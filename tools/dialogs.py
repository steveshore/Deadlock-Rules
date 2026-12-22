"""dialogs.py - write rewrite/data/dialogs.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 11. Reads every dialog template (resource type 5, RT_DIALOG) from the
exe's resource section and writes one object per template: the header (style, position and
size in dialog units, title, font) and every control in template order (id, class, style,
position and size, text or picture number, creation data). Styles are kept as the hex value
of the exe with the names of their bits beside it. Uses the exe reader of buildings.py.

Step 5b (session 82): every call that makes a dialog (an E8 scan for the two import stubs), with
the template id, parent, procedure and parameter read from the pushes before it; each template
gets its openers and procedures, and the opening object lists every procedure with the messages
its switch handles (decoded from the instruction bytes) and what each handler's block calls.
opening.system_dialogs lists the dialogs Windows itself draws: the COMDLG32 file dialog and
every MessageBoxA call.
Step 5c (session 83): control_calls, every call of the ten imports that work on a dialog's
controls or end a dialog (591), with its arguments read from the instructions before it. The
script has its own instruction-length decoder (ilen; compared in session 83 with all 112,841
instructions of the objdump listing) and decodes each routine from its push ebp; mov ebp,esp.
A control id is a constant, a run read from the counting loop around the call (loop_of), what
the callers pass, or a run read by hand whose instruction bytes are checked (MANUAL_IDS). Each
call is placed with its dialogs by following its window handle back to a dialog procedure
(Scan.owners). Each procedure gets commands: the control ids its WM_COMMAND handler tells apart
(cmd_switch walks the compares, subtracts and jump tables). Each dialog gets control_use.

Usage (any Python 3.8+, no packages):
  python -I dialogs.py [--exe PATH] [--out PATH]
  python -I dialogs.py --check [--dlgmd PATH] [--ui PATH]
Defaults as in buildings.py; out = ../data/dialogs.json; dlgmd = dlgmd.py in the Deadlock
Tools folder.
The script stops when a template is not the plain DLGTEMPLATE form, when a template's
parsed length does not match its resource size, or when a style has a bit it cannot name; also
when a call's pushes are not one of the known forms, when a call opens an id the exe has no
template for, when a template has no opener and is not listed in NOT_OPENED, when the exe
imports another dialog-making function, when a procedure's message switch has an instruction
it does not know, or when a message number has no name; in step 5c when a control call's
arguments cannot be read, when a hand-read id's instruction bytes differ, when a WM_COMMAND
switch cannot be read, when a call names an id a template lacks and MISSING_WHY has no
sentence for it, or when a call ends up with no dialog and no reason.
--check runs dlgmd.py (the tool the Original UI Spec's dialog tables were made with) on
every template and compares its table, row by row, with the same table made from the JSON;
it prints each difference; exit code 1 if any. It also looks up every text source that names
a strings.json entry in the strings.json beside --out. With a text copy of the Original UI Spec
(--ui, default ui.txt in the Deadlock Tools folder, made by spec_text.py from a full read) it
also compares every row of the doc's 48 dialog tables (size, font, control count, and each
control's id, kind, text, place and hidden/disabled note) and the message box table of U8.1
with the JSON.
Step 5d also adds opening.commands_against_templates: each procedure's WM_COMMAND cases beside
the controls of each template it serves (cases with no control, buttons with no case, what id 2
does where there is no Cancel button); a difference with no sentence in CASE_WHY, ID2_WHY or
BUTTON_WHY stops the script, and so does a sentence that is no longer needed.
"""
import argparse, hashlib, json, os, re, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, TOOLS, DEF_EXE, EXE_SHA  # noqa: E402
from computer_players import calls_of, check_bytes, fixups, routine_of  # noqa: E402
from strings import imports  # noqa: E402

RT_DIALOG = 5

# Window styles (high word), shared by dialogs and controls; bits 0x20000 and 0x10000 mean
# WS_MINIMIZEBOX / WS_MAXIMIZEBOX on a dialog and WS_GROUP / WS_TABSTOP on a control.
WS = [(0x80000000, "WS_POPUP"), (0x40000000, "WS_CHILD"), (0x20000000, "WS_MINIMIZE"), (0x10000000, "WS_VISIBLE"),
      (0x08000000, "WS_DISABLED"), (0x04000000, "WS_CLIPSIBLINGS"), (0x02000000, "WS_CLIPCHILDREN"),
      (0x01000000, "WS_MAXIMIZE"), (0x00800000, "WS_BORDER"), (0x00400000, "WS_DLGFRAME"),
      (0x00200000, "WS_VSCROLL"), (0x00100000, "WS_HSCROLL"), (0x00080000, "WS_SYSMENU"),
      (0x00040000, "WS_THICKFRAME")]
WS_DIALOG = [(0x00020000, "WS_MINIMIZEBOX"), (0x00010000, "WS_MAXIMIZEBOX")]
WS_CONTROL = [(0x00020000, "WS_GROUP"), (0x00010000, "WS_TABSTOP")]
DS = [(0x1, "DS_ABSALIGN"), (0x2, "DS_SYSMODAL"), (0x4, "DS_3DLOOK"), (0x8, "DS_FIXEDSYS"), (0x10, "DS_NOFAILCREATE"),
      (0x20, "DS_LOCALEDIT"), (0x40, "DS_SETFONT"), (0x80, "DS_MODALFRAME"), (0x100, "DS_NOIDLEMSG"),
      (0x200, "DS_SETFOREGROUND"), (0x400, "DS_CONTROL"), (0x800, "DS_CENTER"), (0x1000, "DS_CENTERMOUSE"),
      (0x2000, "DS_CONTEXTHELP")]
WS_EX = [(0x1, "WS_EX_DLGMODALFRAME"), (0x4, "WS_EX_NOPARENTNOTIFY"), (0x8, "WS_EX_TOPMOST"),
         (0x10, "WS_EX_ACCEPTFILES"), (0x20, "WS_EX_TRANSPARENT"), (0x40, "WS_EX_MDICHILD"),
         (0x80, "WS_EX_TOOLWINDOW"), (0x100, "WS_EX_WINDOWEDGE"), (0x200, "WS_EX_CLIENTEDGE"),
         (0x400, "WS_EX_CONTEXTHELP"), (0x1000, "WS_EX_RIGHT"), (0x2000, "WS_EX_RTLREADING"),
         (0x4000, "WS_EX_LEFTSCROLLBAR"), (0x10000, "WS_EX_CONTROLPARENT"), (0x20000, "WS_EX_STATICEDGE"),
         (0x40000, "WS_EX_APPWINDOW")]

# Control classes given by number in a template, and the names of their style bits (low word).
CLASSES = {0x80: "button", 0x81: "edit", 0x82: "static", 0x83: "listbox", 0x84: "scrollbar", 0x85: "combobox"}
BS_TYPE = ["BS_PUSHBUTTON", "BS_DEFPUSHBUTTON", "BS_CHECKBOX", "BS_AUTOCHECKBOX", "BS_RADIOBUTTON", "BS_3STATE",
           "BS_AUTO3STATE", "BS_GROUPBOX", "BS_USERBUTTON", "BS_AUTORADIOBUTTON", "BS_PUSHBOX", "BS_OWNERDRAW"]
BS = [(0x20, "BS_LEFTTEXT"), (0x40, "BS_ICON"), (0x80, "BS_BITMAP"), (0x100, "BS_LEFT"), (0x200, "BS_RIGHT"),
      (0x400, "BS_TOP"), (0x800, "BS_BOTTOM"), (0x1000, "BS_PUSHLIKE"), (0x2000, "BS_MULTILINE"),
      (0x4000, "BS_NOTIFY"), (0x8000, "BS_FLAT")]
SS_TYPE = ["SS_LEFT", "SS_CENTER", "SS_RIGHT", "SS_ICON", "SS_BLACKRECT", "SS_GRAYRECT", "SS_WHITERECT",
           "SS_BLACKFRAME", "SS_GRAYFRAME", "SS_WHITEFRAME", "SS_USERITEM", "SS_SIMPLE", "SS_LEFTNOWORDWRAP",
           "SS_OWNERDRAW", "SS_BITMAP", "SS_ENHMETAFILE", "SS_ETCHEDHORZ", "SS_ETCHEDVERT", "SS_ETCHEDFRAME"]
SS = [(0x80, "SS_NOPREFIX"), (0x100, "SS_NOTIFY"), (0x200, "SS_CENTERIMAGE"), (0x400, "SS_RIGHTJUST"),
      (0x800, "SS_REALSIZEIMAGE"), (0x1000, "SS_SUNKEN")]
ES = [(0x1, "ES_CENTER"), (0x2, "ES_RIGHT"), (0x4, "ES_MULTILINE"), (0x8, "ES_UPPERCASE"), (0x10, "ES_LOWERCASE"),
      (0x20, "ES_PASSWORD"), (0x40, "ES_AUTOVSCROLL"), (0x80, "ES_AUTOHSCROLL"), (0x100, "ES_NOHIDESEL"),
      (0x400, "ES_OEMCONVERT"), (0x800, "ES_READONLY"), (0x1000, "ES_WANTRETURN"), (0x2000, "ES_NUMBER")]
LBS = [(0x1, "LBS_NOTIFY"), (0x2, "LBS_SORT"), (0x4, "LBS_NOREDRAW"), (0x8, "LBS_MULTIPLESEL"),
       (0x10, "LBS_OWNERDRAWFIXED"), (0x20, "LBS_OWNERDRAWVARIABLE"), (0x40, "LBS_HASSTRINGS"),
       (0x80, "LBS_USETABSTOPS"), (0x100, "LBS_NOINTEGRALHEIGHT"), (0x200, "LBS_MULTICOLUMN"),
       (0x400, "LBS_WANTKEYBOARDINPUT"), (0x800, "LBS_EXTENDEDSEL"), (0x1000, "LBS_DISABLENOSCROLL"),
       (0x2000, "LBS_NODATA"), (0x4000, "LBS_NOSEL")]
CBS_TYPE = [None, "CBS_SIMPLE", "CBS_DROPDOWN", "CBS_DROPDOWNLIST"]
CBS = [(0x10, "CBS_OWNERDRAWFIXED"), (0x20, "CBS_OWNERDRAWVARIABLE"), (0x40, "CBS_AUTOHSCROLL"),
       (0x80, "CBS_OEMCONVERT"), (0x100, "CBS_SORT"), (0x200, "CBS_HASSTRINGS"), (0x400, "CBS_NOINTEGRALHEIGHT"),
       (0x800, "CBS_DISABLENOSCROLL"), (0x2000, "CBS_UPPERCASE"), (0x4000, "CBS_LOWERCASE")]
SBS = [(0x1, "SBS_VERT"), (0x2, "SBS_TOPALIGN or SBS_LEFTALIGN"), (0x4, "SBS_BOTTOMALIGN or SBS_RIGHTALIGN"),
       (0x8, "SBS_SIZEBOX"), (0x10, "SBS_SIZEGRIP")]

# Kind names as dlgmd.py gives them (the Original UI Spec's dialog tables use these words).
MD_BUTTON = {0: "button", 1: "default button", 2: "check box", 3: "check box", 4: "radio", 5: "3-state box",
             6: "3-state box", 7: "group box", 9: "radio", 0xB: "owner-drawn"}
MD_CLASS = {0x81: "edit", 0x82: "text", 0x83: "list", 0x84: "scroll bar", 0x85: "combo"}


# Control classes given by name in a template. The exe registers the Xeno classes itself (0x4408e1: for each,
# mov [ebx+4],window procedure; mov [ebx+0x24],name; RegisterClassA); BorShade comes from Borland's BWCC32.DLL.
XENO = {"XenoVideo": (0x440958, 0x453C2E, 0x47FA33), "XenoCustom": (0x440980, 0x4300A3, 0x47FA46)}
BWCC_NAMES = 0x47FCF4            # the DLL loader 0x4409db's text block: +0x4d 'BWCC32.DLL', +0x58 'BWCCRegister'
BWCC_LOAD = (0x440A69, "8d464d50e8", "8d465850ff35e0205700e8")   # lea eax,[esi+0x4d]; push; LoadLibraryA ... GetProcAddress
BWCC_SLOT = (0x440A90, "891d90fc4700")                              # mov [0x47fc90],ebx
BWCC_CALL = (0x465BBF, "ff1590fc4700")                              # call [0x47fc90] (BWCCRegister, or the stub 0x4409c9)


def custom_classes(exe, dialogs):
    used = {}
    for t in dialogs.values():
        for c in t["controls"]:
            if c["class"] not in CLASSES.values():
                u = used.setdefault(c["class"], {})
                u.setdefault(c["style"], []).append("%d control %d" % (t["id"], c["index"]))
    out = {}
    for name, (at, proc, text) in XENO.items():
        want = bytes.fromhex("c74304") + struct.pack("<I", proc) + bytes.fromhex("c74324") + struct.pack("<I", text)
        if exe.read(at, len(want)) != want or exe.cstr(text) != name:
            raise ValueError("class %s: registration at 0x%x changed" % (name, at))
        out[name] = {"from": "registered by the exe (0x4408e1, RegisterClassA)", "window_procedure": "0x%x" % proc,
                     "name_address": "0x%x" % text, "registered_at": "0x%x" % at}
    out["XenoVideo"]["note"] = ("The video window of the UI spec's U11: the control's place in the dialog is where a "
                                "movie or a still picture is shown.")
    out["XenoCustom"]["note"] = ("A tiled panel (UI U2.3); the low 4 style bits pick its edge: 7 chamfered corners, "
                                 "8 and 9 the two bevels of 0x4300a3's paint routine 0x42ff18.")
    if exe.cstr(BWCC_NAMES + 0x4D) != "BWCC32.DLL" or exe.cstr(BWCC_NAMES + 0x58) != "BWCCRegister":
        raise ValueError("BWCC32.DLL names moved")
    a, first, second = BWCC_LOAD
    if exe.read(a, 5) != bytes.fromhex(first) or exe.read(a + 0x12, 11) != bytes.fromhex(second):
        raise ValueError("BWCC32.DLL loader changed")
    for at, hx in (BWCC_SLOT, BWCC_CALL):
        if exe.read(at, len(hx) // 2) != bytes.fromhex(hx):
            raise ValueError("BWCCRegister slot use at 0x%x changed" % at)
    out["BorShade"] = {
        "from": "BWCC32.DLL (Borland Windows Custom Controls), not part of the exe: loaded by name at 0x440a6d "
                "(LoadLibraryA 'BWCC32.DLL' 0x%x), its BWCCRegister stored in 0x47fc90 (0x440a90) and called at "
                "0x465bbf; if that load fails the slot keeps the stub 0x4409c9. The exe's import table also names "
                "BWCC32.dll (DialogBoxParamA and CreateDialogParamA, see opening), so Windows does not start "
                "the program without the DLL" % (BWCC_NAMES + 0x4D),
        "note": "A shaded line or box drawn by the DLL. The low style bits pick its form; every BorShade in these "
                "templates has 2, a horizontal dip line (BSS_HDIP in Borland's BWCC documentation: 1 group box, "
                "2 horizontal dip, 3 vertical dip, 4 horizontal bump, 5 vertical bump; these names are not from "
                "the exe). The class name is stored only in the templates."}
    for name in used:
        if name not in out:
            raise ValueError("control class %r is not known" % name)
    for name, o in out.items():
        if name not in used:
            raise ValueError("control class %r is in no template" % name)
        o["styles"] = {st: where for st, where in sorted(used[name].items())}
    return dict(sorted(out.items()))


def bits(v, table, what):
    out = []
    for bit, name in table:
        if v & bit:
            out.append(name)
            v &= ~bit
    if v:
        raise ValueError("%s: style bits 0x%x have no name" % (what, v))
    return out


def control_style_names(cls, st, what):
    hi = bits(st & 0xFFFF0000, WS + WS_CONTROL, what)
    lo = st & 0xFFFF
    if cls == 0x80:
        if lo & 0xF >= len(BS_TYPE):
            raise ValueError("%s: button type %d" % (what, lo & 0xF))
        low = [BS_TYPE[lo & 0xF]] + bits(lo & ~0xF, BS, what)
    elif cls == 0x82:
        if lo & 0x1F >= len(SS_TYPE):
            raise ValueError("%s: static type %d" % (what, lo & 0x1F))
        low = [SS_TYPE[lo & 0x1F]] + bits(lo & ~0x1F, SS, what)
    elif cls == 0x81:
        low = ([] if lo & 3 else ["ES_LEFT"]) + bits(lo, ES, what)
    elif cls == 0x83:
        low = bits(lo, LBS, what)
    elif cls == 0x85:
        low = ([CBS_TYPE[lo & 3]] if lo & 3 else []) + bits(lo & ~3, CBS, what)
    elif cls == 0x84:
        low = ([] if lo & 1 else ["SBS_HORZ"]) + bits(lo, SBS, what)
    else:
        low = ["0x%x" % lo] if lo else []     # a class given by name: its own style bits, kept as a number
    return hi + low


def md_kind(cls, st):
    if cls == 0x80:
        return MD_BUTTON.get(st & 0xF, "button %x" % (st & 0xF))
    if cls == 0x82 and (st & 0x1F) == 0xE:
        return "picture"
    if cls == 0x82 and (st & 0x1F) in (4, 5, 6, 7, 8, 9):
        return "frame"
    if isinstance(cls, int):
        return MD_CLASS.get(cls, hex(cls))
    return cls


class Res:
    """The exe's resource directory (data directory 2)."""

    def __init__(self, exe):
        self.exe, d = exe, exe.data
        pe = struct.unpack_from("<I", d, 0x3C)[0]
        rva, size = struct.unpack_from("<II", d, pe + 24 + 96 + 2 * 8)
        self.va, self.size = exe.base + rva, size
        self.root = exe.off(self.va)

    def entries(self, off):
        d = self.exe.data
        nn, ni = struct.unpack_from("<HH", d, off + 12)
        return [struct.unpack_from("<II", d, off + 16 + 8 * k) for k in range(nn + ni)]

    def of_type(self, rtype):
        """[(id, language, address, size, code page)] for every resource of a type, in directory order."""
        d, out = self.exe.data, []
        for tid, tp in self.entries(self.root):
            if tid != rtype:
                continue
            if not tp & 0x80000000:
                raise ValueError("resource type %d: no name directory" % rtype)
            for nid, np in self.entries(self.root + (tp & 0x7FFFFFFF)):
                if nid & 0x80000000:
                    raise ValueError("resource type %d: a resource named by a string" % rtype)
                for lid, lp in self.entries(self.root + (np & 0x7FFFFFFF)):
                    rva, size, cp, _ = struct.unpack_from("<IIII", d, self.root + lp)
                    out.append((nid, lid, self.exe.base + rva, size, cp))
        return out


def template(exe, rid, lang, addr, size):
    d = exe.data
    start = exe.off(addr, size)
    if start % 4:
        raise ValueError("dialog %d: template not on a 4-byte boundary" % rid)
    style, ex, n, x, y, cx, cy = struct.unpack_from("<IIHhhhh", d, start)
    if style & 0xFFFF == 1 and style >> 16 == 0xFFFF:
        raise ValueError("dialog %d: extended template (DLGTEMPLATEEX)" % rid)
    o = start + 18

    def ustr(o):
        e = o
        while d[e:e + 2] != b"\0\0":
            e += 2
        return d[o:e].decode("utf-16-le"), e + 2

    def sz_or_ord(o):
        c = struct.unpack_from("<H", d, o)[0]
        if c == 0xFFFF:
            return struct.unpack_from("<H", d, o + 2)[0], o + 4
        if c == 0:
            return "", o + 2
        return ustr(o)

    what = "dialog %d" % rid
    menu, o = sz_or_ord(o)
    cls, o = sz_or_ord(o)
    title, o = ustr(o)
    rec = {"id": rid, "id_hex": "0x%x" % rid, "language": lang, "address": "0x%x" % addr, "file_offset": "0x%x" % start,
           "size": size, "title": title, "x": x, "y": y, "w": cx, "h": cy,
           "style": "0x%08x" % style,
           "style_names": bits(style & 0xFFFF0000, WS + WS_DIALOG, what) + bits(style & 0xFFFF, DS, what),
           "ex_style": "0x%08x" % ex, "ex_style_names": bits(ex, WS_EX, what),
           "menu": menu or None, "class": cls or None}
    if style & 0x40:
        pt = struct.unpack_from("<H", d, o)[0]
        face, o = ustr(o + 2)
        rec["font"] = {"point_size": pt, "face": face}
    else:
        rec["font"] = None
    rec["control_count"] = n
    controls = []
    for i in range(n):
        o = start + ((o - start + 3) & ~3)
        st, ex2, x2, y2, w2, h2, cid = struct.unpack_from("<IIhhhhH", d, o)
        o += 18
        c, o = sz_or_ord(o)
        t, o = sz_or_ord(o)
        extra = struct.unpack_from("<H", d, o)[0]
        data = d[o + 2:o + 2 + extra]
        o += 2 + extra
        w = "%s control %d (id %d)" % (what, i, cid)
        if isinstance(c, int) and c not in CLASSES:
            raise ValueError("%s: class 0x%x" % (w, c))
        ctl = {"index": i, "id": cid, "class": CLASSES[c] if isinstance(c, int) else c,
               "kind": md_kind(c, st), "x": x2, "y": y2, "w": w2, "h": h2}
        if isinstance(t, int):
            ctl["text"], ctl["image"] = None, t     # the title is a resource number (a bitmap or icon)
        else:
            ctl["text"] = t
        ctl["visible"] = bool(st & 0x10000000)
        ctl["disabled"] = bool(st & 0x08000000)
        ctl["style"] = "0x%08x" % st
        ctl["style_names"] = control_style_names(c, st, w)
        ctl["ex_style"] = "0x%08x" % ex2
        if ex2:
            ctl["ex_style_names"] = bits(ex2, WS_EX, w)
        if extra:
            ctl["creation_data"] = data.hex()
        controls.append(ctl)
    used = o - start
    if not 0 <= size - used < 4:
        raise ValueError("%s: parsed %d bytes of %d" % (what, used, size))
    if any(d[start + used:start + size]):
        raise ValueError("%s: bytes after the last control are not 0" % what)
    rec["controls"] = controls
    return rec


# ---- step 5b: who opens each template, and with which procedure --------------------------------------------
# The two imports and what they make. Both come from BWCC32.dll, not USER32.
OPEN_API = {"BWCC32.dll!DialogBoxParamA": True, "BWCC32.dll!CreateDialogParamA": False}   # name: modal
# Any other import that could make or run a dialog must be absent (the scan stops if one is imported).
NO_API = ("DialogBoxA", "DialogBoxIndirect", "CreateDialogA", "CreateDialogIndirect", "DialogBoxParamW",
          "CreateDialogParamW", "PropertySheet", "BWCCMessageBox", "MessageBoxIndirect")
HINST = "ff35bcd84d00"           # push d[0x4dd8bc], the program's instance handle
# Pushes of the parent window (third argument), by their bytes.
PARENT = {"ff35c4d84d00": "d[0x4dd8c4], the main window", "57": "edi", "53": "ebx", "56": "esi", "52": "edx",
          "ff7508": "the routine's first argument [ebp+0x8]", "ff750c": "the routine's second argument [ebp+0xc]"}
PARENT_CALL = "USER32.DLL!GetActiveWindow"   # call stub; push eax
# Pushes of the dialog's parameter (fifth argument, lParam of WM_INITDIALOG).
LPARAM = {"50": "eax", "53": "ebx", "56": "esi", "52": "edx", "ff7508": "the routine's first argument [ebp+0x8]",
          "ff3540eb5700": "d[0x57eb40]"}
# The message box 0x45a5fc picks its template in edx before the call: (address, bytes before the id, meaning).
MSGBOX_CALL = 0x45A67D
MSGBOX_IDS = [(0x45A63A, "ba", "any other buttons value"), (0x45A644, "ba", "buttons value 4"),
              (0x45A655, "ba", "buttons value 6 or 0x18")]
MSGBOX_CHECK = (0x45A63F, "83f8047507baa2280000eb0f83f806740583f8187505baa1280000")
MSGBOX_ID_PUSH = "0fb7c250"      # movzx eax,dx; push eax
# A dialog procedure nothing opens (exe_facts.md session 37): no call, no jump and no address of it in the exe.
UNUSED_PROCS = {0x410C99: "the unused Mplayer joining-box procedure (UI U6.5)",
                0x43D0A8: "the unused name-entry procedure (UI U6.1)",
                0x45F0D7: "the unused territory-picker procedure (UI U6.6)"}
# Templates no call opens, with what was checked.
NOT_OPENED = {20000: ("no call pushes 20000 (0x4e20) as a template id: the code holds the value twice, as the "
                      "factor of an imul at 0x429d4e and as a memset size pushed at 0x42fb8a",
                      [(0x429D4E, "69d2"), (0x42FB8A, "68")])}      # imul edx,edx,imm32; push imm32


def h(a):
    return "0x%x" % a


def _back(exe, end, table, what):
    """The entry of table whose bytes end at address end; exactly one must match."""
    hits = [(k, v) for k, v in table.items() if exe.read(end - len(k) // 2, len(k) // 2).hex() == k]
    if len(hits) != 1:
        raise ValueError("%s before 0x%x: %d known forms match (%s)" % (
            what, end, len(hits), exe.read(end - 8, 8).hex()))
    k, v = hits[0]
    return end - len(k) // 2, v


def imm_uses(exe, value):
    """Addresses in the code section of every dword equal to value that the relocation table does not mark."""
    va, _, raw, rsize = exe.secs[0]
    pat, d, out, o = struct.pack("<I", value), exe.data, [], exe.secs[0][2]
    fx = fixups(exe)
    while True:
        o = d.find(pat, o, raw + rsize)
        if o < 0:
            return out
        if va + o - raw not in fx:
            out.append(va + o - raw)
        o += 1


def open_scan(exe, dialogs):
    slots, stubs = imports(exe)
    for name in slots.values():
        if any(name.split("!")[1].startswith(n) for n in NO_API):
            raise ValueError("import %s can make a dialog: not handled" % name)
    fx = fixups(exe)
    va, _, raw, rsize = exe.secs[0]
    d = exe.data
    get_active = [a for a, n in stubs.items() if n == PARENT_CALL]
    if len(get_active) != 1:
        raise ValueError("stub of %s" % PARENT_CALL)
    api = {}
    for name, modal in OPEN_API.items():
        st = [a for a, n in stubs.items() if n == name]
        sl = [a for a, n in slots.items() if n == name]
        if len(st) != 1 or len(sl) != 1:
            raise ValueError("%s: %d stubs, %d slots" % (name, len(st), len(sl)))
        stub, slot = st[0], sl[0]
        # the slot's address is held only by the stub; the stub is reached only by E8 calls
        held = sorted(a for a in fx if struct.unpack("<I", exe.read(a, 4))[0] == slot)
        if held != [stub + 2]:
            raise ValueError("%s: slot 0x%x is held at %s" % (name, slot, [h(a) for a in held]))
        if any(struct.unpack("<I", exe.read(a, 4))[0] == stub for a in fx):
            raise ValueError("%s: the stub's address is stored somewhere" % name)
        for o in range(raw, raw + rsize - 5):
            if d[o] in (0xE9,) and va + o - raw + 5 + struct.unpack_from("<i", d, o + 1)[0] == stub:
                raise ValueError("%s: a jump to the stub at 0x%x" % (name, va + o - raw))
        api[name] = {"import": name, "stub": h(stub), "slot": h(slot), "modal": modal,
                     "calls": len(calls_of(exe, stub))}

    if exe.read(MSGBOX_CHECK[0], len(MSGBOX_CHECK[1]) // 2).hex() != MSGBOX_CHECK[1]:
        raise ValueError("message box template choice at 0x%x changed" % MSGBOX_CHECK[0])
    opens, procs, pushed = [], {}, set()
    for name, modal in OPEN_API.items():
        for call in calls_of(exe, int(api[name]["stub"], 16)):
            e = call - 6
            if exe.read(e, 6).hex() != HINST:
                raise ValueError("call 0x%x: the instance push is not %s" % (call, HINST))
            # template id
            if call == MSGBOX_CALL:
                if exe.read(e - 4, 4).hex() != MSGBOX_ID_PUSH:
                    raise ValueError("message box id push changed")
                e -= 4
                ids = []
                for at, pre, why in MSGBOX_IDS:
                    if exe.read(at, 1).hex() != pre:
                        raise ValueError("message box id at 0x%x" % at)
                    ids.append((struct.unpack("<I", exe.read(at + 1, 4))[0], h(at), why))
            else:
                if exe.read(e - 5, 1) != b"\x68" or (e - 4) in fx:
                    raise ValueError("call 0x%x: the template id is not a pushed number (%s)" % (
                        call, exe.read(e - 8, 8).hex()))
                ids = [(struct.unpack("<I", exe.read(e - 4, 4))[0], h(e - 5), None)]
                e -= 5
            # parent window
            if exe.read(e - 6, 1) == b"\xe8" and exe.read(e - 1, 1) == b"\x50" and \
                    e - 1 + struct.unpack("<i", exe.read(e - 5, 4))[0] == get_active[0]:
                e, parent = e - 6, "the result of GetActiveWindow() (call at %s)" % h(e - 6)
            else:
                e, parent = _back(exe, e, PARENT, "call 0x%x: parent push" % call)
            # dialog procedure
            if exe.read(e - 5, 1) != b"\x68" or (e - 4) not in fx:
                raise ValueError("call 0x%x: the procedure is not a pushed address" % call)
            proc = struct.unpack("<I", exe.read(e - 4, 4))[0]
            e -= 5
            if exe.read(proc, 3) != b"\x55\x8b\xec":
                raise ValueError("procedure 0x%x does not start with push ebp; mov ebp,esp" % proc)
            # lParam
            if (e - 4) in fx and exe.read(e - 5, 1) == b"\x68":
                lp = "the address %s" % h(struct.unpack("<I", exe.read(e - 4, 4))[0])
            elif exe.read(e - 2, 1) == b"\x6a":
                if exe.read(e - 1, 1).hex() in LPARAM:       # 6a 50 could be push 0x50 or ..6a; push eax
                    raise ValueError("call 0x%x: lParam bytes %s cannot be told apart" % (call, exe.read(e - 2, 2).hex()))
                lp = exe.read(e - 1, 1)[0]
            else:
                _, lp = _back(exe, e, LPARAM, "call 0x%x: lParam push" % call)
            for tid, at, why in ids:
                if str(tid) not in dialogs:
                    raise ValueError("call 0x%x opens template %d, which the exe does not have" % (call, tid))
                pushed.add(tid)
                o = {"call": h(call), "routine": h(routine_of(exe, call)), "api": name.split("!")[1], "modal": modal,
                     "procedure": h(proc), "parent": parent, "lparam": lp, "id_at": at}
                if why:
                    o["when"] = why
                opens.append((tid, o))
                p = procs.setdefault(proc, {"address": h(proc), "templates": [], "opened_at": []})
                if tid not in p["templates"]:
                    p["templates"].append(tid)
                if h(call) not in p["opened_at"]:
                    p["opened_at"].append(h(call))
    return api, opens, procs, pushed


def attach(exe, data):
    """Add openers and procedures to the dialogs of data, and the opening object."""
    dialogs = data["dialogs"]
    api, opens, procs, pushed = open_scan(exe, dialogs)
    for t in dialogs.values():
        t["openers"], t["procedures"] = [], []
    for tid, o in sorted(opens, key=lambda x: (x[0], int(x[1]["call"], 16))):
        t = dialogs[str(tid)]
        t["openers"].append(o)
        if o["procedure"] not in t["procedures"]:
            t["procedures"].append(o["procedure"])
    not_opened = {}
    for rid, t in dialogs.items():
        # move the two new keys before controls
        c = t.pop("controls")
        t["controls"] = c
        if not t["openers"]:
            if int(rid) not in NOT_OPENED:
                raise ValueError("template %s is opened by no call and is not in NOT_OPENED" % rid)
            why, known = NOT_OPENED[int(rid)]
            uses = imm_uses(exe, int(rid))
            if uses != [a + len(hx) // 2 for a, hx in known] or any(
                    exe.read(a, len(hx) // 2).hex() != hx for a, hx in known):
                raise ValueError("template %s: its id is in the code at %s" % (rid, [h(a) for a in uses]))
            not_opened[rid] = {"title": t["title"], "why": why, "value_in_code_at": [h(a) for a, _ in known]}
    for tid in NOT_OPENED:
        if tid in pushed:
            raise ValueError("template %d is opened after all" % tid)
    fx = fixups(exe)
    unused = {}
    for a, what in UNUSED_PROCS.items():
        if a in procs or calls_of(exe, a) or any(struct.unpack("<I", exe.read(x, 4))[0] == a for x in fx):
            raise ValueError("procedure 0x%x is used" % a)
        if exe.read(a, 3) != b"\x55\x8b\xec":
            raise ValueError("0x%x is not a routine start" % a)
        unused[a] = {"address": h(a), "what": what + ": no call of it, and the relocation table marks no dword "
                     "holding its address"}
    plist = [procs[a] for a in sorted(procs)]
    for p in plist:
        p["templates"].sort()
        p["opened_at"].sort(key=lambda s: int(s, 16))
    add_dispatch(exe, plist + list(unused.values()))
    # every routine that opens a dialog must itself be called, or have its address stored, somewhere
    held = {}
    for x in fx:
        held.setdefault(struct.unpack("<I", exe.read(x, 4))[0], []).append(x)
    for t in dialogs.values():
        for o in t["openers"]:
            r = int(o["routine"], 16)
            o["routine_calls"] = len(calls_of(exe, r))
            if held.get(r):
                o["routine_address_at"] = [h(x) for x in sorted(held[r])]
            if not o["routine_calls"] and not held.get(r):
                raise ValueError("opener routine 0x%x is never called" % r)
    data["opening"] = {
        "notes": [
            "Every dialog is made by one of two imports, and both come from BWCC32.dll (Borland Windows Custom "
            "Controls), not from USER32: the DLL's own DialogBoxParamA (modal: returns when the dialog ends, "
            "with the value given to EndDialog) and CreateDialogParamA (modeless: returns the window at once). "
            "The exe imports no other function that makes a dialog; each import slot is read only by its "
            "jmp [slot] stub and each stub is reached only by direct calls, all listed here.",
            "Each call pushes, last to first: the instance handle d[0x4dd8bc], the template id, the parent "
            "window, the dialog procedure's address and the parameter WM_INITDIALOG gets as lParam. parent and "
            "lparam say which push it is (a number is a constant; a register or argument is the calling "
            "routine's value at that point).",
            "The message box 0x45a5fc is the one call whose template id is not a constant: it opens 10400, "
            "10401 or 10402 by its buttons argument (when says which); the same call is listed under each.",
            "A template can have several procedures (10400 is also the layout of the waiting and progress "
            "boxes, 9875 of several pickers), and one procedure can serve two templates.",
            "routine is the start of the routine holding the call (the nearest push ebp; mov ebp,esp before "
            "it); routine_calls counts the direct calls of that routine and routine_address_at lists the "
            "dwords the relocation table marks as holding its address (a handler table or a pushed "
            "procedure). Every opener's routine has at least one of the two.",
            "procedures: for each dialog procedure the messages its switch on the message number handles, "
            "decoded from the cmp / sub / dec and jump instructions after the procedure loads [ebp+0xc]; "
            "handler is where that case's code starts and other_messages the address every other message "
            "goes to (the procedure returns 0 there). calls lists, in address order, the targets of the "
            "call instructions in the handler's block (from handler to the next handler, the default exit "
            "or the next routine): an import by name, a routine by address. Message 0x1a0a (WM_USER + "
            "0x160a) is the program's own."],
        "api": list(api.values()),
        "counts": {"calls": sum(a["calls"] for a in api.values()),
                   "modal_calls": sum(a["calls"] for a in api.values() if a["modal"]),
                   "modeless_calls": sum(a["calls"] for a in api.values() if not a["modal"]),
                   "templates_opened": len(pushed), "templates_not_opened": len(not_opened),
                   "procedures": len(plist)},
        "templates_not_opened": not_opened,
        "procedures_not_used": list(unused.values()),
        "system_dialogs": system_dialogs(exe),
        "procedures": plist,
    }
    return data


# ---- message dispatch of a dialog procedure -------------------------------------------------------------
WM = {0x02: "WM_DESTROY", 0x05: "WM_SIZE", 0x06: "WM_ACTIVATE", 0x07: "WM_SETFOCUS", 0x0F: "WM_PAINT",
      0x10: "WM_CLOSE", 0x14: "WM_ERASEBKGND", 0x1C: "WM_ACTIVATEAPP", 0x20: "WM_SETCURSOR", 0x2B: "WM_DRAWITEM",
      0x2C: "WM_MEASUREITEM", 0x2D: "WM_DELETEITEM", 0x2E: "WM_VKEYTOITEM", 0x2F: "WM_CHARTOITEM",
      0x46: "WM_WINDOWPOSCHANGING", 0x47: "WM_WINDOWPOSCHANGED", 0x4E: "WM_NOTIFY", 0x53: "WM_HELP",
      0x7B: "WM_CONTEXTMENU", 0x82: "WM_NCDESTROY", 0x84: "WM_NCHITTEST", 0x100: "WM_KEYDOWN", 0x101: "WM_KEYUP",
      0x102: "WM_CHAR", 0x110: "WM_INITDIALOG", 0x111: "WM_COMMAND", 0x112: "WM_SYSCOMMAND", 0x113: "WM_TIMER",
      0x114: "WM_HSCROLL", 0x115: "WM_VSCROLL", 0x132: "WM_CTLCOLORMSGBOX", 0x133: "WM_CTLCOLOREDIT",
      0x134: "WM_CTLCOLORLISTBOX", 0x135: "WM_CTLCOLORBTN", 0x136: "WM_CTLCOLORDLG",
      0x137: "WM_CTLCOLORSCROLLBAR", 0x138: "WM_CTLCOLORSTATIC", 0x200: "WM_MOUSEMOVE", 0x201: "WM_LBUTTONDOWN",
      0x202: "WM_LBUTTONUP", 0x203: "WM_LBUTTONDBLCLK", 0x204: "WM_RBUTTONDOWN", 0x205: "WM_RBUTTONUP",
      0x30F: "WM_QUERYNEWPALETTE", 0x311: "WM_PALETTECHANGED", 0x3B9: "MM_MCINOTIFY"}
# Instructions a procedure may have before it loads the message number.
PROLOGUE = [("55", 1), ("8bec", 2), ("83c4", 3), ("81c4", 6), ("51", 1), ("53", 1), ("56", 1), ("57", 1),
            ("8b5d08", 3), ("8b7508", 3), ("8b7d08", 3), ("8b5d10", 3), ("8b7510", 3), ("8b7d10", 3),
            ("8b5d14", 3), ("8b7514", 3), ("8b7d14", 3), ("bb", 5), ("be", 5), ("bf", 5)]   # last: mov reg,imm32
LOAD_MSG = [("8b450c", 3, "eax", 32), ("0fb7450c", 4, "eax", 16), ("8b550c", 3, "edx", 32), ("0fb7550c", 4, "edx", 16)]


def _rel(exe, a, n):
    v = exe.read(a, n)
    return struct.unpack("<b" if n == 1 else "<i", v)[0]


def dispatch(exe, proc):
    """({message number: handler address}, default address, message width) of a dialog procedure's switch."""
    a = proc
    while True:
        for hx, n, reg, width in LOAD_MSG:
            if exe.read(a, n).hex() == hx:
                break
        else:
            for hx, n in PROLOGUE:
                if exe.read(a, len(hx) // 2).hex() == hx:
                    a += n
                    break
            else:
                raise ValueError("procedure 0x%x: unknown instruction at 0x%x (%s)" % (proc, a, exe.read(a, 8).hex()))
            continue
        a += n
        break
    if reg != "eax":
        raise ValueError("procedure 0x%x: the message number is in %s" % (proc, reg))
    cases, defaults = {}, set()

    def case(msg, target, at):
        if msg in cases and cases[msg] != target:
            raise ValueError("procedure 0x%x: message 0x%x twice" % (proc, msg))
        cases[msg] = target

    def walk(a, k, last):
        # eax = message - k; last = the value eax was last compared with (None after sub / dec: compared with 0)
        while True:
            b = exe.read(a, 6)
            if b[0] == 0x3D:                                   # cmp eax,imm32
                last, a = struct.unpack("<I", b[1:5])[0], a + 5
            elif b[0] == 0x83 and b[1] == 0xF8:                # cmp eax,imm8
                last, a = b[2], a + 3
            elif b[0] == 0x2D:                                 # sub eax,imm32
                k, last, a = k + struct.unpack("<I", b[1:5])[0], 0, a + 5
            elif b[0] == 0x83 and b[1] == 0xE8:                # sub eax,imm8
                k, last, a = k + b[2], 0, a + 3
            elif b[0] == 0x48:                                 # dec eax
                k, last, a = k + 1, 0, a + 1
            elif b[0] in (0x7F, 0x74, 0x75, 0xEB) or (b[0] == 0x0F and b[1] in (0x8F, 0x84, 0x85)) or b[0] == 0xE9:
                if b[0] == 0x0F:
                    op, t, a = b[1] - 0x10, a + 6 + _rel(exe, a + 2, 4), a + 6
                elif b[0] == 0xE9:
                    op, t, a = 0xEB, a + 5 + _rel(exe, a + 1, 4), a + 5
                else:
                    op, t, a = b[0], a + 2 + _rel(exe, a + 1, 1), a + 2
                if op == 0xEB:
                    defaults.add(t)
                    return
                if last is None:
                    raise ValueError("procedure 0x%x: a jump at 0x%x with nothing compared" % (proc, a))
                if op == 0x7F:                                 # jg: the upper half of the switch
                    walk(t, k, None)
                elif op == 0x74:
                    case(last + k, t, a)
                else:                                          # jne: this case falls through, the rest is default
                    case(last + k, a, a)
                    defaults.add(t)
                    return
            else:
                raise ValueError("procedure 0x%x: unknown switch instruction at 0x%x (%s)" % (proc, a, b.hex()))

    walk(a, 0, None)
    if len(defaults) != 1:
        raise ValueError("procedure 0x%x: %d default targets" % (proc, len(defaults)))
    return cases, defaults.pop(), width


def message_name(m):
    if m in WM:
        return WM[m]
    if m >= 0x400:
        return "application message (WM_USER + 0x%x)" % (m - 0x400)
    raise ValueError("message 0x%x has no name" % m)


def block_calls(exe, lo, hi, stubs):
    """Targets of the E8 calls in lo..hi-1 that go to a routine start or an import stub, in order."""
    out = []
    d, o0 = exe.data, exe.off(lo)
    va, size = exe.secs[0][0], exe.secs[0][1]
    for o in range(o0, o0 + hi - lo - 4):
        if d[o] == 0xE8:
            a = lo + o - o0
            t = a + 5 + struct.unpack_from("<i", d, o + 1)[0]
            if t in stubs:
                out.append(stubs[t].split("!")[1])
            elif va <= t < va + size - 3 and exe.read(t, 3) == bytes.fromhex("558bec"):
                out.append(h(t))
    return out


def add_dispatch(exe, plist):
    _, stubs = imports(exe)
    for p in plist:
        proc = int(p["address"], 16)
        cases, default, width = dispatch(exe, proc)
        # a handler's block runs to the next handler, the default exit or the procedure's end
        nxt = exe.data.find(bytes.fromhex("558bec"), exe.off(proc) + 3) - exe.off(proc) + proc
        marks = sorted(set(cases.values()) | {default, nxt})
        p["messages"] = []
        for m, t in sorted(cases.items()):
            end = min(x for x in marks if x > t)
            p["messages"].append({"message": h(m), "name": message_name(m), "handler": h(t),
                                  "calls": block_calls(exe, t, end, stubs)})
        p["other_messages"] = h(default)
        if width == 16:
            p["message_read_as"] = "the low word of the message number (movzx eax,w[ebp+0xc])"


# ---- system dialogs: the two COMDLG32 file dialogs and USER32's MessageBoxA ------------------------------
FILE_DLG = 0x43834F              # the routine (save flag): returns the name buffer 0x4d2ae0, or 0 when cancelled
# test ebx,ebx; je +0x75; test ebx,ebx; jne +0x71: both jumps go to 0x4383d4, so the code between them and
# 0x4383d4 (a default name '%s%03d' + '.SAV' from the race tag and the turn) is never run.
FILE_DLG_DEAD = (0x43835B, "85db747585db7571")
FILE_DLG_FILL = (0x4383D4, "beb3d44700" "bff82b4d00" "8bc7" "a5" "66a5"        # '*.sav' -> 0x4d2bf8
                 "6a4c6a008d45b450e85c6f020083c40c"                               # memset(record, 0, 0x4c)
                 "c605e02a4d0000"                                                 # name buffer = ""
                 "c745b44c000000" "a1c4d84d00" "8945b8" "c745c08c174a00" "c745d0e02a4d00" "c745d418010000"
                 "c745d8f82b4d00" "c745dc18010000" "c745e80a000000" "c745f0afd44700"
                 "85db7411" "8d45b450e8")                                         # save flag != 0: GetSaveFileNameA
OFN = [(1, "OFN_READONLY"), (2, "OFN_OVERWRITEPROMPT"), (4, "OFN_HIDEREADONLY"), (8, "OFN_NOCHANGEDIR"),
       (0x10, "OFN_SHOWHELP"), (0x20, "OFN_ENABLEHOOK"), (0x40, "OFN_ENABLETEMPLATE")]
FILE_DLG_CALLS = {0x41065C: ("6a00", 0), 0x43847E: ("6a01", 1), 0x438813: ("6a00", 0)}
MB = {0: "MB_OK", 4: "MB_YESNO"}
MAIN_WINDOW = 0x4DD8C4
# Pushes before a MessageBoxA call, as regular expressions on the hex of the bytes: (pattern, kind).
MB_FORMS = [("6a([0-9a-f]{2})", "imm8"), ("68([0-9a-f]{8})", "addr"), ("ff35([0-9a-f]{8})", "cell"),
            ("8d45[0-9a-f]{2}50", "local"), ("8d85[0-9a-f]{8}50", "local"), ("ff1500024a0050", "strerror"),
            ("83c81050", "flags"), ("53", "ebx"), ("56", "esi")]
MB_CALLS = 8


def _le(hx):
    return struct.unpack("<I", bytes.fromhex(hx))[0]


def _mb_args(exe, call):
    """The four pushes before a MessageBoxA call, nearest first (hwnd, text, caption, type); one parse only."""
    import re
    tail = exe.read(call - 40, 40).hex()
    found = []

    def go(end, got):
        if len(got) == 4:
            found.append(got)
            return
        for pat, kind in MB_FORMS:
            m = re.search("(?:" + pat + ")$", tail[:end])
            if m and (m.end() - m.start()) % 2 == 0 and m.start() % 2 == 0:
                go(m.start(), got + [(kind, m.group(1) if m.lastindex else None, call - 40 + m.start() // 2)])

    go(len(tail), [])
    fx = fixups(exe)
    good = []
    for got in found:
        ok = True
        for kind, val, at in got:
            if kind == "addr" and at + 1 not in fx:
                ok = False
            if kind == "cell" and at + 2 not in fx:
                ok = False
        if ok:
            good.append(got)
    if len(good) != 1:
        raise ValueError("MessageBoxA call 0x%x: %d ways to read its pushes (%s)" % (call, len(good), tail))
    return good[0]


def _mb_value(exe, kind, val, role):
    fx = fixups(exe)
    if kind == "imm8":
        v = int(val, 16)
        if role == "type":
            if v not in MB:
                raise ValueError("MessageBoxA type %d" % v)
            return "%d (%s)" % (v, MB[v])
        if v:
            raise ValueError("MessageBoxA %s = %d" % (role, v))
        return "0 (no owner window)" if role == "owner" else 0
    if kind == "addr":
        a = _le(val)
        return {"address": h(a), "text": exe.cstr(a)}
    if kind == "cell":
        a = _le(val)
        if a == MAIN_WINDOW:
            return "d[0x4dd8c4], the main window"
        if a not in fx:
            raise ValueError("MessageBoxA: cell 0x%x holds no address" % a)
        p = struct.unpack("<I", exe.read(a, 4))[0]
        return {"pointer_at": h(a), "address": h(p), "text": exe.cstr(p)}
    return {"local": "a text the routine builds in a local buffer",
            "strerror": "the result of the call through d[0x4a0200]",
            "flags": "the routine's flags value with 0x10 (MB_ICONHAND) set",
            "ebx": "ebx", "esi": "esi"}[kind]


def system_dialogs(exe):
    slots, stubs = imports(exe)
    by = {n: a for a, n in stubs.items()}
    known = {"COMDLG32.DLL!GetSaveFileNameA", "COMDLG32.DLL!GetOpenFileNameA", "USER32.DLL!MessageBoxA"}
    for n in slots.values():
        if (n.startswith("COMDLG32") or "MessageBox" in n) and n not in known:
            raise ValueError("import %s shows a system dialog: not handled" % n)
    for a, hx in (FILE_DLG_DEAD, FILE_DLG_FILL):
        if exe.read(a, len(hx) // 2).hex() != hx:
            raise ValueError("file dialog routine changed at 0x%x" % a)
    save, load = calls_of(exe, by["COMDLG32.DLL!GetSaveFileNameA"]), calls_of(exe, by["COMDLG32.DLL!GetOpenFileNameA"])
    if save != [0x438442] or load != [0x438453]:
        raise ValueError("file dialog calls moved")
    callers = calls_of(exe, FILE_DLG)
    if sorted(callers) != sorted(FILE_DLG_CALLS):
        raise ValueError("file dialog callers: %s" % [h(a) for a in callers])
    for a, (hx, _) in FILE_DLG_CALLS.items():
        if exe.read(a - 2, 2).hex() != hx:
            raise ValueError("file dialog caller 0x%x" % a)
    filt, o = [], exe.off(0x4A178C)
    while exe.data[o]:
        e = exe.data.index(b"\0", o)
        filt.append(exe.data[o:e].decode("cp1252"))
        o = e + 1
    if len(filt) % 2:
        raise ValueError("file dialog filter is not pairs")
    files = {
        "routine": h(FILE_DLG),
        "what": "The Windows file dialog of COMDLG32.DLL, not a template of the exe: 0x43834f(save) fills an "
                "OPENFILENAME record (0x4c bytes, zeroed first) and calls GetSaveFileNameA when save is not 0 "
                "(0x438442), else GetOpenFileNameA (0x438453); it returns the file name buffer 0x4d2ae0, or 0 "
                "when the dialog was cancelled.",
        "record": {"lStructSize": 0x4C, "hwndOwner": "d[0x4dd8c4], the main window",
                   "lpstrFilter": {"address": "0x4a178c",
                                   "pairs": [[filt[i], filt[i + 1]] for i in range(0, len(filt), 2)]},
                   "lpstrFile": "0x4d2ae0, set to an empty text first", "nMaxFile": 0x118,
                   "lpstrFileTitle": "0x4d2bf8, set to '%s' first" % exe.cstr(0x47D4B3), "nMaxFileTitle": 0x118,
                   "Flags": "0xa", "Flags_names": [n for b, n in OFN if 0xA & b],
                   "lpstrDefExt": {"address": "0x47d4af", "text": exe.cstr(0x47D4AF)},
                   "other_fields": "0: no title, no start folder, no hook, no template"},
        "never_run": "0x43835f-0x4383d3: test ebx,ebx; je 0x4383d4; test ebx,ebx; jne 0x4383d4 jumps past it for "
                     "every value, so the default name it would build (format '%s' 0x47d4a7 from the local "
                     "player's race tag and the turn, then '%s' 0x47d4ae) is never used." % (
                         exe.cstr(0x47D4A7), exe.cstr(0x47D4AE)),
        "callers": [{"call": h(a), "routine": h(routine_of(exe, a)), "save": FILE_DLG_CALLS[a][1]}
                    for a in sorted(FILE_DLG_CALLS)],
    }
    boxes = []
    mcalls = calls_of(exe, by["USER32.DLL!MessageBoxA"])
    if len(mcalls) != MB_CALLS:
        raise ValueError("%d MessageBoxA calls" % len(mcalls))
    for c in mcalls:
        hwnd, text, cap, typ = _mb_args(exe, c)
        boxes.append({"call": h(c), "routine": h(routine_of(exe, c)),
                      "owner": _mb_value(exe, hwnd[0], hwnd[1], "owner"),
                      "text": _mb_value(exe, text[0], text[1], "text"),
                      "caption": _mb_value(exe, cap[0], cap[1], "caption"),
                      "type": _mb_value(exe, typ[0], typ[1], "type")})
    return {"notes": ["Dialogs the exe shows without a template of its own. They are drawn by Windows, not by "
                      "the game's dialog code (no tiled background, no game font).",
                      "message_boxes: every call of USER32's MessageBoxA (8). The game's own message box is "
                      "0x45a5fc with templates 10400-10402; these calls are the exceptions."],
            "file_dialog": files, "message_boxes": boxes}


# ---- an instruction-length decoder for the 32-bit code section (used by step 5c) --------------------------
_ONE = set([0x06, 0x07, 0x0E, 0x16, 0x17, 0x1E, 0x1F, 0x27, 0x2F, 0x37, 0x3F, 0xC3, 0xC9, 0xCB, 0xCC, 0xCE, 0xCF,
            0xD6, 0xD7, 0xEC, 0xED, 0xEE, 0xEF, 0xF4, 0xF5, 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD, 0x6C, 0x6D, 0x6E, 0x6F,
            0xA4, 0xA5, 0xA6, 0xA7, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE, 0xAF]) | set(range(0x40, 0x62)) | set(range(0x90, 0x9A)) \
    | set(range(0x9B, 0xA0))
_MRM = set([0x62, 0x63, 0x8D, 0xC4, 0xC5, 0xFE, 0xFF]) | set(range(0x84, 0x90)) | set(range(0xD0, 0xD4)) \
    | set(range(0xD8, 0xE0)) | set(b + k for b in range(0, 0x40, 8) for k in range(4))
_I8 = set([0xA8, 0x6A, 0xEB, 0xCD, 0xD4, 0xD5]) | set(range(0x70, 0x80)) | set(range(0xE0, 0xE8)) \
    | set(range(0xB0, 0xB8)) | set(b + 4 for b in range(0, 0x40, 8))
_IZ = set([0xA9, 0x68, 0xE8, 0xE9]) | set(range(0xB8, 0xC0)) | set(b + 5 for b in range(0, 0x40, 8))
_MRM_I8 = set([0x6B, 0x80, 0x82, 0x83, 0xC0, 0xC1, 0xC6])
_MRM_IZ = set([0x69, 0x81, 0xC7])
_PFX = set([0x66, 0x67, 0xF2, 0xF3, 0x2E, 0x36, 0x3E, 0x26, 0x64, 0x65, 0xF0])
_0F_MRM = set([0x00, 0x01, 0x02, 0x03, 0x20, 0x21, 0x22, 0x23, 0xA3, 0xAB, 0xB3, 0xBB, 0xA5, 0xAD, 0xAF, 0xC0, 0xC1]) \
    | set(range(0x90, 0xA0)) | set(range(0xB0, 0xB8)) | set(range(0xBC, 0xC0)) | set(range(0x40, 0x50))
_0F_ONE = set([0x06, 0x31, 0xA0, 0xA1, 0xA2, 0xA8, 0xA9]) | set(range(0xC8, 0xD0))


def _modrm(d, o, a16):
    m = d[o]
    mod, rm = m >> 6, m & 7
    if mod == 3:
        return 1
    if a16:
        return 1 + (2 if (mod == 0 and rm == 6) or mod == 2 else 1 if mod == 1 else 0)
    n = 1
    if rm == 4:
        n += 1
        if mod == 0 and d[o + 1] & 7 == 5:
            n += 4
    if mod == 0 and rm == 5:
        n += 4
    elif mod == 1:
        n += 1
    elif mod == 2:
        n += 4
    return n


def ilen(d, o):
    """Length in bytes of the instruction at file offset o; ValueError on an opcode not in the tables."""
    s, o16, a16 = o, False, False
    while d[o] in _PFX:
        o16 |= d[o] == 0x66
        a16 |= d[o] == 0x67
        o += 1
    op = d[o]
    o += 1
    z = 2 if o16 else 4
    if op == 0x0F:
        op2 = d[o]
        o += 1
        if 0x80 <= op2 < 0x90:
            o += z
        elif op2 in _0F_MRM:
            o += _modrm(d, o, a16)
        elif op2 in (0xA4, 0xAC, 0xBA):
            o += _modrm(d, o, a16) + 1
        elif op2 not in _0F_ONE:
            raise ValueError("opcode 0f %02x at file offset 0x%x" % (op2, s))
    elif op in _ONE:
        pass
    elif op in _MRM:
        o += _modrm(d, o, a16)
    elif op in _I8:
        o += 1
    elif op in _IZ:
        o += z
    elif op in _MRM_I8:
        o += _modrm(d, o, a16) + 1
    elif op in _MRM_IZ:
        o += _modrm(d, o, a16) + z
    elif 0xA0 <= op <= 0xA3:
        o += 2 if a16 else 4
    elif op in (0xC2, 0xCA):
        o += 2
    elif op == 0xC8:
        o += 3
    elif op in (0x9A, 0xEA):
        o += z + 2
    elif op == 0xF6:
        o += _modrm(d, o, a16) + (1 if (d[o] >> 3) & 7 < 2 else 0)
    elif op == 0xF7:
        o += _modrm(d, o, a16) + (z if (d[o] >> 3) & 7 < 2 else 0)
    else:
        raise ValueError("opcode %02x at file offset 0x%x" % (op, s))
    return o - s


def decode(exe, start, end):
    """[(address, bytes)] for the instructions from start up to end (an instruction must end exactly at end)."""
    out, a = [], start
    while a < end:
        o = exe.off(a)
        n = ilen(exe.data, o)
        out.append((a, bytes(exe.data[o:o + n])))
        a += n
    if a != end:
        raise ValueError("decoding from 0x%x does not land on 0x%x" % (start, end))
    return out


# ---- reading the arguments of a call from the decoded instructions before it (step 5c) ---------------------
REGS = ["eax", "ecx", "edx", "ebx", "esp", "ebp", "esi", "edi"]


def _s8(v):
    return v - 256 if v > 127 else v


def _s32(b, o):
    return struct.unpack_from("<i", b, o)[0]


def modrm(b, o):
    """The ModRM operand starting at b[o]: dict with mod, reg, and for memory base, index, scale, disp, abs."""
    m = b[o]
    mod, reg, rm = m >> 6, (m >> 3) & 7, m & 7
    r = {"mod": mod, "reg": reg, "rm": rm, "base": None, "index": None, "scale": 1, "disp": 0, "abs": False}
    if mod == 3:
        return r
    o += 1
    if rm == 4:
        s = b[o]
        o += 1
        r["scale"], idx, base = 1 << (s >> 6), (s >> 3) & 7, s & 7
        r["index"] = None if idx == 4 else idx
        if mod == 0 and base == 5:
            r["disp"], r["abs"] = struct.unpack_from("<I", b, o)[0], True
            return r
        r["base"] = base
    elif mod == 0 and rm == 5:
        r["disp"], r["abs"] = struct.unpack_from("<I", b, o)[0], True
        return r
    else:
        r["base"] = rm
    if mod == 1:
        r["disp"] = _s8(b[o])
    elif mod == 2:
        r["disp"] = _s32(b, o)
    return r


def mem_text(r):
    p = []
    if r["base"] is not None:
        p.append(REGS[r["base"]])
    if r["index"] is not None:
        p.append(REGS[r["index"]] + ("*%d" % r["scale"] if r["scale"] > 1 else ""))
    if r["abs"]:
        p.append("0x%x" % r["disp"])
    elif r["disp"]:
        p.append(("-0x%x" % -r["disp"]) if r["disp"] < 0 else "0x%x" % r["disp"])
    return "[" + "+".join(p).replace("+-", "-") + "]"


def is_jump(b):
    op = b[0]
    if 0x70 <= op <= 0x7F or op in (0xEB, 0xE9, 0xE3, 0xE0, 0xE1, 0xE2, 0xC3, 0xC2, 0xEA, 0xCB, 0xCA):
        return True
    if op == 0x0F and 0x80 <= b[1] <= 0x8F:
        return True
    return op == 0xFF and (b[1] >> 3) & 7 in (4, 5)


def jump_target(a, b):
    op = b[0]
    if 0x70 <= op <= 0x7F or op in (0xEB, 0xE3, 0xE0, 0xE1, 0xE2):
        return a + 2 + _s8(b[1])
    if op == 0xE9:
        return a + 5 + _s32(b, 1)
    if op == 0x0F and 0x80 <= b[1] <= 0x8F:
        return a + 6 + _s32(b, 2)
    return None


class Routine:
    """The instructions of one routine (from its push ebp; mov ebp,esp to the next one), jump tables skipped."""

    def __init__(self, exe, start, end, fx):
        self.start, self.ins, self.labels, self.tables = start, [], set(), []
        d, a, skip = exe.data, start, {}
        while a < end:
            if a in skip:                        # index bytes and jump table of a switch
                a = skip[a]
                continue
            o = exe.off(a)
            try:
                n = ilen(d, o)
            except ValueError:
                break                            # padding or data after the routine's last instruction
            b = bytes(d[o:o + n])
            self.ins.append((a, b))
            t = jump_target(a, b)
            if t is not None:
                self.labels.add(t)
            if b[0] == 0xFF and b[1] == 0x24 and n == 7 and (a + 3) in fx:     # jmp [reg*4 + table]
                t = struct.unpack_from("<I", b, 3)[0]
                e = t
                while e in fx:
                    self.labels.add(struct.unpack("<I", exe.read(e, 4))[0])
                    e += 4
                self.tables.append((t, e))
                skip[a + n] = e                  # the index bytes (if any) lie between the jump and its table
            a += n
        self.at = {x: i for i, (x, _) in enumerate(self.ins)}


# Instructions that do not change a general register (so a search for a register's value may pass them).
def _writes(b, r):
    """True/False: the instruction writes register r (or a part of it); None: not known (the search stops)."""
    if b[0] == 0x66:
        b = b[1:]
    op = b[0]
    if op == 0xE8 or (op == 0xFF and (b[1] >> 3) & 7 == 2):
        return r in (0, 1, 2)                    # a call keeps ebx, esi, edi
    if op in (0xF7, 0xF6) and (b[1] >> 3) & 7 >= 4:
        return r in (0, 2)                       # mul, imul, div, idiv
    if op in (0xF7, 0xF6) and (b[1] >> 3) & 7 in (2, 3):
        m = modrm(b, 1)
        return m["mod"] == 3 and m["rm"] == (r if op == 0xF7 else r & 3)
    if op in (0xC9, 0xC8):
        return False
    if op == 0x87:
        m = modrm(b, 1)
        return m["reg"] == r or (m["mod"] == 3 and m["rm"] == r)
    if op in (0xF3, 0xF2) and b[1] in (0xA4, 0xA5, 0xAA, 0xAB, 0xAE, 0xAF, 0xA6, 0xA7):
        return r in (1, 6, 7)                    # string instructions: ecx, esi, edi
    if op == 0x0F and 0x90 <= b[1] <= 0x9F:
        m = modrm(b, 2)
        return m["mod"] == 3 and (m["rm"] & 3) == r
    if 0xB0 <= op <= 0xB7:
        return (op & 3) == r
    if 0xD8 <= op <= 0xDF:
        return op == 0xDF and b[1] == 0xE0 and r == 0
    if 0x50 <= op <= 0x57 or op in (0x6A, 0x68):
        return False
    if op == 0xFF and (b[1] >> 3) & 7 == 6:
        return False
    if op in (0x89, 0x88, 0xC7, 0xC6, 0x01, 0x29, 0x09, 0x21, 0x31, 0x00, 0x28, 0x08, 0x20, 0x30, 0x11, 0x19):
        m = modrm(b, 1)
        return m["mod"] == 3 and m["rm"] == (r if op not in (0x88, 0xC6, 0x00, 0x28, 0x08, 0x20, 0x30) else r & 3)
    if op in (0xA3, 0xA2, 0x39, 0x3B, 0x3D, 0x38, 0x3A, 0x3C, 0x85, 0x84, 0xA8, 0xA9, 0x90):
        return False
    if op in (0x83, 0x81, 0x80):
        m = modrm(b, 1)
        if m["reg"] == 7:
            return False
        return m["mod"] == 3 and m["rm"] == (r if op != 0x80 else r & 3)
    if op in (0xF6, 0xF7) and (b[1] >> 3) & 7 == 0:
        return False
    if op in (0x8B, 0x8D, 0x03, 0x2B, 0x0B, 0x23, 0x33, 0x13, 0x1B, 0x6B, 0x69):
        return modrm(b, 1)["reg"] == r
    if op in (0x8A, 0x02, 0x2A, 0x0A, 0x22, 0x32):
        return modrm(b, 1)["reg"] & 3 == r
    if op == 0x0F and b[1] in (0xBE, 0xBF, 0xB6, 0xB7, 0xAF):
        return modrm(b, 2)["reg"] == r
    if 0xB8 <= op <= 0xBF:
        return op - 0xB8 == r
    if 0x40 <= op <= 0x4F:
        return (op & 7) == r
    if 0x58 <= op <= 0x5F:
        return op - 0x58 == r
    if op in (0x05, 0x2D, 0x25, 0x0D, 0x35, 0xA1, 0x04, 0x2C, 0x24, 0x0C, 0x34, 0xA0):
        return r == 0
    if op in (0xC1, 0xD1, 0xD3, 0xC0, 0xD0, 0xFE):
        m = modrm(b, 1)
        return m["mod"] == 3 and m["rm"] == (r if op not in (0xC0, 0xD0, 0xFE) else r & 3)
    if op == 0x99:
        return r == 2
    if op == 0xFF and (b[1] >> 3) & 7 in (0, 1):
        m = modrm(b, 1)
        return m["mod"] == 3 and m["rm"] == r
    return None


def reg_value(R, i, r, fx, depth=0):
    """What register r holds after instruction i-1 of routine R, searching backwards: a dict.
    {"const": n} | {"reg": name, "add": n, "at": address of the instruction that starts the value}
    | {"local": disp} (address of a local) | {"mem": text} | {"call": target} | {"unknown": why}"""
    add = 0
    post = 0                                     # inc/dec of the source register after a mov r,r2 copy
    while i > 0:
        i -= 1
        a, b = R.ins[i]
        if (R.ins[i + 1][0] in R.labels):
            return {"reg": REGS[r], "add": add, "at": R.ins[i + 1][0], "why": "a jump lands here"}
        if is_jump(b):
            return {"reg": REGS[r], "add": add, "at": R.ins[i + 1][0], "why": "after a jump"}
        op = b[0]
        if op == 0xE8 or (op == 0xFF and (b[1] >> 3) & 7 == 2):
            if r in (0, 1, 2):
                if r == 0:
                    t = a + 5 + _s32(b, 1) if op == 0xE8 else None
                    return {"call": t, "add": add, "at": a}
                return {"unknown": "%s after the call at 0x%x" % (REGS[r], a)}
            continue
        w = _writes(b, r)
        if w is None:
            return {"unknown": "instruction %s at 0x%x" % (b.hex(), a)}
        if not w:
            continue
        if op == 0x8D:
            m = modrm(b, 1)
            if m["index"] is None and m["base"] == 5:
                return {"local": m["disp"] + add, "at": a}
            if m["index"] is None and m["base"] is not None and not m["abs"]:
                if m["base"] == r:
                    add += m["disp"]
                    continue
                return {"reg": REGS[m["base"]], "add": add + m["disp"], "at": a}
            if m["abs"] and m["base"] is None and m["index"] is None:
                return {"const": m["disp"] + add, "fix": (a + 2) in fx, "at": a}
            return {"mem": "lea " + mem_text(m), "add": add, "at": a}
        if op == 0x8B:
            m = modrm(b, 1)
            if m["mod"] == 3:
                return {"reg": REGS[m["rm"]], "add": add, "at": a}
            return {"mem": mem_text(m), "add": add, "at": a, "m": m}
        if op == 0xA1:
            return {"mem": "[0x%x]" % struct.unpack_from("<I", b, 1)[0], "add": add, "at": a,
                    "m": {"abs": True, "base": None, "index": None, "disp": struct.unpack_from("<I", b, 1)[0]}}
        if 0xB8 <= op <= 0xBF:
            return {"const": struct.unpack_from("<I", b, 1)[0] + add, "fix": (a + 1) in fx, "at": a}
        if op == 0x83 and b[1] == 0xC0 + r:
            add += _s8(b[2])
            continue
        if op == 0x83 and b[1] == 0xE8 + r:
            add -= _s8(b[2])
            continue
        if op == 0x05 and r == 0:
            add += _s32(b, 1)
            continue
        if op == 0x81 and b[1] == 0xC0 + r:
            add += _s32(b, 2)
            continue
        if 0x40 <= op <= 0x47:
            add += 1
            continue
        if 0x48 <= op <= 0x4F:
            add -= 1
            continue
        if op in (0x33, 0x31) and b[1] == 0xC0 + r * 9:
            return {"const": add, "fix": False, "at": a}
        if op == 0x0F and b[1] in (0xBE, 0xBF, 0xB6, 0xB7):
            m = modrm(b, 2)
            src = REGS[m["rm"]] + " (low part)" if m["mod"] == 3 else mem_text(m)
            return {"mem": src, "add": add, "at": a, "ext": True}
        return {"unknown": "instruction %s at 0x%x" % (b.hex(), a)}
    return {"reg": REGS[r], "add": add, "at": R.start, "why": "routine start"}


def push_value(R, i, fx):
    """The value pushed by instruction i (which must be a push), as a dict; None if it is not a push."""
    a, b = R.ins[i]
    op = b[0]
    if op == 0x6A:
        return {"const": _s8(b[1]) & 0xFFFFFFFF, "fix": False, "at": a}
    if op == 0x68:
        return {"const": struct.unpack_from("<I", b, 1)[0], "fix": (a + 1) in fx, "at": a}
    if 0x50 <= op <= 0x57:
        v = reg_value(R, i, op - 0x50, fx)
        v["push"] = a
        return v
    if op == 0xFF and (b[1] >> 3) & 7 == 6:
        m = modrm(b, 1)
        if m["mod"] == 3:
            v = reg_value(R, i, m["rm"], fx)
            v["push"] = a
            return v
        return {"mem": mem_text(m), "add": 0, "at": a, "m": m, "push": a}
    return None


def call_args(R, call, n, fx, nested):
    """The n arguments of the call at address `call`, first argument first. nested: {stub address: (name, args)} for
    calls whose result may be pushed (their own arguments are skipped). Raises ValueError when it cannot read them."""
    i = R.at[call]
    args = []
    while len(args) < n:
        i -= 1
        if i < 0:
            raise ValueError("routine start reached")
        a, b = R.ins[i]
        if R.ins[i + 1][0] in R.labels:
            raise ValueError("a jump lands at 0x%x, inside the pushes" % R.ins[i + 1][0])
        if is_jump(b):
            raise ValueError("a jump at 0x%x, inside the pushes" % a)
        op = b[0]
        v = push_value(R, i, fx)
        if v is not None:
            if "call" in v and v["at"] == R.ins[i - 1][0] and v["add"] == 0:
                t = v["call"]
                if t not in nested:
                    raise ValueError("the result of the call at 0x%x is pushed (target %s)" % (
                        v["at"], "0x%x" % t if t else "indirect"))
                name, k = nested[t]
                inner, i = call_args_at(R, i - 1, k, fx, nested)
                v = {"result_of": name, "call": v["at"], "args": inner}
            args.append(v)
            continue
        if op == 0xE8 or (op == 0xFF and (b[1] >> 3) & 7 == 2):
            raise ValueError("a call at 0x%x between the pushes" % a)
        if (0x58 <= op <= 0x5F) or (op in (0x83, 0x81) and b[1] in (0xC4, 0xEC)):
            raise ValueError("the stack pointer changes at 0x%x" % a)
    return args


def call_args_at(R, i, n, fx, nested):
    """As call_args, for the call that is instruction i; also returns the index of its first push."""
    args = []
    while len(args) < n:
        i -= 1
        a, b = R.ins[i]
        if R.ins[i + 1][0] in R.labels or is_jump(b):
            raise ValueError("a jump inside the pushes of the inner call, at 0x%x" % a)
        v = push_value(R, i, fx)
        if v is None:
            if b[0] == 0xE8 or (0x58 <= b[0] <= 0x5F):
                raise ValueError("a call or pop inside the pushes of the inner call, at 0x%x" % a)
            continue
        if "call" in v and v.get("at") == R.ins[i - 1][0]:
            raise ValueError("a call result inside the pushes of the inner call, at 0x%x" % a)
        args.append(v)
    return args, i


# ---- the loop a register counts in (step 5c: control ids computed as register + base) ---------------------
_JCC = {0x7C: "<", 0x7E: "<=", 0x72: "<", 0x76: "<=", 0x75: "!="}


def loop_of(R, call, reg, fx):
    """The innermost counting loop around the instruction at `call` whose counter is register `reg`:
    {"first", "last" or "last_from", "init_at", "cmp_at", "jump_at", "step"}; None when no such loop is found.
    Form read: [mov reg,imm | xor reg,reg] ... head: ... inc reg ; cmp reg,imm|[addr] ; jl/jle head."""
    r = REGS.index(reg)
    i0 = R.at[call]
    for j in range(i0 + 1, len(R.ins)):
        a, b = R.ins[j]
        op = b[0]
        rel = None
        if op in _JCC:
            rel, t = _JCC[op], a + 2 + _s8(b[1])
        elif op == 0x0F and b[1] in (0x8C, 0x8E, 0x82, 0x86, 0x85):
            rel, t = _JCC[b[1] - 0x10], a + 6 + _s32(b, 2)
        if rel is None or t > call or t not in R.at:
            continue
        ca, cb = R.ins[j - 1]
        bound = None
        if cb[0] == 0x83 and cb[1] == 0xF8 + r:
            bound = _s8(cb[2])
        elif cb[0] == 0x81 and cb[1] == 0xF8 + r:
            bound = _s32(cb, 2)
        elif cb[0] == 0x3D and r == 0:
            bound = _s32(cb, 1)
        elif cb[0] == 0x3B and cb[1] == 0x05 + 8 * r and (ca + 2) in fx:
            bound = "d[0x%x]" % struct.unpack_from("<I", cb, 2)[0]
        else:
            continue
        # the step: the nearest write to reg before the compare, inside the loop
        k, step = j - 1, None
        while k > R.at[t]:
            k -= 1
            ka, kb = R.ins[k]
            if 0x40 <= kb[0] <= 0x47 and kb[0] - 0x40 == r:
                step = (ka, 1)
                break
            if kb[0] == 0x83 and kb[1] == 0xC0 + r:
                step = (ka, _s8(kb[2]))
                break
        if step is None:
            continue
        # the start value: the last write to reg before the loop head (or before a jump to the compare)
        h0 = R.at[t]
        pa, pb = R.ins[h0 - 1]
        if pb[0] in (0xEB, 0xE9) and jump_target(pa, pb) in (ca, R.ins[j - 2][0], R.ins[j - 3][0]):
            h0 -= 1
        k, init = h0, None
        while k > 0:
            k -= 1
            ka, kb = R.ins[k]
            if is_jump(kb) or R.ins[k + 1][0] in R.labels and k + 1 != R.at[t] and k + 1 != h0:
                break
            if kb[0] in (0xE8,) or (kb[0] == 0xFF and (kb[1] >> 3) & 7 == 2):
                if r in (0, 1, 2):
                    break
                continue
            w = _writes(kb, r)
            if w is None:
                break
            if not w:
                continue
            if kb[0] in (0x33, 0x31) and kb[1] == 0xC0 + r * 9:
                init = (ka, 0)
            elif kb[0] == 0xB8 + r:
                init = (ka, struct.unpack_from("<I", kb, 1)[0])
            break
        if init is None:
            continue
        out = {"counter": reg, "first": init[1], "step": step[1], "init_at": init[0], "step_at": step[0],
               "cmp_at": ca, "jump_at": a, "head": t}
        if isinstance(bound, int):
            out["last"] = bound - (1 if rel == "<" else 0)
            if rel == "!=":
                out["last"] = bound - step[1]
        else:
            out["last_from"] = bound + (" - 1" if rel == "<" else "")
        return out
    return None


# ---- step 5c: the dialog-item calls (control ids the code reads or writes, texts it sets) ----------------
# import: (number of arguments, what the call does)
ITEM_API = {"SetDlgItemTextA": (3, "sets the control's text"),
            "GetDlgItemTextA": (4, "reads the control's text into a buffer"),
            "SetDlgItemInt": (4, "sets the control's text to a number"),
            "GetDlgItemInt": (4, "reads the control's text as a number"),
            "GetDlgItem": (2, "gets the control's window (for a later call on it)"),
            "SendDlgItemMessageA": (5, "sends the control a message"),
            "CheckDlgButton": (3, "sets a check box or radio button"),
            "CheckRadioButton": (4, "checks one radio button of a run and clears the others"),
            "SetWindowTextA": (2, "sets a window's text (a control's, or the dialog's title)"),
            "EndDialog": (2, "ends a modal dialog with a result")}
SHARED_FROM = 6                  # a routine reached from this many procedures is a shared helper
MSG_NAMES = {0x0C: "WM_SETTEXT", 0x30: "WM_SETFONT", 0xC5: "EM_LIMITTEXT", 0xB1: "EM_SETSEL", 0x180: "LB_ADDSTRING",
             0x184: "LB_RESETCONTENT", 0x186: "LB_SETCURSEL", 0x188: "LB_GETCURSEL", 0x18B: "LB_GETCOUNT",
             0x19A: "LB_SETITEMDATA", 0x199: "LB_GETITEMDATA", 0x143: "CB_ADDSTRING", 0x14E: "CB_SETCURSEL",
             0x147: "CB_GETCURSEL", 0x14B: "CB_RESETCONTENT", 0xF0: "BM_GETCHECK", 0xF1: "BM_SETCHECK",
             0xF7: "BM_SETIMAGE", 0x172: "STM_SETIMAGE", 0x170: "STM_SETICON", 0x194: "LB_SETHORIZONTALEXTENT",
             0x1A0: "LB_SETITEMHEIGHT", 0x197: "LB_SETTOPINDEX", 0x18E: "LB_GETTOPINDEX", 0x182: "LB_DELETESTRING",
             0x181: "LB_INSERTSTRING", 0x189: "LB_GETTEXT", 0x192: "LB_SETTABSTOPS", 0x0B: "WM_SETREDRAW",
             0xF4: "BM_SETSTYLE", 0x401: "DM_SETDEFID", 0x400: "DM_GETDEFID", 0xCF: "EM_SETREADONLY",
             0x18A: "LB_GETTEXTLEN", 0x185: "LB_SETSEL", 0x190: "LB_GETSELCOUNT", 0x191: "LB_GETSELITEMS",
             0x18C: "LB_SELECTSTRING", 0x1A2: "LB_FINDSTRINGEXACT", 0x18F: "LB_FINDSTRING", 0x187: "LB_GETSEL"}


def _starts(exe):
    """Every address in the code section where push ebp; mov ebp,esp stands, in order."""
    va, _, raw, rsize = exe.secs[0]
    d, out, o = exe.data, [], raw
    pat = bytes.fromhex("558bec")
    while True:
        o = d.find(pat, o, raw + rsize)
        if o < 0:
            return out
        out.append(va + o - raw)
        o += 1


def call_graph(exe):
    """({routine: set of routines it calls directly}, routine-of function) from an E8 scan of the code section."""
    import bisect
    va, _, raw, rsize = exe.secs[0]
    d, st = exe.data, _starts(exe)
    sts = set(st)

    def owner(a):
        i = bisect.bisect_right(st, a) - 1
        return st[i] if i >= 0 else 0

    edges = {}
    for o in range(raw, raw + rsize - 5):
        if d[o] == 0xE8:
            a = va + o - raw
            t = a + 5 + struct.unpack_from("<i", d, o + 1)[0]
            if t in sts:
                edges.setdefault(owner(a), set()).add(t)
    return edges, owner


# Routines called only through a pointer whose call site is known: the handlers of the event-message table
# 0x47a8a0 (events.json; 18-byte records, handler dword at +2). The Event Log's command code calls
# handler(entry index, dialog window): bytes from the first push to the call, and the register each argument is
# pushed from. A handler is accepted only when every address of it in the relocation table is a handler field.
POINTER_CALL = {"site": 0x436810, "first_push": 0x436803, "bytes": "53ff368d04c08b0445a2a84700ffd0",
                "table": 0x47A8A2, "record": 18, "records": 98, "args": {2: "ebx"}}


class Scan:
    """Shared state of the step 5c scans: decoded routines, relocations, import stubs, the call graph."""

    def __init__(self, exe):
        import bisect
        self.exe, self.fx = exe, fixups(exe)
        self.st = _starts(exe)
        self.bisect = bisect
        self.end = exe.secs[0][0] + exe.secs[0][3]
        slots, self.stubs = imports(exe)
        self.by = {n.split("!")[1]: a for a, n in self.stubs.items()}
        self.slots = slots
        self.nested = {self.by["GetDlgItem"]: ("GetDlgItem", 2)}
        self.cache = {}
        self.edges, self.owner = call_graph(exe)
        self._stores, self.procs, self.cells, self._pointed = {}, {}, {}, None
        self.via_pointer = set()

    def routine(self, a):
        i = self.bisect.bisect_right(self.st, a) - 1
        s = self.st[i]
        if s not in self.cache:
            self.cache[s] = Routine(self.exe, s, self.st[i + 1] if i + 1 < len(self.st) else self.end, self.fx)
        R = self.cache[s]
        if a not in R.at:
            raise ValueError("0x%x is not an instruction of the routine 0x%x" % (a, s))
        return R

    def args(self, call, n):
        return call_args(self.routine(call), call, n, self.fx, self.nested)

    def sole_arg(self, R, reg):
        d = self.sole_def(R, reg)
        return d[1] if d and d[0] == "arg" else None

    def first_arg(self, R, reg, at):
        """N when the first write to reg in the routine is mov reg,[ebp+8+4(N-1)], the next write comes after the
        address `at`, and no jump from behind that write goes back to `at` or before; else None."""
        r = REGS.index(reg)
        found = None
        for i, (a, b) in enumerate(R.ins):
            if b[0] == 0xE8 or is_jump(b) or b[0] in (0x5B, 0x5E, 0x5F) or (b[0] == 0xFF and (b[1] >> 3) & 7 == 2):
                continue
            w = _writes(b, r)
            if w is False:
                continue
            if found is None:
                m = modrm(b, 1) if b[0] == 0x8B else None
                if not (w and m and m["base"] == 5 and m["index"] is None and m["disp"] >= 8 and m["mod"] != 3):
                    return None
                found = (m["disp"] - 8) // 4 + 1
                continue
            if a <= at:
                return None
            for a2, b2 in R.ins[i:]:
                t = jump_target(a2, b2)
                if t is not None and t <= at:
                    return None
            return found
        return found

    def saved_spans(self, R, reg):
        """Indexes of the instructions between a push reg and the pop reg that restores it, when the block between
        them is straight-line: no call, no jump, no jump target, no stack-pointer arithmetic, and its own pushes
        and pops balance. Inside such a block the register is a scratch value; after it the old value is back."""
        r = REGS.index(reg)
        inside = set()
        for i, (a, b) in enumerate(R.ins):
            if b[0] != 0x50 + r:
                continue
            depth = 0
            for j in range(i + 1, len(R.ins)):
                a2, b2 = R.ins[j]
                op = b2[0]
                if (a2 in R.labels or op == 0xE8 or is_jump(b2) or op in (0xC2, 0xC3, 0xC9)
                        or (op == 0xFF and (b2[1] >> 3) & 7 in (2, 4, 6))
                        or (op in (0x83, 0x81) and b2[1] in (0xC4, 0xEC)) or op in (0x68, 0x6A)):
                    break
                if 0x50 <= op <= 0x57:
                    depth += 1
                elif 0x58 <= op <= 0x5F:
                    if depth == 0:
                        if op == 0x58 + r:
                            inside.update(range(i + 1, j + 1))
                        break
                    depth -= 1
        return inside

    def sole_def(self, R, reg, skip=()):
        """("arg", N) when the routine writes register reg only once, by mov reg,[ebp+8+4(N-1)];
        ("const", address) when only once by mov reg,address; else None. skip: instruction indexes left out
        (saved_spans)."""
        r = REGS.index(reg)
        found = None
        for k, (a, b) in enumerate(R.ins):
            if k in skip:
                continue
            if b[0] == 0xE8 or is_jump(b) or (b[0] == 0xFF and (b[1] >> 3) & 7 == 2):
                continue
            if b[0] in (0x5B, 0x5E, 0x5F):
                continue                                         # pop ebx / esi / edi: restored before ret
            w = _writes(b, r)
            if w is False:
                continue
            if w and b[0] == 0x8B and found is None:
                m = modrm(b, 1)
                if m["base"] == 5 and m["index"] is None and m["disp"] >= 8 and m["mod"] != 3:
                    found = ("arg", (m["disp"] - 8) // 4 + 1)
                    continue
            if w and b[0] == 0xB8 + r and found is None and (a + 1) in self.fx:
                found = ("const", struct.unpack_from("<I", b, 1)[0])
                continue
            return None
        return found

    def value(self, R, v):
        """A value read by call_args as a JSON object."""
        if "result_of" in v:
            return {"control": self.value(R, v["args"][1]), "of_window": self.value(R, v["args"][0]),
                    "by": "GetDlgItem at " + h(v["call"])}
        if "const" in v:
            if v.get("fix"):
                return {"address": h(v["const"])}
            c = v["const"]
            return {"value": c - (1 << 32) if c >= 0xFFFF0000 else c}
        if "local" in v:
            return {"local_buffer": "[ebp%+d]" % v["local"]}
        if "reg" in v:
            n = self.sole_arg(R, v["reg"])
            if n is None and "push" in v:
                n = self.first_arg(R, v["reg"], v["push"])
            if n is None and "push" in v:
                # a block that saves and restores the register (an inlined string copy): outside it one definition
                span = self.saved_spans(R, v["reg"])
                if span and R.at[v["push"]] not in span:
                    d = self.sole_def(R, v["reg"], span)
                    n = d[1] if d and d[0] == "arg" else None
            if n is not None:
                o = {"argument": n}
            else:
                o = {"register": v["reg"]}
            if v["add"]:
                o["plus"] = v["add"]
            return o
        if "mem" in v:
            m = v.get("m")
            o = None
            if v.get("ext") or m is None:
                o = {"read_from": v["mem"]}
            elif m["abs"] and m["base"] is None and m["index"] is None:
                o = {"cell": h(m["disp"])}
            elif m["abs"] and m["index"] is not None and m["base"] is None:
                o = {"table": h(m["disp"]), "index": REGS[m["index"]], "scale": m["scale"]}
            elif m["base"] == 5 and m["index"] is None:
                o = {"argument": (m["disp"] - 8) // 4 + 1} if m["disp"] >= 8 else {"local": "[ebp%+d]" % m["disp"]}
            else:
                o = {"read_from": v["mem"]}
                if m["base"] is not None and m["index"] is None:
                    d = self.sole_def(R, REGS[m["base"]])
                    if d and d[0] == "const":
                        o = {"cell": h(d[1] + m["disp"])}
            if v.get("add"):
                o["plus"] = v["add"]
            return o
        if "call" in v:
            t = v["call"]
            name = self.stubs[t].split("!")[1] if t in self.stubs else (h(t) if t else "an indirect call")
            return {"result_of_call": name, "at": h(v["at"])}
        return {"computed": v["unknown"]}

    def cell_stores(self, cell):
        """[(routine, instruction index, register)] for every mov [cell],reg in the code section."""
        if cell not in self._stores:
            out = []
            va = self.exe.secs[0][0]
            for a in self.fx:
                if not (va <= a < self.end) or struct.unpack("<I", self.exe.read(a, 4))[0] != cell:
                    continue
                b1, b2 = self.exe.read(a - 1, 1)[0], self.exe.read(a - 2, 2)
                try:
                    if b1 == 0xA3 and (a - 1) in self.routine(a - 1).at:
                        R = self.routine(a - 1)
                        out.append((R, R.at[a - 1], 0))
                    elif b2[0] == 0x89 and b2[1] & 0xC7 == 0x05 and (a - 2) in self.routine(a - 2).at:
                        R = self.routine(a - 2)
                        out.append((R, R.at[a - 2], (b2[1] >> 3) & 7))
                except ValueError:
                    pass
            self._stores[cell] = out
        return self._stores[cell]

    def owners(self, R, v, depth=0, seen=None):
        """The dialog procedures whose window a window-handle value is, following arguments up through the
        callers and cells back to the instruction that stores them; None when a step cannot be followed."""
        unk = {("unknown", R.start)}
        if depth > 8:
            return unk
        seen = seen if seen is not None else set()
        o = self.value(R, v) if not isinstance(v, dict) or "argument" not in v or "m" in v or "reg" in v else v
        if "plus" in o:
            return unk
        if "argument" in o:
            n = o["argument"]
            if R.start in self.procs:
                return {R.start} if n == 1 else unk
            key = (R.start, n)
            if key in seen:
                return set()
            seen.add(key)
            out = set()
            cs = calls_of(self.exe, R.start)
            if not cs and n in POINTER_CALL["args"] and self.is_handler(R.start):
                R2 = self.routine(POINTER_CALL["site"])
                self.via_pointer.add(R.start)
                return self.owners(R2, {"reg": POINTER_CALL["args"][n], "add": 0, "push": POINTER_CALL["first_push"]},
                                   depth + 1, seen)
            if not cs:
                return {("unused", R.start)} if R.start not in self.pointed() else unk
            for c in cs:
                R2 = self.routine(c)
                try:
                    a = call_args(R2, c, n, self.fx, self.nested)[n - 1]
                except ValueError:
                    out.add(("unknown", c))
                    continue
                out |= self.owners(R2, a, depth + 1, seen)
            return out
        if "cell" in o:
            cell = int(o["cell"], 16)
            if cell in self.cells:
                return {("cell", cell)}
            key = ("cell", cell)
            if key in seen:
                return set()
            seen.add(key)
            out = set()
            st = self.cell_stores(cell)
            if not st:
                return unk
            for R2, i, r in st:
                v2 = reg_value(R2, i, r, self.fx)
                if "const" in v2 and v2["const"] == 0:
                    continue
                out |= self.owners(R2, v2, depth + 1, seen)
            return out
        if R.start in self.procs:
            return {("own", R.start)}
        if not calls_of(self.exe, R.start) and R.start not in self.pointed():
            return {("unused", R.start)}
        return unk

    def is_handler(self, start):
        """True when the routine's address is held only in handler fields of the event-message table."""
        P = POINTER_CALL
        if self.exe.read(P["first_push"], len(P["bytes"]) // 2).hex() != P["bytes"]:
            raise ValueError("handler call at 0x%x: bytes differ" % P["site"])
        held = [a for a in self.fx if struct.unpack("<I", self.exe.read(a, 4))[0] == start]
        return bool(held) and all(a >= P["table"] and (a - P["table"]) % P["record"] == 0
                                  and (a - P["table"]) // P["record"] < P["records"] for a in held)

    def pointed(self):
        """Every dword the relocation table marks as an address (so: every routine something points at)."""
        if self._pointed is None:
            self._pointed = {struct.unpack("<I", self.exe.read(a, 4))[0] for a in self.fx}
        return self._pointed

    def callers_arg(self, routine, n, depth=0):
        """What each caller of `routine` passes as argument n: [{"call", "value" ...}]."""
        out = []
        for c in calls_of(self.exe, routine):
            R = self.routine(c)
            try:
                a = call_args(R, c, n, self.fx, self.nested)[n - 1]
            except ValueError as e:
                out.append({"call": h(c), "not_read": str(e)})
                continue
            out.append({"call": h(c), "routine": h(R.start), "passes": self.ident(R, c, a, depth + 1)})
        return out

    def ident(self, R, call, v, depth=0):
        """A control id argument: a number, a range read from a counting loop, or what the callers pass."""
        if call in MANUAL_IDS:
            m = MANUAL_IDS[call]
            for a, hx in m["check"]:
                check_bytes(self.exe, a, bytes.fromhex(hx), "control id of the call at 0x%x" % call)
            o = {k: m[k] for k in m if k != "check"}
            o["read_at"] = [h(a) for a, _ in m["check"]]
            return o
        if "const" in v and not v.get("fix"):
            return v["const"]
        if "reg" in v:
            L = loop_of(R, call, v["reg"], self.fx)
            if L is not None:
                o = {"first": L["first"] + v["add"]}
                if "last" in L:
                    o["last"] = L["last"] + v["add"]
                else:
                    o["last_from"] = L["last_from"] + (" + %d" % v["add"] if v["add"] else "")
                o["loop"] = "%s from %d by %d; start %s, compare %s, jump %s" % (
                    L["counter"], L["first"], L["step"], h(L["init_at"]), h(L["cmp_at"]), h(L["jump_at"]))
                return o
        o = self.value(R, v)
        if "argument" in o and depth < 4:
            o["callers"] = self.callers_arg(R.start, o["argument"], depth)
        return o


def window_cells(S, data):
    """{cell address: template ids}: where the handle of each modeless dialog is stored (mov [cell],eax after
    the CreateDialogParamA call)."""
    out = {}
    for rid, t in data["dialogs"].items():
        for o in t["openers"]:
            if o["modal"]:
                continue
            c = int(o["call"], 16)
            R = S.routine(c)
            a, b = R.ins[R.at[c] + 1]
            if b[0] == 0xA3 and (a + 1) in S.fx:
                cell = struct.unpack_from("<I", b, 1)[0]
            elif b[0] == 0x89 and b[1] & 0xC7 == 0x05 and (a + 2) in S.fx:
                cell = struct.unpack_from("<I", b, 2)[0]
            else:
                o["handle"] = "not stored right after the call (%s at %s)" % (b.hex(), h(a))
                continue
            o["handle_cell"] = h(cell)
            out.setdefault(cell, set()).add(int(rid))
    return out


def text_source(S, o):
    """Adds what a text argument points at, where the exe holds it."""
    exe = S.exe
    if "address" in o:
        a = int(o["address"], 16)
        try:
            o["text"] = exe.cstr(a)
        except ValueError:
            o["buffer"] = "filled at run time"
    elif "cell" in o:
        a = int(o["cell"], 16)
        try:
            v = struct.unpack("<I", exe.read(a, 4))[0]
        except ValueError:
            v = None
        if v is not None and a in S.fx:
            o["points_to"] = h(v)
            try:
                o["text"] = exe.cstr(v)
            except ValueError:
                o["buffer"] = "filled at run time"
        else:
            o["set_at_run_time"] = True
    return o


def item_calls(exe, data):
    S = Scan(exe)
    for n in S.slots.values():
        f = n.split("!")[1]
        if ("Dlg" in f or f in ("SetWindowTextA", "GetWindowTextA")) and f not in ITEM_API and \
                f not in ("IsDialogMessageA",):
            raise ValueError("import %s works on dialog controls: not handled" % n)
    procs = {int(p["address"], 16): p["templates"] for p in data["opening"]["procedures"]}
    reach = {}
    for p in procs:
        seen, todo = {p}, [p]
        while todo:
            for t in S.edges.get(todo.pop(), ()):
                if t not in seen:
                    seen.add(t)
                    todo.append(t)
        for r in seen:
            reach.setdefault(r, set()).add(p)
    cells = window_cells(S, data)
    S.procs, S.cells = procs, cells
    ids = {int(rid): {c["id"] for c in t["controls"]} for rid, t in data["dialogs"].items()}
    out, counts = [], {}
    for name, (n, what) in ITEM_API.items():
        calls = calls_of(exe, S.by[name])
        counts[name] = len(calls)
        for c in calls:
            R = S.routine(c)
            ps = sorted(reach.get(R.start, ()))
            e = {"call": h(c), "routine": h(R.start), "api": name}
            a = S.args(c, n)
            e["window"] = S.value(R, a[0])
            if name == "SetWindowTextA":
                e["text"] = text_source(S, S.value(R, a[1]))
                if "result_of" in a[0]:
                    e["window"] = S.value(R, a[0]["args"][0])
                    e["control"] = S.ident(R, a[0]["call"], a[0]["args"][1])
            elif name == "EndDialog":
                e["result"] = S.value(R, a[1])
            else:
                e["control"] = S.ident(R, c, a[1])
            if name == "SetDlgItemTextA":
                e["text"] = text_source(S, S.value(R, a[2]))
            elif name == "GetDlgItemTextA":
                e["buffer"], e["size"] = S.value(R, a[2]), S.value(R, a[3])
            elif name == "SetDlgItemInt":
                e["number"], e["signed"] = S.value(R, a[2]), S.value(R, a[3])
            elif name == "SendDlgItemMessageA":
                m = S.value(R, a[2])
                if "value" in m:
                    e["message"] = "0x%x%s" % (m["value"], " " + MSG_NAMES[m["value"]] if m["value"] in MSG_NAMES else "")
                else:
                    e["message"] = m
                e["wparam"], e["lparam"] = S.value(R, a[3]), text_source(S, S.value(R, a[4]))
            elif name == "CheckDlgButton":
                e["state"] = S.value(R, a[2])
            elif name == "CheckRadioButton":
                e["first"], e["last"] = e.pop("control"), S.ident(R, c, a[2])
                e["checked"] = S.value(R, a[3])
            # the dialogs the call belongs to
            wv = a[0]["args"][0] if "result_of" in a[0] else a[0]
            own = S.owners(R, wv)
            pr = sorted({x if not isinstance(x, tuple) else x[1] for x in own
                         if not isinstance(x, tuple) or x[0] == "own"})
            cl = sorted(x[1] for x in own if isinstance(x, tuple) and x[0] == "cell")
            un = sorted(x[1] for x in own if isinstance(x, tuple) and x[0] == "unused")
            uk = sorted(x[1] for x in own if isinstance(x, tuple) and x[0] == "unknown")
            if e["window"].get("cell") == h(MAIN_WINDOW):
                e["dialogs"], e["placed_by"] = [], "the window is the main window (its title), not a dialog"
            elif pr or cl or un:
                e["procedures"] = [h(x) for x in pr]
                e["dialogs"] = sorted({t for x in pr for t in procs[x]} | {t for x in cl for t in cells[x]})
                e["placed_by"] = "the window handle, followed back to the procedure" if not cl else \
                    "the window handle: the cell that holds a modeless dialog's handle"
                if un:
                    e["unused_procedure_code"] = [h(x) for x in un]
                    if not pr and not cl:
                        e["placed_by"] = "the routine is reached only from code nothing refers to"
                if uk:
                    e["not_followed"] = [h(x) for x in uk]
                if not set(pr) <= set(ps):
                    e["placed_note"] = "not reached through direct calls from: " + ", ".join(h(x) for x in pr if x not in ps)
            elif len(ps) >= SHARED_FROM:
                e["dialogs"] = "shared routine (reached from %d procedures)" % len(ps)
            else:
                e["procedures"] = [h(p) for p in ps]
                e["dialogs"] = sorted({t for p in ps for t in procs[p]})
                e["placed_by"] = "the call graph from the procedures (the window handle was not followed)"
            out.append(e)
    out.sort(key=lambda e: int(e["call"], 16))
    return out, counts, S


# ---- step 5c: control ids read by hand from loops the scanner does not follow; the bytes of every instruction
# the range was read from are checked. first > last: the loop runs no time in the full game.
MANUAL_IDS = {
    0x414B63: {"first": 38, "last": 43, "how": '38 + the local counter [ebp-4], which runs 0 to 5 (one row per minister slot)',
                   "check": [(0x414B0A, "33c0"), (0x414B0C, "8945fc"), (0x414B5C, "83c026"),
                             (0x414CD6, "ff45fc"), (0x414CD9, "837dfc06"), (0x414CDD, "0f8c2cfeffff")]},
    0x414BDD: {"first": 61, "last": 66, "how": '61 + the local counter [ebp-4], 0 to 5',
                   "check": [(0x414B0A, "33c0"), (0x414B0C, "8945fc"), (0x414BD6, "83c03d"),
                             (0x414CD6, "ff45fc"), (0x414CD9, "837dfc06"), (0x414CDD, "0f8c2cfeffff")]},
    0x414CD1: {"first": 50, "last": 55, "how": '50 + the local counter [ebp-4], 0 to 5',
                   "check": [(0x414B0A, "33c0"), (0x414B0C, "8945fc"), (0x414CCA, "83c032"),
                             (0x414CD6, "ff45fc"), (0x414CD9, "837dfc06"), (0x414CDD, "0f8c2cfeffff")]},
    0x4266FE: {"first": 80, "last": 89, "how": '79 + argument 2, a resource number 1 to 10: the caller 0x426799 loops ebx 1 to 10; the callers 0x426ae5 and 0x426b59 pass the command id - 52 (ids 53-62) and the command id - 62 (ids 63-72)',
                   "check": [(0x4266C3, "8b5d0c"), (0x4266F7, "83c34f"), (0x426792, "bb01000000"),
                             (0x42679F, "83fb0b"), (0x426A98, "8bde"), (0x426A9A, "83eb35"), (0x426A9D, "43"),
                             (0x426B11, "8bde"), (0x426B13, "83eb3f"), (0x426B16, "43")]},
    0x427D41: {"first": 6, "last": 6, "how": "the routine's id argument, used only when it is 6 (sub eax,6; jne)",
                   "check": [(0x427D10, "0fb7750c"), (0x427D14, "8bc6"), (0x427D16, "83e806"),
                             (0x427D19, "7538")]},
    0x43D779: {"first": 26, "last": 25, "how": "21 + version-limit key 2 up to 25: the planet types above the limit are disabled; the full game's key 2 is 5, so the first id is 26 and nothing is disabled (limited version: 2, ids 23-25)",
                   "check": [(0x43D763, "6a02"), (0x43D765, "ff1538934700"), (0x43D76B, "8bd8"),
                             (0x43D76D, "83c315"), (0x43D770, "83fb19"), (0x43D773, "7f15"), (0x43D784, "43"),
                             (0x43D785, "83fb19"), (0x43D788, "7eeb")]},
    0x447962: {"first": 24, "last": 27, "how": '24 + a slot counter from 0: one line per resource the unit costs (resources 1 to 10 with a cost above 0)',
                   "check": [(0x447921, "33db"), (0x447923, "be01000000"), (0x44795D, "8d4318"),
                             (0x447967, "43"), (0x447968, "46"), (0x447969, "83fe0b"), (0x44796C, "7cba")]},
    0x4479A2: {"first": 24, "last": 27, "how": '24 + the next slot after the cost lines: the technology the unit needs',
                   "check": [(0x44799A, "8bc3"), (0x44799C, "43"), (0x44799D, "83c018")]},
    0x4479CB: {"first": 24, "last": 27, "how": '24 + each slot left, up to slot 3: set to an empty text',
                   "check": [(0x4479B3, "c685f8feffff00"), (0x4479BA, "83fb04"), (0x4479BD, "7d17"),
                             (0x4479C6, "8d4318"), (0x4479D0, "43"), (0x4479D1, "83fb04"), (0x4479D4, "7ce9")]},
    0x456921: {"first": 48, "last": 52, "how": '48 + argument 1, a tax or allocation row 0 to 4: the caller 0x456a96 loops ebx 0 to 4 and the caller 0x457115 is inside the loop ebx 0 to 4 of 0x457093',
                   "check": [(0x456818, "8b5d08"), (0x456917, "83c330"), (0x456A86, "33db"), (0x456A9B, "43"),
                             (0x456A9C, "83fb05"), (0x4570BA, "33db"), (0x45718B, "43"), (0x45718C, "83fb05")]},
    0x45789E: {"first": 38, "last": 42, "how": '38 + (the command id - 53) for the command ids 53 to 57',
                   "check": [(0x457323, "8b5d0c"), (0x457386, "83c0d9"), (0x457389, "83e805"),
                             (0x45738C, "0f82e5040000"), (0x457877, "0fb7c3"), (0x45787A, "83c0cb"),
                             (0x45787D, "8bd8"), (0x457897, "83c326")]},
    0x4578D3: {"first": 38, "last": 42, "how": '38 + (the command id - 63) for the command ids 63 to 67',
                   "check": [(0x457323, "8b5d0c"), (0x457397, "83c0c1"), (0x45739A, "83e805"),
                             (0x45739D, "0f8208050000"), (0x4578AB, "0fb7c3"), (0x4578AE, "83c0c1"),
                             (0x4578B1, "8bd8"), (0x4578CC, "83c326")]},
    0x459391: {"first": 37, "last": 35, "how": "30 + version-limit key 1 up to 35: the player counts above the limit are disabled; the full game's key 1 is 7, so the first id is 37 and nothing is disabled (limited version: 2, ids 32-35)",
                   "check": [(0x45927F, "bf38934700"), (0x45937F, "6a01"), (0x459381, "ff17"),
                             (0x459383, "8bd8"), (0x459385, "83c31e"), (0x459388, "83fb23"), (0x45938B, "7f15"),
                             (0x45939C, "43"), (0x45939D, "83fb23"), (0x4593A0, "7eeb")]},
    0x4593D7: {"first": 47, "last": 46, "how": "42 + version-limit key 4 up to 46; the full game's key 4 is 5, so the first id is 47 and nothing is disabled (limited version: 2, ids 44-46)",
                   "check": [(0x4593C5, "6a04"), (0x4593C7, "ff17"), (0x4593C9, "8bd8"), (0x4593CB, "83c32a"),
                             (0x4593CE, "83fb2e"), (0x4593D1, "7f15"), (0x4593E2, "43"), (0x4593E3, "83fb2e"),
                             (0x4593E6, "7eeb")]},
    0x45941D: {"first": 42, "last": 40, "how": "36 + version-limit key 5 up to 40; the full game's key 5 is 6, so the first id is 42 and nothing is disabled (limited version: 4, id 40)",
                   "check": [(0x45940B, "6a05"), (0x45940D, "ff17"), (0x45940F, "8bd8"), (0x459411, "83c324"),
                             (0x459414, "83fb28"), (0x459417, "7f15"), (0x459428, "43"), (0x459429, "83fb28"),
                             (0x45942C, "7eeb")]},
    0x45B81D: {"first": 10, "last": 16, "how": '10 + the race code (player record byte +2, 0 to 6) of each player in the game: the races already taken are disabled',
                   "check": [(0x45B7EE, "33db"), (0x45B7F2, "69c32f010000"), (0x45B7F8, "0fbe04450ed54e00"),
                             (0x45B800, "40"), (0x45B801, "7425"), (0x45B805, "69c32f010000"),
                             (0x45B80B, "0fbe04450ed54e00"), (0x45B813, "83c00a"), (0x45B828, "43"),
                             (0x45B829, "3b1d48fb4700"), (0x45B82F, "7cc1")]},
    0x45BE8A: {"first": 22, "last": 26, "how": '22 + a slot counter from 0: one line per resource the building costs (resources 1 to 10 with a cost above 0)',
                   "check": [(0x45BE49, "33db"), (0x45BE4B, "be01000000"), (0x45BE85, "8d4316"),
                             (0x45BE8F, "43"), (0x45BE90, "46"), (0x45BE91, "83fe0b"), (0x45BE94, "7cba")]},
    0x45BEC9: {"first": 22, "last": 26, "how": '22 + the next slot after the cost lines: the technology the building needs',
                   "check": [(0x45BEC4, "8d4316"), (0x45BECE, "43")]},
    0x45BEF3: {"first": 22, "last": 26, "how": '22 + each slot left, up to slot 4: set to an empty text',
                   "check": [(0x45BEDB, "c685f8fbffff00"), (0x45BEE2, "83fb05"), (0x45BEE5, "7d17"),
                             (0x45BEEE, "8d4316"), (0x45BEF8, "43"), (0x45BEF9, "83fb05"), (0x45BEFC, "7ce9")]},
    0x45BF28: {"first": 28, "last": 31, "how": "28 + a slot counter from 0: one line per non-zero entry 1 to 4 of the building's byte list +0x18",
                   "check": [(0x45BEFE, "be01000000"), (0x45BF03, "33db"), (0x45BF23, "8d431c"),
                             (0x45BF2D, "43"), (0x45BF2E, "46"), (0x45BF2F, "83fe05"), (0x45BF32, "7cd1")]},
    0x45BF4F: {"first": 28, "last": 28, "how": "slot 0 when the list gave no line: 'Nothing'",
                   "check": [(0x45BF3B, "83fb04"), (0x45BF3E, "7d2d"), (0x45BF40, "85db"), (0x45BF42, "7512"),
                             (0x45BF4A, "8d431c")]},
    0x45BF62: {"first": 28, "last": 31, "how": '28 + each slot left, up to slot 3: set to an empty text',
                   "check": [(0x45BF34, "c685f8fbffff00"), (0x45BF3B, "83fb04"), (0x45BF3E, "7d2d"),
                             (0x45BF5D, "8d431c"), (0x45BF67, "43"), (0x45BF68, "83fb04"), (0x45BF6B, "7cd3")]},
    0x45CF46: {"first": 15, "last": 20, "how": '15 + a slot counter from 0: one check box per other active player (players 0 to 6 without the local player; at most 6)',
                   "check": [(0x45CEFF, "33f6"), (0x45CF12, "33db"), (0x45CF14, "3b1d20d94d00"),
                             (0x45CF1A, "743d"), (0x45CF22, "803c450dd54e0000"), (0x45CF2A, "742d"),
                             (0x45CF41, "8d460f"), (0x45CF58, "46"), (0x45CF59, "43"), (0x45CF5A, "83fb07"),
                             (0x45CF5D, "7cb5")]},
    0x45CFA8: {"first": 15, "last": 20, "how": '15 + each slot left, up to slot 5: the check box is destroyed',
                   "check": [(0x45CF9E, "83fe06"), (0x45CFA1, "7d16"), (0x45CFA3, "8d460f"), (0x45CFB3, "46"),
                             (0x45CFB4, "83fe06"), (0x45CFB7, "7cea")]},
    0x45D9B5: {"first": 20, "last": 32, "how": "the control-group table 0x4af3bc (6 records of 16 bytes): the record's first id (word +0xc) + 0 to count - 1 (word +2); the records give ids 20-21, 22-23, 24-25, 26-28, 29-30 and 31-32",
                   "check": [(0x45D961, "33c0"), (0x45D966, "8b75fc"), (0x45D969, "c1e604"),
                             (0x45D96C, "81c6bcf34a00"), (0x45D9A7, "33db"), (0x45D9AB, "0fbf460c"),
                             (0x45D9AF, "03c3"), (0x45D9F3, "43"), (0x45D9F4, "0fbf4602"), (0x45D9F8, "3bd8"),
                             (0x45D9FA, "7caf"), (0x45DA04, "ff45fc"), (0x45DA07, "837dfc06"),
                             (0x45DA0B, "0f8c55ffffff")]},
    0x44130C: {'default_button': True, 'how': "the dialog's current default button: the low word of what the dialog answers to DM_GETDEFID (message 0x400); the routine takes the default-button look from it before it makes argument 2 the default (DM_SETDEFID) and gives it the focus",
                   "check": [(0x4412E9, "6a00"), (0x4412EB, "6a00"), (0x4412ED, "6800040000"), (0x4412F2, "53"), (0x4412F3, "e87b470200"), (0x4412F8, "8bf8"), (0x4412FA, "85ff"), (0x4412FC, "7419"), (0x441307, "0fb7c7")]},
    0x45E0EF: {'ids': [14, 15], 'how': '14, or 15 when d[0x47fac4] is 0',
                   "check": [(0x45E0DE, "b80e000000"), (0x45E0E3, "833dc4fa470000"), (0x45E0EA, "7501"), (0x45E0EC, "40"), (0x45E0ED, "50")]},
}
CONTROL_GROUPS = (0x4AF3BC, [(2, 20), (2, 22), (2, 24), (3, 26), (2, 29), (2, 31)])          # (count, first id) of each record


# ---- step 5c: the control ids a WM_COMMAND handler switches on ------------------------------------------
_COND = {0x74: "==", 0x75: "!=", 0x72: "<u", 0x73: ">=u", 0x76: "<=u", 0x77: ">u",
         0x7F: ">", 0x7C: "<", 0x7D: ">=", 0x7E: "<="}


def _ranges(ids):
    """A set of numbers as text: '1, 3-8, 10'."""
    out, s = [], sorted(ids)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[j] + 1:
            j += 1
        out.append(str(s[i]) if i == j else "%d-%d" % (s[i], s[j]))
        i = j + 1
    return ", ".join(out)


def _test(rel, x, n, bits):
    if rel in ("==", "!="):
        return (x == n) == (rel == "==")
    if rel.endswith("u"):
        rel = rel[:-1]
    else:
        half = 1 << (bits - 1)
        x = x - (1 << bits) if x >= half else x
        n = n - (1 << bits) if n >= half else n
    return {"<": x < n, ">=": x >= n, "<=": x <= n, ">": x > n}[rel]


def cmd_switch(S, start, disp, regs0=None, ids0=None):
    """The switch on the command id that starts at address `start` (the id is the low word of [ebp+disp], or
    is already in the registers regs0 = {register number: (k, bits)}, value = id - k).
    Returns ([(set of ids, block address)], None) or (None, why it could not be read)."""
    exe, fx = S.exe, S.fx
    R = S.routine(start)
    leaves = []
    full = set(range(0x10000))
    seen_jump = [False]

    def walk(a, ids, regs, flags, started, entry, compared=False):
        while True:
            if not ids:
                return
            if a not in R.at:
                raise ValueError("0x%x is not an instruction" % a)
            b = R.ins[R.at[a]][1]
            n = len(b)
            p66 = b[0] == 0x66
            c = b[1:] if p66 else b
            op = c[0]
            # loads of the id
            if op in (0x8B,) or (op == 0x0F and c[1] == 0xB7):
                m = modrm(c, 2 if op == 0x0F else 1)
                if m["mod"] != 3 and m["base"] == 5 and m["index"] is None and m["disp"] == disp:
                    regs = dict(regs)
                    regs[m["reg"]] = (0, 16 if (p66 or op == 0x0F) else 32)
                    a, started = a + n, True
                    continue
                if m["mod"] == 3 and m["rm"] in regs:
                    regs = dict(regs)
                    k, bits = regs[m["rm"]]
                    regs[m["reg"]] = (k, 16 if (p66 or op == 0x0F) else bits)
                    a = a + n
                    continue
                if m["mod"] == 3 and m["reg"] in regs and op == 0x8B and m["rm"] not in regs and False:
                    pass
            if op == 0x89:
                m = modrm(c, 1)
                if m["mod"] == 3 and m["reg"] in regs:
                    regs = dict(regs)
                    regs[m["rm"]] = regs[m["reg"]]
                    a += n
                    continue
            if not started:
                # the handler's first instructions, before the id is loaded
                if b[0] == 0xE8 and (a + 5 + _s32(b, 1)) in S.stubs:
                    regs = {x: v for x, v in regs.items() if x > 2}        # a Windows call: eax, ecx, edx change
                elif is_jump(b) or b[0] == 0xE8:
                    raise LookupError("the id is not loaded before the jump or call at 0x%x" % a)
                a += n
                continue
            r = None
            imm = None
            kind = None
            if 0x48 <= op <= 0x4F and (op & 7) in regs:
                r, kind, imm = op & 7, "sub", 1
            elif 0x40 <= op <= 0x47 and (op & 7) in regs:
                r, kind, imm = op & 7, "add", 1
            elif op == 0xFF and (c[1] & 0xF0) == 0xC0 and (c[1] & 7) in regs:    # inc / dec, long form
                r, kind, imm = c[1] & 7, "sub" if c[1] & 8 else "add", 1
            elif op == 0x83 and (c[1] & 0xC0) == 0xC0 and (c[1] & 7) in regs and (c[1] >> 3) & 7 in (0, 5, 7):
                r, kind, imm = c[1] & 7, {0: "add", 5: "sub", 7: "cmp"}[(c[1] >> 3) & 7], _s8(c[2])
            elif op == 0x81 and (c[1] & 0xC0) == 0xC0 and (c[1] & 7) in regs and (c[1] >> 3) & 7 in (0, 5, 7):
                r, kind = c[1] & 7, {0: "add", 5: "sub", 7: "cmp"}[(c[1] >> 3) & 7]
                imm = struct.unpack_from("<h" if p66 else "<i", c, 2)[0]
            elif op in (0x05, 0x2D, 0x3D) and 0 in regs:
                r, kind = 0, {0x05: "add", 0x2D: "sub", 0x3D: "cmp"}[op]
                imm = struct.unpack_from("<h" if p66 else "<i", c, 1)[0]
            if r is not None:
                k, bits = regs[r]
                M = 1 << bits
                compared = True
                if kind == "cmp":
                    flags = (r, k, imm % M, bits, True)
                elif kind == "sub":
                    flags = (r, k, imm % M, bits, op in (0x83, 0x81, 0x2D))     # dec sets no carry: == and != only
                    regs = dict(regs)
                    regs[r] = (k + imm, bits)
                else:
                    regs = dict(regs)
                    regs[r] = (k - imm, bits)
                    flags = None
                a += n
                continue
            if op in _COND or (op == 0x0F and (c[1] - 0x10) in _COND):
                rel = _COND[op] if op in _COND else _COND[c[1] - 0x10]
                t = jump_target(a, b)
                if flags is None:
                    raise ValueError("a conditional jump at 0x%x with nothing compared" % a)
                fr, k, cn, bits, carry = flags
                if not carry and rel not in ("==", "!="):
                    raise ValueError("a jump on carry or sign after dec at 0x%x" % a)
                M = 1 << bits
                take = {i for i in ids if _test(rel, (i - k) % M, cn, bits)}
                seen_jump[0] = True
                walk(t, take, regs, flags, started, t, True)
                ids = ids - take
                a += n
                entry = a
                continue
            if op in (0xEB, 0xE9):
                a = jump_target(a, b)
                if compared:
                    entry = a
                continue
            if op == 0xFF and c[1] == 0x24 and (a + 3) in fx:                  # jmp [reg*4 + table]
                sib = c[2]
                idx = (sib >> 3) & 7
                T = struct.unpack_from("<I", c, 3)[0]
                if idx not in regs or sib >> 6 != 2:
                    raise ValueError("a jump table at 0x%x on an untracked register" % a)
                k = regs[idx]
                by = {}
                for i in ids:
                    if k[0] == "map":
                        x = (i - k[2]) % (1 << k[3])
                        j = exe.read(k[1] + x, 1)[0]
                    else:
                        j = (i - k[0]) % (1 << k[1])
                    if (T + 4 * j) not in fx:
                        raise ValueError("jump table 0x%x: entry %d is not an address" % (T, j))
                    by.setdefault(struct.unpack("<I", exe.read(T + 4 * j, 4))[0], set()).add(i)
                seen_jump[0] = True
                for t, sub in sorted(by.items()):
                    walk(t, sub, regs, None, started, t, True)
                return
            if op == 0x8A and (c[1] & 0xC7) in (0x80, 0x81, 0x82, 0x83, 0x86, 0x87) and (a + 2) in fx \
                    and (c[1] & 7) in regs:                                    # mov r8,[reg + byte table]
                k, bits = regs[c[1] & 7]
                regs = dict(regs)
                regs[(c[1] >> 3) & 7] = ("map", struct.unpack_from("<I", c, 2)[0], k, bits)
                a += n
                continue
            if op in (0x33, 0x31) and (c[1] & 0xC0) == 0xC0 and (c[1] & 7) == ((c[1] >> 3) & 7) \
                    and (c[1] & 7) not in regs:
                a += n
                continue
            if not compared:
                # before the first compare: other instructions of the handler's start are passed over
                if is_jump(b) or b[0] == 0xE8 or (b[0] == 0xFF and (b[1] >> 3) & 7 == 2):
                    raise LookupError("no compare of the id before the jump or call at 0x%x" % a)
                for rr in list(regs):
                    if _writes(b, rr) is not False:
                        regs = dict(regs)
                        del regs[rr]
                a += n
                continue
            leaves.append((ids, entry))
            return

    try:
        walk(start, set(ids0) if ids0 is not None else full, dict(regs0 or {}), None, bool(regs0), start)
    except LookupError as e:
        return None, str(e)
    if not seen_jump[0]:
        return None, "no compare of the id"
    return leaves, None


def command_ids(S, p):
    """Adds p["commands"]: the control ids the procedure's WM_COMMAND handler tells apart, with each id's block."""
    exe = S.exe
    proc = int(p["address"], 16)
    hnd = [m for m in p["messages"] if m["message"] == "0x111"]
    if not hnd:
        return
    start = int(hnd[0]["handler"], 16)
    R = S.routine(proc)
    # registers loaded with wParam before the message switch
    regs0 = {}
    for a, b in R.ins:
        if is_jump(b):
            break
        if b[0] == 0x8B and len(b) == 3 and b[2] == 0x10 and b[1] & 0xC7 == 0x45:
            regs0[(b[1] >> 3) & 7] = (0, 32)
        if b[:2] == b"\x0f\xb7" and len(b) == 4 and b[3] == 0x10 and b[2] & 0xC7 == 0x45:
            regs0[(b[2] >> 3) & 7] = (0, 16)
    leaves, why = cmd_switch(S, start, 0x10, regs0)
    where = None
    if leaves is None:
        # the handler passes wParam to a routine: follow the first call that takes it
        i = R.at[start]
        while i < len(R.ins):
            a, b = R.ins[i]
            if is_jump(b):
                break
            if b[0] == 0xE8:
                t = a + 5 + _s32(b, 1)
                if t in S.cache or t in set(S.st):
                    for n in (4, 3, 2, 1):
                        try:
                            args = call_args(R, a, n, S.fx, S.nested)
                        except ValueError:
                            continue
                        for k, v in enumerate(args):
                            src = S.value(R, v)
                            if src.get("argument") == 3 and "plus" not in src or \
                                    ("reg" in v and REGS.index(v["reg"]) in regs0 and v["add"] == 0):
                                leaves, why2 = cmd_switch(S, t, 8 + 4 * k)
                                where = (t, k + 1)
                                if leaves is None:
                                    why = "routine %s (argument %d): %s" % (h(t), k + 1, why2)
                                break
                        break
                    if where:
                        break
            i += 1
    if leaves is None and why.startswith("the id is not loaded") and where is None:
        p["commands"] = {"switch_at": None, "cases": [{"ids": "every id (the handler does not look at the id)",
                                                       "block": h(start)}]}
        return
    if leaves is None:
        raise ValueError("procedure %s: WM_COMMAND switch not read: %s" % (p["address"], why))
    out = []
    marks = sorted({a for _, a in leaves})
    merged = {}
    for ids, a in leaves:
        merged.setdefault(a, set()).update(ids)
    for a, ids in sorted(merged.items(), key=lambda x: (len(x[1]) > 30000, min(x[1]))):
        e = {"ids": "any other id" if len(ids) > 30000 else _ranges(ids), "block": h(a)}
        out.append(e)
    p["commands"] = {"switch_at": h(where[0] if where else start), "cases": out}
    if where:
        p["commands"]["in_routine"] = "%s, called by the handler with the id as argument %d" % (h(where[0]), where[1])


# ---- step 5c: putting the control calls into the data ----------------------------------------------------
# Why a call names a control id that a template of its dialog does not have: call address -> sentence.
_W_GALLIUS = ("The cell 0x4d2d10 holds the handle of the modeless box that is open: 9850 Approaching Gallius IV or "
              "18500 Downloading Save Game. Control 8 is in 9850 only.")
_W_PROD = "The procedure 0x457aaa serves both Building Production templates; 12600 has no control %d."
_W_BTN = ("0x45a30b names the buttons 1, 2 and 9; the 2-button template 10401 has no control 9 and the 1-button "
          "template 10402 has neither 2 nor 9.")
_W_UNIT = "The text is the unit's name (units table, name pointer); template 12700 has no control 14, so nothing shows it."
MISSING_WHY = {
    0x4266AE: "The routine 0x426687 writes the credits line of Black Market Resources (13900, control 34); the "
              "Black Market unit list (template 12700 with the procedure 0x427f24) calls it too, and 12700 has no "
              "control 34.",
    0x427B53: _W_UNIT, 0x44783B: _W_UNIT,
    0x44D33C: "Control 14 is set to the empty text at 0x499e50; template 10200 has no control 14.",
    0x437301: "The loop covers the 16 flags at 0x47fafc (ids 10-25); the template has check boxes for the first 14 "
              "(ids 10-23).",
    0x439782: _W_GALLIUS, 0x43F12C: _W_GALLIUS, 0x43F268: _W_GALLIUS, 0x43F285: _W_GALLIUS, 0x43F2B1: _W_GALLIUS,
    0x456850: _W_PROD % 6, 0x456F5D: _W_PROD % 6, 0x4576E2: _W_PROD % 6, 0x457718: _W_PROD % 6,
    0x457A5F: _W_PROD % 14, 0x457A97: _W_PROD % 13,
    0x457FBE: "The loop covers 5 flags of d[0x4af050] (ids 18-22); the template has no control 21.",
    0x457FCC: "The loop covers 5 flags of d[0x4af050] (ids 18-22); the template has no control 21.",
    0x458008: "The loop covers 8 entries (ids 10-17); the template has no control 17.",
    0x458016: "The loop covers 8 entries (ids 10-17); the template has no control 17.",
    0x458024: "The loop covers 8 entries (ids 10-17); the template has no control 17.",
    0x45907A: "The loop covers 13 flags (ids 10-22); the template has the check boxes 13 and 15-21 only.",
    0x45A355: _W_BTN, 0x45A35B: _W_BTN, 0x45A38E: _W_BTN, 0x45A394: _W_BTN, 0x45A3AA: _W_BTN, 0x45A3B0: _W_BTN,
    0x45A3EA: _W_BTN,
    0x45D4B1: "Template 13100 has no control 18.",
}
# Control calls that never run: call -> (address, bytes there that are checked, why).
NEVER_RUN = {
    0x44D33C: (0x44D30C, "a1c8e057008d04800fbf0445429c4900c1e00381c024774a0085c0740b",
               "The call never runs (UI .220472): the tutorial step box tests the clip record's address "
               "(0x44d30c-0x44d327: the step's clip number, a signed word, times 8 plus 0x4a7724; test eax,eax; "
               "je 0x44d334), which is never 0, so the clip always plays (0x44d32d) and the jump to the call is "
               "never taken."),
}
# Tables of name pointers that other data files hold: base address -> where.
TEXT_TABLES = {0x498BF8: "technologies.csv: name pointer (record + 0x14)", 0x498540: "units.csv: name pointer",
               0x4979A4: "buildings.csv: name pointer",
               0x4AEC58: "strings.json pointer_tables base 0x4aec58",
               0x4AECA8: "strings.json pointer_tables base 0x4aeca8",
               0x4AF124: "the label field (+8) of the message box button records 0x4af11c (message_box.button_records: "
                         "record 0 Advice, 1 Cancel, 2 OK, 3 No, 4 Yes; the index is the bit of the buttons value)"}
STRING_POINTERS = (0x4A1054, 0x4A1A98)           # strings.json string_pointers: the block of pointer slots


def _id_set(c):
    """The ids a control value stands for, or None when it is not a fixed set."""
    if isinstance(c, int):
        return {c}
    if isinstance(c, dict) and "first" in c and "last" in c:
        return set(range(c["first"], c["last"] + 1))
    if isinstance(c, dict) and "ids" in c:
        return set(c["ids"])
    return None


def _text_link(t):
    """Where the other data files hold a text source (by address)."""
    if not isinstance(t, dict):
        return
    if "text" in t and "address" in t:
        a = int(t["address"], 16)
        if STRING_POINTERS[0] <= a < STRING_POINTERS[1]:
            t["initial_text"] = t.pop("text")    # a text buffer of the block: the program writes it at run time
            t["in"] = "strings.json string_pointers buffer " + t["address"]
        elif t["text"] == "":
            t["note"] = "an empty text"
        elif len(t["text"]) == 1:
            t["in"] = "strings.json one_character_texts " + t["address"]
        else:
            t["in"] = "strings.json code_literals " + t["address"]
    elif "cell" in t and STRING_POINTERS[0] <= int(t["cell"], 16) < STRING_POINTERS[1]:
        t["in"] = "strings.json string_pointers slot " + t["cell"]
    elif "table" in t:
        b = int(t["table"], 16)
        if b in TEXT_TABLES:
            t["in"] = TEXT_TABLES[b]
        elif STRING_POINTERS[0] <= b < STRING_POINTERS[1]:
            t["in"] = "strings.json string_pointers array " + t["table"]


def control_calls(exe, data):
    calls, counts, S = item_calls(exe, data)
    for p in data["opening"]["procedures"]:
        command_ids(S, p)
    tids = {int(rid): {c["id"] for c in t["controls"]} for rid, t in data["dialogs"].items()}
    use = {rid: {} for rid in tids}
    kinds = {"placed": {}, "control": {"one id": 0, "a run of ids": 0, "other": 0, "none (window or dialog call)": 0}}
    unused, explained = set(), set()
    for e in calls:
        for k in ("text", "lparam"):
            _text_link(e.get(k))
        c = e.get("control", e.get("first"))
        s = _id_set(c)
        if e["api"] == "CheckRadioButton" and isinstance(e["first"], int) and isinstance(e["last"], int):
            s = set(range(e["first"], e["last"] + 1))
        kinds["control"]["none (window or dialog call)" if c is None else "one id" if isinstance(c, int)
                         else "a run of ids" if s is not None else "other"] += 1
        pb = e.get("placed_by", "a routine many procedures reach")
        kinds["placed"][pb] = kinds["placed"].get(pb, 0) + 1
        unused |= set(e.get("unused_procedure_code", ()))
        ds = e["dialogs"] if isinstance(e["dialogs"], list) else []
        if s is not None and ds:
            miss = {str(t): _ranges(s - tids[t]) for t in ds if not s <= tids[t]}
            if miss:
                call = int(e["call"], 16)
                if call not in MISSING_WHY:
                    raise ValueError("call %s: ids %s are not in the template: no explanation" % (e["call"], miss))
                e["not_in_template"], e["why"] = miss, MISSING_WHY[call]
                explained.add(call)
            for t in ds:
                for i in sorted(s & tids[t]):
                    use[t].setdefault(i, []).append("%s %s" % (e["call"], e["api"]))
    if explained != set(MISSING_WHY):
        raise ValueError("MISSING_WHY has entries for calls with nothing missing: %s" % sorted(
            h(x) for x in set(MISSING_WHY) - explained))
    for call, (at, hx, why) in NEVER_RUN.items():
        check_bytes(exe, at, bytes.fromhex(hx), "the test before the call at 0x%x" % call)
        hit = [e for e in calls if e["call"] == h(call)]
        if len(hit) != 1:
            raise ValueError("NEVER_RUN: the call 0x%x is not a control call" % call)
        hit[0]["never_run"] = why
    if any(isinstance(e["dialogs"], str) for e in calls):
        raise ValueError("a control call is placed with no dialog and no reason")
    nodlg = [e["call"] for e in calls if e["dialogs"] == [] and "main window" not in e["placed_by"]
             and "unused_procedure_code" not in e]
    if nodlg:
        raise ValueError("control calls with no dialog: %s" % nodlg)
    for rid, t in data["dialogs"].items():
        t["control_use"] = {str(i): v for i, v in sorted(use[int(rid)].items())}
    cmds = [p for p in data["opening"]["procedures"] if "commands" in p]
    data["control_calls"] = {
        "notes": ["Every call of the ten imports that work on a dialog's controls or end a dialog (step 5c), from an "
                  "E8 scan of the code section. The arguments are read from the decoded instructions before the "
                  "call (the script stops on a call it cannot read): window is the dialog handle the call is given, "
                  "control the control id.",
                  "control: a number; first/last with loop, a run of ids read from the counting loop around the "
                  "call (the loop's start, compare and jump instructions are named); first/last with how and "
                  "read_at, a run read by hand, the bytes of the instructions at read_at are checked by the script "
                  "(first greater than last: the loop runs no time in the full game); argument N with callers, the "
                  "id is the routine's argument and each caller's value is listed (such a call is not entered in control_use "
                  "and not compared with the templates: each caller has its own dialog); default_button, the "
                  "dialog's current default button.",
                  "dialogs: the templates of the procedures the call belongs to. placed_by says how that was "
                  "found: the window handle is followed back through the callers' arguments, and through the "
                  "cells it is stored in, to a dialog procedure's first argument or to the cell that receives a "
                  "modeless dialog's handle; where the handle cannot be followed, the direct-call graph from the "
                  "procedures is used and said so. not_followed lists routines on the way that are called through "
                  "a pointer. unused_procedure_code: the call can only be reached from a routine that nothing "
                  "calls and no address in the relocation table points at.",
                  "not_in_template with why: ids the call names that a template of its dialogs does not have. On "
                  "a dialog without the control GetDlgItem returns 0 and the other calls do nothing. never_run: "
                  "the call never runs, and why (the instructions named are checked by the script).",
                  "text: where a text argument comes from. address with text: a literal; cell: a pointer slot "
                  "(points_to, text); table: a table of pointers indexed by a register; local_buffer: a text the "
                  "routine builds on its stack (a format call before it). in names the entry of another data "
                  "file by address.",
                  "A dialog's control_use lists, per control id of the template, the calls that name it. A "
                  "procedure's commands (opening.procedures) are the control ids its WM_COMMAND handler tells "
                  "apart, read from the compare, subtract and jump-table instructions, with the address of each "
                  "id's block; in_routine names the routine that holds the switch when the handler passes the id "
                  "on.",
                  "pointer_call: the one place where a window handle is followed through a call by pointer. The "
                  "Event Log's command code (procedure 0x4366e5, dialog 10150) calls an event message's handler "
                  "(events.json, table 0x47a8a0, dword +2) as handler(entry index, dialog window) at 0x436810; "
                  "the handlers listed pass that window on (to the advisor-clip routine 0x454851, and as the "
                  "parent of the research dialog 10250), so their calls belong to dialog 10150."],
        "pointer_call": {"call": h(POINTER_CALL["site"]), "routine": h(S.routine(POINTER_CALL["site"]).start),
                         "table": "0x47a8a0 (events.json), handler field +2 of each 18-byte record",
                         "arguments": ["the entry's index in the turn's message list ([esi])",
                                       "the dialog's window (ebx)"],
                         "handlers_followed": [h(x) for x in sorted(S.via_pointer)]},
        "counts": {"calls": len(calls), "by_import": counts, "control": kinds["control"],
                   "placed_by": kinds["placed"],
                   "calls_with_ids_not_in_a_template": len(explained),
                   "command_switches": len(cmds),
                   "command_cases": sum(len(p["commands"]["cases"]) for p in cmds)},
        "unused_procedure_code": sorted(unused),
        "control_group_table": {"address": h(CONTROL_GROUPS[0]), "record_bytes": 16,
                                "fields": "word +2 count, word +0xc first control id",
                                "count_first_id": [list(x) for x in CONTROL_GROUPS[1]],
                                "reader": "0x45d9ab (routine 0x45d955, dialog 13700)"},
        "calls": calls,
    }
    for i, (n, f) in enumerate(CONTROL_GROUPS[1]):
        got = struct.unpack("<HH", exe.read(CONTROL_GROUPS[0] + 16 * i + 2, 2) + exe.read(CONTROL_GROUPS[0] + 16 * i + 12, 2))
        if got != (n, f):
            raise ValueError("control group table record %d: %s, expected %s" % (i, got, (n, f)))
    return S


def check_links(data, out_path):
    """--check: every text source that names a strings.json entry is found there (when the file is beside --out)."""
    p = os.path.join(os.path.dirname(os.path.abspath(out_path)), "strings.json")
    if not os.path.exists(p):
        print("strings.json is not beside the output: text links not checked")
        return True
    T = json.load(open(p, encoding="utf-8"))["tables"]
    lit = {s["address"] for s in T["code_literals"]["strings"]}
    slots = {s["slot"] for s in T["string_pointers"]["singles"]}
    bufs = {s["address"] for s in T["string_pointers"]["buffers"]}
    one = {s["address"] for s in T["one_character_texts"]["texts"]}
    arr = set()

    def walk(o):
        if isinstance(o, dict):
            if "base" in o and "count" in o and isinstance(o["count"], int):
                b = int(o["base"], 16)
                arr.update(range(b, b + 4 * o["count"], 4))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(T["string_pointers"])
    walk(T["pointer_tables"])
    n = bad = 0
    for e in data["control_calls"]["calls"]:
        for k in ("text", "lparam"):
            t = e.get(k)
            if not isinstance(t, dict) or not t.get("in", "").startswith("strings.json"):
                continue
            n += 1
            kind, addr = t["in"].split()[1], t["in"].split()[-1]
            if kind == "code_literals":
                ok = addr in lit
            elif kind == "one_character_texts":
                ok = addr in one
            elif " buffer " in t["in"]:
                ok = addr in bufs
            elif " slot " in t["in"]:
                ok = addr in slots or int(addr, 16) in arr
            else:
                ok = int(addr, 16) in arr
            if not ok:
                bad += 1
                print("DIFF call %s: %s is not in strings.json" % (e["call"], t["in"]))
    print("checked %d text links against strings.json: %d difference(s)" % (n, bad))
    # every text dialogs.json gives with its exe address (message box texts and titles, control texts): the
    # address must be one a strings.json table holds; an empty text (a pointer to a 0 byte) is no string there
    held, texts = set(), []

    def addrs(o):
        if isinstance(o, dict):
            for v in o.values():
                addrs(v)
        elif isinstance(o, list):
            for v in o:
                addrs(v)
        elif isinstance(o, str):
            held.update(re.findall(r"0x4[0-9a-f]{5}\b", o))

    def find(o):
        if isinstance(o, dict):
            if isinstance(o.get("address"), str) and isinstance(o.get("text"), str):
                texts.append((o["address"], o["text"]))
            for v in o.values():
                find(v)
        elif isinstance(o, list):
            for v in o:
                find(v)

    addrs({k: v for k, v in T.items() if k != "elsewhere"})
    find(data)
    empty = sorted(set(a for a, t in texts if t == ""))
    for a in sorted(set(a for a, t in texts if t != "" and a not in held)):
        bad += 1
        print("DIFF text at %s is in no strings.json table" % a)
    print("checked %d texts given with an address (%d addresses) against strings.json: %d empty text(s) at %s, "
          "%d difference(s)" % (len(texts), len(set(a for a, _ in texts)), len(empty), ", ".join(empty) or "-",
                                 bad))
    return not bad


# ---------------------------------------------------------------------------------------------------------------
# Step 5d: the game's own message box 0x45a5fc and its button records 0x4af11c.
MB_ROUTINE = 0x45A5FC
MB_RECORDS = (0x4AF11C, 12, 5)                    # address, record bytes, count; the dword after them is MB_BUSY
MB_BUSY = 0x4AF158
MB_STARTUP = 0x45A699                             # stores the five label pointers
MB_STARTUP_TABLE = (0x47002C, 0x470030)           # the cells holding the first and the end address of the table
MB_CODE = (0x45A298, 0x45A4C8, "db8608dd4714e795")   # result, label, init and command routines: SHA-256 start
MB_FLAG_NAMES = {1: "Advice", 2: "Cancel", 4: "OK", 8: "No", 16: "Yes"}
# What each reference to the records and the busy flag is (found by the relocation table; an unlisted one stops).
MB_READERS = {
    0x45A2ED: "mov eax,[eax*4+0x4af120]: the result id of record edx (eax = 3 x edx), in 0x45a298",
    0x45A382: "push [eax*4+0x4af124]: the label of record ebx for control 9 (first set bit), in 0x45a30b",
    0x45A39E: "push [eax*4+0x4af124]: the label of record ebx for control 2 (second set bit), in 0x45a30b",
    0x45A3BA: "push [eax*4+0x4af124]: the label of record ebx for control 1 (third set bit), in 0x45a30b",
    0x45A69E: "mov [0x4af124],eax: label of record 0", 0x45A6A8: "mov [0x4af130],eax: label of record 1",
    0x45A6B2: "mov [0x4af13c],eax: label of record 2", 0x45A6BC: "mov [0x4af148],eax: label of record 3",
    0x45A6C6: "mov [0x4af154],eax: label of record 4",
    0x45A607: "cmp d[0x4af158],0: a box is open already, so 0x45a5fc returns 1 without showing one",
    0x45A65A: "mov d[0x4af158],1 before the DialogBoxParamA call",
    0x45A684: "mov [0x4af158],edx (0) after it",
}
# The one call whose pushes are split by another call (the random draw 0x440696): bytes from 0x436b76 to the call.
MB_MANUAL = {0x436B99: (0x436B76, "68ec1a48006a006a04e8129b0000b90700000033d2f7f1ff349584af470068a0d34700",
                        {"title": ("addr", 0x47D3A0),
                         "text": ("note", "d[0x47af84 + 4 x (0x440696() % 7)]: one of the 7 texts of the pointer table "
                                          "0x47af84 (strings.json pointer_tables)"),
                         "buttons": 4, "advice": 0, "frame": 0x481AEC})}


# A text chosen by a jump table before the call: bytes checked from the first case to the call's first push.
MB_SWITCHED = {0x45B3C0: (0x45B38E, "8b1d381a4a00eb168b1d3c1a4a00eb0e8b1d401a4a00eb068b1d441a4a0085db7415", 0x45B37A, 5,
                          "ebx is set to 0 at 0x45b35e; value = the result of the call through d[0x574960] with the argument 0x4af190 "
                          "(the TEN start, routine 0x45b0fc); result + 5 indexes the 5-entry jump table 0x45b37a, a "
                          "result outside -5..-1 leaves ebx 0, and the box is shown only when ebx is not 0")}


def mb_template(b):
    return 10402 if b == 4 else 10401 if b in (6, 0x18) else 10400


def mb_labels(b, recs):
    """What 0x45a30b does to the buttons 9, 2 and 1: ({control: label set}, [controls destroyed])."""
    if b in (4, 6, 7):
        return {}, []
    if b == 0x18:
        return {1: recs[4]["label"], 2: recs[3]["label"]}, []
    order, n, put = (9, 2, 1), 0, {}
    for i in range(5):
        if b >> i & 1:
            if n < 3:
                put[order[n]] = recs[i]["label"]
            n += 1
    return put, {1: [2, 1], 2: [1]}.get(n, [])


def mb_result(b, control, recs):
    """What 0x45a298 returns for a click on control 1, 2 or 9 (button index 2, 1, 0)."""
    idx = {1: 2, 2: 1, 9: 0}[control]
    if b == 4:
        return 1
    if b in (6, 0x18):
        return 1 if idx == 2 else 2
    n = 0
    for i in range(5):
        if not b >> i:
            break
        if b >> i & 1:
            if n == idx:
                return recs[i]["result"]
            n += 1
    return -1


def message_box(exe, S, data):
    fx = S.fx
    a0, size, count = MB_RECORDS
    if hashlib.sha256(exe.read(MB_CODE[0], MB_CODE[1] - MB_CODE[0])).hexdigest()[:16] != MB_CODE[2]:
        raise ValueError("message box routines 0x%x-0x%x: bytes differ" % MB_CODE[:2])
    # The startup routine: five mov eax,[cell]; mov [record + 8],eax pairs and a ret.
    code = exe.read(MB_STARTUP, 10 * count + 1)
    recs = []
    for i in range(count):
        p = code[10 * i:10 * i + 10]
        cell, dest = struct.unpack("<I", p[1:5])[0], struct.unpack("<I", p[6:10])[0]
        if p[0] != 0xA1 or p[5] != 0xA3 or dest != a0 + size * i + 8:
            raise ValueError("startup routine 0x%x: pair %d is not a label store" % (MB_STARTUP, i))
        flag, rid, text = struct.unpack("<III", exe.read(a0 + size * i, 12))
        if flag != 1 << i or text != 0 or cell not in fx:
            raise ValueError("button record %d: flag 0x%x, text 0x%x" % (i, flag, text))
        ptr = struct.unpack("<I", exe.read(cell, 4))[0]
        recs.append({"index": i, "flag": flag, "name": MB_FLAG_NAMES[flag], "result": rid, "label_cell": h(cell),
                     "label_address": h(ptr), "label": exe.cstr(ptr)})
    if code[-1] != 0xC3:
        raise ValueError("startup routine 0x%x does not end after %d pairs" % (MB_STARTUP, count))
    # The Borland start-up table: 6-byte records (a zero byte, a priority byte, the routine's address).
    first, end = (struct.unpack("<I", exe.read(c, 4))[0] for c in MB_STARTUP_TABLE)
    table = []
    for a in range(first, end, 6):
        z, pri, fn = struct.unpack("<BBI", exe.read(a, 6))
        if z or a + 2 not in fx:
            raise ValueError("start-up table record 0x%x" % a)
        table.append((a, pri, fn))
    mine = [t for t in table if t[2] == MB_STARTUP]
    if len(mine) != 1 or calls_of(exe, MB_STARTUP):
        raise ValueError("0x%x: start-up table entries %d, direct calls %d" % (
            MB_STARTUP, len(mine), len(calls_of(exe, MB_STARTUP))))
    game = [t for t in table if t[2] < 0x45F34C]          # 0x45f34c is the first run-time library routine named
    if game != mine:
        raise ValueError("start-up table: other game routines %s" % [h(t[2]) for t in game])
    # Every reference to the records or the busy flag.
    seen = {}
    lo, hi = S.exe.secs[0][0], S.end
    for f in fx:
        if lo <= f < hi and a0 <= struct.unpack("<I", exe.read(f, 4))[0] < MB_BUSY + 4:
            ins = None
            for back in range(1, 4):
                if f - back in MB_READERS:
                    ins = f - back
            if ins is None:
                raise ValueError("unlisted reference to the button records at 0x%x" % f)
            seen[ins] = MB_READERS[ins]
    if set(seen) != set(MB_READERS):
        raise ValueError("button record references not found: %s" % [h(a) for a in set(MB_READERS) - set(seen)])
    # Every call of the message box.
    fmt_calls = {S.by["wsprintfA"]: ("USER32.DLL!wsprintfA(buffer, format, ...)", "format"),
                 0x461E8C: ("0x461e8c(buffer, format, ...), the run-time library's sprintf", "format"),
                 0x45F37C: ("0x45f37c(buffer, text), the run-time library's strcat (appends)", "text")}

    def text_arg(v, what, c0, R):
        if "const" in v:
            if not v["fix"]:
                raise ValueError("message box %s: constant %d" % (what, v["const"]))
            return {"address": h(v["const"]), "text": exe.cstr(v["const"])}
        if "local" in v:
            # every earlier call of the routine that writes the buffer: (formatter, format) or (append, source)
            writers = []
            for a, b in R.ins:
                if a >= c0 or b[0] != 0xE8:
                    continue
                t = a + 5 + struct.unpack("<i", b[1:5])[0]
                try:
                    w = call_args(R, a, 2, fx, S.nested)
                except ValueError:
                    continue
                if w[0].get("local") != v["local"]:
                    continue
                if t not in fmt_calls:
                    raise ValueError("message box call 0x%x: 0x%x writes the text buffer" % (c0, t))
                src = w[1]
                if "const" in src and src["fix"]:
                    src = {"address": h(src["const"]), "text": exe.cstr(src["const"])}
                elif "mem" in src and src["m"].get("abs") and src["m"]["disp"] in fx:
                    q = struct.unpack("<I", exe.read(src["m"]["disp"], 4))[0]
                    src = {"cell": h(src["m"]["disp"]), "address": h(q), "text": exe.cstr(q)}
                elif "local" in src:
                    src = {"local": "[ebp%+d], another local buffer" % src["local"]}
                else:
                    raise ValueError("message box call 0x%x: source of the write at 0x%x" % (c0, a))
                writers.append({"call": h(a), "does": fmt_calls[t][0], fmt_calls[t][1]: src})
            if not writers:
                raise ValueError("message box call 0x%x: nothing writes the text buffer" % c0)
            return {"local": "[ebp%+d], a buffer the routine fills before the call" % v["local"], "written_by": writers}
        if "mem" in v and v["m"].get("abs"):
            c = v["m"]["disp"]
            if c not in fx:
                return {"cell": h(c), "note": "filled at run time"}
            p = struct.unpack("<I", exe.read(c, 4))[0]
            return {"cell": h(c), "address": h(p), "text": exe.cstr(p)}
        if "mem" in v and v["m"]["base"] is not None and v["m"]["index"] is None:
            # [reg+disp]: the routine must load the register once, with an address (mov reg,imm32)
            r = v["m"]["base"]
            loads = [b for a, b in R.ins if b[0] == 0xB8 + r]
            others = [a for a, b in R.ins if b[0] != 0xB8 + r and b[0] != 0x58 + r and _writes(b, r)]
            if len(loads) != 1 or others:
                raise ValueError("message box %s: %s with %d loads, other writes %s" % (
                    what, v["mem"], len(loads), [h(a) for a in others]))
            c = struct.unpack("<I", loads[0][1:5])[0] + v["m"]["disp"]
            if c not in fx:
                raise ValueError("message box %s: cell 0x%x holds no address" % (what, c))
            p = struct.unpack("<I", exe.read(c, 4))[0]
            return {"cell": h(c), "address": h(p), "text": exe.cstr(p), "through": v["mem"]}
        if "reg" in v and c0 in MB_SWITCHED:
            start, want, table, n, why = MB_SWITCHED[c0]
            if exe.read(start, len(want) // 2).hex() != want:
                raise ValueError("message box call 0x%x: bytes differ" % c0)
            cases = []
            for i in range(n):
                t = struct.unpack("<I", exe.read(table + 4 * i, 4))[0]
                o = t - start
                if 0 <= o < len(want) // 2 - 5 and exe.read(t, 2) == bytes((0x8B, 0x1D)):
                    c = struct.unpack("<I", exe.read(t + 2, 4))[0]
                    p = struct.unpack("<I", exe.read(c, 4))[0]
                    cases.append({"value": i - 5, "cell": h(c), "address": h(p), "text": exe.cstr(p)})
                else:
                    cases.append({"value": i - 5, "jump": h(t)})
            return {"one_of": cases, "note": why}
        raise ValueError("message box %s: %r" % (what, v))

    calls, used = [], {}
    for c in sorted(calls_of(exe, MB_ROUTINE)):
        c0, R = c, S.routine(c)
        e = {"call": h(c), "routine": h(S.routine(c).start)}
        if c in MB_MANUAL:
            start, want, m = MB_MANUAL[c]
            if exe.read(start, len(want) // 2).hex() != want:
                raise ValueError("message box call 0x%x: bytes differ" % c)
            kind, val = m["title"]
            e["title"] = {"address": h(val), "text": exe.cstr(val)}
            e["text"] = {"note": m["text"][1]}
            b, adv, frame = m["buttons"], m["advice"], m["frame"]
        else:
            a = S.args(c, 5)
            for i in (2, 3, 4):
                if "const" not in a[i]:
                    raise ValueError("message box call 0x%x: argument %d is not a constant" % (c, i + 1))
            e["title"], e["text"] = text_arg(a[0], "title", c0, R), text_arg(a[1], "text", c0, R)
            b, adv, frame = a[2]["const"], a[3]["const"], a[4]["const"]
            if not a[4]["fix"]:
                raise ValueError("message box call 0x%x: frame record 0x%x" % (c, frame))
        e.update({"buttons": b, "advice": adv, "frame": h(frame)})
        calls.append(e)
        used.setdefault(b, []).append(c)
    by = {}
    for b in sorted(used):
        tid = mb_template(b)
        t = data["dialogs"][str(tid)]
        own = {c["id"]: c["text"] for c in t["controls"] if c["id"] in (1, 2, 9)}
        put, gone = mb_labels(b, recs)
        buttons = []
        for cid in (9, 2, 1):
            if cid not in own or cid in gone:
                continue
            r = mb_result(b, cid, recs)
            buttons.append({"control": cid, "label": put.get(cid, own[cid]),
                            "label_from": "0x45a30b" if cid in put else "the template",
                            "result": r,
                            "click": "advice (see notes)" if r == 9 else "EndDialog(%d)" % r})
        by[str(b)] = {"calls": len(used[b]), "template": tid,
                      "flags": [MB_FLAG_NAMES[1 << i] for i in range(5) if b >> i & 1],
                      "destroyed": gone, "buttons": buttons}
    adv = [e["call"] for e in calls if e["advice"]]
    return {
        "notes": [
            "The game's own message box: 0x45a5fc(title, text, buttons, advice, frame), 117 calls. It copies five "
            "dwords from 0x4af15c (all 0) into a local record and fills it: +0 title, +4 text, +8 advice, +0xc "
            "buttons, +0x10 frame; the record's address is the dialog's parameter and the init routine 0x45a40c "
            "keeps it as the window's user data (SetWindowLongA index -21).",
            "Template by buttons value: 4 -> 10402, 6 or 0x18 -> 10401, any other -> 10400 (opening.notes). While a "
            "box is open d[0x4af158] is 1, and a second call returns 1 without showing anything.",
            "Init 0x45a40c: window title = title, control 8 = text, labels by 0x45a30b, control 10 (Shut Down) "
            "destroyed, window centred (0x441339).",
            "Labels 0x45a30b(dialog, buttons): 4, 6 and 7 keep the template's labels; 0x18 sets control 1 to the Yes "
            "label and control 2 to the No label; for any other value the set bits are taken from bit 0 up: the "
            "first one's label goes to control 9, the second's to control 2, the third's to control 1; with one "
            "set bit controls 2 and 1 are destroyed, with two control 1. With no bit set nothing changes.",
            "Commands 0x45a458: control 1 is button index 2, control 2 index 1, control 9 index 0; result = "
            "0x45a298(dialog, index): buttons 4 -> 1; 6 and 0x18 -> 1 for index 2, else 2 (so Yes gives 1 and No "
            "gives 2, not the records' 6 and 7); any other value -> the result of the record of the index-th set "
            "bit, or -1 when there is none. A result of 9 is the Advice button: when the record's advice dword is "
            "not 0 it calls 0x43b9d9(dialog, low word, high word) and the box stays open, when it is 0 nothing "
            "happens; any other result ends the dialog with that value.",
            "button_records: the label field is 0 in the file; the start-up routine 0x45a699 copies the five label "
            "pointers into it. Nothing calls that routine: it is the first entry (priority 32) of the run-time "
            "library's start-up table, whose bounds the cells 0x47002c and 0x470030 hold, so it runs before WinMain. "
            "The flag field (+0) is read by nothing: the code goes by the record's index as the bit number.",
            "buttons_used gives, for each buttons value a call passes, what the box shows and returns, worked out "
            "from the records by the rules above. No call passes a value with the Advice bit, and the one call with "
            "an advice value (0x434048, the building-orders box for a territory not fully seen) has its buttons and "
            "advice arguments the other way round (buttons 0, advice 4): it shows the three template buttons OK, "
            "Cancel and Advice, and each of them ends the dialog with -1.",
            "calls: title and text say where the string comes from (an address in the exe, a cell holding a "
            "pointer, or a local buffer; for a buffer written_by lists every earlier call of the routine that "
            "writes it, in address order: the formats and appended texts, of which a run may use only some); frame is the 16-byte frame record the owner-drawn "
            "control 7 is drawn from (0x45a4c8 -> 0x43acea).",
        ],
        "routine": h(MB_ROUTINE),
        "procedure": "0x45a575",
        "routines": {"init": "0x45a40c", "labels": "0x45a30b", "commands": "0x45a458", "result": "0x45a298",
                     "draw_item": "0x45a4c8", "startup": h(MB_STARTUP)},
        "busy_flag": h(MB_BUSY),
        "button_records": {
            "address": h(a0), "record_bytes": size, "count": count,
            "fields": "+0 flag (dword, the bit of the buttons value), +4 result id (dword), +8 label (text pointer, "
                      "0 in the file, stored at start-up)",
            "startup_table": {"first": h(first), "end": h(end), "record_bytes": 6, "records": len(table),
                              "entry": h(mine[0][0]), "priority": mine[0][1]},
            "references": [[h(a), seen[a]] for a in sorted(seen)],
            "records": recs,
        },
        "buttons_used": by,
        "counts": {"calls": len(calls), "by_buttons": {str(b): len(used[b]) for b in sorted(used)},
                   "calls_with_advice_value": adv},
        "calls": calls,
    }


# ---- the setup state machine: which setup dialogs can be reached (step 5d, session 87) ----------------------
SETUP = 0x43DE1C
SETUP_LOOP = (0x43DEAD, "8bc383f81377f9ff2485bbde4300")   # mov eax,ebx; cmp eax,0x13; ja loop; jmp [eax*4+0x43debb]
SETUP_TABLE, SETUP_STATES = 0x43DEBB, 20
SETUP_QUIT = (0x43DE6F, "33c05b5dc3")                     # xor eax,eax; pop ebx; pop ebp; ret (TEN did not start)
SETUP_FIRST = {0x43DE29: ("MPLAYER", "launched with MPLAYER on the command line (0x4b4cac)"),
               0x43DE7E: ("TEN", "launched with TEN (0x47fabc), the TEN link opened (0x5748e0) and 0x57494c "
                                 "returns nonzero (hosting)"),
               0x43DE85: ("TEN", "launched with TEN (0x47fabc), the TEN link opened and 0x57494c returns 0 "
                                 "(joining)"),
               0x43DEA8: ("none", "any other start")}
# Where a state routine sets the value it returns, and when it gets there (read in the code, session 87). The
# script finds every such place itself and stops on one without a sentence, or a sentence without a place.
SETUP_WHEN = {
    0x43D135: "always",
    0x43D2A9: "launched with PLAYONTEN (0x47fac0): the start menu is not opened",
    0x43D2F0: "start menu result 12 (Load Game)",
    0x43D2FE: "start menu result 15 (Tutorial), after the tutorial setup 0x44d018(1)",
    0x43D30A: "start menu result 14 (Quick Start), after 0x43d13b",
    0x43D311: "start menu result 13 (New Game)",
    0x43D318: "start menu result 11 (the hidden, disabled Multi-Player button)",
    0x43D31F: "any other start menu result (Exit Game)",
    0x43D3E6: "launched with PLAYONTEN (0x47fac0): Game Style is not opened",
    0x43D41C: "Game Style result 10 (Single Player)",
    0x43D423: "Game Style result 11 (Multi-player)",
    0x43D42A: "Game Style result 12 (E-mail)",
    0x43D431: "Game Style result 2 (Cancel)",
    0x43D438: "any other Game Style result",
    0x43D465: "launched with PLAYONTEN (0x47fac0): the dialog is not opened; its procedure 0x45b0fc is called "
              "directly with WM_COMMAND id 15, Play on TEN (0x43d460)",
    0x43D4A4: "Multi-Player Setup result 1 with the connection 0x47fab0 = 0 (network) and Start New Game "
              "(0x47faac = 0)",
    0x43D4B2: "Multi-Player Setup result 1 with the connection 0x47fab0 = 0 (network) and Join Game "
              "(0x47faac not 0): 7 + 4",
    0x43D4B7: "Multi-Player Setup result 1 with the connection 0x47fab0 = 1 (modem or serial link)",
    0x43D4C8: "Multi-Player Setup result 16 (Play on Mplayer), or result 1 with a connection value above 1: "
              "0x47faa4 = 1, then quit",
    0x43D4CC: "Multi-Player Setup result 2 (Cancel) or any other result",
    0x43D4E0: "always, after writing 'Not Implemented.' to DEBUG.TXT (0x430287 with the text 0x47f443, "
              "through 0x430140); no box is shown",
    0x43D50C: "Modem/Serial Link Configuration result 2 (Cancel)",
    0x43D513: "any other Modem/Serial Link Configuration result, Start New Game (0x47faac = 0)",
    0x43D521: "any other Modem/Serial Link Configuration result, Join Game (0x47faac not 0): 7 + 4",
    0x43D66A: "Enter Name result 1 (OK)",
    0x43D671: "any other Enter Name result",
    0x43D54E: "Game Options result 1 (OK)",
    0x43D55E: "any other Game Options result, launched with TEN (0x47fabc)",
    0x43D562: "any other Game Options result, not TEN",
    0x43D8BC: "Planet Type result 1 with a preset (selection 0x47f3c4 below 4): the memory check 0x43c89c "
              "returned 0 (go back for a smaller world)",
    0x43D8C3: "Planet Type result 1 with the selection 4 (Custom)",
    0x43D8CA: "Planet Type result 1, the memory check passed (or the selection is above 4, which skips it), "
              "no connection (0x47fab0 = -1)",
    0x43D8D8: "Planet Type result 1, the memory check passed, with a connection (0x47fab0 not -1): 15 - 3",
    0x43D8DD: "any other Planet Type result (Cancel)",
    0x43D915: "World Creation result 1: the memory check 0x43c89c returned 0 (go back)",
    0x43D91C: "World Creation result 1, the memory check passed, no connection (0x47fab0 = -1)",
    0x43D92A: "World Creation result 1, the memory check passed, with a connection (0x47fab0 not -1): 15 - 3",
    0x43D92F: "World Creation result 2 (Cancel)",
    0x43D936: "any other World Creation result",
    0x43D99A: "Join a Network Game result 2 (Cancel)",
    0x43D9A2: "Join a Network Game result 1 (OK)",
    0x43D9AA: "any other Join a Network Game result",
    0x43DC3F: "never: NetInitialize (0x5748e0) failed and 0x47fabc (TEN) is set, but this path is entered only "
              "when 0x47fabc is 0 (0x43dbd3)",
    0x43DC46: "NetInitialize (0x5748e0) failed, after its message box",
    0x43DC7F: "NetTest (0x5748dc) does not report the link (1 network, 2 modem or serial), after its message "
              "box",
    0x43DD1D: "waiting box result 2 (Cancel), launched with MPLAYER (0x4b4cac)",
    0x43DD2A: "waiting box result 2 (Cancel), launched with TEN (0x47fabc)",
    0x43DD2E: "waiting box result 2 (Cancel) otherwise",
    0x43DD3A: "waiting box result 1 after sending the setup to the joined computers (0x4466d8), or any other "
              "result, without sending it",
    0x43DDBB: "after Waiting for Game (0x43cc73) with 0x4dd91c set",
    0x43DDBF: "after Waiting for Game (0x43cc73) with 0x4dd91c = 0",
    0x43DDC6: "no session was chosen (0x47f3c8 = -1)",
    0x43DDF7: "the load command 0x4387fc loaded a game (0x47fa7c = 1)",
    0x43DE03: "no game was loaded, after reading DEADLOCK.PRF again (0x43cfc9)",
    0x43DE0A: "always", 0x43DE10: "always", 0x43DE16: "always",
    0x410B9C: "game master (0x574920 returns 1): reading the options from the registry failed (0x410aa8 "
              "nonzero), after its message box",
    0x410C2E: "game master (0x574920 returns 1): the options were read",
    0x410C4D: "not the game master: after Waiting for Game (0x43cc73) with 0x4dd928 = 0",
    0x410C51: "not the game master: after Waiting for Game (0x43cc73) with 0x4dd928 not 0",
    0x410C58: "NetInitialize (0x5748e0) failed",
}
SETUP_FLAGS = {"MPLAYER": 0x4B4CAC, "TEN": 0x47FABC, "PLAYONTEN": 0x47FAC0}   # launch words: at most one is set
SETUP_CONNECTION, SETUP_SESSION = 0x47FAB0, 0x47F3C8
SETUP_RESETS = (2, 3)                    # these states store -1 in the connection cell before anything else
SETUP_JOIN_STATE = 11                    # Join a Network Game: its procedure writes the session cell
SETUP_PLAYONTEN = {2: 0x43D2A9, 3: 0x43D3E6, 4: 0x43D465}   # state: its return when PLAYONTEN is set
SETUP_HIDDEN = (0x43D318, 8900, 11)      # the return that needs control 11 of the start menu
# What each return's condition tests besides the dialog's result (read in the code, session 87).
SETUP_COND = {
    0x43D2A9: {"only_with": ("PLAYONTEN",)}, 0x43D3E6: {"only_with": ("PLAYONTEN",)},
    0x43D465: {"only_with": ("PLAYONTEN",)},
    0x43D4A4: {"sets_connection": True}, 0x43D4B2: {"sets_connection": True}, 0x43D4B7: {"sets_connection": True},
    0x43D55E: {"only_with": ("TEN",)}, 0x43D562: {"not_with": ("TEN",)},
    0x43D8CA: {"connection": False}, 0x43D8D8: {"connection": True},
    0x43D91C: {"connection": False}, 0x43D92A: {"connection": True},
    0x43DC46: {"not_with": ("MPLAYER", "TEN")}, 0x43DC7F: {"not_with": ("MPLAYER", "TEN")},
    0x43DD1D: {"only_with": ("MPLAYER",)}, 0x43DD2A: {"only_with": ("TEN",)},
    0x43DD2E: {"not_with": ("MPLAYER", "TEN")},
    0x43DDC6: {"session": True},
}
# Every instruction that writes one of the five cells (the script finds them from the relocation table and
# stops on one not listed). A writer of the connection cell outside setup must store -1.
SETUP_WRITERS = {
    0x47FAB0: {0x410B3B: "state 19 (MPLAYER)", 0x43D267: "state 2", 0x43D3C5: "state 3",
               0x43DE3B: "setup's TEN start", 0x441975: None, 0x446D7C: None, 0x4470B0: None, 0x4470E8: None,
               0x45328D: None, 0x45B19B: "Multi-Player Setup procedure 0x45b0fc, WM_INITDIALOG",
               0x45B2BE: "Multi-Player Setup procedure 0x45b0fc, commands 13 and 14 (the id - 13)"},
    0x47F3C8: {0x43DE42: "setup's TEN start", 0x459EF8: "Join a Network Game procedure 0x459d68",
               0x45A185: "Join a Network Game procedure 0x459d68",
               0x45A1A7: "Join a Network Game procedure 0x459d68"},
    0x4B4CAC: {0x442E35: "command line 0x442e1d", 0x442E43: "command line 0x442e1d"},
    0x47FABC: {0x442E64: "command line 0x442e1d"},
    0x47FAC0: {0x442E85: "command line 0x442e1d"},
}
_CELL_READ = ("833d", "a1", "ff35", "6b05")      # cmp d[cell],imm8; mov eax,[cell]; push d[cell]; imul eax,[cell],imm8


def cell_writers(S, cell):
    """[(address, value stored or 'eax', routine)] for every instruction that writes the cell; the instructions
    that hold the cell's address come from the relocation table, and an unknown instruction form stops it."""
    out, lo = [], S.exe.secs[0][0]
    for f in sorted(S.fx):
        if not (lo <= f < S.end) or struct.unpack("<I", S.exe.read(f, 4))[0] != cell:
            continue
        s = S.st[S.bisect.bisect_right(S.st, f) - 1]
        ins = [(x, b) for x, b in S.routine(s).ins if x <= f < x + len(b)]
        if len(ins) != 1:
            raise ValueError("no instruction holds the relocation at 0x%x" % f)
        x, b = ins[0]
        hx = b.hex()
        if hx.startswith("c705") and len(b) == 10:
            out.append((x, _s32(b, 6), s))
        elif hx.startswith("a3") and len(b) == 5:
            out.append((x, "eax", s))
        elif not any(hx.startswith(p) for p in _CELL_READ):
            raise ValueError("0x%x: unknown instruction form %s on cell 0x%x" % (x, hx, cell))
    return out


_KEEP_EAX = ("5b", "5d", "5e", "5f", "8be5", "833d")     # pop ebx/ebp/esi/edi; mov esp,ebp; cmp d[cell],imm8


def returns_of(exe, fx, start):
    """Every constant a routine can return in eax: {(value, address where it was set)}. It follows both sides of
    each conditional jump and every entry of a jump table, and stops on a return whose eax is not a constant."""
    d, out, seen, todo = exe.data, set(), set(), [(start, None)]
    while todo:
        a, v = todo.pop()
        while (a, v) not in seen:
            seen.add((a, v))
            o = exe.off(a)
            n = ilen(d, o)
            b = bytes(d[o:o + n])
            hx = b.hex()
            if b[0] in (0xC3, 0xC2):
                if v is None:
                    raise ValueError("the return at 0x%x of routine 0x%x has no constant in eax" % (a, start))
                out.add(v)
                break
            if b[0] == 0xB8:
                v = (struct.unpack_from("<I", b, 1)[0], a)
            elif hx == "33c0":
                v = (0, a)
            elif hx.startswith("83c0") and v is not None:
                v = ((v[0] + _s8(b[2])) & 0xFFFFFFFF, a)
            elif not (is_jump(b) or hx in _KEEP_EAX or hx[:4] in _KEEP_EAX):
                v = None
            if hx.startswith("ff2485") or hx.startswith("ff248d") or hx.startswith("ff2495"):
                e = struct.unpack_from("<I", b, 3)[0]
                while e in fx:
                    todo.append((struct.unpack("<I", exe.read(e, 4))[0], None))
                    e += 4
                break
            t = jump_target(a, b)
            if t is not None:
                if b[0] in (0xEB, 0xE9):
                    a = t
                    continue
                todo.append((t, v))
            a += n
    return out


def setup_flow(exe, S, data):
    """The setup state machine 0x43de1c: each state's routine, the states it can return and the dialogs it opens,
    and from that the states and templates no path reaches."""
    for a, hx in (SETUP_LOOP, SETUP_QUIT):
        if exe.read(a, len(hx) // 2).hex() != hx:
            raise ValueError("the setup state machine's bytes at 0x%x are not as expected" % a)
    if any((SETUP_TABLE + 4 * i) not in S.fx for i in range(SETUP_STATES)) or (SETUP_TABLE + 4 * SETUP_STATES) in S.fx:
        raise ValueError("the setup state table at 0x%x does not have %d entries" % (SETUP_TABLE, SETUP_STATES))
    first, a = [], SETUP
    while a < SETUP_LOOP[0]:                     # the code before the loop: every mov ebx,imm32 is a first state
        o = exe.off(a)
        n = ilen(exe.data, o)
        b = bytes(exe.data[o:o + n])
        if b[0] == 0xBB:
            if a not in SETUP_FIRST:
                raise ValueError("first setup state set at 0x%x has no sentence" % a)
            first.append({"state": struct.unpack_from("<I", b, 1)[0], "set_at": h(a), "launch": SETUP_FIRST[a][0],
                          "when": SETUP_FIRST[a][1]})
        elif b.hex() in ("8bd8", "33db") or (b[0] == 0x8B and (b[1] >> 3) & 7 == 3 and b.hex() != "8bd8"):
            raise ValueError("ebx is written another way at 0x%x" % a)
        a += n
    if len(first) != len(SETUP_FIRST):
        raise ValueError("a first-state sentence has no instruction")
    openers = {}
    for tid, t in data["dialogs"].items():
        for op in t["openers"]:
            openers.setdefault(op["routine"], []).append(int(tid))
    states, used, nexts = [], set(), {}
    for st in range(SETUP_STATES):
        case = struct.unpack("<I", exe.read(SETUP_TABLE + 4 * st, 4))[0]
        b = exe.read(case, 12)
        rec = {"state": st, "case": h(case)}
        if b[0] == 0xE8 and b[5:7].hex() == "8bd8" and jump_target(case + 7, b[7:12]) == SETUP_LOOP[0]:
            r = case + 5 + _s32(b, 1)            # call routine; mov ebx,eax; jmp loop
            rec["routine"] = h(r)
            rets = []
            for v, at in sorted(returns_of(exe, S.fx, r), key=lambda x: x[1]):
                if at not in SETUP_WHEN:
                    raise ValueError("state %d returns %d, set at 0x%x, without a sentence" % (st, v, at))
                if v >= SETUP_STATES:
                    raise ValueError("state %d returns %d" % (st, v))
                used.add(at)
                rets.append({"next": v, "set_at": h(at), "when": SETUP_WHEN[at]})
            rec["dialogs"] = sorted(set(openers.get(h(r), [])))
            rec["returns"] = rets
            nexts[st] = set(x["next"] for x in rets if not x["when"].startswith("never"))
        elif b[:8].hex() == "b8010000005b5dc3":
            rec["ends_setup"] = "returns 1: the game starts"
            nexts[st] = set()
        elif b[:5].hex() == "33c05b5dc3":
            rec["ends_setup"] = "returns 0: the program quits"
            nexts[st] = set()
        else:
            raise ValueError("setup state %d's case at 0x%x has an unknown form" % (st, case))
        states.append(rec)
    if used != set(SETUP_WHEN):
        raise ValueError("sentences without a return: %s" % ", ".join(h(x) for x in sorted(set(SETUP_WHEN) - used)))
    by_state = {rec["state"]: rec for rec in states}
    at_rec = {int(x["set_at"], 16): (rec, x) for rec in states for x in rec.get("returns", [])}
    for at, cond in SETUP_COND.items():          # each condition's cell must be tested in the routine before it
        rec, x = at_rec[at]                      # (or right after it: mov eax,15; cmp d[cell],-1; je; add eax,-3)
        r = int(rec["routine"], 16)
        code = exe.read(r, at - r + 14).hex()
        for key in ("only_with", "not_with"):
            for name in cond.get(key, ()):
                if struct.pack("<I", SETUP_FLAGS[name]).hex() not in code:
                    raise ValueError("0x%x: no test of %s before it in routine 0x%x" % (at, name, r))
        if "connection" in cond and struct.pack("<I", SETUP_CONNECTION).hex() not in code:
            raise ValueError("0x%x: no test of the connection cell before it" % at)
        if "session" in cond and struct.pack("<I", SETUP_SESSION).hex() not in code:
            raise ValueError("0x%x: no test of the session cell before it" % at)
        x.update({k: (list(v) if isinstance(v, tuple) else v) for k, v in cond.items()})
    for st in SETUP_RESETS:                      # mov d[0x47fab0],0xffffffff is the routine's first instruction
        r = int(by_state[st]["routine"], 16)
        if exe.read(r + 3, 10).hex() != "c705" + struct.pack("<I", SETUP_CONNECTION).hex() + "ffffffff":
            raise ValueError("state %d does not reset the connection cell first" % st)
    for st, at in SETUP_PLAYONTEN.items():       # the PLAYONTEN return comes before the state's dialog call
        r = by_state[st]["routine"]
        calls = [int(op["call"], 16) for t in data["dialogs"].values() for op in t["openers"] if op["routine"] == r]
        if not calls or min(calls) < at or "PLAYONTEN" not in SETUP_COND[at].get("only_with", ()):
            raise ValueError("state %d does not return for PLAYONTEN before its dialog" % st)
        for x in by_state[st]["returns"]:
            if int(x["set_at"], 16) != at:
                x["not_with"] = sorted(set(x.get("not_with", [])) | set(["PLAYONTEN"]))
    at, tid, cid = SETUP_HIDDEN
    c = [x for x in data["dialogs"][str(tid)]["controls"] if x["id"] == cid]
    if len(c) != 1 or c[0]["visible"] or not c[0]["disabled"] or str(cid) in data["dialogs"][str(tid)]["control_use"]:
        raise ValueError("control %d of %d is not a hidden, disabled control no call names" % (cid, tid))
    at_rec[at][1]["needs"] = "control %d of %d, which is hidden and disabled in the template and named by no " \
                             "call" % (cid, tid)
    writers = {}
    for cell, known in SETUP_WRITERS.items():
        got = cell_writers(S, cell)
        if sorted(a for a, _, _ in got) != sorted(known):
            raise ValueError("cell 0x%x is written at %s" % (cell, ", ".join(h(a) for a, _, _ in got)))
        if any(known[a] is None and v != -1 for a, v, _ in got):
            raise ValueError("cell 0x%x gets a value other than -1 outside setup" % cell)
        writers[h(cell)] = [{"at": h(a), "routine": h(r), "stores": v, "where": known[a] or "outside setup"}
                            for a, v, r in got]

    def run(launch, button):
        """States reached for one launch; the search also carries whether the connection cell 0x47fab0 holds a
        connection (not -1) and whether the Join dialog's procedure has written the session cell 0x47f3c8."""
        start = [f["state"] for f in first if f["launch"] == (launch if launch in ("MPLAYER", "TEN") else "none")]
        seen, todo = set(), [(s, launch in ("MPLAYER", "TEN"), False) for s in start]
        while todo:
            s, conn, sess = todo.pop()
            if (s, conn, sess) in seen:
                continue
            seen.add((s, conn, sess))
            if s in SETUP_RESETS:
                conn = False
            if s == SETUP_JOIN_STATE:
                sess = True
            for x in by_state[s].get("returns", []):
                if x["when"].startswith("never") or ("needs" in x and not button):
                    continue
                if "only_with" in x and launch not in x["only_with"]:
                    continue
                if launch in x.get("not_with", ()):
                    continue
                if "connection" in x and x["connection"] != conn:
                    continue
                if "session" in x and not sess:
                    continue
                todo.append((x["next"], True if x.get("sets_connection") else conn, sess))
        return set(s for s, _, _ in seen)

    def opened(seen, launch):
        return sorted(set(t for s in seen for t in by_state[s].get("dialogs", [])
                          if not (launch == "PLAYONTEN" and s in SETUP_PLAYONTEN)))

    cases = []
    for launch, button, text in (
            ("none", False, "no launch word on the command line; the return that needs the hidden button left out"),
            ("none", True, "no launch word on the command line, with the return that needs the hidden button"),
            ("MPLAYER", True, "launched with MPLAYER (0x4b4cac)"),
            ("TEN", True, "launched with TEN (0x47fabc)"),
            ("PLAYONTEN", True, "launched with PLAYONTEN (0x47fac0)")):
        seen = run(launch, button)
        cases.append({"case": text, "states": sorted(seen), "dialogs": opened(seen, launch)})
    reach = set(s for c in cases for s in c["states"])
    routines = set(rec["routine"] for rec in states if "routine" in rec)
    lost, lost_t, button_t = [], {}, {}
    for rec in states:
        st = rec["state"]
        frm = sorted(s for s in by_state if any(x["next"] == st for x in by_state[s].get("returns", [])))
        if st not in reach:
            lost.append({"state": st, "routine": rec.get("routine"), "returned_only_by_states": frm})
        for tid in rec.get("dialogs", []):
            t = data["dialogs"][str(tid)]
            if any(op["routine"] not in routines for op in t["openers"]):
                continue                         # also opened outside setup (10400)
            if all(tid not in c["dialogs"] for c in cases):
                lost_t[str(tid)] = {"title": t["title"], "state": st,
                                    "why": "its only opener is in the routine of setup state %d, which is "
                                           "returned only by state %s, and that state is reached in no launch "
                                           "case" % (st, " and ".join(str(x) for x in frm) or "none")}
            elif all(tid not in c["dialogs"] for i, c in enumerate(cases) if i != 1):
                button_t[str(tid)] = {"title": t["title"], "state": st}
    return {
        "notes": ["Setup (0x%x, called at %s) is a loop over a state number kept in ebx: the table at 0x%x has one "
                  "case per state (0 to %d); a case calls the state's routine and takes its return value as the "
                  "next state. State 0 ends setup with 0 (quit) and state 18 with 1 (start the game)."
                  % (SETUP, ", ".join(h(c) for c in calls_of(exe, SETUP)), SETUP_TABLE, SETUP_STATES - 1),
                  "returns: every value the state's routine can return, found by following its code from the "
                  "start through both sides of every conditional jump to each ret; set_at is where eax gets "
                  "the value and when is the condition, read in the code. dialogs: the templates the routine "
                  "itself opens (routines it calls can open more: see each template's openers).",
                  "With TEN on the command line and the TEN link not opening (0x5748e0(0, 0x10) returns 0), "
                  "setup shows a message box and returns 0 at 0x%x before any state runs." % SETUP_QUIT[0],
                  "The launch words: the command line's start is compared with MPLAYER (7 characters), TEN (3) "
                  "and PLAYONTEN (9) at 0x442e1d, so at most one of the cells 0x4b4cac, 0x47fabc and 0x47fac0 "
                  "is set, and nothing else writes them. A return's only_with and not_with name the launch "
                  "words its condition tests. connection: the return needs the connection cell 0x47fab0 to "
                  "hold a connection (true) or -1 (false); sets_connection: the path to the return writes a "
                  "connection there. session: the return needs the session cell 0x47f3c8 to be -1, which "
                  "only the Join a Network Game procedure writes. cell_writers lists every instruction that "
                  "writes the two cells.",
                  "PLAYONTEN is tested by states 2, 3 and 4 before their dialogs. With it setup alternates "
                  "between states 2 and 4 and opens neither the start menu nor Multi-Player Setup: each round "
                  "of state 4 calls NetShutdown (0x5748e4) and then the Multi-Player Setup procedure 0x45b0fc "
                  "with the Play on TEN command, which calls DLNET's TenButton with the path of TEN's "
                  "setup.exe (0x4af190) and shows a message box for its error codes; nothing in the exe ends "
                  "that loop.",
                  "launch_cases: the states reached from the launch's first state and the templates the "
                  "reached states' routines open. needs marks the one return that takes a press of a hidden, "
                  "disabled button; the first case leaves it out, the second counts it. A return whose "
                  "condition can never hold is left out everywhere.",
                  "states_not_reached and templates_not_reached: reached in no launch case; the opening code "
                  "is in the exe and the state's case is in the table. templates_reached_only_by_hidden_button: "
                  "opened only in the second launch case; a player has no way to press that button, so these "
                  "dialogs do not appear in play either."],
        "routine": h(SETUP), "table": h(SETUP_TABLE),
        "launch_flags": {k: h(v) for k, v in SETUP_FLAGS.items()},
        "connection_cell": h(SETUP_CONNECTION), "session_cell": h(SETUP_SESSION),
        "cell_writers": writers,
        "first_states": first,
        "states": states,
        "launch_cases": cases,
        "states_not_reached": lost,
        "templates_not_reached": lost_t,
        "hidden_button": {"dialog": SETUP_HIDDEN[1], "control": SETUP_HIDDEN[2], "return_set_at": h(SETUP_HIDDEN[0])},
        "templates_reached_only_by_hidden_button": button_t,
    }


def check_setup(data, ui_path):
    """The UI doc's 'setup state N, 0x...' statements and its 'Unreachable' headings against opening.setup_flow."""
    flow = data["opening"]["setup_flow"]
    starts = sorted(int(s["routine"], 16) for s in flow["states"] if "routine" in s)
    by = {s["state"]: int(s["routine"], 16) for s in flow["states"] if "routine" in s}
    text = open(ui_path, encoding="utf-8").read()
    diffs, n = [], 0
    for m in re.finditer(r"setup state (\d+), (0x[0-9a-f]+)", text):
        n += 1
        st, a = int(m.group(1)), int(m.group(2), 16)
        r = by.get(st)
        nxt = min([x for x in starts if r is not None and x > r] or [SETUP])
        if r is None or not (r <= a < nxt):
            diffs.append("'%s': state %d's routine is %s" % (m.group(0), st, h(r) if r else "none"))
    lost = set(flow["templates_not_reached"])
    for m in re.finditer(r"(?m)^\[[^\]]+\] (\d{4,5}) [^\n]*", text):
        n += 1
        says = "Unreachable" in m.group(0)
        if says != (m.group(1) in lost):
            diffs.append("heading of %s %s 'Unreachable', setup_flow says it is %sreached"
                         % (m.group(1), "says" if says else "does not say", "not " if m.group(1) in lost else ""))
    for tid in lost:
        if not re.search(r"(?m)^\[[^\]]+\] %s " % tid, text):
            diffs.append("no heading for the unreached template %s" % tid)

    def nums(s):                                 # '8, 9, 10, 12, 13 and 15 to 18' -> the set of numbers
        out = set()
        for a, b in re.findall(r"(\d+)(?: to (\d+))?", s):
            out |= set(range(int(a), int(b or a) + 1))
        return out

    # The 'Reached states by launch' sentence: each list is the launch case's states without state 0 (quit).
    m = re.search(r"Reached states by launch: with no launch word ([^;]*?), opening ([^;]*); with MPLAYER ([^;]*); "
                  r"with TEN ([^;]*); with PLAYONTEN only ([^,]*, [^,]*?), and no dialog", text)
    if not m:
        diffs.append("no 'Reached states by launch' sentence")
    else:
        cases = flow["launch_cases"]
        for name, said, case in (("no launch word", m.group(1), cases[0]), ("MPLAYER", m.group(3), cases[2]),
                                 ("TEN", m.group(4), cases[3]), ("PLAYONTEN", m.group(5), cases[4])):
            n += 1
            if nums(said) != set(case["states"]) - {0}:
                diffs.append("states with %s: the doc says %s, setup_flow %s" % (name, said, case["states"]))
        n += 1
        if nums(m.group(2)) != set(cases[0]["dialogs"]) or cases[4]["dialogs"]:
            diffs.append("dialogs with no launch word: the doc says %s, setup_flow %s" % (m.group(2), cases[0]["dialogs"]))
        m2 = re.search(r"States ([\d, and]+) \(and ([\d and]+) without a launch word\) are reached only when", text)
        n += 1
        if not m2 or nums(m2.group(1)) | nums(m2.group(2)) != set(cases[1]["states"]) - set(cases[0]["states"]):
            diffs.append("the states reached only by the hidden button differ from setup_flow")
        m3 = re.search(r"States ([\d and]+) are reached in no case", text)
        n += 1
        if not m3 or nums(m3.group(1)) != set(x["state"] for x in flow["states_not_reached"]):
            diffs.append("the states reached in no case differ from setup_flow")
    return {"statements": n, "differences": diffs}


def check_system(data, ui_path):
    """The UI doc's two paragraphs on how dialogs are made and on the dialogs Windows draws, against opening.api
    and opening.system_dialogs."""
    text = open(ui_path, encoding="utf-8").read()
    diffs, n = [], 0
    m = re.search(r"(?m)^\[[^\]]+\] How the dialogs are made [^\n]*", text)
    if not m:
        diffs.append("no paragraph 'How the dialogs are made'")
    else:
        for api in data["opening"]["api"]:
            n += 1
            name = api["import"].split("!")[1]
            want = "%s (%sslot %s, stub %s; %s, %d calls" % (name, "import " if api["modal"] else "", api["slot"],
                                                             api["stub"], "modal" if api["modal"] else "modeless",
                                                             api["calls"])
            if want not in m.group(0) or api["import"].split("!")[0] not in m.group(0):
                diffs.append("the paragraph lacks '%s'" % want)
    m = re.search(r"(?m)^\[[^\]]+\] Dialogs that Windows draws [^\n]*", text)
    if not m:
        diffs.append("no paragraph 'Dialogs that Windows draws'")
        return {"statements": n, "differences": diffs}
    p, sd = m.group(0), data["opening"]["system_dialogs"]
    fd = sd["file_dialog"]
    n += 1
    if "routine %s(save)" % fd["routine"] not in p or "flags are %s " % fd["record"]["Flags"] not in p \
            or "default extension is %s," % fd["record"]["lpstrDefExt"]["text"] not in p:
        diffs.append("the file dialog's routine, flags or default extension differ")
    for a, b in fd["record"]["lpstrFilter"]["pairs"]:
        n += 1
        if '"%s" (%s)' % (a, b) not in p:
            diffs.append("the file type '%s' is not given" % a)
    saves = ["%s (routine %s)" % (c["call"], c["routine"]) for c in fd["callers"] if c["save"]]
    loads = ["%s (%s)" % (c["call"], c["routine"]) for c in fd["callers"] if not c["save"]]
    n += 1
    if "to save at %s and to load at %s;" % (" and ".join(saves), " and ".join(loads)) not in p:
        diffs.append("the file dialog's callers differ: save %s, load %s" % (saves, loads))
    boxes = re.findall(r"\((\d)\) (0x[0-9a-f]+), (no owner|main window|owned by the main window)(.*?)(?= \(\d\) 0x|$)", p)
    if len(boxes) != len(sd["message_boxes"]) or "called in eight places" not in p:
        diffs.append("%d Windows message boxes in the paragraph, %d in system_dialogs" % (len(boxes), len(sd["message_boxes"])))
    for (num, call, owner, rest), box in zip(boxes, sd["message_boxes"]):
        n += 1
        bad = []
        if call != box["call"]:
            bad.append("call %s" % box["call"])
        if ("no owner" in owner) != box["owner"].startswith("0 "):
            bad.append("owner")
        if box["routine"] not in p and box["routine"] != "0x41122c":
            bad.append("routine %s" % box["routine"])
        for key in ("caption", "text"):
            if isinstance(box[key], dict):
                for part in box[key]["text"].split("\n"):
                    if part and '"%s"' % part not in rest:
                        bad.append("%s '%s'" % (key, part))
        yes_no = "MB_YESNO" in box["type"]
        if yes_no != ("Yes and No" in rest) or (box["type"].startswith("0 ") and ", OK" not in rest):
            bad.append("buttons")
        if bad:
            diffs.append("Windows message box (%s) %s: %s" % (num, call, ", ".join(bad)))
    return {"statements": n, "differences": diffs}


def build(exe):
    res = Res(exe)
    found = res.of_type(RT_DIALOG)
    ids = [f[0] for f in found]
    if len(set(ids)) != len(ids):
        raise ValueError("a dialog id has more than one language")
    dialogs = {}
    for rid, lang, addr, size, cp in found:
        dialogs[str(rid)] = template(exe, rid, lang, addr, size)
    classes, kinds, fonts = {}, {}, {}
    for t in dialogs.values():
        f = t["font"]
        f = "%s %d pt" % (f["face"], f["point_size"]) if f else "none"
        fonts[f] = fonts.get(f, 0) + 1
        for c in t["controls"]:
            classes[c["class"]] = classes.get(c["class"], 0) + 1
            kinds[c["kind"]] = kinds.get(c["kind"], 0) + 1
    data = {
        "file": "dialogs.json",
        "source": "DEADLOCK.exe v1.31 (GOG), SHA-256 %s..." % EXE_SHA,
        "made_by": "rewrite/tools/dialogs.py",
        "notes": ["One object per dialog template (resource type 5, RT_DIALOG) of the exe's resource section "
                  "0x%x, in resource-directory order (ascending id). All are plain DLGTEMPLATE records; "
                  "address is the template's virtual address (image base 0x400000)." % res.va,
                  "x, y, w, h are dialog units of the dialog's font: a horizontal unit is a quarter of the "
                  "font's average character width, a vertical unit an eighth of its height. Control positions "
                  "are relative to the dialog's client area.",
                  "controls are in template order, which is the tab order and the drawing order. id 65535 "
                  "(0xffff, -1) is the usual id of a control the code never addresses.",
                  "class: button, edit, static, listbox, scrollbar and combobox are the standard classes "
                  "(0x80-0x85 in the template); any other value is a class name stored in the template "
                  "(custom_classes says where each comes from and which controls have it; the script stops on "
                  "a name it does not know).",
                  "kind is the word the Original UI Spec's dialog tables use (dlgmd.py): for a button its "
                  "type (button, default button, check box, radio, group box, owner-drawn), for a static "
                  "text, picture (SS_BITMAP) or frame (rectangle and frame types).",
                  "text is the control's title as stored, with its & accelerator marks and line feeds; when "
                  "the title is a resource number instead (a picture), text is null and image holds the "
                  "number.",
                  "style and ex_style are the template's values; style_names names every bit of them (the "
                  "script stops on a bit it has no name for). visible = WS_VISIBLE, disabled = WS_DISABLED.",
                  "creation_data: the bytes after a control's title (hex), given only when there are any.",
                  "openers: every call that makes a dialog from the template (see opening); procedures: the "
                  "dialog procedures those calls give it. A template with no opener is in "
                  "opening.templates_not_opened."],
        "counts": {"dialogs": len(dialogs), "controls": sum(len(t["controls"]) for t in dialogs.values()),
                   "classes": dict(sorted(classes.items())), "kinds": dict(sorted(kinds.items())),
                   "fonts": dict(sorted(fonts.items())),
                   "languages": sorted(set(t["language"] for t in dialogs.values()))},
        "custom_classes": custom_classes(exe, dialogs),
        "dialogs": dialogs,
    }
    attach(exe, data)
    S = control_calls(exe, data)
    data["message_box"] = message_box(exe, S, data)
    data["opening"]["commands_against_templates"] = commands_against_templates(exe, data)
    data["opening"]["setup_flow"] = setup_flow(exe, S, data)
    data["dialogs"] = data.pop("dialogs")        # dialogs stay the last key
    return data


def dumps(data):
    """JSON with one control per line."""
    out = ["{"]
    keys = [k for k in data if k != "dialogs"]
    for k in keys:
        v = data[k]
        if isinstance(v, list):
            out.append("  %s: [" % json.dumps(k))
            out += ["    %s%s" % (json.dumps(x, ensure_ascii=False), "," if i < len(v) - 1 else "") for i, x in enumerate(v)]
            out.append("  ],")
        elif k == "opening":
            out.append('  "opening": {')
            for a, b in v.items():
                if a in ("notes", "api", "procedures"):
                    out.append("    %s: [" % json.dumps(a))
                    out += ["      %s%s" % (json.dumps(x, ensure_ascii=False), "," if i < len(b) - 1 else "")
                            for i, x in enumerate(b)]
                    out.append("    ],")
                elif a == "system_dialogs":
                    out.append('    "system_dialogs": {')
                    out.append("      \"notes\": %s," % json.dumps(b["notes"], ensure_ascii=False))
                    out.append("      \"file_dialog\": %s," % json.dumps(b["file_dialog"], ensure_ascii=False, indent=2)
                               .replace("\n", "\n      "))
                    out.append('      "message_boxes": [')
                    mb = b["message_boxes"]
                    out += ["        %s%s" % (json.dumps(x, ensure_ascii=False), "," if i < len(mb) - 1 else "")
                            for i, x in enumerate(mb)]
                    out.append("      ]")
                    out.append("    },")
                else:
                    out.append("    %s: %s," % (json.dumps(a), json.dumps(b, ensure_ascii=False)))
            out[-1] = out[-1].rstrip(",")
            out.append("  },")
        elif k == "control_calls":
            out.append('  "control_calls": {')
            for a, b in v.items():
                if a in ("notes", "calls"):
                    out.append("    %s: [" % json.dumps(a))
                    out += ["      %s%s" % (json.dumps(x, ensure_ascii=False), "," if i < len(b) - 1 else "")
                            for i, x in enumerate(b)]
                    out.append("    ],")
                elif a == "counts":
                    out.append("    \"counts\": %s," % json.dumps(b, ensure_ascii=False, indent=2).replace("\n", "\n    "))
                else:
                    out.append("    %s: %s," % (json.dumps(a), json.dumps(b, ensure_ascii=False)))
            out[-1] = out[-1].rstrip(",")
            out.append("  },")
        elif k == "message_box":
            out.append('  "message_box": {')
            for a, b in v.items():
                if a in ("notes", "calls"):
                    out.append("    %s: [" % json.dumps(a))
                    out += ["      %s%s" % (json.dumps(x, ensure_ascii=False), "," if i < len(b) - 1 else "")
                            for i, x in enumerate(b)]
                    out.append("    ],")
                elif a == "button_records":
                    out.append('    "button_records": {')
                    for c, d in b.items():
                        if c in ("references", "records"):
                            out.append("      %s: [" % json.dumps(c))
                            out += ["        %s%s" % (json.dumps(x, ensure_ascii=False),
                                                    "," if i < len(d) - 1 else "") for i, x in enumerate(d)]
                            out.append("      ],")
                        else:
                            out.append("      %s: %s," % (json.dumps(c), json.dumps(d, ensure_ascii=False)))
                    out[-1] = out[-1].rstrip(",")
                    out.append("    },")
                elif a == "buttons_used":
                    out.append('    "buttons_used": {')
                    out += ["      %s: %s%s" % (json.dumps(c), json.dumps(d, ensure_ascii=False),
                                              "," if i < len(b) - 1 else "") for i, (c, d) in enumerate(b.items())]
                    out.append("    },")
                else:
                    out.append("    %s: %s," % (json.dumps(a), json.dumps(b, ensure_ascii=False)))
            out[-1] = out[-1].rstrip(",")
            out.append("  },")
        elif k == "custom_classes":
            out.append("  %s: %s," % (json.dumps(k), json.dumps(v, ensure_ascii=False, indent=2).replace("\n", "\n  ")))
        elif isinstance(v, dict):
            out.append("  %s: {" % json.dumps(k))
            out += ["    %s: %s%s" % (json.dumps(a), json.dumps(b, ensure_ascii=False), "," if i < len(v) - 1 else "")
                    for i, (a, b) in enumerate(v.items())]
            out.append("  },")
        else:
            out.append("  %s: %s," % (json.dumps(k), json.dumps(v, ensure_ascii=False)))
    out.append('  "dialogs": {')
    ds = list(data["dialogs"].items())
    for i, (rid, t) in enumerate(ds):
        out.append("    %s: {" % json.dumps(rid))
        for k, v in t.items():
            if k == "openers" and v:
                out.append('      "openers": [')
                out += ["        %s%s" % (json.dumps(x, ensure_ascii=False), "," if j < len(v) - 1 else "")
                        for j, x in enumerate(v)]
                out.append("      ],")
            elif k != "controls":
                out.append("      %s: %s," % (json.dumps(k), json.dumps(v, ensure_ascii=False)))
        out.append('      "controls": [')
        cs = t["controls"]
        out += ["        %s%s" % (json.dumps(c, ensure_ascii=False), "," if j < len(cs) - 1 else "")
                for j, c in enumerate(cs)]
        out.append("      ]")
        out.append("    }%s" % ("," if i < len(ds) - 1 else ""))
    out.append("  }")
    out.append("}")
    return "\n".join(out)


def md_table(t):
    """The table dlgmd.py prints for a template, made from the JSON."""
    rows = []
    for c in t["controls"]:
        text = "image %d" % c["image"] if c["text"] is None else c["text"]
        note = ([] if c["visible"] else ["hidden"]) + (["disabled"] if c["disabled"] else [])
        text = text.replace("|", "/").replace("\n", " / ")
        if c["kind"] != "edit":      # an edit box's text is its content, not a label: its ampersands stay
            text = text.replace("&", "")
        rows.append("| %s | %s | %s | %d, %d, %d, %d | %s |" % (
            c["id"] if c["id"] != 0xFFFF else "—", c["kind"], text, c["x"], c["y"], c["w"], c["h"], ", ".join(note)))
    font = ", %s %d pt" % (t["font"]["face"], t["font"]["point_size"]) if t["font"] else ""
    head = "**%d %s** — %d × %d dialog units%s, %d controls" % (t["id"], t["title"], t["w"], t["h"], font,
                                                                    t["control_count"])
    return [head, "", "| Id | Kind | Text | x, y, w, h | Note |", "| --- | --- | --- | --- | --- |"] + rows + [""]


# ---- step 5d: the command switches against the templates -----------------------------------
# A case whose id no control of the template has, and why (read in the code in session 85).
CASE_WHY = {
    ("0x4279cc", 10250, "9"): "help page 9 entry 1 (the Black Market topic), then the Skirineen clip again (0x427973); "
                              "the template's Advice button has id 10, so the case never runs",
    ("0x43b971", 10300, "1"): "acts as Detail (22) when the shown entry has sub-entries, else as Overview (23) "
                              "(0x43b94f); the default button is Done (2) and nothing posts id 1, so the case never runs",
    ("0x457aaa", 12600, "11-14"): "the Unit Queue buttons of 12500 (Add Unit.., Delete Unit, Circular Queue, Set "
                                  "Port..), which the shared procedure keeps; 12600 has no Unit Queue panel",
    ("0x459008", 18200, "10-12, 14"): "the handler toggles bit id - 10 of 0x47fb5c for ids 10-21; the template has "
                                      "only the boxes 13 and 15-21",
    ("0x459805", 9000, "29"): "the player-count case takes ids 29-35 (players = id - 28); the template's radios are "
                              "30-35, so one player cannot be picked",
    ("0x459d68", 9200, "20-24"): "status commands sent by DLNET.DLL, not by a control: they set the title to Dialing "
                                 "(20), Waiting for Call (21), Modem Error (22), Connected (23), Ringing (24)",
    ("0x45a575", 10401, "9"): "the message box procedure serves 10400, 10401 and 10402; only 10400 has Advice (9)",
    ("0x45a575", 10402, "9"): "the message box procedure serves 10400, 10401 and 10402; only 10400 has Advice (9)",
    ("0x45a6cc", 10400, "20, 22-23"): "status commands sent by DLNET.DLL, not by a control: they set the title to "
                                      "Dialing (20), Modem Error (22), Connected, Waiting for Players (23)",
    ("0x45d73c", 13100, "18"): "the init code ticks a control 18 from 0x57f62c and the handler has its case; the "
                               "template has no control 18",
}
# What id 2 does where the template has no control 2: Windows sends it for the close box and, in a
# modal dialog, for Esc.
ID2_WHY = {
    ("0x410074", 18500): "DestroyWindow (0x410137); the box is modeless and the message pump 0x4411b8 passes keys "
                         "only to the box in 0x4dd908, so only the close box sends it",
    ("0x433420", 18000): "EndDialog(2) (0x4335be); OK gives 1",
    ("0x4336f6", 18300): "EndDialog(2) (0x433822); OK gives 1",
    ("0x444894", 8800): "EndDialog(-1) (0x444a39), which the opener 0x444a4a takes as no code",
    ("0x458d61", 13400): "EndDialog(2) (0x4585dd); OK gives 1",
    ("0x45a575", 10402): "result 1, the same as OK (0x45a47f: button index 1, which 0x45a298 turns into 1 for a "
                         "buttons value of 4)",
}
# A button of the template that is neither disabled, destroyed when the box opens nor named by a case.
BUTTON_WHY = {
    ("0x43d323", 8950, "9"): "Advice: no case, so it does nothing",
    ("0x457aaa", 12500, "38-42"): "the owner-drawn production bars; they take no command",
    ("0x457aaa", 12600, "38-42"): "the owner-drawn production bars; they take no command",
    ("0x45b705", 14200, "9-15, 22, 38-43"): "Advice (9) does nothing; Enable Ministers (22) only ticks itself; the "
                                            "procedure has no WM_DRAWITEM handler, so the owner-drawn buttons 10-15 "
                                            "and 38-43 are never painted",
    ("0x45db21", 13700, "9-15, 20-34"): "Advice (9) does nothing; 10-15 are the owner-drawn building pictures and "
                                        "20-34 the bars, which take no command (a click on a bar is handled by "
                                        "0x45d855, rules spec F37.9)",
    ("0x45d73c", 13100, "29-30"): "the owner-drawn Volume readouts; they take no command",
    ("0x45ec40", 9750, "16-23"): "the owner-drawn readouts (width, height, territory size, terrain shares); they "
                                 "take no command",
}
DESTROY_WINDOW = "USER32.dll!DestroyWindow"


def id_runs(ids):
    """[1, 2, 3, 7] -> '1-3, 7'"""
    out, ids = [], sorted(ids)
    i = 0
    while i < len(ids):
        j = i
        while j + 1 < len(ids) and ids[j + 1] == ids[j] + 1:
            j += 1
        out.append(str(ids[i]) if i == j else "%d-%d" % (ids[i], ids[j]))
        i = j + 1
    return ", ".join(out)


def case_ids(cmds):
    """the ids a commands object names; None when the handler does not look at the id"""
    ids = set()
    for case in cmds["cases"]:
        v = case["ids"]
        if v == "any other id":
            continue
        if v.startswith("every id"):
            return None
        for part in v.split(", "):
            if "-" in part:
                a, b = part.split("-")
                ids.update(range(int(a), int(b) + 1))
            else:
                ids.add(int(part))
    return ids


def commands_against_templates(exe, data):
    """Every procedure's WM_COMMAND cases beside the controls of each template it serves."""
    _, stubs = imports(exe)
    destroy = [a for a, n in stubs.items() if n.lower() == DESTROY_WINDOW.lower()]
    if len(destroy) != 1:
        raise ValueError("no single DestroyWindow stub")
    destroyed = {}                      # (procedure, template, control id) -> address of the DestroyWindow call
    for c in data["control_calls"]["calls"]:
        if c["api"] != "GetDlgItem" or not isinstance(c.get("control"), int):
            continue
        a = int(c["call"], 16) + 5      # push eax; call DestroyWindow right after the GetDlgItem call
        b = exe.read(a, 6)
        if b[0] == 0x50 and b[1] == 0xE8 and a + 6 + struct.unpack("<i", b[2:6])[0] == destroy[0]:
            for p in c["procedures"]:
                for t in c["dialogs"]:
                    destroyed[(p, t, c["control"])] = h(a + 1)
    rows, used = [], set()
    n_case = n_button = 0
    for p in data["opening"]["procedures"]:
        cmds = p.get("commands")
        if not cmds:
            continue
        ids = case_ids(cmds)
        for t in p["templates"]:
            T = data["dialogs"][str(t)]
            have = {c["id"] for c in T["controls"]}
            row = {"procedure": p["address"], "template": t}
            if ids is None:
                row["every_id"] = "the handler does not look at the id, so every button is answered"
                rows.append(row)
                continue
            extra = sorted(ids - have)
            if 2 in extra:
                key = (p["address"], t)
                if key not in ID2_WHY:
                    raise ValueError("id 2 without a control in %s %d has no sentence" % key)
                row["id_2_without_a_control"] = ID2_WHY[key]
                used.add(("id2",) + key)
                extra.remove(2)
            if extra:
                key = (p["address"], t, id_runs(extra))
                if key not in CASE_WHY:
                    raise ValueError("cases %s of %s for %d have no control and no sentence" % (key[2], key[0], t))
                row["cases_without_a_control"] = {"ids": key[2], "why": CASE_WHY[key]}
                used.add(("case",) + key)
                n_case += len(extra)
            dis, gone, rest = [], {}, []
            for c in T["controls"]:
                if c["class"] != "button" or c["kind"] == "group box" or c["id"] in ids:
                    continue
                if c["disabled"]:
                    dis.append(c["id"])
                elif (p["address"], t, c["id"]) in destroyed:
                    gone[c["id"]] = destroyed[(p["address"], t, c["id"])]
                else:
                    rest.append(c["id"])
            if dis or gone or rest:
                b = row["buttons_without_a_case"] = {}
                n_button += len(dis) + len(gone) + len(rest)
                if dis:
                    b["disabled_in_the_template"] = id_runs(set(dis))
                if gone:
                    b["destroyed_when_the_box_opens"] = {str(k): v for k, v in sorted(gone.items())}
                if rest:
                    key = (p["address"], t, id_runs(set(rest)))
                    if key not in BUTTON_WHY:
                        raise ValueError("buttons %s of %d under %s have no case and no sentence" % (key[2], t, key[0]))
                    b["other"] = {"ids": key[2], "why": BUTTON_WHY[key]}
                    used.add(("button",) + key)
            if len(row) > 2:
                rows.append(row)
    for kind, table in (("case", CASE_WHY), ("button", BUTTON_WHY), ("id2", ID2_WHY)):
        for key in table:
            if (kind,) + key not in used:
                raise ValueError("%s sentence %r is no longer needed" % (kind, key))
    no_id2 = []
    for t, T in data["dialogs"].items():
        if 2 in {c["id"] for c in T["controls"]}:
            continue
        for p in data["opening"]["procedures"]:
            if int(t) in p["templates"] and p.get("commands"):
                ids = case_ids(p["commands"])
                if ids is not None and 2 not in ids:
                    no_id2.append({"procedure": p["address"], "template": int(t)})
    posts = []
    va, _, raw, rsize = exe.secs[0]     # the code section
    code = exe.data[raw:raw + rsize]
    i = code.find(b"\x68\x11\x01\x00\x00")
    while i >= 0:
        posts.append(h(va + i))
        i = code.find(b"\x68\x11\x01\x00\x00", i + 1)
    if posts != ["0x43d455", "0x45ef92"]:
        raise ValueError("the pushes of 0x111 are not the two known ones: %r" % posts)
    return {
        "notes": ["Each procedure's WM_COMMAND cases (commands) beside the controls of each template it serves; only "
                  "the pairs where they differ are listed.",
                  "Command id 2 is what Windows sends for the close box of the title bar and, in a modal dialog, "
                  "for Esc (standard dialog behaviour, not code in the exe; no procedure handles WM_CLOSE). Every "
                  "template but 9800 has a system menu. id_2_without_a_control says what the case does where no "
                  "Cancel button exists; no_case_for_id_2 lists the dialogs without a control 2 whose procedure "
                  "has no such case, where the close box and Esc do nothing.",
                  "buttons_without_a_case: the template's buttons (group boxes left out) no case names: disabled "
                  "in the template (pictures, bars), destroyed when the box opens (a GetDlgItem call followed by "
                  "push eax; call DestroyWindow, found by its bytes; the address is the DestroyWindow call), or "
                  "other, with a sentence.",
                  "The code itself sends WM_COMMAND in two places only (push 0x111): 0x43d455 calls the "
                  "Multi-Player Setup procedure 0x45b0fc directly with id 15, and 0x45ef92 (in 0x45eeeb) posts id 1 on "
                  "a map double-click in Select Your Landing Site and in the spy report, mercenary landing and ship "
                  "launch site pickers."],
        "command_pushes": posts,
        "no_case_for_id_2": no_id2,
        "counts": {"pairs_listed": len(rows), "case_ids_without_a_control": n_case,
                   "buttons_without_a_case": n_button, "id_2_without_a_control": len(ID2_WHY)},
        "pairs": rows,
    }


# ---- step 5d: --check against the Original UI Spec's dialog tables ---------------------------
# The UI doc is read from a text copy made by spec_text.py (one block per line, '[id] text'; a
# table is '{table id}' followed by its rows '[id] | a | b | ... |'). Every row of a dialog's
# table is expanded into the controls it stands for; the compressed forms of dlgcomp.py and the
# hand-made ones are the forms ui_rects and ui_expand know, and a row in another form stops the
# check.
UI_HEAD = re.compile(r'\[[^\]]*\] (\d{4,5}) (.*?) — (\d+) × (\d+), (.*?) (\d+) pt, (\d+) controls?[.:]')
UI_ROW = re.compile(r'\[[^\]]*\] \| ')
UI_NUM = r'(-?\d+)'


def ui_tables(path):
    """dialog id -> {'line', 'w', 'h', 'face', 'pt', 'count', 'rows': [[5 cells], ...]}"""
    out, cur = {}, None
    for n, l in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        m = UI_HEAD.match(l)
        if m:
            cur = {'line': n, 'title': m.group(2), 'w': int(m.group(3)), 'h': int(m.group(4)), 'face': m.group(5),
                   'pt': int(m.group(6)), 'count': int(m.group(7)), 'rows': [], 'head': l}
            if int(m.group(1)) in out:
                raise SystemExit('UI text: two headings for dialog %s' % m.group(1))
            out[int(m.group(1))] = cur
            continue
        if l.startswith('#'):
            cur = None
        if cur is not None and UI_ROW.match(l) and '| Id | Kind |' not in l:
            if cur.get('closed'):
                continue
            cells = [x.strip() for x in re.sub(r'^\[[^\]]*\] ', '', l).strip()[1:-1].split(' | ')]
            cells = [c.strip() for c in cells]
            if len(cells) != 5:
                raise SystemExit('UI text line %d: %d cells' % (n, len(cells)))
            cur['rows'].append((n, cells))
        elif cur is not None and cur['rows'] and not l.startswith('{table'):
            cur['closed'] = True          # the dialog's table has ended; later tables are not its own
    return out


def ui_id_list(cell):
    """'30-35' -> [30..35]; '10, 12' -> [10, 12]; em dash -> None (one unnamed control per position)"""
    if cell == '—':
        return None
    ids = []
    for part in cell.split(', '):
        m = re.fullmatch(r'(\d+)–(\d+)', part)
        if m:
            ids += list(range(int(m.group(1)), int(m.group(2)) + 1))
        elif re.fullmatch(r'\d+', part):
            ids.append(int(part))
        else:
            raise SystemExit('UI id cell not understood: %r' % cell)
    return ids


def ui_rects(xy, n_ids, note):
    """the list of (x, y, w, h) a coordinate cell stands for"""
    m = re.fullmatch(r'%s, %s, %s, %s' % (UI_NUM, UI_NUM, UI_NUM, UI_NUM), xy)
    if m:
        return [tuple(map(int, m.groups()))], 'simple'
    m = re.fullmatch(r'%s, %s \+ %sn, %s, %s' % (UI_NUM, UI_NUM, UI_NUM, UI_NUM, UI_NUM), xy)
    if m:
        x, y, dy, w, h = map(int, m.groups())
        a, b = map(int, re.fullmatch(r'n = (\d+)–(\d+)', note).groups())
        return [(x, y + dy * k, w, h) for k in range(a, b + 1)], 'y step'
    m = re.fullmatch(r'%s \+ %sn, %s, %s, %s' % (UI_NUM, UI_NUM, UI_NUM, UI_NUM, UI_NUM), xy)
    if m:
        x, dx, y, w, h = map(int, m.groups())
        a, b = map(int, re.fullmatch(r'n = (\d+)–(\d+)', note).groups())
        return [(x + dx * k, y, w, h) for k in range(a, b + 1)], 'x step'
    m = re.fullmatch(r'%s, y ([\d/]+), %s, %s' % (UI_NUM, UI_NUM, UI_NUM), xy)
    if m:
        ys = [int(v) for v in m.group(2).split('/')]
        return [(int(m.group(1)), y, int(m.group(3)), int(m.group(4))) for y in ys], 'y list'
    m = re.fullmatch(r'x, y ((?:-?\d+, -?\d+; )*-?\d+, -?\d+), %s, %s' % (UI_NUM, UI_NUM), xy)
    if m:
        pts = [tuple(map(int, p.split(', '))) for p in m.group(1).split('; ')]
        return [(x, y, int(m.group(2)), int(m.group(3))) for x, y in pts], 'point list'
    m = re.fullmatch(r'x, y ((?:-?\d+, -?\d+; )*-?\d+, -?\d+), w ([\d/]+), %s' % UI_NUM, xy)
    if m:
        pts = [tuple(map(int, p.split(', '))) for p in m.group(1).split('; ')]
        ws = [int(v) for v in m.group(2).split('/')]
        if len(ws) != len(pts):
            raise SystemExit('UI coordinate cell: %d points, %d widths: %r' % (len(pts), len(ws), xy))
        return [(x, y, w, int(m.group(3))) for (x, y), w in zip(pts, ws)], 'point and width list'
    m = re.fullmatch(r'x ([\d/]+), %s, w ([\d/]+), %s' % (UI_NUM, UI_NUM), xy)
    if m:
        xs = [int(v) for v in m.group(1).split('/')]
        ws = [int(v) for v in m.group(3).split('/')]
        if len(ws) != len(xs):
            raise SystemExit('UI coordinate cell: %d x, %d widths: %r' % (len(xs), len(ws), xy))
        return [(x, int(m.group(2)), w, int(m.group(4))) for x, w in zip(xs, ws)], 'x and width list'
    m = re.fullmatch(r'%s, %s and %s, %s, %s, %s' % (UI_NUM, UI_NUM, UI_NUM, UI_NUM, UI_NUM, UI_NUM), xy)
    if m:
        a, b, c, d, w, h = map(int, m.groups())
        return [(a, b, w, h), (c, d, w, h)], 'two points'
    raise SystemExit('UI coordinate cell in a form not listed: %r' % xy)


def ui_expand(table):
    """rows -> expected controls: dicts id (None = unnamed), kind, rect, text (None = not compared), flags, line"""
    exp, forms = [], {}
    rows = table['rows']
    i = 0
    while i < len(rows):
        n, (idc, kind, text, xy, note) = rows[i]
        i += 1
        m = re.fullmatch(r'panel × (\d+)', kind)
        if m:
            count = int(m.group(1))
            mo = re.fullmatch(r'origins \(first control\) (.*)', xy)
            origins = [tuple(map(int, p.split(', '))) for p in mo.group(1).split('; ')]
            members = int(re.fullmatch(r'(\d+) controls each, rows below', note).group(1))
            if len(origins) != count:
                raise SystemExit('UI line %d: panel x %d with %d origins' % (n, count, len(origins)))
            forms['panel'] = forms.get('panel', 0) + 1
            for n2, (idc2, kind2, text2, xy2, note2) in rows[i:i + members]:
                ids = ui_id_list(idc2)
                r, form = ui_rects(xy2, len(ids or []), note2)
                if form == 'simple':
                    x, y, w, h = r[0]
                    r = [(x + ox - origins[0][0], y + oy - origins[0][1], w, h) for ox, oy in origins]
                if len(r) != count or (ids is not None and len(ids) != count):
                    raise SystemExit('UI line %d: panel member with %d ids, %d places, panel x %d' % (n2, len(ids or []), len(r), count))
                texts = ui_split_text(text2, count)
                for k in range(count):
                    exp.append({'id': ids[k] if ids else None, 'kind': kind2, 'rect': r[k], 'text': texts[k], 'flags': ui_note_flags(note2), 'line': n2})
            i += members
            continue
        if kind == 'group box + text':
            lab = re.fullmatch(r'label at %s, %s' % (UI_NUM, UI_NUM), note)
            r, form = ui_rects(xy, 1, note)
            exp.append({'id': None, 'kind': 'group box', 'rect': r[0], 'text': '', 'flags': set(), 'line': n})
            exp.append({'id': None, 'kind': 'text', 'rect': (int(lab.group(1)), int(lab.group(2)), None, None), 'text': text, 'flags': set(), 'line': n})
            forms[kind] = forms.get(kind, 0) + 1
            continue
        ids = ui_id_list(idc)
        r, form = ui_rects(xy, len(ids or []), note)
        forms[form] = forms.get(form, 0) + 1
        if ids is not None and len(ids) != len(r):
            raise SystemExit('UI line %d: %d ids, %d places' % (n, len(ids), len(r)))
        texts = ui_split_text(text, len(r))
        hi = re.fullmatch(r'(.+) is (\d+) high', note)
        for k in range(len(r)):
            rect = r[k]
            if hi and texts[k] == hi.group(1):
                rect = rect[:3] + (int(hi.group(2)),)
            exp.append({'id': ids[k] if ids else None, 'kind': kind, 'rect': rect, 'text': texts[k], 'flags': ui_note_flags(note), 'line': n})
    return exp, forms


def ui_note_flags(note):
    return {w for w in ('hidden', 'disabled') if re.search(r'\b%s\b' % w, note)}


def ui_split_text(text, n):
    """the texts of a row that stands for n controls"""
    if n == 1:
        return [text]
    if text == '':
        return [''] * n
    if len(text.split(', ')) == n:
        return text.split(', ')
    m = UI_NOTE_IN_TEXT.fullmatch(text)
    base = m.group(1) if m else text          # 'a, b (what they are)': the bracket is the doc's remark
    parts = base.split(', ')
    if len(parts) == n:
        return parts
    if len(parts) == 1:
        return [base] * n        # one text shared by every control of the row
    return [('joined', base)] * n  # the texts hold commas themselves: compared joined, in template order


UI_NOTE_IN_TEXT = re.compile(r'(.*\S) \(([^()]*)\)')


def ui_same_text(want, got, kind):
    """a row's text against the template's: equal, or the row adds a remark in brackets after it,
    or the row calls an owner-drawn control '(picture ...)' instead of giving its unused text"""
    if want == got:
        return True
    if kind == 'owner-drawn' and want.startswith('(picture'):
        return True
    m = UI_NOTE_IN_TEXT.fullmatch(want)
    return bool(m) and m.group(1) == got


def ui_norm_text(s, kind=None):
    if kind != 'edit':               # an edit box's text is its content: its ampersands stay
        s = s.replace('&', '')
    s = s.replace('\r', '').replace('\t', '[tab]')
    s = ' / '.join(p.strip() for p in s.split('\n'))
    return ' '.join(s.split())


def check_ui(data, ui_path, verbose=False):
    tables = ui_tables(ui_path)
    diffs, rows, controls, forms_all = [], 0, 0, {}
    D = data['dialogs']
    for t in sorted(D, key=int):
        T = D[t]
        if int(t) not in tables:
            diffs.append('%s: no table in the UI doc' % t)
            continue
        U = tables[int(t)]
        rows += len(U['rows'])
        if (U['w'], U['h']) != (T['w'], T['h']):
            diffs.append('%s: size %d x %d in the UI doc, %d x %d in the template' % (t, U['w'], U['h'], T['w'], T['h']))
        if U['count'] != len(T['controls']):
            diffs.append('%s: %d controls in the UI doc, %d in the template' % (t, U['count'], len(T['controls'])))
        f = T.get('font') or {}
        if (U['face'].rstrip(','), U['pt']) != (f.get('face'), f.get('point_size')):
            diffs.append('%s: font %r %r in the UI doc, %r in the template' % (t, U['face'], U['pt'], f))
        if ui_norm_text(T['title']) not in U['title']:
            diffs.append('%s: title %r not in the heading %r' % (t, T['title'], U['title'][:60]))
        exp, forms = ui_expand(U)
        for k, v in forms.items():
            forms_all[k] = forms_all.get(k, 0) + v
        left = list(T['controls'])
        joined = {}
        controls += len(left)
        for e in exp:
            want_id = 65535 if e['id'] is None else e['id']
            hit = None
            for c in left:
                rect = (c['x'], c['y'], c['w'], c['h'])
                if c['id'] == want_id and all(a is None or a == b for a, b in zip(e['rect'], rect)):
                    hit = c
                    break
            if hit is None:
                diffs.append('%s line %d: no control with id %s at %s (%s %r)' % (t, e['line'], e['id'], e['rect'], e['kind'], str(e['text'])[:40]))
                continue
            left.remove(hit)
            if hit['kind'] != e['kind']:
                diffs.append('%s line %d id %s: kind %r in the UI doc, %r in the template' % (t, e['line'], e['id'], e['kind'], hit['kind']))
            got = ui_norm_text(hit['text'], hit['kind'])
            if isinstance(e['text'], tuple):
                joined.setdefault((e['line'], e['text'][1]), []).append((hit['index'], got))
            elif not ui_same_text(e['text'], got, hit['kind']):
                diffs.append('%s line %d id %s: text %r in the UI doc, %r in the template' % (t, e['line'], e['id'], e['text'][:200], got[:200]))
            flags = set()
            if not hit['visible']:
                flags.add('hidden')
            if hit['disabled']:
                flags.add('disabled')
            if flags != e['flags']:
                diffs.append('%s line %d id %s: %s in the UI doc, %s in the template' % (t, e['line'], e['id'], sorted(e['flags']) or 'no flag', sorted(flags) or 'no flag'))
        for (line, want), got in joined.items():
            got = ', '.join(g for _, g in sorted(got))
            if want != got:
                diffs.append('%s line %d: texts %r in the UI doc, %r in the template' % (t, line, want[:70], got[:70]))
        for c in left:
            diffs.append('%s: control %d (id %d, %s %r at %d, %d, %d, %d) is in no row of the UI doc' % (t, c['index'], c['id'], c['kind'], c['text'][:30], c['x'], c['y'], c['w'], c['h']))
    # the message box table of U8.1: buttons value -> template
    want = {}
    for l in open(ui_path, encoding='utf-8').read().split('\n'):
        m = re.match(r'\[[^\]]*\] \| (\d+|0x[0-9a-f]+ \(\d+\)|any other) \| (\d{5}) \d Button Dialog \| ', l)
        if m:
            want[m.group(1)] = int(m.group(2))
    if sorted(want) != ['0x18 (24)', '4', '6', '7', 'any other']:
        diffs.append('message box table: rows %r' % sorted(want))
    else:
        for k, v in data['message_box']['buttons_used'].items():
            w = want.get({'24': '0x18 (24)'}.get(k, k), want['any other'])
            if v['template'] != w:
                diffs.append('message box buttons value %s: template %d in the UI doc, %d in the code' % (k, w, v['template']))
    extra = sorted(set(tables) - {int(t) for t in D})
    for t in extra:
        diffs.append('%d: a table in the UI doc, no template' % t)
    return {'tables': len(tables), 'rows': rows, 'controls': controls, 'forms': forms_all, 'differences': diffs}


# ---- the UI doc's opener, procedure and handler statements against opening (step 5d, session 86) ----------
# Every "proc 0x..." of the UI doc must be a dialog procedure of this file (and belong to a template the
# paragraph names) or a window procedure listed in CLASS_PROCS; every other code address in a dialog
# heading's bracket and every address of an "opened by / at / from" or "opener" statement must be an opener
# of that template (the call, the push of its id, one of the call's argument pushes, the routine holding it,
# or a call of that routine); every address labelled init, commands, draw, timer, background, colours,
# measure or WM_... must be that message's handler in one of the paragraph's procedures, a routine the
# handler calls or an address inside such a routine. Last, every procedure and every opening call of
# opening must be named somewhere in the UI doc.
LABEL = re.compile(r'\b(?:(init|commands|draw|timer|background|colours|measure|list|panel|fill|Buy|WM_[A-Z]+) |(init|commands|draw) \()'
                   r'(0x4[0-6][0-9a-f]{4})\b', re.I)
PUSH_BYTES = (0x50, 0x51, 0x52, 0x53, 0x56, 0x57, 0x68, 0x6a, 0xff)
NOT_DIALOG = {0x440878: 'the routine that opens a file (U1)', 0x44eb29: 'the sound channels opened at start-up (U11)'}
CLASS_PROCS = {0x445199: 'XenoMainWnd', 0x425ebc: 'XenoBackground', 0x44c61f: 'toolbar', 0x4211f7: 'XenoWinG',
               0x4300a3: 'XenoCustom', 0x453c2e: 'XenoVideo', 0x45ea7d: 'controls 16-23 of 9000'}


OP_ADDR = re.compile(r'0x4[0-6][0-9a-f]{4}\b')
MSG_OF_LABEL = {'init': 'WM_INITDIALOG', 'commands': 'WM_COMMAND', 'draw': 'WM_DRAWITEM', 'timer': 'WM_TIMER',
                'background': 'WM_ERASEBKGND', 'colours': 'WM_CTLCOLOR', 'measure': 'WM_MEASUREITEM'}


class _Lab:
    def __init__(self, label, addr):
        self.g = (None, label, addr)

    def group(self, n):
        return self.g[n]


def check_openers(data, exe, ui_path, verbose=False):
    L = open(ui_path, encoding='utf-8').read().split('\n')
    Dl = data['dialogs']
    tids = {int(t) for t in Dl}
    titles = {int(t): ui_norm_text(T['title']) for t, T in Dl.items() if len(T['title']) >= 8}
    procs = {}                                   # address -> record
    for p in data['opening']['procedures']:
        procs[int(p['address'], 16)] = p
    unused = {int(p['address'], 16): p for p in data['opening']['procedures_not_used']}
    proc_t = {a: set(p['templates']) for a, p in procs.items()}
    openers = {}                                 # template -> list of (call, id_at, routine)
    for t, T in Dl.items():
        openers[int(t)] = [(int(o['call'], 16), int(o['id_at'], 16), int(o['routine'], 16), int(o['procedure'], 16))
                           for o in T['openers']]
    fx = fixups(exe)
    relocated = {int.from_bytes(exe.data[exe.off(x):exe.off(x) + 4], 'little') for x in fx}
    callers = {}                                 # opener routine -> (call sites, routines holding them)

    def callers_of(r):
        if r not in callers:
            cs = calls_of(exe, r)
            callers[r] = (set(cs), {routine_of(exe, c) for c in cs})
        return callers[r]

    def opener_class(a, ts):
        for t in ts:
            for call, idat, rout, proc in openers.get(t, []):
                if a == call:
                    return 'call'
                if a == idat:
                    return 'id push'
                if a == rout:
                    return 'routine'
        for t in ts:
            for call, idat, rout, proc in openers.get(t, []):
                cs, rs = callers_of(rout)
                if a in cs:
                    return 'call of the opener routine'
                if a in rs:
                    return 'routine that calls the opener routine'
        for t in ts:
            for call, idat, rout, proc in openers.get(t, []):
                if rout < a < call and call - a <= 0x20:
                    try:
                        ins = decode(exe, a, call)
                    except ValueError:
                        continue
                    if len(ins) <= 5 and all(b[0] in PUSH_BYTES for _, b in ins):
                        return 'argument push of the call'
        return None

    def handler_class(a, p, label):
        P = procs.get(p) or unused.get(p)
        want = MSG_OF_LABEL.get(label.lower(), label if label.startswith('WM_') else None)
        for m in P['messages']:
            if want and not m['name'].startswith(want):
                continue
            if int(m['handler'], 16) == a:
                return m['name'] + ' handler'
            if h(a) in m['calls']:
                return 'called by the %s handler' % m['name']
            if h(routine_of(exe, a)) in m['calls']:
                return 'inside the routine the %s handler calls' % m['name']
        if (not want or want == 'WM_COMMAND') and P.get('commands'):
            c = P['commands']
            if int(c['switch_at'], 16) == a:
                return 'command switch'
            for k in c['cases']:
                if int(k['block'], 16) == a:
                    return 'command case block'
        return None

    diffs, tally, named_procs, named_open = [], {}, set(), set()
    no_bracket = []

    def ok(kind):
        tally[kind] = tally.get(kind, 0) + 1

    # sections: the dialog heading a line stands under (U6 only), None elsewhere
    sect, cur = {}, None
    for i, l in enumerate(L, 1):
        m = UI_HEAD.match(l)
        if m:
            cur = int(m.group(1))
        elif l.startswith('#'):
            cur = None
        sect[i] = cur
    for i, l in enumerate(L, 1):
        if not OP_ADDR.search(l):
            continue
        ctx = {int(x) for x in re.findall(r'\b\d{4,5}\b', l) if int(x) in tids}
        ctx |= {t_ for t_, n_ in titles.items() if n_ in l}
        if sect[i]:
            ctx.add(sect[i])
        head = UI_HEAD.match(l)
        # 1. every 'proc 0x...'
        for m in re.finditer(r'\b([Pp]roc(?:edure)?s?) (0x[0-9a-f]{6})', l):
            a = int(m.group(2), 16)
            if a in procs:
                named_procs.add(a)
                if ctx and not (ctx & proc_t[a]):
                    diffs.append('line %d: proc %s stands with %s; its templates are %s' % (i, h(a), sorted(ctx), sorted(proc_t[a])))
                else:
                    ok('dialog procedure')
            elif a in unused:
                ok('unused dialog procedure')
            elif a in CLASS_PROCS:
                if a not in relocated:
                    diffs.append('line %d: %s is listed as a window procedure but no relocated dword holds it' % (i, h(a)))
                ok('window procedure of a class or control')
            else:
                diffs.append('line %d: proc %s is no dialog procedure of dialogs.json and not a listed window procedure' % (i, h(a)))
        # 2. heading: every other address is an opener
        if head:
            t = int(head.group(1))
            par = l[:l.index(' — ')]
            if '(' not in par:
                no_bracket.append(t)
            par = par[par.index('('):] if '(' in par else ''
            for m in OP_ADDR.finditer(par):
                a = int(m.group(0), 16)
                before = par[:m.start()].rstrip()
                if re.search(r'[Pp]roc(edure)?$', before):
                    continue
                if a in procs or a in unused:
                    continue                      # a second proc named without the word: checked in 1 when worded
                lab = before.split(' ')[-1] if before else ''
                if lab in ('handle',):
                    ok('heading: window handle cell')
                    continue
                if before.endswith('the result goes to'):
                    sites = calls_of(exe, a)
                    if any(o[0] < c <= o[0] + 8 for o in openers[t] for c in sites):
                        ok('heading: routine called with the result')
                    else:
                        diffs.append('line %d: heading of %d: %s is not called right after the opening call' % (i, t, h(a)))
                    continue
                if lab == 'commands':
                    pp = [o[3] for o in openers[t]]
                    c = next((handler_class(a, p, 'commands') for p in pp if handler_class(a, p, 'commands')), None)
                    if c:
                        ok('heading: ' + c)
                    else:
                        diffs.append('line %d: heading of %d: commands %s is not in its procedures' % (i, t, h(a)))
                    continue
                c = opener_class(a, {t})
                if c:
                    ok('heading: opener, ' + c)
                    named_open.add((t, a))
                    if verbose and c not in ('routine', 'call', 'id push'):
                        print('  line %d heading %d: %s = %s' % (i, t, h(a), c))
                else:
                    diffs.append('line %d: heading of %d: %s is not an opener of it (openers %s)' % (
                        i, t, h(a), ', '.join('%s in %s' % (h(o[0]), h(o[2])) for o in openers[t])))
            continue
        # 3. 'opened by / at / from', 'opener'
        for m in re.finditer(r'\b(?:opened (?:by|at|from)|[Oo]pener|opens? (?:first|it))\b([^;.)]*(?:\([^()]*\)[^;.)]*)*)', l):
            for am in OP_ADDR.finditer(m.group(1)):
                a = int(am.group(0), 16)
                if a in procs:
                    continue
                if a in NOT_DIALOG:
                    ok('statement: not about a dialog (listed)')
                    continue
                c = opener_class(a, ctx)
                if c:
                    ok('statement: opener, ' + c)
                    if verbose and c not in ('routine', 'call', 'id push'):
                        print('  line %d %s: %s = %s' % (i, sorted(ctx), h(a), c))
                else:
                    diffs.append('line %d: "%s" %s is not an opener of %s' % (i, m.group(0)[:50], h(a), sorted(ctx)))
        # 4. handler labels inside a bracket that names one procedure
        ps = sorted({x for x in re.findall(r'\b[Pp]roc(?:edure)? (0x[0-9a-f]{6})', l)
                     if int(x, 16) in procs or int(x, 16) in unused})
        ps = sorted(set(ps) | {h(p_) for t_ in ctx for p_ in proc_t if t_ in proc_t[p_]})
        if ps:
            for hm_ in LABEL.finditer(l):
                hm = _Lab(hm_.group(1) or hm_.group(2), hm_.group(3))
                if hm.group(1).lower() in ('list', 'panel', 'fill', 'buy'):
                    inner = set()
                    for p_ in ps:
                        P = procs.get(int(p_, 16)) or unused[int(p_, 16)]
                        inner |= {int(x, 16) for m_ in P['messages'] for x in m_['calls'] if x.startswith('0x')} | {int(p_, 16)}
                    a = int(hm.group(2), 16)
                    if a in inner or any(routine_of(exe, c_) in inner for c_ in calls_of(exe, a)):
                        ok('handler: a routine the procedure or its handlers call')
                    else:
                        diffs.append('line %d: %s %s is not called by proc %s or its handlers' % (i, hm.group(1), hm.group(2), ', '.join(ps)))
                    continue
                c = next((x for x in (handler_class(int(hm.group(2), 16), int(p_, 16), hm.group(1)) for p_ in ps) if x), None)
                if c:
                    ok('handler: ' + c)
                else:
                    diffs.append('line %d: %s %s is not a %s of proc %s in dialogs.json' % (
                        i, hm.group(1), hm.group(2), MSG_OF_LABEL.get(hm.group(1).lower(), 'handler or call'), ', '.join(ps)))
        # 5. the U7 table of screens: | screen | opener | template, proc | ref |
        m = re.match(r'\[[^\]]*\] \| ([^|]+) \| ([^|]*0x[^|]*) \| (\d{4,5})[^|]*proc (0x[0-9a-f]{6})[^|]* \| ', l)
        if m:
            t = int(m.group(3))
            for am in OP_ADDR.finditer(m.group(2)):
                a = int(am.group(0), 16)
                c = opener_class(a, {t})
                if c:
                    ok('U7 table: opener, ' + c)
                    named_open.add((t, a))
                else:
                    diffs.append('line %d: U7 table: %s is not an opener of %d' % (i, h(a), t))
    # 6. coverage
    text = '\n'.join(L)
    for a in sorted(procs):
        if a not in named_procs:
            diffs.append('procedure %s (templates %s) is nowhere named as a proc in the UI doc' % (h(a), sorted(proc_t[a])))
    miss = 0
    for t in sorted(openers):
        for call, idat, rout, proc in openers[t]:
            if not (any(h(x) in text for x in (call, idat, rout)) or
                    any(h(x) in text for x in range(call - 0x20, call)
                        if opener_class(x, {t}) == 'argument push of the call')):
                miss += 1
                diffs.append('opener of %d at %s (routine %s, proc %s) is nowhere in the UI doc' % (t, h(call), h(rout), h(proc)))
    return {'statements': sum(tally.values()), 'kinds': tally, 'headings_without_a_bracket': no_bracket,
            'differences': diffs}


def check(data, exe_path, dlgmd):
    ids = list(data["dialogs"])
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", dlgmd, exe_path] + ids, capture_output=True, env=env)
    if r.returncode:
        sys.exit("dlgmd.py failed: %s" % r.stderr.decode("utf-8", "replace"))
    got = r.stdout.decode("utf-8").replace("\r\n", "\n").split("\n")
    want = [l for rid in ids for l in md_table(data["dialogs"][rid])]
    while got and got[-1] == "":
        got.pop()
    while want and want[-1] == "":
        want.pop()
    bad = 0
    for i in range(max(len(got), len(want))):
        a = got[i] if i < len(got) else "(no line)"
        b = want[i] if i < len(want) else "(no line)"
        if a != b:
            bad += 1
            print("DIFF line %d: dlgmd.py %r, dialogs.json %r" % (i + 1, a, b))
    rows = sum(1 for l in want if l.startswith("| ") and not l.startswith("| Id") and not l.startswith("| ---"))
    print("checked %d dialog headings and %d control rows against %s: %d difference(s)" % (
        len(ids), rows, os.path.normpath(dlgmd), bad))
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "dialogs.json"))
    ap.add_argument("--dlgmd", default=os.path.join(TOOLS, "dlgmd.py"))
    ap.add_argument("--ui", default=os.path.join(TOOLS, "ui.txt"),
                    help="text copy of the Original UI Spec (spec_text.py); skipped when the file is missing")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    data = build(Exe(a.exe))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    json.load(open(a.out, encoding="utf-8"))     # the file written must parse
    print("wrote %d dialogs, %d controls to %s" % (data["counts"]["dialogs"], data["counts"]["controls"],
                                                    os.path.normpath(a.out)))
    oc = data["opening"]["counts"]
    print("openers: %d calls (%d modal, %d modeless), %d templates opened, %d not opened, %d procedures" % (
        oc["calls"], oc["modal_calls"], oc["modeless_calls"], oc["templates_opened"], oc["templates_not_opened"],
        oc["procedures"]))
    cc = data["control_calls"]["counts"]
    print("control calls: %d (%d with ids missing from a template, each explained); command switches: %d with %d "
          "cases" % (cc["calls"], cc["calls_with_ids_not_in_a_template"], cc["command_switches"],
                     cc["command_cases"]))
    ct = data["opening"]["commands_against_templates"]["counts"]
    print("commands against templates: %d pairs listed, %d case ids without a control, %d buttons without a "
          "case, %d dialogs where id 2 has no control" % (ct["pairs_listed"], ct["case_ids_without_a_control"],
                                                           ct["buttons_without_a_case"], ct["id_2_without_a_control"]))
    if a.check:
        ok = check(data, a.exe, a.dlgmd)
        ok = check_links(data, a.out) and ok
        if os.path.exists(a.ui):
            r = check_ui(data, a.ui)
            for d in r["differences"]:
                print("DIFF UI doc:", d)
            print("checked %d dialog tables (%d rows, %d controls) and the message box table against %s (%s): "
                  "%d difference(s)" % (r["tables"], r["rows"], r["controls"], os.path.normpath(a.ui),
                                        open(a.ui, encoding="utf-8").readline().strip(), len(r["differences"])))
            ok = ok and not r["differences"]
            r = check_openers(data, Exe(a.exe), a.ui)
            for d in r["differences"]:
                print("DIFF UI doc:", d)
            print("checked %d opener, procedure and handler statements of the UI doc against opening: "
                  "%d difference(s)" % (r["statements"], len(r["differences"])))
            ok = ok and not r["differences"]
            r = check_setup(data, a.ui)
            for d in r["differences"]:
                print("DIFF UI doc:", d)
            print("checked %d setup state and dialog heading statements of the UI doc against "
                  "opening.setup_flow: %d difference(s)" % (r["statements"], len(r["differences"])))
            ok = ok and not r["differences"]
            r = check_system(data, a.ui)
            for d in r["differences"]:
                print("DIFF UI doc:", d)
            print("checked %d statements of the UI doc on the dialog imports, the file dialog and the Windows "
                  "message boxes against opening.api and opening.system_dialogs: %d difference(s)"
                  % (r["statements"], len(r["differences"])))
            ok = ok and not r["differences"]
        else:
            print("no UI doc text at %s: the dialog tables were not compared" % os.path.normpath(a.ui))
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
