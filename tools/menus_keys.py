"""Make rewrite/data/menus_keys.json: the menu bar, its commands and the keys of DEADLOCK.exe v1.31 (GOG).

Step 1 (session 88): the two resources and the code that loads and uses them.
  menu          menu resource 100 (RT_MENU, old format): the six menus, every item in order with its
                flags, command number, text as stored (with its address), label, underlined letter and
                key text. Every flag bit is named; the script stops on one it cannot name and on bytes
                left over after the last item.
  accelerators  accelerator table 400 (RT_ACCELERATOR): the 45 entries in table order with flags, key
                and command, and where the command stands in the menu.
  loading       every call of the six menu and key-table imports that load, attach, translate and free
                (LoadMenuA, LoadAcceleratorsA, TranslateAcceleratorA, SetMenu, DestroyMenu), each checked
                by its bytes, and every instruction that holds the address of the menu handle 0x4dd8d0
                or the key-table handle 0x4dd8c0 (from the relocation table). The script stops when the
                exe imports a menu or accelerator function that it does not list.
  menu_against_keys   the menu's key texts beside the table's keys: differences in wording, keys
                without a menu item, menu items without a key.
Step 2 (session 88):
  menu_state    every call of EnableMenuItem (17), CheckMenuItem (7) and DrawMenuBar (4): the item or
                bar position, the flags, the condition and the routine. The six routines that hold
                them are checked by a SHA-256 of their bytes, each call's constant arguments are read
                from the pushes before it, and the script stops when an import has a call that is not
                listed. by_item and by_position sum the calls up per menu item and per menu.

Step 3 (session 88):
  main_window   the seven window classes (RegisterClassA), the main window's message switch 0x445199
                and every CreateWindowExA call with its class: the only windows of a standard control
                class are two scroll bars, so no child control sends the main window a command.
  commands      the command switch 0x444b09 read with the switch walker of dialogs.py: the gate at its
                start, every case with its block, the test in the block, the routines it calls with
                their constant arguments, the menu item and key that send it, and the other callers
                of its routine. A block is decoded instruction by instruction; a form not listed stops
                the script. Also every place in the code that holds the number 0x111 (WM_COMMAND),
                classed by its instruction: nothing sends the main window a command but Windows.

Step 4a (session 89):
  window_procedures   the eleven window procedures (the seven classes' and the four put on dialog
                controls with SetWindowLongA index -4), each hand-read and checked by a SHA-256 of its
                bytes: every message with its block, handler, arguments and what is returned, and the
                second switch used while the busy cell 0x47fa90 is not 0. They must be the eleven
                routines that call DefWindowProcA. None has a case for a key message. mouse_messages
                lists which procedure handles which mouse message. Every GetWindowLongA and
                SetWindowLongA call is listed by its index; the script stops on a push form or an
                index it does not know, and when the exe imports one of the functions in WPROC_ABSENT.

Step 4b (session 89):
  dialog_keys   reads dialogs.json beside --out. Every dialog procedure's message switch is decoded again
                (dispatch of dialogs.py): the script stops on a case for a key, focus or scroll message.
                procedures gives what each WM_INITDIALOG block returns, found by following every branch
                of the block to the procedure's return (block_returns), and the SetFocus and
                default-button calls (0x4412dd) the block reaches; every such call in the exe must be
                listed in FOCUS_CALLS with the bytes that hold its control id. by_dialog gives, from each
                template, the tab stops in order, the default button, the underlined letters and the
                controls that take text.

Step 4c (session 89):
  key_state     the three GetKeyState calls and the GetAsyncKeyState call: key, routine, the test made on
                the answer and the tutorial test before it, all read from the bytes; the script stops on
                another call and on an import that reads the keyboard. mouse_flag_tests lists every test
                of a mouse message's wParam bit held in an argument (a scan for test byte [ebp+n],4 or 8
                must find only the listed ones).
  message_pump  the routine 0x4411b8, hand-read and checked by its hash: its steps in order, the five
                imports that are called only there, the cells it tests with the routines that hold them
                (relocation table) and every call of it.

Step 4d (session 90):
  command_codes the typed command codes of Ctrl+F1 (rule F37.8): the opener's two tests and its jump
                table, the dialog procedure's steps, the five code texts found by the instruction that
                loads each (the relocation table must show no other holder of the texts) with the
                EndDialog result that follows, the upper-case flag table, and what each result calls.
                The dialog of result 4 and the message box of result 5 are read from dialogs.json beside
                --out. The routines are hand-read and checked by a SHA-256 of their bytes.
  battle_keys   the keys in the battle view. Every instruction that holds the view cell 0x47fa9c is
                classed by its form (the script stops on a new one) and the five that write it must be
                the listed ones, so view 2 is stored only by the replay start 0x452e86. For each key of
                table 400: whether its command is sent during a replay (from menu_state) and what its
                routine does in view 2 (BATTLE_ROUTINES, hand-read; the script stops when a routine
                tests the view at an address not listed, or calls a routine that holds the view cell
                and is not in BATTLE_CALLEES).

Step 5 (session 180, Steve's decisions of 2026-12-17, REVIEW_QUEUE lines 38 and 40):
  toolbars      the 55 whole records (48 bytes) of the toolbar lists 0x480c84 (world), 0x4810a4 (settlement) and
                0x4814f4 (battle): help entry, name, id, kind, icon frame, flags, width in units, rectangle,
                picture, readout text and routine, every byte read from the exe; the script stops when a byte the
                file leaves 0 is not 0, when the relocation table holds inside the lists anything but the name
                pointers and the routines, or when a relocated dword points inside a list but at its start.
  forms         machine-readable forms beside the English phrases: commands.cases[].calls[].argument_forms beside
                arguments, and menu_state.routines[].calls[].when_form, condition_form and command_form beside
                when, condition and a computed command (STATE_FORMS, hand-read; every global and routine a form
                names must be held by an instruction of the routine that makes the call).

Usage (from rewrite/tools):
  python -I -X utf8 menus_keys.py [--exe PATH] [--out PATH]
  python -I -X utf8 menus_keys.py --check [--resdump PATH] [--ui PATH]
--check runs resdump.py (Deadlock Tools folder) as a second parser of both resources and compares
its lines with the JSON, then compares the tables and sentences of section U3 of the Original UI Spec
(--ui, default ui.txt in the Deadlock Tools folder) with the JSON, then the menu-state rule F37.2 of
the rules spec (--spec, default spec.txt in the Deadlock Tools folder); it prints each difference;
exit code 1 if any. It also compares window_procedures with dialogs.json (beside --out) and with
the U3 paragraph 'Window procedures, keys and the mouse', and dialog_keys with dialogs.json and the
U6 paragraph 'Keys in dialogs', and key_state and message_pump with the U3 paragraph 'Key state and
the message pump', the pump paragraph of U3.2 and the spec paragraphs that name Alt, and command_codes
with the paragraph 'How the code is read' under dialog 8800 and rule F37.8, and battle_keys with the U3
paragraph 'Keys in the battle view' and the paragraph of the same name in F37.1, and toolbars with the
U2.2 paragraphs and table .46272 of the UI doc and the F37.6 button table .400844 and paragraph .402156 of
the rules spec, and every machine-readable form with the phrase beside it.
Text is decoded from UTF-16 (the resource format) and every character must be Windows-1252.
"""
import argparse, hashlib, json, os, re, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, TOOLS, DEF_EXE  # noqa: E402
from computer_players import calls_of, check_bytes, fixups, routine_of  # noqa: E402
from strings import imports  # noqa: E402
from dialogs import Res, Scan, cmd_switch, ilen  # noqa: E402
import dialogs as _dialogs  # noqa: E402

RT_MENU, RT_ACCELERATOR = 4, 9
MENU_ID, ACCEL_ID = 100, 400

# Item flags of an old-format menu resource.
MF = [(0x0001, "MF_GRAYED"), (0x0002, "MF_DISABLED"), (0x0004, "MF_BITMAP"), (0x0008, "MF_CHECKED"),
      (0x0010, "MF_POPUP"), (0x0020, "MF_MENUBARBREAK"), (0x0040, "MF_MENUBREAK"), (0x0080, "MF_END"),
      (0x0100, "MF_OWNERDRAW"), (0x4000, "MF_HELP")]
# Flags of an accelerator entry.
AF = [(0x01, "FVIRTKEY"), (0x02, "FNOINVERT"), (0x04, "FSHIFT"), (0x08, "FCONTROL"), (0x10, "FALT"),
      (0x80, "last entry")]
VK = {0x08: "Backspace", 0x09: "Tab", 0x0D: "Enter", 0x1B: "Esc", 0x20: "Space", 0x21: "PgUp", 0x22: "PgDn",
      0x23: "End", 0x24: "Home", 0x25: "Left", 0x26: "Up", 0x27: "Right", 0x28: "Down", 0x2D: "Ins",
      0x2E: "Del", 0x6B: "Num+", 0x6D: "Num-"}
VK.update({0x70 + i: "F%d" % (i + 1) for i in range(12)})

INSTANCE, MAIN_WINDOW, MENU_HANDLE, ACCEL_HANDLE = 0x4DD8BC, 0x4DD8C4, 0x4DD8D0, 0x4DD8C0
# The imports this file covers. Step 1 reads the calls of LOAD_API; the calls of STATE_API
# (gray, check, redraw) are step 2. Any other import with Menu or Accel in its name stops the script.
LOAD_API = ["LoadMenuA", "LoadAcceleratorsA", "TranslateAcceleratorA", "SetMenu", "DestroyMenu"]
STATE_API = ["EnableMenuItem", "CheckMenuItem", "DrawMenuBar"]


def h(a):
    return "0x%x" % a


def a32(v):
    return struct.pack("<I", v)


def named(v, table, what):
    out, rest = [], v
    for bit, name in table:
        if v & bit:
            out.append(name)
            rest &= ~bit
    if rest:
        raise ValueError("%s: flag bits 0x%x have no name" % (what, rest))
    return out


def one(res, rtype, rid, what):
    got = res.of_type(rtype)
    if [g[0] for g in got] != [rid]:
        raise ValueError("%s: resources %s, expected only %d" % (what, [g[0] for g in got], rid))
    return got[0]


def split_text(text, what):
    """label (the & taken out), underlined letter, key text (after the tab)."""
    text.encode("cp1252")
    if text.count("\t") > 1:
        raise ValueError("%s: more than one tab" % what)
    left, _, key = text.partition("\t")
    if left.count("&") > 1 or left.endswith("&"):
        raise ValueError("%s: & used other than once before a letter" % what)
    i = left.find("&")
    return left.replace("&", ""), (left[i + 1] if i >= 0 else None), (key if "\t" in text else None)


def read_menu(exe, res):
    rid, lang, addr, size, cp = one(res, RT_MENU, MENU_ID, "menu")
    d, o = exe.data, exe.off(addr, size)
    end = o + size
    version, header = struct.unpack_from("<HH", d, o)
    if (version, header) != (0, 0):
        raise ValueError("menu %d: version %d, header size %d (not the old format)" % (rid, version, header))
    p, popups, cur, n = o + 4, [], None, 0

    def ustr(p):
        e = p
        while d[e:e + 2] != b"\0\0":
            e += 2
        return d[p:e].decode("utf-16-le"), e + 2

    done = False
    while not done:
        if p >= end:
            raise ValueError("menu %d: ran past the resource" % rid)
        at = p
        flags = struct.unpack_from("<H", d, p)[0]
        p += 2
        if flags & 0x10:
            if cur is not None:
                raise ValueError("menu %d: a popup inside a popup at 0x%x" % (rid, addr + at - o))
            text_at = p
            text, p = ustr(p)
            label, letter, key = split_text(text, "popup %r" % text)
            if key is not None:
                raise ValueError("popup %r has a key text" % text)
            cur = {"index": len(popups), "address": h(addr + at - o), "flags": h(flags),
                   "flags_named": named(flags, MF, "popup %r" % text), "text": text,
                   "text_address": h(addr + text_at - o), "label": label, "underlined": letter, "items": []}
            popups.append(cur)
            bar_end = bool(flags & 0x80)
            continue
        if cur is None:
            raise ValueError("menu %d: an item on the menu bar itself at 0x%x" % (rid, addr + at - o))
        cmd = struct.unpack_from("<H", d, p)[0]
        text_at = p + 2
        text, p = ustr(p + 2)
        item = {"index": len(cur["items"]), "address": h(addr + at - o), "flags": h(flags),
                "flags_named": named(flags, MF, "item %r" % text), "command": cmd}
        if text == "":
            if cmd != 0 or flags & ~0x80:
                raise ValueError("menu %d: empty text with command %d, flags 0x%x" % (rid, cmd, flags))
            item.update(separator=True)
            del item["command"]
        else:
            label, letter, key = split_text(text, "item %r" % text)
            item.update(text=text, text_address=h(addr + text_at - o), label=label, underlined=letter,
                        key_text=key)
            n += 1
        cur["items"].append(item)
        if flags & 0x80:
            cur = None
            done = bar_end
    pad = d[p:end]
    if pad.strip(b"\0") or len(pad) > 3:
        raise ValueError("menu %d: %d bytes after the last item: %s" % (rid, len(pad), pad.hex()))
    cmds = [i["command"] for q in popups for i in q["items"] if "command" in i]
    if len(set(cmds)) != len(cmds):
        raise ValueError("menu %d: a command number is used twice" % rid)
    for q in popups:
        letters = [i["underlined"].upper() for i in q["items"] if i.get("underlined")]
        q["underlined_letters_used_twice"] = sorted(set(x for x in letters if letters.count(x) > 1))
    return {"resource": {"type": "RT_MENU (4)", "id": rid, "language": lang, "address": h(addr), "size": size,
                         "code_page": cp, "version": version, "header_size": header,
                         "bytes_after_last_item": len(pad)},
            "format": "old menu format: a word of flags; a popup then has its text, an item its command word and "
                      "text (UTF-16, zero-ended); MF_END marks the last item of a popup and the last popup of the "
                      "bar; a separator is an item with command 0 and no text. In a text, & goes before the "
                      "underlined letter and a tab before the key text, which Windows draws in a second column.",
            "counts": {"popups": len(popups), "items": n,
                       "separators": sum(1 for q in popups for i in q["items"] if i.get("separator"))},
            "popups": popups}


def key_name(flags, key):
    if flags & 1:
        if key in VK:
            base = VK[key]
        elif 0x30 <= key <= 0x39 or 0x41 <= key <= 0x5A:
            base = chr(key)
        else:
            raise ValueError("accelerator: virtual key 0x%x has no name" % key)
    else:
        raise ValueError("accelerator: a character entry (flags 0x%x, key 0x%x): not handled" % (flags, key))
    return "".join(m for b, m in ((8, "Ctrl+"), (0x10, "Alt+"), (4, "Shift+")) if flags & b) + base


def read_accel(exe, res, menu):
    rid, lang, addr, size, cp = one(res, RT_ACCELERATOR, ACCEL_ID, "accelerator table")
    if size % 8:
        raise ValueError("accelerator table: size %d" % size)
    where = {i["command"]: (q, i) for q in menu["popups"] for i in q["items"] if "command" in i}
    out, seen = [], set()
    for k in range(size // 8):
        flags, key, cmd, pad = struct.unpack("<HHHH", exe.read(addr + 8 * k, 8))
        if pad:
            raise ValueError("accelerator %d: padding word 0x%x" % (k, pad))
        if bool(flags & 0x80) != (k == size // 8 - 1):
            raise ValueError("accelerator %d: the last-entry flag is in the wrong place" % k)
        name = key_name(flags, key)
        if (flags & 0x1C, key) in seen:
            raise ValueError("accelerator %d: key %s is in the table twice" % (k, name))
        seen.add((flags & 0x1C, key))
        e = {"index": k, "address": h(addr + 8 * k), "flags": h(flags), "flags_named": named(flags, AF, name),
             "key": h(key), "key_name": name, "command": cmd}
        if cmd in where:
            q, i = where[cmd]
            e.update(menu=q["label"], menu_item=i["label"], menu_key_text=i["key_text"])
        else:
            e.update(menu=None)
        out.append(e)
    cmds = [e["command"] for e in out]
    if len(set(cmds)) != len(cmds):
        raise ValueError("accelerator table: a command has two keys")
    return {"resource": {"type": "RT_ACCELERATOR (9)", "id": rid, "language": lang, "address": h(addr),
                         "size": size, "code_page": cp},
            "format": "8 bytes an entry: flags word, key word (a virtual-key code when FVIRTKEY is set), command "
                      "word, a zero word. TranslateAcceleratorA takes the first entry whose key and whose Shift, "
                      "Ctrl and Alt flags all equal the keys held, so B and Ctrl+B are different entries; no key "
                      "and no command is in the table twice, so the order decides nothing.",
            "counts": {"entries": len(out), "in_the_menu": sum(1 for e in out if e["menu"]),
                       "not_in_the_menu": sum(1 for e in out if not e["menu"])},
            "entries": out}


def against(menu, acc):
    """The menu's key texts beside the table."""
    by_cmd = {e["command"]: e for e in acc["entries"]}
    same, differ, no_key, plain = [], [], [], []
    for q in menu["popups"]:
        for i in q["items"]:
            if "command" not in i:
                continue
            e = by_cmd.get(i["command"])
            if i["key_text"] is None:
                (plain if e is None else differ).append(
                    i["command"] if e is None else
                    {"command": i["command"], "menu_key_text": None, "table_key": e["key_name"]})
            elif e is None:
                no_key.append({"command": i["command"], "menu": q["label"], "item": i["label"],
                               "menu_key_text": i["key_text"]})
            elif i["key_text"] == e["key_name"]:
                same.append(i["command"])
            else:
                differ.append({"command": i["command"], "menu_key_text": i["key_text"], "table_key": e["key_name"]})
    WHY = {650: "the menu shows + ; the table's key is the numeric keypad's + (virtual key 0x6b), so the main "
                "keyboard's + key does nothing",
           651: "the menu shows - ; the table's key is the numeric keypad's - (virtual key 0x6d)"}
    NOKEY = {160: "Alt+F4 is not in the table: Windows itself turns Alt+F4 into the close command of the "
                  "window menu"}
    for x in differ:
        if x["command"] not in WHY:
            raise ValueError("menu key text and table key differ, no sentence: %r" % x)
        x["note"] = WHY.pop(x["command"])
    for x in no_key:
        if x["command"] not in NOKEY:
            raise ValueError("menu key text without a table entry, no sentence: %r" % x)
        x["note"] = NOKEY.pop(x["command"])
    if WHY or NOKEY:
        raise ValueError("sentences no longer needed: %s" % (sorted(WHY) + sorted(NOKEY)))
    return {"note": "Windows does not read a menu's key text: it is only drawn. The keys work through the table.",
            "counts": {"same_wording": len(same), "different_wording": len(differ),
                       "key_text_without_a_table_entry": len(no_key), "items_without_a_key": len(plain),
                       "table_entries_without_a_menu_item": acc["counts"]["not_in_the_menu"]},
            "same_wording": same, "different_wording": differ, "key_text_without_a_table_entry": no_key,
            "items_without_a_key": plain,
            "table_entries_without_a_menu_item": [{"key": e["key_name"], "command": e["command"]}
                                                  for e in acc["entries"] if not e["menu"]]}


def loading(exe):
    slots, stubs = imports(exe)
    fx = fixups(exe)
    names = sorted(n.split("!")[1] for n in slots.values() if re.search("Menu|Accel", n))
    if names != sorted(LOAD_API + STATE_API):
        raise ValueError("menu and accelerator imports: %s" % names)
    stub, api = {}, []
    for name in LOAD_API + STATE_API:
        st = [a for a, n in stubs.items() if n == "USER32.DLL!" + name]
        sl = [a for a, n in slots.items() if n == "USER32.DLL!" + name]
        if len(st) != 1 or len(sl) != 1:
            raise ValueError("%s: %d stubs, %d slots" % (name, len(st), len(sl)))
        # the slot's address is held only by the stub, and the stub is reached only by E8 calls
        held = sorted(a for a in fx if struct.unpack("<I", exe.read(a, 4))[0] == sl[0])
        if held != [st[0] + 2]:
            raise ValueError("%s: slot 0x%x is held at %s" % (name, sl[0], [h(a) for a in held]))
        if any(struct.unpack("<I", exe.read(a, 4))[0] == st[0] for a in fx):
            raise ValueError("%s: the stub's address is stored somewhere" % name)
        stub[name] = st[0]
        cs = calls_of(exe, st[0])
        api.append({"import": "USER32.DLL!" + name, "slot": h(sl[0]), "stub": h(st[0]), "calls": len(cs),
                    "read_in": "loading.calls" if name in LOAD_API else "step 2 (menu state)"})

    def call(at, name):
        return b"\xe8" + struct.pack("<i", stub[name] - (at + 5))

    push_m = lambda cell: b"\xff\x35" + a32(cell)        # noqa: E731  push dword [cell]
    # (start, bytes before the call, api, bytes after the call, routine, what, when)
    SITES = [
        (0x440D44, b"\x6a\x64" + push_m(INSTANCE), "LoadMenuA", b"\xa3" + a32(MENU_HANDLE), 0x440CE2,
         "LoadMenuA(instance d[0x4dd8bc], 100); the handle goes to 0x4dd8d0",
         "program start, in the start-up routine 0x440ce2 (called once, at 0x442f24), right after the main "
         "window is made; the window is made without a menu and the menu is not attached here"),
        (0x440E03, b"\x68" + a32(ACCEL_ID) + push_m(INSTANCE), "LoadAcceleratorsA", b"\xa3" + a32(ACCEL_HANDLE),
         0x440CE2, "LoadAcceleratorsA(instance d[0x4dd8bc], 400); the handle goes to 0x4dd8c0",
         "program start, later in the same routine"),
        (0x4427A3, push_m(MENU_HANDLE) + push_m(MAIN_WINDOW), "SetMenu", b"", 0x44279A,
         "SetMenu(main window d[0x4dd8c4], menu d[0x4dd8d0]): the menu bar appears",
         "first call of routine 0x44279a, which runs when play begins: called at 0x4430f3 for a new game and "
         "at 0x43877d in the load routine 0x438579 after a save has been read"),
        (0x440FFC, b"\x6a\x00" + push_m(MAIN_WINDOW), "SetMenu", b"", 0x440FAC,
         "SetMenu(main window d[0x4dd8c4], 0): the menu bar is taken off; the menu itself is kept",
         "routine 0x440fac, which closes a game: called at 0x443423 after a game ends, at 0x438720 in the "
         "load routine 0x438579 (the game in play is closed before the save is read) and at 0x441088 in the "
         "program exit routine; skipped when the main window handle 0x4dd8c4 is 0 (cmp, je at 0x440ff3)"),
        (0x4410CB, push_m(MENU_HANDLE), "DestroyMenu", b"\x33\xc0\xa3" + a32(MENU_HANDLE), 0x441073,
         "DestroyMenu(d[0x4dd8d0]), then 0x4dd8d0 = 0",
         "program exit routine 0x441073 (called at 0x44345b); skipped when 0x4dd8d0 is 0 (cmp, je at "
         "0x4410c2). The key table is not freed by the program"),
        (0x4412AB, b"\x8d\x45\xdc\x50" + push_m(ACCEL_HANDLE) + push_m(MAIN_WINDOW), "TranslateAcceleratorA",
         b"\x85\xc0\x75\x12\x8d\x45\xdc\x50", 0x4411B8,
         "TranslateAcceleratorA(main window d[0x4dd8c4], table d[0x4dd8c0], the message at ebp-0x24); a result "
         "other than 0 skips TranslateMessage and DispatchMessageA for this message",
         "the message pump 0x4411b8, for each message it takes that IsDialogMessageA did not use and that is "
         "not message 0x15; the only place where the key table is used, so a key of the table works wherever "
         "this pump runs and becomes a WM_COMMAND of the main window with the command number"),
    ]
    # the main window is made with no menu: CreateWindowExA gets lpParam 0, the instance, hMenu 0, parent 0;
    # its class record is cleared (0x28 bytes) and +0x20, the menu name, is not written before RegisterClassA
    check_bytes(exe, 0x440CE9, bytes([0x6A, 0]) + push_m(INSTANCE) + bytes([0x6A, 0, 0x6A, 0]),
                "last arguments of the main window's CreateWindowExA")
    reg = exe.read(0x4408EF, 0x44093E - 0x4408EF)
    if bytes([0xC7, 0x43, 0x20]) in reg or bytes([0x89, 0x43, 0x20]) in reg or bytes([0x89, 0x73, 0x20]) in reg:
        raise ValueError("the main window class gets a menu name")
    calls, used = [], {}
    for start, before, name, after, routine, what, when in SITES:
        at = start + len(before)
        check_bytes(exe, start, before + call(at, name) + after, "%s call" % name)
        if routine_of(exe, at) != routine:
            raise ValueError("%s call at 0x%x: routine 0x%x" % (name, at, routine_of(exe, at)))
        used.setdefault(name, []).append(at)
        calls.append({"call": h(at), "import": name, "routine": h(routine), "does": what, "when": when})
    for name in LOAD_API:
        if sorted(used[name]) != calls_of(exe, stub[name]):
            raise ValueError("%s: calls %s" % (name, [h(a) for a in calls_of(exe, stub[name])]))
    for a in api:
        if a["read_in"] != "loading.calls":
            a["call_addresses"] = [h(c) for c in calls_of(exe, stub[a["import"].split("!")[1]])]

    def holders(cell):
        out = []
        for a in sorted(x for x in fx if struct.unpack("<I", exe.read(x, 4))[0] == cell):
            lead = exe.read(a - 2, 2)
            if lead == b"\xff\x35":
                form, ins = "push dword [cell]", a - 2
            elif lead[1:] == b"\xa3":
                form, ins = "mov [cell],eax", a - 1
            elif lead == b"\x83\x3d":
                form, ins = "cmp dword [cell],imm8", a - 2
            elif lead[1] == 0xBE and exe.read(a + 4, 1) != b"":
                # the cell's address goes into esi; the routine then reads the handle as [esi]
                form, ins = "mov esi,cell (the handle is then read as [esi])", a - 1
            else:
                raise ValueError("0x%x holds 0x%x in an instruction form not listed (%s)" % (a, cell, lead.hex()))
            out.append({"instruction": h(ins), "form": form, "routine": h(routine_of(exe, ins))})
        return out

    hm, ha = holders(MENU_HANDLE), holders(ACCEL_HANDLE)
    if [x["instruction"] for x in ha] != ["0x440e13", "0x4412af", "0x441aa5"]:
        raise ValueError("key-table handle 0x4dd8c0 is held at %s" % [x["instruction"] for x in ha])
    # the third holder hands the table to the network library
    check_bytes(exe, 0x441A9F, push_m(0x47FB44) + push_m(ACCEL_HANDLE) + push_m(MAIN_WINDOW) + bytes([0x68])
                + a32(0x4DD920), "arguments of NetInitDLLPtrs")
    check_bytes(exe, 0x441AC5, bytes([0x8D, 0x45, 0xFC, 0x50, 0xFF, 0x15]) + a32(0x574910), "NetInitDLLPtrs call")
    if 0x441AC5 + 6 not in fx or routine_of(exe, 0x441AA5) != 0x44195C:
        raise ValueError("NetInitDLLPtrs call")
    network = {"call": "0x441ac9", "routine": "0x44195c", "function_pointer": "0x574910",
               "function": "NetInitDLLPtrs (DLNET.DLL, or DLNETNT.DLL when 0x4d1c8c is 2; strings.json "
                           "dll_function_names)",
               "argument": "the 7th of 10 arguments is the key-table handle d[0x4dd8c0], pushed at 0x441aa5; the "
                           "6th is the main window d[0x4dd8c4]",
               "when": "ResetVariables 0x44195c, before each new game and at the start of loading a save "
                       "(called at 0x4430b6 and 0x43862f)",
               "note": "Both libraries import TranslateAcceleratorA (their import names were read in session "
                       "88), so the library's own message loop can turn the table's keys into commands while "
                       "it waits; what it does with the table is in the library, not in the exe, and belongs "
                       "with the network transport."}
    return {"notes": [
                "The exe imports eight menu and key-table functions and no other: nothing adds, changes or removes "
                "a menu item, reads the menu back, or shows a pop-up menu, so the bar always holds exactly the "
                "items of resource 100.",
                "The main window (class XenoMainWnd, procedure 0x445199) is made at 0x440d1d with no menu and its "
                "class has no menu name (both checked by their bytes), so the bar is on the window only between "
                "the two SetMenu calls below: from the start of play to the close of the game. The setup "
                "screens before the first game and between games have no menu bar.",
                "Every instruction that holds the address of a handle cell is listed (the relocation table says "
                "which dwords are addresses); an instruction form not listed stops the script."],
            "cells": {"instance": h(INSTANCE), "main_window": h(MAIN_WINDOW), "menu_handle": h(MENU_HANDLE),
                      "key_table_handle": h(ACCEL_HANDLE)},
            "api": api, "calls": calls,
            "menu_handle_instructions": hm, "key_table_handle_instructions": ha,
            "key_table_passed_to_network_library": network}


# ---------------------------------------------------------------- step 2: menu state

MF_STATE = {0x0: "MF_ENABLED", 0x1: "MF_GRAYED", 0x8: "MF_CHECKED", 0x400: "MF_BYPOSITION, MF_ENABLED",
            0x401: "MF_BYPOSITION, MF_GRAYED"}
# The routines that hold the calls: start, end, SHA-256 of the bytes (first 16 hex digits), name.
STATE_ROUTINES = [
    (0x444592, 0x444768, "666142b6f72a3621", "menu state at WM_INITMENU"),
    (0x43576F, 0x4357A8, "dca6f5514eb47268", "gray every menu but Map"),
    (0x4357A8, 0x4357DC, "5bb243aeed7c04ff", "enable every menu"),
    (0x435D61, 0x435DA0, "0a7b9ac169ab1c4c", "commands 513 to 518 (Alt+1 to Alt+6)"),
    (0x44D018, 0x44D043, "119b24b21d5d9fa5", "tutorial start (its first part)"),
    (0x44D0F5, 0x44D167, "7f42188485475670", "tutorial end"),
]
# Every call, hand-read: call address -> (import, target, flags, when). target: a command number, a
# list of bar positions, or a text for a computed one; flags: a number, or (value when the condition
# holds, value otherwise). A constant target or flags value must be the push the decoder finds.
REPLAY = "a watched battle is being replayed (0x478f44 not 0)"
STATE_CALLS = {
    0x4445C1: ("CheckMenuItem", "513 + i for i = 0 to 5", 0x8, "i equals the local colony's tax level, the byte at "
               "+0xb of the record d[0x47fa78] (loop 0x4445a7 to 0x4445dc)"),
    0x4445D3: ("CheckMenuItem", "513 + i for i = 0 to 5", 0x0, "i is not the tax level (same loop)"),
    0x4445F7: ("CheckMenuItem", 991, (0x8, 0x0), "the debug flag d[0x4d1d10] is not 0"),
    0x444615: ("CheckMenuItem", 992, (0x8, 0x0), "the debug flag d[0x4d1d14] is not 0"),
    0x444633: ("CheckMenuItem", 993, (0x8, 0x0), "the debug flag d[0x4d1d18] is not 0"),
    0x444651: ("CheckMenuItem", 994, (0x8, 0x0), "the debug flag d[0x4d1d1c] is not 0"),
    0x444672: ("EnableMenuItem", 120, 0x1, "only in a network game (0x4dd928 not 0) when the local player "
               "0x4dd920 is not the host 0x47fab8; otherwise no call"),
    0x444686: ("EnableMenuItem", 110, 0x1, "only while 0x4b4cac is set (started by Mplayer); otherwise no call"),
    0x4446A0: ("EnableMenuItem", 120, 0x1, "only when 0x4b4cac is 0 and the version pointer 0x479338 is not the "
               "full game's function 0x42fdf4 (the limited version); otherwise no call"),
    0x4446AE: ("EnableMenuItem", 130, 0x1, "same condition as the call before it"),
    0x4446CF: ("EnableMenuItem", 630, (0x1, 0x0), REPLAY),
    0x4446E1: ("EnableMenuItem", 640, (0x1, 0x0), REPLAY),
    0x4446F3: ("EnableMenuItem", 650, (0x1, 0x0), REPLAY),
    0x444705: ("EnableMenuItem", 651, (0x1, 0x0), REPLAY),
    0x444717: ("EnableMenuItem", 995, (0x1, 0x0), REPLAY),
    0x444729: ("EnableMenuItem", 405, (0x1, 0x0), REPLAY),
    0x44473B: ("EnableMenuItem", 408, (0x1, 0x0), REPLAY),
    0x44474D: ("EnableMenuItem", 409, (0x1, 0x0), REPLAY),
    0x44475D: ("EnableMenuItem", 350, (0x1, 0x0), REPLAY),
    0x43578F: ("EnableMenuItem", [0, 2, 3, 4, 5, 6, 7, 8, 9], 0x401, "always, for each position 0 to 9 but 1 "
               "(loop 0x43577c to 0x435798); the routine does nothing when the menu handle 0x4dd8d0 is 0"),
    0x4357A0: ("DrawMenuBar", None, None, "after that loop"),
    0x4357C3: ("EnableMenuItem", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], 0x400, "always, for each position 0 to 9 (loop "
               "0x4357b5 to 0x4357cc); the routine does nothing when the menu handle 0x4dd8d0 is 0"),
    0x4357D4: ("DrawMenuBar", None, None, "after that loop"),
    0x435D96: ("CheckMenuItem", "the command number, 513 to 518", 0x8, "always, after the tax level was changed "
               "when it differed (0x445e95(local player, command - 513))"),
    0x44D02D: ("EnableMenuItem", [1, 2, 3, 4, 5], 0x401, "always, for each position 1 to 5 (loop 0x44d01c to "
               "0x44d036)"),
    0x44D03E: ("DrawMenuBar", None, None, "after that loop"),
    0x44D145: ("EnableMenuItem", [1, 2, 3, 4, 5], 0x400, "for each position 1 to 5 (loop 0x44d134 to 0x44d14e), "
               "when the menu handle 0x4dd8d0 is not 0"),
    0x44D15F: ("DrawMenuBar", None, None, "when the main window handle 0x4dd8c4 is not 0"),
}
STATE_CALLERS = {
    0x444592: "the main window procedure 0x445199 at 0x4452cb, for message 0x116 (WM_INITMENU), with the "
              "message's menu handle; the routine does nothing unless that handle is the game's menu d[0x4dd8d0]",
    0x43576F: "the Combat Report 0x4357dc, at 0x435889 and 0x4358e9, before a battle replay",
    0x4357A8: "the Combat Report 0x4357dc, at 0x4358dd and 0x435927, after it",
    0x435D61: "the command switch, at 0x445036, for commands 513 to 518",
    0x44D018: "setup, at 0x43d2f9, when the tutorial is chosen",
    0x44D0F5: "0x43d27f (setup, before the start menu), 0x440fdf (closing a game), 0x44d407 and 0x44dc6d (the "
              "tutorial's own end)",
}

# Machine-readable forms beside the English phrases (Steve's decision of 2026-12-17, REVIEW_QUEUE line 40).
# A form is {"always": true}, {"all": [form, ...]} or {"compare": "==" or "!=", "left": operand, "right": operand};
# an operand is {"value": n}, a named global {"global": address, "name", "type"}, a field of the record a global
# points to {"field_of": global, "offset", "type", "name"}, a routine address {"routine": address, "name"}, a loop
# variable {"loop_variable", "from", "to"} or an argument of the routine {"routine_argument": n, "name"}.
# Hand-read with the phrases; the script stops when an address of a form is not held by an instruction of the
# routine that holds the call (relocation table).
FORM_GLOBALS = {
    0x4DD8D0: ("game menu handle", "u32"), 0x4DD8C4: ("main window handle", "u32"),
    0x47FA78: ("local player record", "ptr"), 0x4D1D10: ("debug flag of command 991", "u32"),
    0x4D1D14: ("debug flag of command 992 (developer see-all switch)", "u32"),
    0x4D1D18: ("debug flag of command 993", "u32"), 0x4D1D1C: ("debug flag of command 994", "u32"),
    0x4DD928: ("network game flag", "u32"), 0x4DD920: ("local player", "u32"), 0x47FAB8: ("host player", "u32"),
    0x4B4CAC: ("MPLAYER mode", "u32"), 0x479338: ("version limits routine", "u32"),
    0x478F44: ("watched battle replay flag", "u32")}
FORM_ROUTINES = {0x42FDF4: "VersionLimitFullGame"}


def _g(a):
    return {"global": h(a), "name": FORM_GLOBALS[a][0], "type": FORM_GLOBALS[a][1]}


def _cmp(left, op, right):
    return {"compare": op, "left": left if isinstance(left, dict) else _g(left),
            "right": right if isinstance(right, dict) else {"value": right}}


ALWAYS = {"always": True}
_MENU_SET = _cmp(MENU_HANDLE, "!=", 0)
_TAX_LOOP = {"loop_variable": "i", "from": 0, "to": 5}
_TAX_LEVEL = {"field_of": _g(0x47FA78), "offset": "0xb", "type": "i8", "name": "tax level"}
_LIMITED = {"all": [_cmp(0x4B4CAC, "==", 0), _cmp(0x479338, "!=", {"routine": h(0x42FDF4),
                                                                    "name": FORM_ROUTINES[0x42FDF4]})]}
_REPLAY_SET = _cmp(0x478F44, "!=", 0)
# call -> {"when_form" or "condition_form": form, "command_form": the computed item, when it is computed}
STATE_FORMS = {
    0x4445C1: {"command_form": dict(_TAX_LOOP, plus=513), "when_form": _cmp(_TAX_LOOP, "==", _TAX_LEVEL)},
    0x4445D3: {"command_form": dict(_TAX_LOOP, plus=513), "when_form": _cmp(_TAX_LOOP, "!=", _TAX_LEVEL)},
    0x4445F7: {"condition_form": _cmp(0x4D1D10, "!=", 0)}, 0x444615: {"condition_form": _cmp(0x4D1D14, "!=", 0)},
    0x444633: {"condition_form": _cmp(0x4D1D18, "!=", 0)}, 0x444651: {"condition_form": _cmp(0x4D1D1C, "!=", 0)},
    0x444672: {"when_form": {"all": [_cmp(0x4DD928, "!=", 0), _cmp(0x4DD920, "!=", _g(0x47FAB8))]}},
    0x444686: {"when_form": _cmp(0x4B4CAC, "!=", 0)},
    0x4446A0: {"when_form": _LIMITED}, 0x4446AE: {"when_form": _LIMITED},
    **{c: {"condition_form": _REPLAY_SET} for c in (0x4446CF, 0x4446E1, 0x4446F3, 0x444705, 0x444717, 0x444729,
                                                    0x44473B, 0x44474D, 0x44475D)},
    0x43578F: {"when_form": _MENU_SET}, 0x4357A0: {"when_form": _MENU_SET},
    0x4357C3: {"when_form": _MENU_SET}, 0x4357D4: {"when_form": _MENU_SET},
    0x435D96: {"when_form": ALWAYS, "command_form": {"routine_argument": 1, "name": "command", "from": 513, "to": 518}},
    0x44D02D: {"when_form": ALWAYS}, 0x44D03E: {"when_form": ALWAYS},
    0x44D145: {"when_form": _MENU_SET}, 0x44D15F: {"when_form": _cmp(MAIN_WINDOW, "!=", 0)}}


def form_addresses(form):
    """Every global and routine address a form names."""
    out = []
    if isinstance(form, dict):
        for k, v in form.items():
            if k in ("global", "routine") and isinstance(v, str):
                out.append(int(v, 16))
            else:
                out += form_addresses(v)
    elif isinstance(form, list):
        for v in form:
            out += form_addresses(v)
    return out


def argument_form(a):
    """The machine-readable form of one argument of a command case's call (read_block's phrases)."""
    if isinstance(a, int):
        return {"value": a}
    if a == "the main window":
        return _g(MAIN_WINDOW)
    if a == "the window":
        return {"switch_argument": 1, "name": "window"}
    m = re.match(r"the command(?: - (\d+))?$", a)
    if m:
        return dict({"switch_argument": 2, "name": "command", "part": "low 16 bits"},
                    **({"plus": -int(m.group(1))} if m.group(1) else {}))
    raise ValueError("argument %r has no machine-readable form" % a)


def pushes_before(exe, call, n):
    """The n pushes right before a call, last pushed first: a number, or a register / cell name."""
    out, a = [], call
    for _ in range(n):
        b6, b5, b2, b1 = exe.read(a - 6, 6), exe.read(a - 5, 5), exe.read(a - 2, 2), exe.read(a - 1, 1)
        if b6[:2] == bytes([0xFF, 0x35]):
            out.append("d[0x%x]" % struct.unpack("<I", b6[2:])[0])
            a -= 6
        elif b5[0] == 0x68 and b2[0] != 0x6A:
            out.append(struct.unpack("<I", b5[1:])[0])
            a -= 5
        elif b2 == bytes([0xFF, 0x36]):
            out.append("d[esi]")
            a -= 2
        elif b2[0] == 0x6A:
            out.append(b2[1])
            a -= 2
        elif b1[0] in (0x50, 0x53):
            out.append("eax" if b1[0] == 0x50 else "ebx")
            a -= 1
            if exe.read(a - 6, 2) in (bytes([0x8D, 0x83]), bytes([0x81, 0xC3])):
                a -= 6          # lea eax,[ebx+imm32] / add ebx,imm32: the register was worked out just before
        else:
            raise ValueError("call 0x%x: push form not listed before 0x%x" % (call, a))
    return out


def menu_state(exe, menu):
    slots, stubs = imports(exe)
    stub = {n.split("!")[1]: a for a, n in stubs.items() if n.split("!")[1] in STATE_API}
    labels = {i["command"]: (q["label"], i["label"].rstrip()) for q in menu["popups"] for i in q["items"]
              if "command" in i}
    bar = [q["label"] for q in menu["popups"]]
    routines = []
    for start, end, sha, name in STATE_ROUTINES:
        got = hashlib.sha256(exe.read(start, end - start)).hexdigest()[:16]
        if got != sha:
            raise ValueError("routine 0x%x to 0x%x: SHA-256 %s, expected %s" % (start, end, got, sha))
        if exe.read(start, 3) != bytes([0x55, 0x8B, 0xEC]):
            raise ValueError("0x%x is not a routine start" % start)
        routines.append({"routine": h(start), "end": h(end), "what": name, "called_from": STATE_CALLERS[start],
                         "calls": []})
    found = {}
    for name in STATE_API:
        for c in calls_of(exe, stub[name]):
            found[c] = name
    fx = fixups(exe)
    if sorted(STATE_FORMS) != sorted(STATE_CALLS):
        raise ValueError("menu state calls without a form: %s" % [h(c) for c in sorted(set(STATE_CALLS) ^ set(STATE_FORMS))])
    if sorted(found) != sorted(STATE_CALLS):
        raise ValueError("menu state calls: %s not listed, %s listed and not found" % (
            [h(c) for c in sorted(set(found) - set(STATE_CALLS))], [h(c) for c in sorted(set(STATE_CALLS) - set(found))]))
    by_item, by_pos = {}, {}
    for call in sorted(STATE_CALLS):
        name, target, flags, when = STATE_CALLS[call]
        if found[call] != name:
            raise ValueError("call 0x%x is %s" % (call, found[call]))
        R = [r for r, (start, end, _, _) in zip(routines, STATE_ROUTINES) if start <= call < end]
        if len(R) != 1:
            raise ValueError("call 0x%x is in no listed routine" % call)
        e = {"call": h(call), "import": name}
        forms = STATE_FORMS[call]
        r_start, r_end = next((s, x) for s, x, _, _ in STATE_ROUTINES if s <= call < x)
        held = {struct.unpack("<I", exe.read(x, 4))[0] for x in fx if r_start <= x < r_end}
        for a in form_addresses(forms):
            if a not in held:
                raise ValueError("call 0x%x: the form names 0x%x, which no instruction of its routine holds" % (call, a))
        if name == "DrawMenuBar":
            if pushes_before(exe, call, 1) != ["d[0x%x]" % MAIN_WINDOW]:
                raise ValueError("DrawMenuBar at 0x%x: argument" % call)
            e.update(does="redraws the main window's menu bar", when=when, **forms)
            R[0]["calls"].append(e)
            continue
        hmenu, item, fl = pushes_before(exe, call, 3)
        if hmenu not in ("d[esi]", "d[0x%x]" % MENU_HANDLE):
            raise ValueError("call 0x%x: menu argument %s" % (call, hmenu))
        if isinstance(target, int) and item != target:
            raise ValueError("call 0x%x: item %r, listed %r" % (call, item, target))
        if not isinstance(target, int) and item not in ("eax", "ebx"):
            raise ValueError("call 0x%x: item %r is a constant, listed as computed" % (call, item))
        if isinstance(flags, int) and fl != flags:
            raise ValueError("call 0x%x: flags %r, listed 0x%x" % (call, fl, flags))
        if isinstance(flags, tuple) and fl not in ("eax", "ebx"):
            raise ValueError("call 0x%x: flags %r are a constant, listed as computed" % (call, fl))
        if isinstance(target, list):
            e.update(by="position on the bar", positions=target,
                     menus=[bar[k] for k in target if k < len(bar)],
                     positions_without_a_menu=[k for k in target if k >= len(bar)])
        elif isinstance(target, int):
            e.update(by="command", command=target, in_menu=target in labels)
            if target in labels:
                e.update(item="%s > %s" % labels[target])
        else:
            e.update(by="command", command=target, in_menu=False)
        if isinstance(flags, tuple):
            e.update(flags_when_true=h(flags[0]), flags_named_when_true=MF_STATE[flags[0]],
                     flags_otherwise=h(flags[1]), flags_named_otherwise=MF_STATE[flags[1]], condition=when)
        else:
            e.update(flags=h(flags), flags_named=MF_STATE[flags], when=when)
        if ("condition_form" in forms) != isinstance(flags, tuple) or ("command_form" in forms) != (
                not isinstance(target, (int, list))):
            raise ValueError("call 0x%x: forms %s do not fit the call" % (call, sorted(forms)))
        e.update(forms)
        R[0]["calls"].append(e)
        if isinstance(target, list):
            for k in target:
                by_pos.setdefault(k, []).append((call, flags))
        elif isinstance(target, int):
            by_item.setdefault(target, []).append((call, flags))
    # per item: can it be grayed, and does anything enable it again?
    items = []
    for cmd in sorted(by_item):
        if cmd not in labels:
            continue
        uses = by_item[cmd]
        grayed = [h(c) for c, f in uses if (f if isinstance(f, int) else f[0]) & 1]
        enabled = [h(c) for c, f in uses if isinstance(f, tuple) and not f[1] & 1]
        items.append({"command": cmd, "item": "%s > %s" % labels[cmd], "grayed_by": grayed, "enabled_by": enabled,
                      "stays_grayed": not enabled})
    never = sorted(c for c in labels if c not in by_item)
    absent = sorted({c for c in by_item if c not in labels} | set(range(513, 519)))
    if absent != [513, 514, 515, 516, 517, 518, 991, 992, 993, 994]:
        raise ValueError("commands of state calls that are not menu items: %s" % absent)
    if [x["command"] for x in items if x["stays_grayed"]] != [110, 120, 130]:
        raise ValueError("items grayed and never enabled: %s" % [x["command"] for x in items if x["stays_grayed"]])
    positions = []
    for k in sorted(by_pos):
        positions.append({"position": k, "menu": bar[k] if k < len(bar) else None,
                          "grayed_by": [h(c) for c, f in by_pos[k] if f & 1],
                          "enabled_by": [h(c) for c, f in by_pos[k] if not f & 1]})
    return {"notes": [
                "EnableMenuItem(menu, item, flags): flags 1 grays the item, 0 enables it; with 0x400 the item is a "
                "position on the bar (0 File, 1 Map, 2 Reports, 3 Diplomacy, 4 Taxes, 5 Help), which grays or "
                "enables a whole menu, and DrawMenuBar then redraws the bar. CheckMenuItem(menu, item, flags): "
                "flags 8 puts a check mark beside the item, 0 takes it away.",
                "Items are grayed and checked in the menu loaded at program start, which lives until the program "
                "ends, so a state lasts until a call changes it. New Game (110), Load Game (120) and Save Game "
                "(130) are only ever grayed: no call enables them, so once one of them has been grayed (Load Game "
                "for a player who is not the host of a network game) it stays grayed in every later game of the "
                "same program run. 0x4b4cac is set once, at program start (0x442e35 or 0x442e43). The version "
                "pointer 0x479338 can only go from the limited function to the full one (stores at 0x42fee1 and, "
                "when a network host's setup data says so, 0x446620), so Load Game and Save Game, once grayed "
                "under the limited version, also stay grayed after that. In this exe the case does not arise: the "
                "start-up sets the full version (0x4407fc), and the only store of the limited one, 0x42fd2c, is in "
                "0x42fc40, which nothing calls.",
                "The nine Map items of the replay condition are set both ways on every WM_INITMENU. Show Flat "
                "Buildings (412) and every item of Reports, Diplomacy, Taxes and Help are never grayed one by one.",
                "Commands 513 to 518 and 991 to 994 are not items of menu 100 and nothing adds items, so the seven "
                "CheckMenuItem calls change nothing that can be seen (CheckMenuItem fails for an item that is not "
                "there).",
                "The loops by position run to 9 but the bar has six menus: positions 6 to 9 name nothing "
                "(EnableMenuItem fails for them). The enable-all routine 0x4357a8 does not look at the tutorial "
                "flag: a Combat Report replay during the tutorial would enable the five menus the tutorial "
                "grayed.",
                "Windows sends WM_INITMENU when the bar is opened with the mouse or the keyboard; Microsoft's "
                "description of TranslateAcceleratorA says it is also sent before a key's command when that "
                "command is a menu item, and that no command is sent for a key whose menu item is disabled or "
                "grayed. That is the behaviour of Windows, not of the exe.",
                "when_form, condition_form and command_form give the phrases when, condition and command in a "
                "machine-readable form: {\"always\": true}, {\"all\": [form, ...]} or {\"compare\": \"==\" or "
                "\"!=\", \"left\", \"right\"}, whose operands are {\"value\": n}, a named global {\"global\": "
                "address, \"name\", \"type\"}, a field of the record a global points to {\"field_of\", \"offset\", "
                "\"type\", \"name\"}, a routine address {\"routine\", \"name\"}, a loop variable {\"loop_variable\", "
                "\"from\", \"to\"} (command_form adds \"plus\") or an argument of the routine {\"routine_argument\", "
                "\"name\"}. Every global and routine a form names is held by an instruction of the routine that "
                "makes the call."],
            "counts": {"EnableMenuItem": sum(1 for v in STATE_CALLS.values() if v[0] == "EnableMenuItem"),
                       "CheckMenuItem": sum(1 for v in STATE_CALLS.values() if v[0] == "CheckMenuItem"),
                       "DrawMenuBar": sum(1 for v in STATE_CALLS.values() if v[0] == "DrawMenuBar"),
                       "routines": len(routines), "items_grayed_one_by_one": len(items),
                       "items_never_grayed_one_by_one": len(never)},
            "routines": routines, "by_item": items, "items_never_grayed_one_by_one": never,
            "commands_that_are_not_menu_items": absent, "by_position": positions}


# ---------------------------------------------------------------- step 3: commands

MAIN_PROC, CMD_SWITCH, CMD_EXIT, CMD_DEBUG_ONLY = 0x445199, 0x444B09, 0x445176, 0x445128
VIEW, VERSION, FULL = 0x47FA9C, 0x479338, 0x42FDF4
WM = {0x1: "WM_CREATE", 0x2: "WM_DESTROY", 0x5: "WM_SIZE", 0x6: "WM_ACTIVATE", 0x10: "WM_CLOSE",
      0x14: "WM_ERASEBKGND", 0x1C: "WM_ACTIVATEAPP", 0x111: "WM_COMMAND", 0x113: "WM_TIMER",
      0x116: "WM_INITMENU", 0x30F: "WM_QUERYNEWPALETTE", 0x311: "WM_PALETTECHANGED",
      0x7B0: "0x7b0 (the program's own message)"}
# The main window's message switch, hand-read from 0x445199 to 0x4452fa and checked by its hash:
# message -> (block, routine called, arguments, value returned).
MAIN_MESSAGES = {
    0x1: (0x44525D, 0x444374, "window", 0), 0x2: (0x44526A, 0x444389, "window", 0),
    0x5: (0x445280, 0x44455B, "window, wParam, lParam", 0), 0x6: (0x4452BF, 0x44452D, "wParam, lParam", 0),
    0x10: (0x445277, 0x4443B5, "", 0), 0x14: (0x4452D4, 0x444768, "window, wParam", 1),
    0x1C: (0x4452B4, 0x4444F4, "wParam, lParam", 0), 0x111: (0x44528C, 0x444B09, "window, wParam", 0),
    0x113: (0x445297, 0x444445, "", 0), 0x116: (0x4452CA, 0x444592, "wParam", 0),
    0x30F: (0x4452AB, 0x4444A4, "", 0), 0x311: (0x4452A0, 0x444547, "window, wParam", 0),
    0x7B0: (0x4452E2, 0x44517B, "", 1)}
MAIN_PROC_SHA = "533ac8929e48f54c"
VIEWS = {0: "the world view", 1: "the settlement view", 2: "the battle view"}
# What each case is, in a few words; the rule is in the spec paragraph named.
CMD_WHAT = {
    110: ("New Game", "F37.1"), 120: ("Load Game", "F37.1"), 130: ("Save Game", "F37.1"),
    140: ("About Deadlock, dialog 10000", "F37.1"), 150: ("Personal Settings, dialog 13100", "F37.1"),
    151: ("Message Filter, dialog 14500", "F37.1"), 160: ("Exit to Windows", "F37.1"),
    310: ("Contact Skirineen (black market)", "F37.1"), 350: ("End Turn", "F37.1"),
    351: ("Global Production, dialog 13700", "F37.1"), 352: ("Budget Allocation, dialog 14200", "F37.1"),
    401: ("scroll the map (401 to 404: the argument is the command - 401)", "F37.1"),
    405: ("View Stats Bar", "F37.1"), 406: ("Page Up", "F37.1"), 407: ("Page Down", "F37.1"),
    408: ("Change Borders", "F37.1"), 409: ("Center on Territory", "F37.1"),
    410: ("cancel the mouse mode", "F37.1"), 411: ("Disband Unit", "F37.1"),
    412: ("Show Flat Buildings", "F37.1"), 413: ("Send Insult (canned message 35)", "F37.1"),
    414: ("Send Threat (36)", "F37.1"), 415: ("Send Brag (37)", "F37.1"), 416: ("Send Complaint (38)", "F37.1"),
    510: ("Set Tax Rates, dialog 11000", "F37.1"),
    513: ("tax level 0 to 5 (513 to 518: the argument is the command)", "F37.1"),
    540: ("Research Report, dialog 10250", "F37.1"), 610: ("next unit of the same category", "F37.8"),
    630: ("Next Territory", "F37.1"), 640: ("Previous Territory", "F37.1"),
    650: ("Zoom In to Settlement", "F37.1"), 651: ("Zoom Out from Settlement", "F37.1"),
    801: ("Combat Report", "F37.1"), 802: ("Empire Stats Report, dialog 13400", "F37.1"),
    803: ("Events Report, dialog 10100", "F37.1"), 804: ("Send Message, dialog 13600", "F37.1"),
    806: ("the line 'Not Implemented Yet' in DEBUG.TXT (no box)", "F37.1"), 807: ("arm Demolish", "F37.1"),
    813: ("View Game Options, dialog 18000", "F37.1"), 900: ("Help: Contents", "F37.1"),
    901: ("Help topic", "F37.1"), 902: ("Help topic", "F37.1"), 903: ("Help topic", "F37.1"),
    904: ("Help topic", "F37.1"), 905: ("Help topic", "F37.1"), 906: ("Help topic", "F37.1"),
    907: ("Help topic", "F37.1"), 908: ("Help topic", "F37.1"), 909: ("Help topic", "F37.1"),
    910: ("Help topic", "F37.1"), 911: ("Help topic", "F37.1"), 912: ("Help topic", "F37.1"),
    961: ("Command Code Input", "F37.8"), 962: ("the FRODO code's routine", "F37.8"),
    963: ("the GHOTI code's routine", "F37.8"), 990: ("debug: display and memory figures", "F37.1"),
    991: ("debug flag 0 (0x4d1d10)", "F37.1"), 992: ("debug flag 1 (0x4d1d14)", "F37.1"),
    993: ("debug flag 2 (0x4d1d18)", "F37.1"), 994: ("debug flag 3 (0x4d1d1c)", "F37.1"),
    995: ("Top-down World", "F37.1")}
# The one block that is more than tests and calls, hand-read; its bytes are checked.
LOAD_BLOCK = (0x444DD9, 0x444E30, "1c07e66b06c37805",
              "only in the full version (d[0x479338] == 0x42fdf4): DialogBoxParamA(10500, parent the main window, "
              "proc 0x45a4ed) at 0x444e02; answer 7 (No): the load 0x4387fc; answer 1 (Yes): the save "
              "0x43846e(0, 1), then the load when the save returned other than 0; any other answer: nothing")
# Every place where the code holds the dword 0x111, by the two bytes before it.
WMC_COMPARE = {"3d": "cmp eax,0x111", "2d": "sub eax,0x111", "81eb": "sub ebx,0x111"}
WMC_NOT_A_MESSAGE = {0x42EC2F: "je with the displacement 0x111", 0x417AF6: "jne with the displacement 0x111",
                     0x43BD5A: "add esi,0x111", 0x452D9D: "add esi,0x111", 0x455D17: "jmp with a displacement "
                     "that holds the bytes"}
WMC_PUSHES = {0x43D455: "setup state 4 calls the dialog procedure 0x45b0fc itself with (main window, 0x111, 15, 0): "
                        "a direct call of that procedure, not a message to the main window (dialogs.json)",
              0x45EF92: "PostMessageA of command 1 to a dialog (dialogs.json)"}


STANDARD_CLASSES = {"SCROLLBAR": "a Windows scroll bar: it sends its parent WM_HSCROLL or WM_VSCROLL, never "
                                 "WM_COMMAND"}


def window_classes(exe):
    """[(class name address, name, procedure)] from the seven RegisterClassA calls of 0x4408e1."""
    slots, stubs = imports(exe)
    reg = [a for a, n in stubs.items() if n.endswith("!RegisterClassA")][0]
    calls = calls_of(exe, reg)
    fx = fixups(exe)
    out, lo = [], 0x4408EF
    for c in calls:
        blk = exe.read(lo, c - lo)
        k, j = blk.rfind(bytes([0xC7, 0x43, 0x24])), blk.rfind(bytes([0xC7, 0x43, 0x04]))
        if k < 0 or j < 0 or lo + k + 3 not in fx or lo + j + 3 not in fx:
            raise ValueError("RegisterClassA at 0x%x: name or procedure store not found" % c)
        name, proc = struct.unpack_from("<I", blk, k + 3)[0], struct.unpack_from("<I", blk, j + 3)[0]
        out.append((name, exe.cstr(name), proc, c))
        lo = c + 5
    return out


FORWARD_ROUTINE = 0x426054                        # push ebp at 0x426054, ret 0x10 at 0x4260eb; next routine 0x4260ee


def unused_routine(exe, start, inside):
    """Stops unless `inside` lies in the routine at `start` and nothing reaches that routine: no E8 call or E9 jump
    in the code section has it as its target and no dword of the relocation table holds its address."""
    from computer_players import fixups
    va, _, raw, rsize = exe.secs[0]
    d = exe.data
    o = exe.off(start)
    if d[o:o + 3] != bytes([0x55, 0x8B, 0xEC]) or d.rfind(bytes([0x55, 0x8B, 0xEC]), raw, exe.off(inside)) != o:
        raise ValueError("0x%x is not in a routine that starts at 0x%x" % (inside, start))
    for q in range(raw, raw + rsize - 4):
        if d[q] in (0xE8, 0xE9) and va + (q - raw) + 5 + struct.unpack_from("<i", d, q + 1)[0] == start:
            raise ValueError("0x%x is reached from 0x%x: not an unused routine" % (start, va + q - raw))
    for f in fixups(exe):
        try:
            if struct.unpack("<I", exe.read(f, 4))[0] == start:
                raise ValueError("0x%x is held at 0x%x: not an unused routine" % (start, f))
        except ValueError as e:
            if "unused" in str(e):
                raise


def main_window(exe):
    slots, stubs = imports(exe)
    got = hashlib.sha256(exe.read(MAIN_PROC, 0x4452FD - MAIN_PROC)).hexdigest()[:16]
    if got != MAIN_PROC_SHA:
        raise ValueError("main window procedure: SHA-256 %s" % got)
    classes = window_classes(exe)
    if len(classes) != 7 or classes[0][1:3] != ("XenoMainWnd", MAIN_PROC):
        raise ValueError("window classes: %r" % classes)
    msgs = []
    for m in sorted(MAIN_MESSAGES):
        block, routine, args, ret = MAIN_MESSAGES[m]
        # the block ends with the call of the routine
        blk = exe.read(block, 12)
        k = blk.find(b"\xe8")
        while k >= 0 and block + k + 5 + struct.unpack_from("<i", blk, k + 1)[0] != routine:
            k = blk.find(b"\xe8", k + 1)
        if k < 0:
            raise ValueError("main window message 0x%x: block 0x%x does not call 0x%x" % (m, block, routine))
        msgs.append({"message": h(m), "name": WM[m], "block": h(block), "calls": h(routine), "arguments": args,
                     "returns": ret})
    cw = [a for a, n in stubs.items() if n.endswith("!CreateWindowExA")][0]
    made, names = [], {c[1] for c in classes}
    for c in calls_of(exe, cw):
        b = exe.read(c - 7, 7)
        if b[0] != 0x68 or b[5] != 0x6A:
            raise ValueError("CreateWindowExA at 0x%x: class push not found" % c)
        cls = struct.unpack_from("<I", b, 1)[0]
        std = exe.cstr(cls)             # by its text: XenoWinG is pushed from a second copy of the name
        if std in names:
            made.append({"call": h(c), "class": std, "class_name_address": h(cls), "extended_style": b[6]})
            continue
        if std not in STANDARD_CLASSES:
            raise ValueError("CreateWindowExA at 0x%x: class %r is not listed" % (c, std))
        made.append({"call": h(c), "class": std, "extended_style": b[6], "standard_class": STANDARD_CLASSES[std]})
    return {"notes": [
                "The main window's procedure handles thirteen messages and passes every other one to "
                "DefWindowProcA: it has no case for a key or a mouse message. Keys reach it only as commands, "
                "through the key table.",
                "Every CreateWindowExA call names one of the program's seven classes, but for two that make a "
                "Windows scroll bar. A scroll bar reports with WM_HSCROLL or WM_VSCROLL, so no window of a "
                "standard control class (button, edit, list) sends WM_COMMAND to its parent."],
            "procedure": h(MAIN_PROC), "class": "XenoMainWnd",
            "classes": [{"name": n, "name_address": h(a), "procedure": h(pr), "registered_at": h(c)}
                        for a, n, pr, c in classes],
            "messages": msgs, "windows_made": made}


def message_calls(exe):
    """The message number of every SendMessageA and PostMessageA call, read from the pushes before the call."""
    slots, stubs = imports(exe)
    d, out = exe.data, {}
    for name in ("SendMessageA", "PostMessageA"):
        st = [a for a, n in stubs.items() if n.endswith("!" + name)]
        if len(st) != 1:
            raise ValueError("%s: %d stubs" % (name, len(st)))
        counts, forwarded = {}, []
        for c in calls_of(exe, st[0]):
            o = exe.off(c)
            if c == 0x441312:
                # the window is the result of GetDlgItem; the message was pushed before that call's arguments
                check_bytes(exe, 0x441302, bytes.fromhex("68f40000000fb7c75053e8"), "message of the call at 0x441312")
                counts[0xF4] = counts.get(0xF4, 0) + 1
                continue
            # the window: push dword [cell], push dword [ebp+x], push register
            if d[o - 6:o - 4] == bytes([0xFF, 0x35]):
                o, win = o - 6, "d[0x%x]" % struct.unpack_from("<I", d, o - 4)[0]
            elif d[o - 3:o - 1] == bytes([0xFF, 0x75]):
                o, win = o - 3, "a local or argument"
            elif 0x50 <= d[o - 1] <= 0x57:
                o, win = o - 1, "a register"
            elif d[o - 2:o] == bytes([0x6A, 0]) and d[o - 4:o - 2] == bytes([0x6A, 0x12]):
                o, win = o - 2, "no window (WM_QUIT to the thread's queue)"
            else:
                raise ValueError("%s at 0x%x: window push not a listed form" % (name, c))
            # the message: push imm32, push imm8, push edi
            if d[o - 5] == 0x68 and d[o - 2] != 0x6A:
                msg = struct.unpack_from("<I", d, o - 4)[0]
            elif d[o - 2] == 0x6A:
                msg = d[o - 1]
            elif d[o - 1] == 0x57 and c in (0x4260A1, 0x4260E0):
                unused_routine(exe, FORWARD_ROUTINE, c)
                forwarded.append({"call": h(c), "to": win, "routine": h(FORWARD_ROUTINE),
                                  "note": "the message the routine itself received, "
                                  "passed on to the speed bar window (0x4dd8c8) or the background window "
                                  "(0x4dd8cc), never to the main window; the routine (0x426054 to 0x4260ee: "
                                  "it maps the position in lParam from its window to each of the two windows "
                                  "with MapWindowPoints and posts the message to both) is unused: the code has "
                                  "no call or jump to it and no relocated dword holds its address"})
                continue
            else:
                raise ValueError("%s at 0x%x: message push not a listed form" % (name, c))
            if msg == 0x111 and c != 0x45EF9A:
                raise ValueError("%s at 0x%x sends WM_COMMAND" % (name, c))
            counts[msg] = counts.get(msg, 0) + 1
        out[name] = {"calls": len(calls_of(exe, st[0])),
                     "by_message": {h(m): n for m, n in sorted(counts.items())}, "message_passed_on": forwarded}
    for name in slots.values():
        if re.search("CallWindowProc|SendNotifyMessage|PostThreadMessage|SendMessageTimeout|SendMessageCallback",
                     name):
            raise ValueError("import %s can deliver a message: not handled" % name)
    fx = fixups(exe)
    held = sorted(a for a in fx if struct.unpack("<I", exe.read(a, 4))[0] == MAIN_PROC)
    if held != [0x440933] or calls_of(exe, MAIN_PROC):
        raise ValueError("main window procedure 0x445199 is held at %s" % [h(a) for a in held])
    return out


def wm_command_sites(exe):
    va, _, raw, rsize = exe.secs[0]
    d, pat, o = exe.data, bytes([0x11, 1, 0, 0]), raw
    compares, pushes = [], []
    while True:
        o = d.find(pat, o, raw + rsize)
        if o < 0:
            break
        a = va + o - raw
        two, one = d[o - 2:o].hex(), d[o - 1:o].hex()
        if a - 2 in WMC_NOT_A_MESSAGE or a - 1 in WMC_NOT_A_MESSAGE:
            pass
        elif one == "68":
            if a - 1 not in WMC_PUSHES:
                raise ValueError("push 0x111 at 0x%x is not listed" % (a - 1))
            pushes.append({"instruction": h(a - 1), "what": WMC_PUSHES[a - 1]})
        elif two in WMC_COMPARE:
            compares.append(a - 2)
        elif one in WMC_COMPARE:
            compares.append(a - 1)
        else:
            raise ValueError("0x111 at 0x%x after bytes %s: form not listed" % (a, two))
        o += 1
    if len(pushes) != len(WMC_PUSHES):
        raise ValueError("push 0x111 sites: %d" % len(pushes))
    return {"note": "Every place where the code section holds the dword 0x111. A message number that is sent "
                    "is pushed; it is pushed in two places only, and neither is a message to the main window. "
                    "No instruction loads 0x111 into a register. So a WM_COMMAND reaches the main window only "
                    "from Windows itself: a menu item chosen, or a key of table 400 (TranslateAcceleratorA).",
            "pushed": pushes, "compared_in_message_switches": len(compares),
            "message_calls_note": "Every SendMessageA and PostMessageA call with its message number, read from the "
                                  "push before the window argument: the only 0x111 is the PostMessageA at 0x45ef9a "
                                  "(to a dialog). The exe imports no other function that delivers a message, and "
                                  "the main window procedure's address is held only by its class record (0x440933) "
                                  "and is never called directly.",
            "message_calls": message_calls(exe),
            "not_a_message_number": [{"instruction": h(a), "what": w} for a, w in sorted(WMC_NOT_A_MESSAGE.items())]}


def read_block(exe, start, why):
    """A case's block up to its jump to the switch's exit: (test, [calls]); stops on a form not listed."""
    d, a, stack, calls, test = exe.data, start, [], [], None
    while a != CMD_EXIT:
        o = exe.off(a)
        n = ilen(d, o)
        b = d[o:o + n]
        if b[0] == 0x6A:
            stack.append(struct.unpack("<b", b[1:2])[0])
        elif b[0] == 0x68:
            stack.append(struct.unpack("<I", b[1:5])[0])
        elif b[:2] == bytes([0xFF, 0x35]) and struct.unpack("<I", b[2:6])[0] == MAIN_WINDOW:
            stack.append("the main window")
        elif b == bytes([0xFF, 0x75, 0x08]):
            stack.append("the window")
        elif b == bytes([0x50]):
            stack.append("the command")
        elif b == bytes([0x0F, 0xB7, 0xC0]):
            pass                                              # movzx eax,ax: the command again
        elif b[0] == 0x05 and stack == [1]:
            stack.append("the command - %d" % (0x100000000 - struct.unpack("<I", b[1:5])[0]))
            a += n
            if d[exe.off(a)] != 0x50:
                raise ValueError("block 0x%x: add eax without push eax" % start)
            n = 1
        elif b[0] == 0xE8:
            t = a + 5 + struct.unpack("<i", b[1:5])[0]
            calls.append((t, stack[::-1]))
            stack = []
        elif b[:2] == bytes([0x83, 0x3D]) and struct.unpack("<I", b[2:6])[0] == VIEW and test is None and not calls:
            nxt = d[o + n:o + n + 6]
            if nxt[:2] == bytes([0x0F, 0x85]) and a + n + 6 + struct.unpack("<i", nxt[2:6])[0] == CMD_EXIT:
                jn = 6
            elif nxt[0] == 0x75 and a + n + 2 + struct.unpack("<b", nxt[1:2])[0] == CMD_EXIT:
                jn = 2
            else:
                raise ValueError("block 0x%x: view test without jne to the exit" % start)
            test = "only in %s (0x47fa9c == %d)" % (VIEWS[b[6]], b[6])
            n += jn
        elif b[0] == 0xEB:
            if a + 2 + struct.unpack("<b", b[1:2])[0] != CMD_EXIT:
                raise ValueError("block 0x%x: short jump not to the exit" % start)
            break
        elif b[0] == 0xE9:
            if a + 5 + struct.unpack("<i", b[1:5])[0] != CMD_EXIT:
                raise ValueError("block 0x%x: jump to 0x%x" % (start, a + 5 + struct.unpack("<i", b[1:5])[0]))
            break
        else:
            raise ValueError("block 0x%x (%s): instruction %s at 0x%x is not a listed form" % (start, why, b.hex(), a))
        a += n
    if stack:
        raise ValueError("block 0x%x: pushes left over" % start)
    return test, calls


def commands(exe, menu, acc):
    S = Scan(exe)
    fx = fixups(exe)
    # the gate: movzx of the command, busy flag, game-running flag
    check_bytes(exe, CMD_SWITCH, bytes.fromhex("558bec538b450c0fb7c0833d90fa4700000f8508060000"
                                               "833da0fa4700000f84fb0500008bd0"), "start of the command switch")
    leaves, why = cmd_switch(S, 0x444B2D, 0xC, {0: (0, 16)})
    if leaves is None:
        raise ValueError("command switch: %s" % why)
    gated, why = cmd_switch(S, CMD_DEBUG_ONLY, 0xC, {0: (0, 16)})
    if gated is None:
        raise ValueError("command switch, debug part: %s" % why)
    item = {i["command"]: "%s > %s" % (q["label"], i["label"].rstrip()) for q in menu["popups"] for i in q["items"]
            if "command" in i}
    key = {e["command"]: e["key_name"] for e in acc["entries"]}
    by_block, handled = {}, set()
    for ids, block in leaves:
        if block != CMD_EXIT:
            by_block.setdefault(block, set()).update(ids)
            handled |= set(ids)
    gate_ids = sorted(i for ids, block in gated if block != CMD_EXIT for i in ids)
    if gate_ids != [990, 991, 992, 993, 994]:
        raise ValueError("commands that pass the gate: %s" % gate_ids)
    gate_blocks = {block: sorted(ids) for ids, block in gated if block != CMD_EXIT}
    got = hashlib.sha256(exe.read(LOAD_BLOCK[0], LOAD_BLOCK[1] - LOAD_BLOCK[0])).hexdigest()[:16]
    if got != LOAD_BLOCK[2]:
        raise ValueError("Load Game block: SHA-256 %s" % got)
    cases, used_what = [], set()
    for block in sorted(by_block, key=lambda b: min(by_block[b])):
        ids = sorted(by_block[block])
        if ids != list(range(ids[0], ids[-1] + 1)):
            raise ValueError("block 0x%x: commands %s" % (block, ids))
        if ids[0] not in CMD_WHAT:
            raise ValueError("command %d has no entry in CMD_WHAT" % ids[0])
        used_what.add(ids[0])
        what, rule = CMD_WHAT[ids[0]]
        e = {"commands": ids, "block": h(block), "what": what, "rule": rule}
        if block == LOAD_BLOCK[0]:
            e.update(test="only in the full version", calls=[
                {"routine": "0x4387fc", "arguments": [], "argument_forms": []},
                {"routine": "0x43846e", "arguments": [0, 1], "argument_forms": [argument_form(0), argument_form(1)]}],
                flow=LOAD_BLOCK[3])
        else:
            test, calls = read_block(exe, block, what)
            e.update(test=test, calls=[
                {"routine": h(t), "arguments": args, "argument_forms": [argument_form(x) for x in args],
                 **({"import": stubs_name(exe, t)} if stubs_name(exe, t) else {})}
                for t, args in calls])
        if len(ids) == 1:
            e.update(menu_item=item.get(ids[0]), key=key.get(ids[0]))
        else:
            e.update(menu_item=[item.get(i) for i in ids] if any(i in item for i in ids) else None,
                     key=[key.get(i) for i in ids] if any(i in key for i in ids) else None)
        others, ptrs = [], []
        for c in e["calls"]:
            if "import" in c:
                continue
            t = int(c["routine"], 16)
            for x in calls_of(exe, t):
                if not (CMD_SWITCH <= x < MAIN_PROC):
                    others.append(h(x))
            for x in sorted(fx):
                if struct.unpack("<I", exe.read(x, 4))[0] == t:
                    ptrs.append(h(x))
        e["routines_also_called_at"] = sorted(set(others))
        e["routine_addresses_stored_at"] = ptrs
        cases.append(e)
    left = sorted(set(CMD_WHAT) - used_what - set(range(402, 405)) - set(range(514, 519)))
    if left:
        raise ValueError("CMD_WHAT entries without a case: %s" % left)
    for block, ids in gate_blocks.items():
        test, calls = read_block(exe, block, "debug")
        main = [c for c in cases if c["commands"] == ids][0]
        if [(h(t), a) for t, a in calls] != [(c["routine"], c["arguments"]) for c in main["calls"]]:
            raise ValueError("debug command %s: the two blocks differ" % ids)
        main["second_block"] = h(block)
    sent = set(item) | set(key)
    no_case = sorted(sent - handled)
    no_sender = sorted(handled - sent)
    if no_case != [550]:
        raise ValueError("commands sent with no case: %s" % no_case)
    if no_sender != [351, 352, 610, 806, 962, 963, 991, 992, 993, 994]:
        raise ValueError("cases with no menu item and no key: %s" % no_sender)
    topics = {c["commands"][0]: c["calls"][0]["arguments"][1] for c in cases if 901 <= c["commands"][0] <= 912}
    by_cmd = {i: c for c in cases for i in c["commands"]}
    dead = sorted(i for i in no_sender if not by_cmd[i]["routines_also_called_at"]
                  and not by_cmd[i]["routine_addresses_stored_at"])
    if dead != [351, 352, 806, 991, 992, 993, 994]:
        raise ValueError("cases whose routine nothing else reaches: %s" % dead)
    return {"notes": [
                "The main window's procedure calls the switch 0x444b09(window, wParam) for WM_COMMAND and nowhere "
                "else is it called; the command is the low word of wParam.",
                "Gate (0x444b13 to 0x444b27): while the busy flag d[0x47fa90] is not 0, or while no game is "
                "running (d[0x47faa0] == 0), only commands 990 to 994 are handled (second switch at 0x445128, "
                "with the same calls); every other command does nothing.",
                "A case's test is the test made in the switch itself; the tests inside the routines (view, "
                "tutorial, selection) are in the rule named.",
                "Help topics: commands 901 to 912 call the help dialog routine 0x43b9d9(main window, topic, -1) "
                "with topics " + ", ".join("%d: %d" % (k, topics[k]) for k in sorted(topics)) + "; the topic "
                "numbers do not follow the menu order. 900 calls it with topic -1.",
                "Ten cases have no menu item and no key, and nothing in the exe sends the main window a command "
                "(wm_command_sites), so those cases cannot be reached in play: 351, 352, 610, 806, 962, 963 and "
                "991 to 994. Where their routines are reached another way, routines_also_called_at lists the "
                "calls and routine_addresses_stored_at the tables that hold the routine's address (the toolbar "
                "button tables).",
                "The routines of 351, 352, 806 and 991 to 994 are called from nowhere else and no table holds "
                "their addresses (unreachable_routines): Global Production (dialog 13700, 0x43366e) and Budget "
                "Allocation (dialog 14200, 0x43362a) are opened by nothing else, so the two dialogs never open "
                "in play; 806 would show no box in any case (its routine 0x444afa only appends the line "
                "'Turn nnn: Not Implemented Yet' to DEBUG.TXT, through 0x430287 and 0x430140), so that line is "
                "never written; and the four debug flags 0x4d1d10 to "
                "0x4d1d1c are never switched by a command.",
                "Ctrl+M sends 550, which has no case: the key does nothing.",
                "argument_forms gives each call's arguments in a machine-readable form beside the phrases of "
                "arguments: {\"value\": n}, the named global {\"global\": \"0x4dd8c4\", \"name\": \"main window "
                "handle\", \"type\": \"u32\"} (pushed from that cell), or an argument of the switch 0x444b09(window, "
                "wParam): {\"switch_argument\": 1, \"name\": \"window\"} or {\"switch_argument\": 2, \"name\": "
                "\"command\", \"part\": \"low 16 bits\"} with \"plus\" when a number is added to it."],
            "switch": h(CMD_SWITCH), "called_from": "0x44528e (main window procedure 0x445199, message 0x111)",
            "exit": h(CMD_EXIT),
            "gate": {"busy_flag": "0x47fa90", "game_running_flag": "0x47faa0", "commands_that_pass": gate_ids,
                     "second_switch": h(CMD_DEBUG_ONLY)},
            "counts": {"cases": len(handled), "blocks": len(cases), "sent_by_menu_or_key": len(sent),
                       "sent_with_no_case": len(no_case), "cases_with_no_menu_item_and_no_key": len(no_sender)},
            "cases": cases, "sent_with_no_case": no_case, "cases_with_no_menu_item_and_no_key": no_sender,
            "unreachable_routines": [{"command": i, "routine": by_cmd[i]["calls"][0]["routine"],
                                      "what": by_cmd[i]["what"]} for i in dead],
            "wm_command_sites": wm_command_sites(exe)}


# ---------------------------------------------------------------- step 4a: window procedures

KEY_MESSAGES = {0x100: "WM_KEYDOWN", 0x101: "WM_KEYUP", 0x102: "WM_CHAR", 0x103: "WM_DEADCHAR",
                0x104: "WM_SYSKEYDOWN", 0x105: "WM_SYSKEYUP", 0x106: "WM_SYSCHAR", 0x107: "WM_SYSDEADCHAR"}
MOUSE_MESSAGES = {0x200: "WM_MOUSEMOVE", 0x201: "WM_LBUTTONDOWN", 0x202: "WM_LBUTTONUP",
                  0x203: "WM_LBUTTONDBLCLK", 0x204: "WM_RBUTTONDOWN", 0x205: "WM_RBUTTONUP",
                  0x206: "WM_RBUTTONDBLCLK", 0x207: "WM_MBUTTONDOWN", 0x208: "WM_MBUTTONUP",
                  0x209: "WM_MBUTTONDBLCLK"}
WM_ALL = dict(WM)
WM_ALL.update({0x3: "WM_MOVE", 0xF: "WM_PAINT", 0x114: "WM_HSCROLL", 0x115: "WM_VSCROLL"})
WM_ALL.update(KEY_MESSAGES)
WM_ALL.update(MOUSE_MESSAGES)
BUSY = 0x47FA90
DEFPROC = "DefWindowProcA"
# Every window procedure of the exe, hand-read and checked by a SHA-256 of its bytes:
# (procedure, kind, name, what, {message: (block, routine called or None, arguments in call order, value
# returned or DEFPROC when the block goes on to DefWindowProcA, note)}, {message: block while busy} or None,
# hash). A procedure with a busy table tests the busy cell 0x47fa90 first and has a second, shorter switch.
WPROCS = [
    (0x445199, "class", "XenoMainWnd", "the main window (messages: main_window)", None, None, MAIN_PROC_SHA),
    (0x4260EE, "class", "XenoBalloonWnd", "the balloon help window", {
        0x2: (0x4261C0, None, "", DEFPROC, "stores 0 in the cell 0x47816c"),
        0xF: (0x426111, None, "", 0, "paints in the block: a rectangle and the text d[0x478178] (DrawTextA)")},
     None, "198aec3f44b964db"),
    (0x453C2E, "class", "XenoVideo", "the video window", {
        0x2: (0x453C7C, 0x453B46, "window", 0, ""), 0x3: (0x453C90, 0x453B1B, "window, lParam", 0, ""),
        0x6: (0x453CA2, None, "", DEFPROC, "stores 1 in the cell 0x4a7600"),
        0xF: (0x453C86, 0x453B84, "window", 0, ""), 0x14: (0x453C9B, None, "", 1, "")},
     None, "bcd695344e01dde2"),
    (0x4211F7, "class", "XenoWinG", "a picture window inside a dialog; 0x4211d7 posts the mouse message to the parent "
     "window as message 0x1a0a (wParam the message number, lParam the point)", {
        0x2: (0x42123E, 0x421115, "window", 0, ""), 0x5: (0x421233, 0x421070, "window, lParam", 0, ""),
        0xF: (0x421248, 0x421153, "window", 0, ""), 0x14: (0x421252, None, "", 1, ""),
        0x201: (0x421259, 0x4211D7, "window, message, lParam", 1, ""),
        0x202: (0x421259, 0x4211D7, "window, message, lParam", 1, ""),
        0x203: (0x421268, 0x4211D7, "window, message, lParam", 1, ""),
        0x204: (0x421259, 0x4211D7, "window, message, lParam", 1, ""),
        0x205: (0x421259, 0x4211D7, "window, message, lParam", 1, ""),
        0x206: (0x421259, 0x4211D7, "window, message, lParam", 1, "")},
     None, "afb44ca18b98818b"),
    (0x4300A3, "class", "XenoCustom", "a framed panel inside a dialog", {
        0xF: (0x4300BF, 0x42FF18, "window", 1, ""), 0x14: (0x4300B8, None, "", 1, "")},
     None, "b6b7531f105c3568"),
    (0x44C61F, "class", "XenoSpeedBar", "the toolbar", {
        0x2: (0x44C67C, 0x44C357, "window", 0, ""), 0x5: (0x44C66E, 0x44C31C, "window, lParam", 0, ""),
        0xF: (0x44C686, 0x44C366, "window", 0, ""), 0x200: (0x44C6B4, 0x44C564, "window, lParam", 0, ""),
        0x201: (0x44C690, 0x44C375, "window, message, lParam", 0, ""),
        0x202: (0x44C6A8, 0x44C48B, "window, message, lParam", 0, ""),
        0x204: (0x44C69C, 0x44C40B, "window, message, lParam", 0, "")},
     {0x2: 0x44C6DD, 0x5: 0x44C6D2, 0xF: 0x44C6E7}, "ff4fc078de3502a6"),
    (0x425EBC, "class", "XenoBackground", "the game view (world, settlement, battle)", {
        0x1: (0x425F3B, 0x42568E, "window", 0, ""), 0x2: (0x425F63, 0x4256A3, "window", 0, ""),
        0x5: (0x425F48, 0x4256BD, "window, lParam", 0, ""), 0xF: (0x425F56, 0x425832, "window", 0, ""),
        0x113: (0x425F70, 0x4257C9, "", 0, ""), 0x114: (0x425F7C, 0x425940, "wParam", 0, ""),
        0x115: (0x425F89, 0x425841, "wParam", 0, ""), 0x200: (0x425F96, 0x425B38, "wParam, lParam", 0, ""),
        0x201: (0x425FA4, 0x425A5B, "lParam, wParam", 0, ""), 0x202: (0x425FB2, 0x425E9B, "lParam", 0, ""),
        0x203: (0x425FBF, 0x425DE4, "lParam, wParam", 0, ""),
        0x204: (0x425FCD, 0x425B7D, "window, lParam", 0, "")},
     {0x1: 0x425FFE, 0x2: 0x42601D, 0x5: 0x426008, 0xF: 0x426013, 0x113: 0x426027, 0x114: 0x426030,
      0x115: 0x42603A}, "cf30db17e2eb1a18"),
    (0x456B03, "subclass", "allocation bar", "a percent bar of Building Production (button controls)", {
        0xF: (0x456BDC, 0x43A79A, "", DEFPROC, "paints in the block ('%d%%' 0x4aeff2, the bar 0x43a79a)"),
        0x200: (0x456BB6, 0x456AAA, "window, bar, lParam", DEFPROC,
                "only with the left button held (wParam bit 0) and the drag cell 0x4aef8c not 0"),
        0x201: (0x456B40, 0x456AAA, "window, bar, lParam", DEFPROC,
                "after the tutorial test (0x499c20, step 0x499c34: 0x44d4b6 refuses); stores 1 in the drag cell "
                "0x4aef8c"),
        0x202: (0x456BAA, None, "", DEFPROC, "stores 0 in the drag cell 0x4aef8c")},
     None, "90cc8b32981c8f9f"),
    (0x45D30B, "subclass", "volume readout", "the music and sound volume bars of Personal Settings (button controls)", {
        0xF: (0x45D35C, 0x43A79A, "", DEFPROC, "paints in the block ('%d%%' 0x4af3ac, the bar 0x43a79a)"),
        0x200: (0x45D349, 0x45D274, "window, lParam", DEFPROC, "only with the left button held (wParam bit 0)"),
        0x201: (0x45D33D, 0x45D274, "window, lParam", DEFPROC, "")},
     None, "2226922207c583ae"),
    (0x45D8FC, "subclass", "production bar", "a bar of Global Production (button controls)", {
        0xF: (0x45D93C, 0x45D7D8, "window", 0, ""), 0x200: (0x45D92D, 0x45D8E4, "window, wParam, lParam", 1, ""),
        0x201: (0x45D91F, 0x45D855, "window, lParam", 1, "")},
     None, "8258d2d1b768aa86"),
    (0x45EA7D, "subclass", "world slider", "a slider of World Creation (button controls)", {
        0xF: (0x45EABD, 0x45E926, "window", 0, ""), 0x200: (0x45EAAE, 0x45EA17, "window, wParam, lParam", 1, ""),
        0x201: (0x45EAA0, 0x45EA2F, "window, lParam", 1, "")},
     None, "2a4317eda853f92c")]
# Every SetWindowLongA call that stores a window procedure (index -4): call -> (procedure, the GetDlgItem call
# that gives the control, the controls, the dialogs, note). --check compares controls and dialogs with
# dialogs.json's control_calls.
SUBCLASS = {
    0x45710F: (0x456B03, 0x4570E0, (38, 42), [12500, 12600],
               "38 + row, rows 0 to 4; the control's own procedure is first read (GetWindowLongA 0x4570f5) and "
               "stored in 0x57e9d4 + 4 x row, a table nothing reads; only for a row in use (the controls of an unused row are destroyed)"),
    0x45D400: (0x45D30B, 0x45D3FA, (29, 29), [13100], ""),
    0x45D415: (0x45D30B, 0x45D40F, (30, 30), [13100], ""),
    0x45D9CE: (0x45D8FC, 0x45D9B5, (20, 32), [13700],
               "the controls of the control-group table 0x4af3bc whose flag is set; the others are destroyed"),
    0x45DA25: (0x45D8FC, 0x45DA16, (33, 33), [13700], ""),
    0x45DA4C: (0x45D8FC, 0x45DA3D, (34, 34), [13700], ""),
    0x45EB5C: (0x45EA7D, 0x45EB41, (16, 23), [9750], "")}
GWL = {-4: "GWL_WNDPROC", -12: "GWL_ID", -16: "GWL_STYLE", -21: "GWL_USERDATA", 0: "window data +0",
       4: "window data +4", 8: "window data +8", 12: "window data +12"}
# Imports that would be another way for a window to get keys or a procedure; the exe has none of them.
WPROC_ABSENT = ["CallWindowProcA", "RegisterClassExA", "SetWindowsHookExA", "SetCapture",
                "SetClassLongA", "GetMessageA"]
OLD_PROCS = (0x57E9D4, 5, 0x4570FA)       # the table the allocation bars' own procedures are stored in; its writer


def _window_push(exe, a):
    """Address of the push of the first argument (the window) of the call at a; the index push (6a xx) ends
    there. The window is a register, an argument, a table entry, or the result of a GetDlgItem(reg, imm8) call
    made between the two pushes."""
    if exe.read(a - 1, 1)[0] == 0x50 and exe.read(a - 6, 1)[0] == 0xE8 and stubs_name(
            exe, a - 1 + struct.unpack("<i", exe.read(a - 5, 4))[0]) == "GetDlgItem":
        if not 0x50 <= exe.read(a - 7, 1)[0] <= 0x57 or exe.read(a - 9, 1)[0] != 0x6A or \
                exe.read(a - 11, 1)[0] != 0x6A:
            raise ValueError("window-long call 0x%x: GetDlgItem form not listed" % a)
        return a - 9
    if 0x50 <= exe.read(a - 1, 1)[0] <= 0x57 and exe.read(a - 3, 1)[0] == 0x6A:
        return a - 1
    if exe.read(a - 3, 2) == bytes([0xFF, 0x75]) and exe.read(a - 5, 1)[0] == 0x6A:
        return a - 3
    if exe.read(a - 7, 3) == bytes([0xFF, 0x34, 0x9D]) and exe.read(a - 9, 1)[0] == 0x6A:
        return a - 7
    if exe.read(a - 6, 2) == bytes([0xFF, 0x35]) and exe.read(a - 8, 1)[0] == 0x6A:     # push d[cell]
        return a - 6
    if exe.read(a - 3, 2) == bytes([0xFF, 0x34]) and exe.read(a - 5, 1)[0] == 0x6A:     # push d[reg+reg*4]
        return a - 3
    raise ValueError("window-long call 0x%x: window push form not listed" % a)


def window_longs(exe, api):
    """{index: [call]} of every call of GetWindowLongA or SetWindowLongA: the index is the push imm8 before the
    window's push."""
    slots, stubs = imports(exe)
    out = {}
    for c in calls_of(exe, [a for a, n in stubs.items() if n.endswith("!" + api)][0]):
        w = _window_push(exe, c)
        idx = struct.unpack("<b", exe.read(w - 1, 1))[0]
        if idx not in GWL:
            raise ValueError("%s at 0x%x: index %d is not listed" % (api, c, idx))
        out.setdefault(idx, []).append(c)
    return out


def window_procedures(exe):
    slots, stubs = imports(exe)
    fx = fixups(exe)
    have = {n.split("!")[1] for n in slots.values()}
    for n in WPROC_ABSENT:
        if n in have:
            raise ValueError("the exe imports %s: read its calls" % n)
    classes = {pr: n for a, n, pr, c in window_classes(exe)}
    dwp = [a for a, n in stubs.items() if n.endswith("!" + DEFPROC)][0]
    dcalls = {routine_of(exe, c): c for c in calls_of(exe, dwp)}
    if set(dcalls) != {w[0] for w in WPROCS}:
        raise ValueError("DefWindowProcA is called by %s: not the procedures listed" % sorted(map(h, dcalls)))
    if {p for p, k, *_ in WPROCS if k == "class"} != set(classes):
        raise ValueError("the class procedures are not the seven registered ones")
    procs, by_msg = [], {}
    for proc, kind, name, what, msgs, busy, sha in WPROCS:
        end = exe.data.find(b"\xc2\x10\x00", exe.off(dcalls[proc])) - exe.off(proc) + 3
        body = exe.read(proc, end)
        got = hashlib.sha256(body).hexdigest()[:16]
        if sha and got != sha:
            raise ValueError("window procedure 0x%x: SHA-256 %s" % (proc, got))
        gate = body.find(bytes([0x83, 0x3D]) + struct.pack("<I", BUSY) + b"\x00")
        if kind == "class" and classes[proc] != name:
            raise ValueError("window procedure 0x%x: class %s" % (proc, classes[proc]))
        e = {"procedure": h(proc), "kind": kind, "name": name, "what": what,
             "bytes": "%s to %s" % (h(proc), h(proc + end)), "sha256_16": got}
        if msgs is None:                      # the main window: its switch is in main_window
            if gate >= 0:
                raise ValueError("main window procedure: a busy test")
            e["messages"] = "main_window.messages"
            nums = {int(m["message"], 16) for m in main_window(exe)["messages"]}
        else:
            if (gate >= 0) != (busy is not None) or (gate >= 0 and proc + gate + 2 not in fx):
                raise ValueError("window procedure 0x%x: busy test at offset %d" % (proc, gate))
            if busy is not None:
                e["busy_test"] = ("at %s: while the busy cell 0x47fa90 is not 0 a second switch is used, which "
                                  "has only the messages marked while_busy" % h(proc + gate))
            rows = []
            for m in sorted(msgs):
                block, routine, args, ret, note = msgs[m]
                if not proc < block < proc + end:
                    raise ValueError("window procedure 0x%x: block 0x%x outside it" % (proc, block))
                r = {"message": h(m), "name": WM_ALL[m], "block": h(block)}
                if routine is not None:
                    at = [block + k for k in range(0x80) if exe.read(block + k, 1) == b"\xe8" and
                          block + k + 5 + struct.unpack("<i", exe.read(block + k + 1, 4))[0] == routine]
                    if not at:
                        raise ValueError("window procedure 0x%x: block 0x%x does not call 0x%x" % (
                            proc, block, routine))
                    r["calls"], r["call_at"], r["arguments"] = h(routine), h(at[0]), args
                r["then"] = "DefWindowProcA" if ret == DEFPROC else "returns %d" % ret
                if note:
                    r["note"] = note
                if busy is not None:
                    if m in busy:
                        b = busy[m]
                        if routine is not None and not any(
                                exe.read(b + k, 1) == b"\xe8" and
                                b + k + 5 + struct.unpack("<i", exe.read(b + k + 1, 4))[0] == routine
                                for k in range(8)):
                            raise ValueError("window procedure 0x%x: busy block 0x%x does not call 0x%x" % (
                                proc, b, routine))
                        r["while_busy"] = "the same, block %s" % h(b)
                    else:
                        r["while_busy"] = "DefWindowProcA"
                rows.append(r)
                if m in MOUSE_MESSAGES or m in KEY_MESSAGES:
                    by_msg.setdefault(m, []).append({"procedure": h(proc), "name": name,
                                                     "calls": h(routine) if routine else None})
            e["messages"] = rows
            nums = set(msgs)
        e["key_messages"] = [WM_ALL[m] for m in sorted(nums) if m in KEY_MESSAGES]
        procs.append(e)
    # subclassing: every SetWindowLongA call with index -4
    setl, getl = window_longs(exe, "SetWindowLongA"), window_longs(exe, "GetWindowLongA")
    if sorted(setl.get(-4, [])) != sorted(SUBCLASS):
        raise ValueError("SetWindowLongA with index -4 at %s" % [h(c) for c in setl.get(-4, [])])
    sub = []
    for c in sorted(SUBCLASS):
        proc, gdi, (first, last), dialogs_, note = SUBCLASS[c]
        w = _window_push(exe, c)
        b = exe.read(w - 7, 5)
        if b[0] != 0x68 or struct.unpack("<I", b[1:])[0] != proc or w - 6 not in fx:
            raise ValueError("SetWindowLongA at 0x%x: the procedure pushed is not 0x%x" % (c, proc))
        if stubs_name(exe, gdi + 5 + struct.unpack("<i", exe.read(gdi + 1, 4))[0]) != "GetDlgItem":
            raise ValueError("0x%x is not a GetDlgItem call" % gdi)
        s = {"call": h(c), "procedure": h(proc), "routine": h(routine_of(exe, c)), "control_from": h(gdi),
             "controls": first if first == last else {"first": first, "last": last}, "dialogs": dialogs_}
        if note:
            s["note"] = note
        sub.append(s)
    if {s["procedure"] for s in sub} != {h(p) for p, k, *_ in WPROCS if k == "subclass"}:
        raise ValueError("the subclass procedures are not the ones installed")
    if getl.get(-4, []) != [0x4570F5]:
        raise ValueError("GetWindowLongA with index -4 at %s" % [h(c) for c in getl.get(-4, [])])
    lo, n, writer = OLD_PROCS
    held = sorted(a for a in fx if lo <= struct.unpack("<I", exe.read(a, 4))[0] < lo + 4 * n)
    if held != [writer + 3]:
        raise ValueError("the stored procedures 0x%x are held at %s" % (lo, [h(a) for a in held]))
    keyed = [p["procedure"] for p in procs if p["key_messages"]]
    if keyed:
        raise ValueError("a window procedure with a key message: %s (write its cases)" % keyed)
    return {
        "notes": [
            "The exe has eleven window procedures: the seven of its classes and four put on dialog controls with "
            "SetWindowLongA (index -4). They are the eleven routines that call DefWindowProcA. Dialog procedures "
            "are in dialogs.json.",
            "None of the eleven has a case for a key message (0x100 to 0x107): every key message that reaches "
            "one of these windows goes to DefWindowProcA. So in play a key acts only through the key table "
            "(accelerators), a dialog, or code that asks for a key's state (GetKeyState, GetAsyncKeyState).",
            "The four subclass procedures pass every message, the ones they handle included where 'then' says "
            "so, to DefWindowProcA and never to the control's own procedure (the exe does not import "
            "CallWindowProcA). A subclassed control therefore keeps none of its class's behaviour: it does not "
            "draw itself, takes no key and sends no notification.",
            "A mouse message is handled only where mouse_messages lists it; the toolbar and the game view drop "
            "all mouse messages while the busy cell 0x47fa90 is not 0."],
        "procedures": procs,
        "subclassing": {"calls": sub,
                        "old_procedure": "GetWindowLongA(control, -4) at 0x4570f5 stores the allocation bar's "
                                         "own procedure at 0x4570fa in 0x57e9d4 + 4 x row (5 dwords); no other "
                                         "instruction holds an address of that table, so it is never called"},
        "window_long_calls": {api: [{"index": i, "name": GWL[i], "calls": [h(c) for c in sorted(v)]}
                                    for i, v in sorted(d.items())]
                              for api, d in (("SetWindowLongA", setl), ("GetWindowLongA", getl))},
        "key_messages": {"handled_by": [], "numbers_looked_for": [h(m) for m in sorted(KEY_MESSAGES)]},
        "mouse_messages": [{"message": h(m), "name": WM_ALL[m], "handled_by": by_msg.get(m, [])}
                           for m in sorted(MOUSE_MESSAGES)],
        "imports_absent": WPROC_ABSENT}


# ---------------------------------------------------------------- step 4b: keys in dialogs

DEFAULT_ROUTINE = 0x4412DD        # (dialog, id): makes id the default button and gives it the focus
DEFAULT_ROUTINE_SHA = "b58d8b2bf81c6152"
# Messages through which a dialog procedure could take keys itself.
DIALOG_KEY_MESSAGES = dict(KEY_MESSAGES)
DIALOG_KEY_MESSAGES.update({0x87: "WM_GETDLGCODE", 0x2E: "WM_VKEYTOITEM", 0x2F: "WM_CHARTOITEM",
                            0x114: "WM_HSCROLL", 0x115: "WM_VSCROLL", 0x7: "WM_SETFOCUS", 0x8: "WM_KILLFOCUS"})
# Every call that sets the keyboard focus or the default button in a dialog: call -> (kind, control, bytes
# before the call that hold the control id, note).
FOCUS_CALLS = {
    0x426DBD: ("SetFocus", 10, "6a0a53e8", ""), 0x43D0DE: ("SetFocus", 14, "6a0e53e8", ""),
    0x43D5DA: ("SetFocus", 14, "6a0e53e8", ""), 0x4448E9: ("SetFocus", 14, "6a0e53e8", ""),
    0x44FEF8: ("SetFocus", 10, "6a0a53e8", ""),
    0x42AD31: ("default", 2, "6a0253", ""), 0x436A5C: ("default", 10, "6a0a53", ""),
    0x4421ED: ("default", 9, "6a0953", ""), 0x45B619: ("default", 2, "6a0256", ""),
    0x45B888: ("default", 1, "6a0153", ""), 0x45C727: ("default", 1, "6a0153", "when the local player picks"),
    0x45C764: ("default", 9, "6a0953", "when another player picks"),
    0x45E0EF: ("default", "14, or 15 when the cell 0x47fac4 is 0", "b80e000000833dc4fa4700007501405053",
               "")}
# The one init block whose return value is worked out, not a constant: its routine's last instructions.
INIT_COMPUTED = {0x45CA9B: (0x45CA0F, "a1e4f557003b0520d94d000f94c083e0015b5dc20400",
                            "1 when the picking player (0x57f5e4) is the local player (0x4dd920), else 0")}
_EAX_REG = {0x8B, 0x8A, 0x8D, 0x03, 0x0B, 0x13, 0x1B, 0x23, 0x2B, 0x33, 0x02, 0x0A, 0x12, 0x1A, 0x22, 0x2A, 0x32,
            0x69, 0x6B, 0x86, 0x87}
_EAX_RM = {0x89, 0x88, 0x01, 0x09, 0x11, 0x19, 0x21, 0x29, 0x31, 0x00, 0x08, 0x10, 0x18, 0x20, 0x28, 0x30,
           0xC7, 0xC6, 0xC1, 0xC0, 0xD1, 0xD0, 0xD3, 0xD2}
_EAX_ACC = {0x05, 0x0D, 0x15, 0x1D, 0x25, 0x2D, 0x35, 0x04, 0x0C, 0x14, 0x1C, 0x24, 0x2C, 0x34, 0xA0, 0xA1, 0x40,
            0x48, 0x58, 0x98, 0xAD, 0xAC, 0x91, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97}


def _eax_effect(b):
    """None: the instruction does not write eax; a number: eax gets that constant; '?': something else."""
    while b[0] in (0x66, 0xF3, 0xF2, 0x2E, 0x3E, 0x26, 0x64, 0x65, 0x36):
        b = b[1:]
    op, m = b[0], b[1]
    reg, rm, mod = (m >> 3) & 7, m & 7, m >> 6
    if op == 0xB8:
        return struct.unpack("<I", b[1:5])[0]
    if op in (0x33, 0x31, 0x2B, 0x29) and m == 0xC0:
        return 0
    if op in (0xE8, 0x9A) or (op == 0xFF and reg in (2, 3)) or op in _EAX_ACC:
        return "?"
    if (op in _EAX_REG and reg == 0) or (op in _EAX_RM and mod == 3 and rm == 0):
        return "?"
    if op in (0x81, 0x83, 0x80) and mod == 3 and rm == 0 and reg != 7:
        return "?"
    if op in (0xF7, 0xF6) and (reg >= 4 or (reg in (2, 3) and mod == 3 and rm == 0)):
        return "?"
    if op in (0xFF, 0xFE) and reg in (0, 1) and mod == 3 and rm == 0:
        return "?"
    if op == 0x0F:
        o2, m2 = b[1], b[2]
        if o2 in (0xAF, 0xB6, 0xB7, 0xBE, 0xBF) and (m2 >> 3) & 7 == 0:
            return "?"
        if 0x90 <= o2 <= 0x9F and m2 >> 6 == 3 and m2 & 7 == 0:
            return "?"
    return None


def block_returns(exe, start, lo, hi):
    """Every value eax can hold at the ret reached from start, following all branches inside lo..hi: constants,
    or '?' when the last write of eax is not a constant."""
    out, seen, todo = set(), set(), [(start, "?")]
    while todo:
        a, st = todo.pop()
        while (a, st) not in seen:
            seen.add((a, st))
            if not lo <= a < hi:
                raise ValueError("block 0x%x leaves its procedure at 0x%x" % (start, a))
            b = exe.read(a, 12)
            op = b[0]
            if op in (0xC2, 0xC3):
                out.add(st)
                break
            if op == 0xEB:
                a = a + 2 + struct.unpack("<b", b[1:2])[0]
                continue
            if op == 0xE9:
                a = a + 5 + struct.unpack("<i", b[1:5])[0]
                continue
            if 0x70 <= op <= 0x7F or op in (0xE3, 0xE2):
                todo.append((a + 2 + struct.unpack("<b", b[1:2])[0], st))
            elif op == 0x0F and 0x80 <= b[1] <= 0x8F:
                todo.append((a + 6 + struct.unpack("<i", b[2:6])[0], st))
            elif op == 0xFF and (b[1] >> 3) & 7 in (4, 5):
                raise ValueError("block 0x%x: indirect jump at 0x%x" % (start, a))
            else:
                e = _eax_effect(b)
                if e is not None:
                    st = e
            a += ilen(exe.data, exe.off(a))
    return out


def _mnemonic(text):
    """The letter after the first single '&' of a control's text ('&&' is a plain ampersand), or None."""
    k = 0
    while True:
        k = text.find("&", k)
        if k < 0 or k + 1 >= len(text):
            return None
        if text[k + 1] == "&":
            k += 2
            continue
        return text[k + 1].upper()


def template_keys(dlg):
    """What a template alone says about keys: tab stops, default button, letters, controls that take text."""
    cs = dlg["controls"]
    tabs = [c for c in cs if "WS_TABSTOP" in c["style_names"]]
    usable = [c["id"] for c in tabs if c["visible"] and not c["disabled"]]
    deflt = [c["id"] for c in cs if "BS_DEFPUSHBUTTON" in c["style_names"]]
    letters, seen = [], {}
    for i, c in enumerate(cs):
        k = _mnemonic(c["text"])
        if k is None:
            continue
        e = {"key": k, "control": c["id"], "kind": c["kind"], "text": c["text"]}
        if c["class"] == "static":            # a label: the letter goes to the next control that is not a label
            nxt = [x["id"] for x in cs[i + 1:] if x["class"] != "static"]
            e["moves_to"] = nxt[0] if nxt else None
        letters.append(e)
        seen.setdefault(k, []).append(c["id"])
    out = {"tab_stops": [c["id"] for c in tabs],
           "first_tab_stop_shown_and_enabled": usable[0] if usable else None,
           "default_buttons": deflt,
           "enter_sends": deflt[0] if deflt else 1,
           "has_control_1": any(c["id"] == 1 for c in cs), "has_control_2": any(c["id"] == 2 for c in cs),
           "letters": letters,
           "letters_used_twice": {k: v for k, v in sorted(seen.items()) if len(v) > 1},
           "take_text_or_arrow_keys": [{"control": c["id"], "kind": c["kind"]} for c in cs
                                       if c["class"] in ("edit", "listbox", "combobox")],
           "edits_that_take_enter": [c["id"] for c in cs if "ES_WANTRETURN" in c["style_names"]]}
    if len(deflt) > 1:
        out["note"] = "more than one default button in the template: Windows uses the first"
    return out


def dialog_keys(exe, dialogs_path):
    dj = json.load(open(dialogs_path, encoding="utf-8"))
    slots, stubs = imports(exe)
    setfocus = [a for a, n in stubs.items() if n.endswith("!SetFocus")][0]
    # the default-button routine, by its bytes
    end = exe.data.find(b"\xc2\x08\x00", exe.off(DEFAULT_ROUTINE)) - exe.off(DEFAULT_ROUTINE) + 3
    got = hashlib.sha256(exe.read(DEFAULT_ROUTINE, end)).hexdigest()[:16]
    if DEFAULT_ROUTINE_SHA and got != DEFAULT_ROUTINE_SHA:
        raise ValueError("default-button routine: SHA-256 %s" % got)
    inside = [c for c in calls_of(exe, setfocus) if DEFAULT_ROUTINE <= c < DEFAULT_ROUTINE + end]
    sites = sorted([c for c in calls_of(exe, setfocus) if c not in inside] + calls_of(exe, DEFAULT_ROUTINE))
    if len(inside) != 1 or sites != sorted(FOCUS_CALLS):
        raise ValueError("focus calls at %s" % [h(c) for c in sites])
    for c, (kind, ctl, hx, note) in FOCUS_CALLS.items():
        n = len(hx) // 2
        back = n + (5 if kind == "SetFocus" else 0)   # SetFocus: push id; push ebx; call GetDlgItem; push eax
        if exe.read(c - back, n).hex() != hx:
            raise ValueError("focus call 0x%x: bytes %s" % (c, exe.read(c - back, n).hex()))
    procs = [(p, True) for p in dj["opening"]["procedures"]] + [
        (p, False) for p in dj["opening"]["procedures_not_used"]]
    rows, msgs_seen, by_site = [], {}, {}
    for p, used in procs:
        proc = int(p["address"], 16)
        cases, _, _ = _dialogs.dispatch(exe, proc)
        for m in cases:
            msgs_seen[m] = msgs_seen.get(m, 0) + 1
        bad = sorted(m for m in cases if m in DIALOG_KEY_MESSAGES)
        if bad:
            raise ValueError("dialog procedure 0x%x has a case for %s: read it" % (proc, [h(m) for m in bad]))
        init = cases[0x110]
        pend = proc + exe.data.find(b"\xc2\x10\x00", exe.off(init)) - exe.off(proc) + 3
        rets = block_returns(exe, init, proc, pend)
        if proc in INIT_COMPUTED:
            at, hx, what = INIT_COMPUTED[proc]
            if rets != {"?"} or exe.read(at, len(hx) // 2).hex() != hx:
                raise ValueError("dialog procedure 0x%x: its init block's return is not as read" % proc)
            ret = what
        elif rets in ({0}, {1}):
            ret = min(rets)
        else:
            raise ValueError("dialog procedure 0x%x: init block returns %s" % (proc, sorted(map(str, rets))))
        # focus calls its init block reaches: in the procedure itself, or in a routine the block calls
        mine, a = [], init
        called = set()
        blk_end = pend
        # the block ends where the next handler of the procedure starts
        nxt = sorted(x for x in set(cases.values()) if x > init)
        blk_end = nxt[0] if nxt else pend
        while a < blk_end:
            n = ilen(exe.data, exe.off(a))
            b = exe.read(a, n)
            if b[0] == 0xE8 and n == 5:
                called.add(a + 5 + struct.unpack("<i", b[1:5])[0])
            a += n
        reachable = set()
        for t in called:
            reachable |= {t} | reach(exe, t, 3)
        for c in sorted(FOCUS_CALLS):
            r = routine_of(exe, c)
            if init <= c < blk_end or (r != proc and r in reachable):
                mine.append(c)
                by_site.setdefault(c, []).append(h(proc))
        e = {"procedure": h(proc), "templates": p.get("templates", []), "init_block": h(init),
             "init_returns": ret,
             "focus_calls": [{"call": h(c), "kind": "SetFocus(GetDlgItem(dialog, control))"
                              if FOCUS_CALLS[c][0] == "SetFocus" else "the default-button routine 0x4412dd",
                              "control": FOCUS_CALLS[c][1], **({"when": FOCUS_CALLS[c][3]} if FOCUS_CALLS[c][3]
                                                                else {})} for c in mine]}
        if not used:
            e["unused"] = True
        if ret == 1:
            e["focus_at_open"] = ("Windows gives the focus to the first control that is shown, enabled and a "
                                  "tab stop" + ("; the default button stays the one the routine set"
                                                if any(FOCUS_CALLS[c][0] == "default" for c in mine) else ""))
        elif ret == 0:
            e["focus_at_open"] = ("the control the procedure gave it to" if mine else
                                  "no control: the procedure returns 0 and sets no focus")
        else:
            e["focus_at_open"] = ("returns 1: the first control that is shown, enabled and a tab stop; returns "
                                  "0: the control the procedure gave it to")
        rows.append(e)
    missing = sorted(set(FOCUS_CALLS) - set(by_site))
    if missing:
        raise ValueError("focus calls no init block reaches: %s" % [h(c) for c in missing])
    per = {}
    for k in sorted(dj["dialogs"], key=int):
        per[k] = {"title": dj["dialogs"][k]["title"], **template_keys(dj["dialogs"][k])}
    return {
        "notes": [
            "No dialog procedure (60 in use, 3 unused) has a case for a key message, for WM_GETDLGCODE, "
            "WM_VKEYTOITEM or WM_CHARTOITEM, for a focus message or a scroll message, and no control is given a "
            "procedure that takes keys (window_procedures). Every key in a dialog is therefore handled by "
            "Windows: the dialog manager (Tab and Shift+Tab between tab stops, arrow keys inside a group, Enter "
            "for the default button, Esc for id 2, Alt+letter or the letter alone for an underlined letter) "
            "and the standard controls (Space presses the button with the focus; an edit box, list box or "
            "combo box takes text and arrow keys).",
            "What the exe decides is in the templates and in the init blocks: by_dialog gives each template's "
            "tab stops in order, default button, underlined letters and text controls; procedures gives what "
            "each init block returns and the focus and default-button calls it reaches. Controls shown, hidden, "
            "enabled, disabled or destroyed at run time are in dialogs.json (control_calls); by_dialog reads "
            "the template only.",
            "Enter sends WM_COMMAND with the default button's id; a template without a default button sends "
            "id 1 whether or not it has a control 1. Esc sends id 2 whether or not there is a control 2 "
            "(dialogs.json commands_against_templates says what each procedure does with it)."],
        "messages_handled": [{"message": h(m), "name": _dialogs.WM.get(m) or WM_ALL.get(m) or "the program's own message",
                              "procedures": n} for m, n in sorted(msgs_seen.items())],
        "messages_looked_for": [{"message": h(m), "name": n} for m, n in sorted(DIALOG_KEY_MESSAGES.items())],
        "default_button_routine": {
            "routine": h(DEFAULT_ROUTINE), "bytes": "%s to %s" % (h(DEFAULT_ROUTINE), h(DEFAULT_ROUTINE + end)),
            "sha256_16": got,
            "does": "(dialog, id): DM_GETDEFID (0x400); when there is a default button it is sent BM_SETSTYLE "
                    "(0xf4) with style 0 and redraw 1, which makes it a plain push button; then DM_SETDEFID "
                    "(0x401) with id, and SetFocus(GetDlgItem(dialog, id)) at %s" % h(inside[0]),
            "calls": [{"call": h(c), "control": FOCUS_CALLS[c][1], "procedures": by_site[c]}
                      for c in sorted(FOCUS_CALLS) if FOCUS_CALLS[c][0] == "default"]},
        "set_focus_calls": [{"call": h(c), "control": FOCUS_CALLS[c][1], "procedures": by_site[c]}
                            for c in sorted(FOCUS_CALLS) if FOCUS_CALLS[c][0] == "SetFocus"],
        "procedures": rows, "by_dialog": per}


# ---------------------------------------------------------------- step 4c: key state and the message pump

TUTORIAL = 0x499C20
VK_STATE = {0x12: "Alt (VK_MENU)", 0x91: "Scroll Lock (VK_SCROLL)"}
# Every call that asks Windows for the state of a key: call -> (import, routine, only outside the tutorial,
# what the held key does, where the rule is).
KEY_STATE_CALLS = {
    0x433B66: ("GetKeyState", 0x433B44, True,
               "the colonist drop in the settlement view: with Alt as many colonists as fit are moved, not one",
               "B12, F37.12"),
    0x4344D0: ("GetKeyState", 0x434387, False,
               "the unit drop on the world map: with Alt every unit of the same colony and category in the "
               "selected unit's list gets the destination", "M6, F37.13"),
    0x4564BA: ("GetKeyState", 0x4564A2, True,
               "the init of Unit Orders 12900: with Alt the dialog gives group orders (flag 0x57e9c8)",
               "U10, F37.12"),
    0x44E623: ("GetAsyncKeyState", 0x44E60C, False,
               "push-to-talk of the Mplayer voice link, only while the network cell 0x4b4cac is not 0: "
               "down starts the recorder, up stops it", "UI U11.1")}
KEY_IMPORTS_KNOWN = {"GetKeyState", "GetAsyncKeyState", "RegOpenKeyExA", "RegCloseKey"}
KEY_IMPORT_WORDS = ("Key", "Kbd", "Ascii", "Unicode", "Input", "Hot")
# Every test of a bit of a mouse message's wParam held in an argument (test byte [ebp+n],imm): instruction ->
# (bit name, routine, what). Tests of bits 4 and 8 that are not mouse flags are in NOT_MOUSE_FLAGS.
MOUSE_FLAG_TESTS = {
    0x425B61: ("MK_LBUTTON", 0x425B38, "mouse move in the game view: only with the left button held ..."),
    0x425B67: ("MK_SHIFT", 0x425B38, "... and Shift up is the move treated as a new press (0x425a5b)"),
    0x433F0A: ("MK_SHIFT", 0x433E99, "press in the settlement view: Shift opens the square information box"),
    0x4340DB: ("MK_SHIFT", 0x434052, "double-click in the settlement view"),
    0x434DB4: ("MK_SHIFT", 0x434BED, "press on a unit in the world view: Shift only selects it, or selects the "
                                    "next unit of the category when it is already selected"),
    0x456BB6: ("MK_LBUTTON", 0x456B03, "mouse move over a percent bar of Building Production: a drag"),
    0x45D349: ("MK_LBUTTON", 0x45D30B, "mouse move over a volume bar of Personal Settings: a drag")}
NOT_MOUSE_FLAGS = {0x4329D4: "edge bit 4 of a border cell (0x4329c5)", 0x432A73: "edge bit 8 of a border cell"}
PUMP, PUMP_END, PUMP_SHA = 0x4411B8, 0x4412DD, "b70de954cf80e765"
PUMP_API = ["PeekMessageA", "IsDialogMessageA", "TranslateAcceleratorA", "TranslateMessage", "DispatchMessageA"]
PUMP_STEPS = [
    (0x4411CD, "PeekMessageA(&msg, 0, 0, 0, 1 = PM_REMOVE): without a message the routine returns 0"),
    (0x4411DA, "message 0x12 (WM_QUIT): stores 1 in 0x4dd91c and in the quit flag 0x4dd918; the routine will "
               "return 1. The message still goes through the steps from 0x441222 on"),
    (0x4411FB, "any other message while the cell 0x47fa8c is not 0 (a movie or still that a key or click may "
               "close): 0x100 (WM_KEYDOWN, any key) or 0x201 (left button down) calls 0x45417a and stores 0 in "
               "0x47fa8c. The message is not dropped: it goes on through the next steps"),
    (0x441222, "while the balloon cell 0x47816c is not 0: 0x201, 0x202, 0x204 or 0x205 calls 0x42621e; so does "
               "0x200 when the pointer (GetCursorPos) is not at 0x4bf6f0, 0x4bf6f4"),
    (0x441281, "while the modeless box 0x4dd908 is not 0: IsDialogMessageA(box, &msg); when it returns other "
               "than 0 the call ends here"),
    (0x44129D, "message 0x15 (WM_SYSCOLORCHANGE): calls the pointer d[0x47fc8c] and ends"),
    (0x4412AB, "TranslateAcceleratorA(main window d[0x4dd8c4], key table d[0x4dd8c0], &msg): when it returns "
               "other than 0 (a key of the table, sent as a command) the call ends here"),
    (0x4412C4, "TranslateMessage(&msg), then DispatchMessageA(&msg) at 0x4412d1")]


def key_state(exe):
    slots, stubs = imports(exe)
    names = {n.split("!")[1] for n in slots.values()}
    odd = sorted(n for n in names if any(w in n for w in KEY_IMPORT_WORDS) and n not in KEY_IMPORTS_KNOWN)
    if odd:
        raise ValueError("the exe imports %s: read its calls" % odd)
    sites = []
    for api in ("GetKeyState", "GetAsyncKeyState"):
        sites += calls_of(exe, [a for a, n in stubs.items() if n.endswith("!" + api)][0])
    if sorted(sites) != sorted(KEY_STATE_CALLS):
        raise ValueError("key-state calls at %s" % [h(c) for c in sorted(sites)])
    calls = []
    for c in sorted(KEY_STATE_CALLS):
        api, routine, no_tut, what, rule = KEY_STATE_CALLS[c]
        if stubs_name(exe, c + 5 + struct.unpack("<i", exe.read(c + 1, 4))[0]) != api or routine_of(exe, c) != routine:
            raise ValueError("key-state call 0x%x: not %s in 0x%x" % (c, api, routine))
        if exe.read(c - 2, 1)[0] == 0x6A:
            key, push = exe.read(c - 1, 1)[0], c - 2
        elif exe.read(c - 5, 1)[0] == 0x68:
            key, push = struct.unpack("<I", exe.read(c - 4, 4))[0], c - 5
        else:
            raise ValueError("key-state call 0x%x: key push not found" % c)
        nxt = c + 5
        while exe.read(nxt, 2) == bytes([0x33, 0xDB]):          # xor ebx,ebx between the call and the test
            nxt += 2
        if exe.read(nxt, 3) != bytes([0xF6, 0xC4, 0x80]):       # test ah,0x80: bit 15, the key is down now
            raise ValueError("key-state call 0x%x: the test after it is not test ah,0x80" % c)
        gate = exe.read(push - 9, 9)
        tut = gate[:2] == bytes([0x83, 0x3D]) and struct.unpack("<I", gate[2:6])[0] == TUTORIAL and \
            gate[6] == 0 and gate[7] == 0x75 and push - 7 in fixups(exe)
        if tut != no_tut:
            raise ValueError("key-state call 0x%x: tutorial test before it: %s" % (c, tut))
        e = {"call": h(c), "import": api, "routine": h(routine), "key": h(key), "key_name": VK_STATE[key],
             "test": "bit 15 of the result (test ah,0x80 at %s): the key is down at this moment" % h(nxt),
             "only_outside_the_tutorial": tut, "held_key_does": what, "rule": rule}
        if tut:
            e["tutorial_test"] = "cmp d[0x499c20],0 at %s: in the tutorial the key is not asked for" % h(push - 9)
        if key == 0x91:
            e["also_tested"] = "bit 0 of the result (test al,1 at 0x44e62f): pressed since the last call"
            if exe.read(0x44E62F, 2) != bytes([0xA8, 0x01]):
                raise ValueError("0x44e62f is not test al,1")
        calls.append(e)
    # mouse flags
    va, _, raw, rsize = exe.secs[0]
    d = exe.data
    found = [va + o - raw for o in range(raw, raw + rsize - 4)
             if d[o] == 0xF6 and d[o + 1] == 0x45 and d[o + 3] in (4, 8)]
    listed = sorted([a for a, v in MOUSE_FLAG_TESTS.items() if v[0] != "MK_LBUTTON"] + list(NOT_MOUSE_FLAGS))
    if found != listed:
        raise ValueError("tests of bit 4 or 8 of an argument at %s" % [h(a) for a in found])
    flags = []
    bits = {"MK_LBUTTON": 1, "MK_SHIFT": 4}
    for a in sorted(MOUSE_FLAG_TESTS):
        name, routine, what = MOUSE_FLAG_TESTS[a]
        b = exe.read(a, 4)
        if b[0] != 0xF6 or b[1] != 0x45 or b[3] != bits[name] or not (
                routine_of(exe, a) == routine or routine in (0x456B03, 0x45D30B)):
            raise ValueError("mouse flag test 0x%x: bytes %s" % (a, b.hex()))
        flags.append({"instruction": h(a), "flag": name, "bit": bits[name], "routine": h(routine), "what": what})
    return {
        "notes": [
            "The exe asks for the state of a key in four places: Alt three times, Scroll Lock once. It imports "
            "no other function that reads the keyboard (the script stops on an import whose name holds one of "
            "%s and is not listed)." % ", ".join(KEY_IMPORT_WORDS),
            "Shift is never asked for: it is read from the wParam of a mouse message (MK_SHIFT, bit 4) in "
            "four places. No instruction of the form test byte [ebp+n],8 reads MK_CONTROL: the two tests of "
            "bit 8 or 4 that are not mouse flags are in not_mouse_flags."],
        "calls": calls, "mouse_flag_tests": flags,
        "not_mouse_flags": [{"instruction": h(a), "what": w} for a, w in sorted(NOT_MOUSE_FLAGS.items())]}


def message_pump(exe):
    slots, stubs = imports(exe)
    got = hashlib.sha256(exe.read(PUMP, PUMP_END - PUMP)).hexdigest()[:16]
    if PUMP_SHA and got != PUMP_SHA:
        raise ValueError("message pump: SHA-256 %s" % got)
    api = []
    for n in PUMP_API:
        cs = calls_of(exe, [a for a, m in stubs.items() if m.endswith("!" + n)][0])
        if len(cs) != 1 or not PUMP <= cs[0] < PUMP_END:
            raise ValueError("%s is called at %s: not once in the pump" % (n, [h(c) for c in cs]))
        api.append({"import": n, "call": h(cs[0])})
    for a, _ in PUMP_STEPS:
        if not PUMP <= a < PUMP_END:
            raise ValueError("pump step 0x%x outside the routine" % a)
    fx = fixups(exe)
    cells = {}
    for cell, what in ((0x47FA8C, "a movie or still that a key or click may close is showing"),
                       (0x4DD908, "the handle of the open modeless box"),
                       (0x47816C, "the balloon help window")):
        at = sorted(a for a in fx if struct.unpack("<I", exe.read(a, 4))[0] == cell and
                    exe.secs[0][0] <= a < exe.secs[0][0] + exe.secs[0][3])
        cells[h(cell)] = {"what": what, "held_by_instructions_in": sorted({h(routine_of(exe, a)) for a in at}),
                          "instructions": len(at)}
    callers = [{"call": h(c), "routine": h(routine_of(exe, c))} for c in calls_of(exe, PUMP)]
    return {
        "notes": [
            "The program's only message loop: the one PeekMessageA call of the exe is here, and so are the "
            "only calls of IsDialogMessageA, TranslateAcceleratorA, TranslateMessage and DispatchMessageA. The "
            "exe does not import GetMessageA. Each call handles at most one message; the waiting loops and the "
            "turn's wait loop call it again and again (calls).",
            "While Windows runs a loop of its own (a modal dialog opened with DialogBoxParamA, a message box, "
            "the file dialog, a menu that is open) this routine is not running: no key of the key table sends a "
            "command, and a key or click does not close a movie or still.",
            "A key press that closes a movie or still is not used up: the same WM_KEYDOWN goes on to the "
            "modeless box, the key table and the dispatch, so a key of the table is also sent as its command. "
            "Only 0x100 closes: a key pressed with Alt held (WM_SYSKEYDOWN 0x104) and a right click do not.",
            "TranslateMessage turns key presses into WM_CHAR for the window with the focus. No window "
            "procedure has a case for it (window_procedures), so typed characters act only in a dialog's "
            "controls."],
        "routine": h(PUMP), "bytes": "%s to %s" % (h(PUMP), h(PUMP_END)), "sha256_16": got,
        "returns": "1 when the message was WM_QUIT, else 0",
        "steps": [{"at": h(a), "does": w} for a, w in PUMP_STEPS], "imports_called_only_here": api,
        "cells": cells, "calls": callers, "call_count": len(callers)}


# ---------------------------------------------------------------- step 4d: typed command codes, battle view keys

CODE_PROC, CODE_PROC_END = 0x444894, 0x444A4A
CODE_OPENER, CODE_OPENER_END = 0x444A4A, 0x444AFA
CODE_HASHES = [
    (CODE_PROC, CODE_PROC_END, "c741cc1498dd5058", "the procedure of Command Code Input"),
    (CODE_OPENER, CODE_OPENER_END, "9d79e22c2fa073d6", "the opener, command 961"),
    (0x4447B3, 0x444805, "c10ff58b5a0712ab", "the routine of MAKE IT SO"),
    (0x444805, 0x444853, "450b994ee2870f1d", "the routine of FRODO"),
    (0x444853, 0x444894, "3002608168067695", "the routine of GHOTI"),
    (0x4631F4, 0x463218, "94b726fec986e2ec", "upper-case a text"),
    (0x463218, 0x463240, "8220b25ebb8527d5", "upper-case a character"),
]
CODE_TEXTS = (0x480060, 0x480087)          # the five code texts lie here, one after the other
CODE_JUMPS = 0x444A94                      # the opener's jump table, results 0 to 5
CTYPE = 0x4B3C49                           # one flag byte a character; bit 8: a lower-case letter
CODE_RESULT = {
    1: {"routine": 0x4447B3, "does": [
        "nothing at all when the local colony has no home territory (word +6 of the colony record "
        "d[0x47fa78] is -1): no credits either",
        "adds 100 to each of the stocks 1 to 10 of the home territory (dwords at +0x3a + 4 r of territory "
        "record 0x4f241e + 0x6ce x home; loop 0x4447dc)",
        "adds 5,000 to the colony's credits (dword +0xc; 0x4447ec)",
        "redraws the status panel 0x44c27b(colony record) and the stats part 0x425287"]},
    2: {"routine": 0x444853, "does": [
        "learns the colony's current research: 0x44de3b(local player 0x4dd920, technology record 0x498be4 + "
        "40 x byte +0x3a of the colony record), the routine of Formulas 24; with nothing being researched "
        "(0) that is technology record 0",
        "picks the next project with 0x44ddb9(colony record, 0), the pick of F24.2, and stores it in byte "
        "+0x3a itself (0 when there is nothing to pick); no command 32 is sent",
        "redraws the stats part 0x425361"]},
    3: {"routine": 0x444805, "does": [
        "for every territory 1 to the territory count 0x47fb68 whose owner byte +0x20 is the local player: "
        "sets its colonists (word +0x30) to its housing capacity 0x43f788 and assigns its labor again "
        "(0x4281d3)",
        "redraws the stats part 0x4252f4 and the map 0x425168"]},
}
CODE_OPENER_CHECKS = [
    (0x444A4D, "833db0fa4700ff0f859e000000", "leaves unless 0x47fab0 is -1 (a single-player game)"),
    (0x444A5A, "b8f4fd42003b05389347000f858d000000", "leaves unless the version pointer 0x479338 holds 0x42fdf4 "
                                                   "(the full game)"),
    (0x444A88, "83f805776bff248594", "a result above 5 as an unsigned number (so -1 too) does nothing; the "
                                     "others go through the jump table 0x444a94"),
]
CODE_PROC_CHECKS = [
    (0x4448E0, "6a0e53", "init: the edit control 14"),
    (0x4448EE, "6aff6a0068b10000006a0e53", "init: EM_SETSEL (0xb1) with 0 and -1 for control 14: all its text is selected"),
    (0x444921, "6a3f8d45c0506a0e53", "OK: GetDlgItemTextA(dialog, 14, the 64-byte buffer at [ebp-0x40], 63): at "
                                     "most 62 characters are taken"),
    (0x44492F, "8d45c050e8", "the buffer is upper-cased in place by 0x4631f4"),
]

VIEW_CELL, REPLAY_CELL, VIEW_SAVED = 0x47FA9C, 0x478F44, 0x57E83C
REPLAY_START, REPLAY_END, COMBAT_REPORT = 0x452E86, 0x452F5A, 0x4357DC
COMBAT_REPORT_END = 0x435959
BATTLE_HASHES = [
    (REPLAY_START, REPLAY_END, "b270b6bf234e84ca", "start a battle replay"),
    (REPLAY_END, 0x452F95, "8301bbd882308693", "end a battle replay"),
    (COMBAT_REPORT, COMBAT_REPORT_END, "672099f7af1209ce", "the Combat Report"),
]
BATTLE_CHECKS = [
    (0x452EAA, "a19cfa4700a33ce85700", "the view is saved in 0x57e83c"),
    (0x452F0F, "c705448f470001000000", "the replay cell 0x478f44 becomes 1"),
    (0x452F25, "c7059cfa470002000000", "the view becomes 2"),
    (0x452F2F, "c705f0fa470002000000", "the stats bar cell 0x47faf0 becomes 2"),
    (0x452F62, "33c0a3448f4700", "the replay cell becomes 0"),
    (0x452F70, "a13ce85700a39cfa4700", "the view is put back from 0x57e83c"),
    (0x4358BC, "e8f7b80000833d18d94d00007509833d9cfa47000274e9", "the first wait loop of the Combat Report"),
    (0x435906, "e8adb80000833d18d94d00007509833d9cfa47000274e9", "the second wait loop of the Combat Report"),
    (0x4419C5, "33c0a39cfa4700", "the view becomes 0 (0x44195c)"),
    (0x44D07A, "33c0a39cfa4700", "the view becomes 0 (tutorial start 0x44d018)"),
    (0x435B2A, "83359cfa470001", "the view is flipped between 0 and 1 (0x435b18)"),
]
# Each routine a key's command calls that tests the view itself: the tests (address: the view it is compared
# with) and what the routine does in view 2. The script stops when a routine has another test.
BATTLE_ROUTINES = {
    0x43235C: ({0x43235F: 0}, False, "nothing: the routine leaves unless the view is 0"),
    0x43540D: ({0x435410: 0}, False, "nothing: the routine leaves unless the view is 0"),
    0x44AEA1: ({0x44AEA4: 1, 0x44AEC0: 2}, True,
               "flips the flat-building switch 0x480b10 and redraws the map (0x425168), as in the settlement "
               "view, where 0x44ac60 is called between the two"),
    0x435B3F: ({0x435B5C: 2, 0x435BAC: 0}, False, "nothing: the routine leaves when the view is 2"),
    0x435BEA: ({0x435C07: 2, 0x435C53: 0}, False, "nothing: the routine leaves when the view is 2"),
    0x4356EB: ({0x4356EF: 2}, False, "nothing: the routine leaves when the view is 2"),
    0x433690: ({0x433693: 0}, False, "nothing: the routine leaves unless the view is 0"),
    0x4250D5: ({0x4250D8: 2}, False, "nothing: the routine leaves when the view is 2"),
    0x4250EF: ({0x4250F2: 2}, False, "nothing: the routine leaves when the view is 2"),
    0x425111: ({0x425114: 2}, False, "nothing: the routine leaves when the view is 2"),
    COMBAT_REPORT: ({0x4357E2: 2, 0x4358CA: 2, 0x435914: 2}, False,
                    "nothing: the routine leaves at its first test when the view is 2 (the other two tests are "
                    "its wait loops)"),
    0x43544B: ({0x435457: 0}, True,
               "moves the view's origin with 0x435284: 50 pixels left or right, 25 up or down, each times the "
               "step argument (1 for a key), as in the settlement view; then redraws the map (0x425168)"),
}
BATTLE_SWITCH_TESTS = {650: (0x4450F3, 0), 651: (0x445103, 1), 807: (0x444FCC, 1)}
BATTLE_CALLEES = {
    0x425168: "redraws the map part by view",
    0x4253CE: "redraws the screen by view (0x44a66f draws the settlement view and the battle view)",
    0x43532A: "centres the world view on a cell",
    0x435B18: "switches between the world and the settlement view",
    REPLAY_START: "starts a battle replay",
}
VIEW_FORMS = {"833d": "cmp d[cell],n", "8335": "xor d[cell],n", "c705": "mov d[cell],n"}


def _sha(exe, lo, hi):
    return hashlib.sha256(exe.read(lo, hi - lo)).hexdigest()[:16]


def _hashes(exe, table, what):
    out = []
    for lo, hi, sha, name in table:
        got = _sha(exe, lo, hi)
        if sha != got:
            raise ValueError("%s: %s (0x%x to 0x%x) has SHA-256 %s" % (what, name, lo, hi, got))
        out.append({"routine": h(lo), "bytes": "%s to %s" % (h(lo), h(hi)), "sha256_16": got, "what": name})
    return out


def _zstr(exe, a):
    b = exe.read(a, 128)
    return b[:b.index(0)].decode("cp1252")


def _find_call(o, call):
    """The record of dialogs.json whose 'call' is the given address."""
    if isinstance(o, dict):
        if o.get("call") == call:
            return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            r = _find_call(v, call)
            if r:
                return r
    return None


def command_codes(exe, dialogs_path, cmds):
    hashes = _hashes(exe, CODE_HASHES, "command codes")
    for a, hx, _ in CODE_OPENER_CHECKS + CODE_PROC_CHECKS:
        check_bytes(exe, a, bytes.fromhex(hx), "command codes")
    fx = fixups(exe)
    stubs = imports(exe)[1]
    end_dialog = [a for a, m in stubs.items() if m.endswith("!EndDialog")][0]
    ends = [c for c in calls_of(exe, end_dialog) if CODE_PROC <= c < CODE_PROC_END]
    results = []
    for c in ends:
        b = exe.read(c - 3, 3)
        if b[0] != 0x6A or b[2] != 0x53:
            raise ValueError("EndDialog call 0x%x: not push n; push ebx" % c)
        results.append((c, b[1] - 256 if b[1] > 127 else b[1]))
    # the code texts: lea eax,[ebp-0x40]; mov edx,text
    d = exe.read(CODE_PROC, CODE_PROC_END - CODE_PROC)
    codes, o = [], 0
    while True:
        o = d.find(bytes.fromhex("8d45c0ba"), o)
        if o < 0:
            break
        site = CODE_PROC + o + 4
        if site not in fx:
            raise ValueError("command codes: 0x%x holds no relocated address" % site)
        t = struct.unpack_from("<I", d, o + 4)[0]
        nxt = [r for r in results if r[0] > site][0]
        codes.append({"order": len(codes) + 1, "text": _zstr(exe, t), "text_address": h(t),
                      "compared_at": h(CODE_PROC + o), "end_dialog_call": h(nxt[0]), "result": nxt[1]})
        o += 4
    held = sorted((a, struct.unpack("<I", exe.read(a, 4))[0]) for a in fx
                  if CODE_TEXTS[0] <= struct.unpack("<I", exe.read(a, 4))[0] < CODE_TEXTS[1])
    if [(a, v) for a, v in held] != [(int(c["compared_at"], 16) + 4, int(c["text_address"], 16)) for c in codes]:
        raise ValueError("command codes: the code texts are held at %s" % [(h(a), h(v)) for a, v in held])
    a = CODE_TEXTS[0]
    for c in codes:                              # the texts follow one another with nothing between
        if int(c["text_address"], 16) != a:
            raise ValueError("command codes: text at %s, expected %s" % (c["text_address"], h(a)))
        a += len(c["text"]) + 1
    if a != CODE_TEXTS[1] or [c["result"] for c in codes] != [1, 2, 3, 4, 5]:
        raise ValueError("command codes: texts end at %s, results %s" % (h(a), [c["result"] for c in codes]))
    rest = [r for r in results if r[0] not in {int(c["end_dialog_call"], 16) for c in codes}]
    if [r[1] for r in rest] != [-1, -1]:
        raise ValueError("command codes: other EndDialog calls %s" % rest)
    low = [i for i in range(256) if exe.read(CTYPE + i, 1)[0] & 8]
    if low != list(range(0x61, 0x7B)):
        raise ValueError("command codes: the lower-case flag is set for %s" % low)
    if struct.unpack("<I", exe.read(0x46322E, 4))[0] != CTYPE or 0x46322E not in fx:
        raise ValueError("command codes: 0x46322c does not test the flag table 0x%x" % CTYPE)
    # the opener's jump table
    targets = []
    for i in range(6):
        if CODE_JUMPS + 4 * i not in fx:
            raise ValueError("command codes: jump table entry %d is not relocated" % i)
        targets.append(struct.unpack("<I", exe.read(CODE_JUMPS + 4 * i, 4))[0])
    if CODE_JUMPS + 24 != targets[1]:
        raise ValueError("command codes: the jump table does not end at case 1")
    dj = json.load(open(dialogs_path, encoding="utf-8"))
    by_command = {}
    for c in cmds["cases"]:
        for r in c["calls"]:
            by_command.setdefault(r["routine"], []).extend(c["commands"])
    out = []
    for c in codes:
        n, t = c["result"], targets[c["result"]]
        e = {"result": n, "code": c["text"], "block": h(t)}
        b = exe.read(t, 5)
        if n in CODE_RESULT:
            r = CODE_RESULT[n]["routine"]
            if b[0] != 0xE8 or t + 5 + struct.unpack("<i", b[1:])[0] != r or exe.read(t + 5, 2) != b"\x5d\xc3":
                raise ValueError("command codes: case %d is not call 0x%x; pop ebp; ret" % (n, r))
            e["calls"] = h(r)
            e["does"] = CODE_RESULT[n]["does"]
            e["routine_called_at"] = [h(x) for x in calls_of(exe, r)]
            e["command_with_the_same_routine"] = sorted(x for x in by_command.get(h(r), []) if x != 961) or None
        elif n == 4:
            call = [x for x in calls_of(exe, [a for a, m in stubs.items() if m.endswith("!DialogBoxParamA")][0])
                    if t <= x < targets[5]]
            rec = _find_call(dj["dialogs"], h(call[0])) if len(call) == 1 else None
            if not rec or exe.read(call[0] + 5, 2) != b"\x5d\xc3":
                raise ValueError("command codes: case 4 is not one dialog call that dialogs.json has")
            tid = struct.unpack("<I", exe.read(int(rec["id_at"], 16) + 1, 4))[0]
            e["opens_dialog"] = {"template": tid, "title": dj["dialogs"][str(tid)]["title"], "call": rec["call"],
                                 "procedure": rec["procedure"], "modal": rec["modal"]}
            e["does"] = ["opens the dialog and leaves; its result is not used"]
        else:
            call = [x for x in calls_of(exe, 0x45A5FC) if t <= x < CODE_OPENER_END]
            rec = _find_call(dj["message_box"], h(call[0])) if len(call) == 1 else None
            if not rec:
                raise ValueError("command codes: case 5 is not one message box call that dialogs.json has")
            e["message_box"] = {"call": rec["call"], "title": rec["title"], "text": rec["text"],
                                "buttons": rec["buttons"], "advice": rec["advice"], "frame": rec["frame"]}
            e["does"] = ["shows the message box and leaves; its result is not used"]
        out.append(e)
    if targets[0] != CODE_OPENER_END - 2 or exe.read(targets[0], 2) != b"\x5d\xc3":
        raise ValueError("command codes: case 0 is not the routine's end")
    opener_calls = calls_of(exe, CODE_OPENER)
    dlg = dj["dialogs"]["8800"]
    edit = [c for c in dlg["controls"] if c["id"] == 14][0]
    return {
        "notes": [
            "Ctrl+F1 sends command 961, whose case calls the opener 0x444a4a. It opens Command Code Input "
            "(template 8800) only in a single-player game of the full version; otherwise the key does nothing.",
            "OK (id 1) reads the edit control, upper-cases the text and compares it with the five code texts "
            "in order; the dialog ends with the number of the first that is equal, and with -1 when none is. "
            "Esc and the close box (id 2; the template has no Cancel button) also end it with -1.",
            "The comparison is of the whole text, character by character up to and including the ending zero: "
            "nothing is trimmed, so a space before or after the code, or two spaces inside MAKE IT SO, makes "
            "the text a wrong one. Only the letters a to z are changed by the upper-casing (flag bit 8 of the "
            "table 0x4b3c49 is set for those 26 characters only), so the codes may be typed in either case.",
            "At most 62 characters are read. The edit control has no ES_AUTOHSCROLL style and the code sets "
            "no text limit, so the control itself takes only as much text as fits its width.",
            "The opener then acts on the dialog's result: 1 to 5 through the jump table 0x444a94, anything "
            "else (0, -1) does nothing. A wrong code gives no message.",
            "The routines of results 2 and 3 are also the cases of commands 963 and 962, which have none of "
            "the opener's two tests; no key or menu item sends those commands (commands)."],
        "key": "Ctrl+F1", "command": 961,
        "opener": {"routine": h(CODE_OPENER), "called_at": [h(x) for x in opener_calls],
                   "tests": [{"at": h(a), "bytes": hx, "what": w} for a, hx, w in CODE_OPENER_CHECKS[:2]],
                   "dialog_call": dlg["openers"][0]["call"], "result_test": CODE_OPENER_CHECKS[2][2],
                   "jump_table": {"address": h(CODE_JUMPS), "blocks": {str(i): h(t) for i, t in enumerate(targets)}}},
        "dialog": {"template": 8800, "title": dlg["title"], "procedure": h(CODE_PROC),
                   "edit_control": {"id": 14, "style_names": edit["style_names"]},
                   "steps": [{"at": h(a), "bytes": hx, "what": w} for a, hx, w in CODE_PROC_CHECKS],
                   "upper_case": {"routine": "0x4631f4", "character_routine": "0x463218", "flag_table": h(CTYPE),
                                  "flag": 8, "characters_changed": "a to z (0x61 to 0x7a), each less 0x20"},
                   "end_dialog_calls": [{"call": h(c), "result": r} for c, r in results],
                   "result_when_no_code_is_equal": -1, "result_of_id_2": -1},
        "codes": codes, "results": out, "routines_checked_by_hash": hashes}


def battle_keys(exe, acc, cmds, state):
    hashes = _hashes(exe, BATTLE_HASHES, "battle keys")
    for a, hx, _ in BATTLE_CHECKS:
        check_bytes(exe, a, bytes.fromhex(hx), "battle keys")
    fx = fixups(exe)
    lo, hi = exe.secs[0][0], exe.secs[0][0] + exe.secs[0][3]

    def holders(cell):
        return sorted(a for a in fx if struct.unpack("<I", exe.read(a, 4))[0] == cell)

    forms, by_routine, stores = {}, {}, []
    for a in holders(VIEW_CELL):
        if not lo <= a < hi:
            raise ValueError("battle keys: the view cell's address is held in data at 0x%x" % a)
        b = exe.read(a - 2, 7)
        r = routine_of(exe, a)
        if b[1] == 0xA3:
            form, n = "mov d[cell],eax", None
            stores.append((a - 1, r, None))
        elif b[1] == 0xA1:
            form, n = "mov eax,d[cell]", None
        elif b[:2].hex() in VIEW_FORMS:
            form, n = VIEW_FORMS[b[:2].hex()], b[6]
            if b[0] == 0xC7:
                n = struct.unpack("<I", exe.read(a + 4, 4))[0]
                stores.append((a - 2, r, n))
            elif b[1] == 0x35:
                stores.append((a - 2, r, "xor %d" % n))
        else:
            raise ValueError("battle keys: instruction form %s at 0x%x holds the view cell" % (b[:2].hex(), a))
        forms[form] = forms.get(form, 0) + 1
        if form == "cmp d[cell],n":
            by_routine.setdefault(r, {})[a - 2] = n
    if [(a, n) for a, _, n in stores] != [(0x435B2A, "xor 1"), (0x4419C7, None), (0x44D07C, None),
                                           (0x452F25, 2), (0x452F75, None)]:
        raise ValueError("battle keys: the view cell is written at %s" % [(h(a), n) for a, _, n in stores])
    saved = holders(VIEW_SAVED)
    if saved != [0x452EB0, 0x452F71]:
        raise ValueError("battle keys: the saved view 0x57e83c is held at %s" % [h(a) for a in saved])
    replay_writes = [a for a in holders(REPLAY_CELL) if exe.read(a - 1, 1)[0] == 0xA3 or exe.read(a - 2, 2) == b"\xc7\x05"]
    if replay_writes != [0x42FBDD, 0x452F11, 0x452F65]:
        raise ValueError("battle keys: the replay cell is written at %s" % [h(a) for a in replay_writes])
    for r, (tests, _, _) in BATTLE_ROUTINES.items():
        if by_routine.get(r, {}) != tests:
            raise ValueError("battle keys: routine 0x%x tests the view at %s" % (
                r, {h(a): n for a, n in by_routine.get(r, {}).items()}))
    sw = int(cmds["switch"], 16)
    if by_routine.get(sw, {}) != {a: n for a, n in BATTLE_SWITCH_TESTS.values()}:
        raise ValueError("battle keys: the switch tests the view at %s" % by_routine.get(sw))
    # menu state during a replay
    init = [r for r in state["routines"] if r["routine"] == "0x444592"][0]
    grayed_items = sorted(c["command"] for c in init["calls"] if c.get("condition") == REPLAY and
                          c.get("flags_named_when_true") == "MF_GRAYED")
    gray_routine = [r for r in state["routines"] if r["routine"] == "0x43576f"][0]
    gray_call = [c["call"] for c in gray_routine["calls"] if c["import"] == "EnableMenuItem"][0]
    grayed_places = {p["menu"] for p in state["by_position"] if gray_call in p["grayed_by"] and p["menu"]}
    kept = [p["menu"] for p in state["by_position"] if p["menu"] and p["menu"] not in grayed_places]
    if kept != ["Map"]:
        raise ValueError("battle keys: the replay keeps the menus %s" % kept)
    case_of = {}
    for c in cmds["cases"]:
        for n in c["commands"]:
            case_of[n] = c
    keys, counts = [], {}
    for e in acc["entries"]:
        n, c = e["command"], case_of.get(e["command"])
        k = {"key": e["key_name"], "command": n, "what": c["what"] if c else None, "menu": e.get("menu")}
        if e.get("menu") is None:
            k["command_sent"] = "yes: the key is not a menu item"
            sent = "yes"
        elif n in grayed_items:
            k["command_sent"] = "no: the item is grayed at WM_INITMENU while a battle is replayed (0x444592)"
            sent = "no"
        elif e["menu"] in grayed_places:
            k["command_sent"] = ("not sent in play: the item itself is not grayed, but its menu is, by its place on the "
                                 "bar (0x43576f), and Windows then sends no command (see notes)")
            sent = "not known"
        else:
            k["command_sent"] = "yes: neither the item nor its menu is grayed"
            sent = "yes"
        if c is None:
            k["in_the_battle_view"] = "nothing: the command has no case"
            acts = False
        elif n in BATTLE_SWITCH_TESTS:
            a, v = BATTLE_SWITCH_TESTS[n]
            k["view_tests"] = [{"at": h(a), "in": h(sw), "compared_with": v}]
            k["in_the_battle_view"] = "nothing: the switch runs the case only in view %d" % v
            acts = False
        else:
            acts, texts, tests, callees = False, [], [], {}
            for r in [int(x["routine"], 16) for x in c["calls"]]:
                if r in BATTLE_ROUTINES:
                    t, does, text = BATTLE_ROUTINES[r]
                    tests += [{"at": h(a), "in": h(r), "compared_with": v} for a, v in sorted(t.items())]
                    texts.append(text)
                    acts = acts or does
                else:
                    if by_routine.get(r):
                        raise ValueError("battle keys: routine 0x%x tests the view and is not listed" % r)
                    texts.append("as in the other views: the routine %s has no test of the view" % h(r))
                    acts = True
                for t in sorted(x for x in reach(exe, r, 1) if lo <= x < hi and x in by_routine or x == 0x435B18):
                    if t == r:
                        continue
                    if t not in BATTLE_CALLEES:
                        raise ValueError("battle keys: 0x%x calls 0x%x, which holds the view cell" % (r, t))
                    callees[h(t)] = BATTLE_CALLEES[t]
            if tests:
                k["view_tests"] = tests
            if callees:
                k["routines_called_that_hold_the_view_cell"] = callees
            k["in_the_battle_view"] = "; ".join(dict.fromkeys(texts))
        k["acts_in_the_battle_view"] = ("no" if not acts or sent == "no" else
                                        "yes" if sent == "yes" else "only if the command is sent")
        counts[k["acts_in_the_battle_view"]] = counts.get(k["acts_in_the_battle_view"], 0) + 1
        keys.append(k)
    table_holders = {}
    for r, name in ((0x452FF6, "Replay Battle"), (0x453072, "Previous Battle"), (0x45309F, "Next Battle"),
                    (REPLAY_END, "Exit Battle Report"), (COMBAT_REPORT, "Combat Report")):
        table_holders[h(r)] = {"what": name, "address_stored_at": [h(a) for a in holders(r)],
                               "called_at": [h(x) for x in calls_of(exe, r)]}
    return {
        "notes": [
            "The battle view is view 2 of the game view (cell 0x47fa9c: 0 world, 1 settlement, 2 battle). One "
            "instruction stores 2 there, 0x452f25 in the replay start 0x452e86, so the battle view exists only "
            "while a battle of the Combat Report is replayed; the replay cell 0x478f44 is 1 for the same time. "
            "The replay end 0x452f5a puts back the view saved at the start.",
            "The Combat Report 0x4357dc starts the replay and then runs the message pump 0x4411b8 until the "
            "view is no longer 2 or the program is closing (0x4dd918), so the key table works during a replay "
            "as at any other time: a key sends its command to the switch 0x444b09, whose gate (commands) "
            "applies as in every view. The game view's procedure has no case for a key (window_procedures).",
            "Before the replay 0x43576f grays every menu but Map by its place on the bar, and 0x4357a8 "
            "enables them all after it. While the replay cell is set, the menu state routine 0x444592 grays "
            "nine items of the Map menu at WM_INITMENU (commands %s); Windows sends that message for a key "
            "whose command is a menu item before it looks at the item, and sends no command for a grayed "
            "item (Microsoft's description of TranslateAccelerator)." % ", ".join(str(x) for x in grayed_items),
            "command_sent says what follows from that for each key. Whether Windows also stops a key when only its "
            "menu is grayed is not in the exe, but the running game shows it: F3 and F4, two keys of the five menus "
            "grayed by place, did nothing during a replay (2026-12-18; the other 14 were not tried; spec .559128). "
            "So none of these 16 keys acts in the battle view. in_the_battle_view says what the command's routine does in view 2 when the "
            "command is sent.",
            "The replay's own controls (Replay, Previous Battle, Next Battle, Exit Battle Report) are toolbar "
            "buttons: their routines are held only by the button tables (replay_routines) and no key reaches "
            "them. Esc does not end a replay: its command 410 only cancels the mouse mode and closes a movie, an advisor clip and the balloon help (0x4444d1).",
            "The battle view takes no mouse press on the map (F37.13), so the Shift and Alt tests of "
            "key_state, which are in the world and settlement presses and drops, are not reached in it."],
        "view_cell": {"address": h(VIEW_CELL), "values": {"0": "world", "1": "settlement", "2": "battle"},
                      "instructions_holding_it": sum(forms.values()), "by_form": forms,
                      "written_at": [{"at": h(a), "routine": h(r), "value": (
                          n if n is not None else "the saved view d[0x57e83c]" if a == 0x452F75 else 0)}
                          for a, r, n in stores],
                      "saved_view_cell": {"address": h(VIEW_SAVED), "written_at": "0x452eaf", "read_at": "0x452f70"}},
        "replay_cell": {"address": h(REPLAY_CELL), "set_at": "0x452f0f", "cleared_at": ["0x42fbdc", "0x452f64"]},
        "steps": [{"at": h(a), "bytes": hx, "what": w} for a, hx, w in BATTLE_CHECKS],
        "replay_start_called_at": [{"call": h(x), "routine": h(routine_of(exe, x))} for x in calls_of(exe, REPLAY_START)],
        "replay_routines": table_holders,
        "menus_grayed_by_place_during_a_replay": sorted(grayed_places),
        "map_items_grayed_during_a_replay": grayed_items,
        "counts": {"keys": len(keys), "acts_in_the_battle_view": counts},
        "keys": keys, "routines_checked_by_hash": hashes}


# ---------------------------------------------------------------- step 5: toolbars (session 180)

# Two routines with no "push ebp; mov ebp,esp" start, which routine_of cannot find: first instruction -> its bytes.
FRAMELESS_TOOLBAR_ROUTINES = {0x44C899: "33c0a398fa4700", 0x44C8C2: "33c0a398fa4700"}


def toolbar_routine_of(exe, a):
    """routine_of, with the two routines of FRAMELESS_TOOLBAR_ROUTINES."""
    start = routine_of(exe, a)
    for s, b in FRAMELESS_TOOLBAR_ROUTINES.items():
        check_bytes(exe, s, bytes.fromhex(b), "start of a routine without a frame")
        if start < s <= a:
            start = s
    return start


# Steve's decision of 2026-12-17 (REVIEW_QUEUE line 38): the whole toolbar records, here.
TOOLBAR_LISTS = [(0x480C84, "world"), (0x4810A4, "settlement"), (0x4814F4, "battle")]
TOOLBAR_LIST_IN_USE = 0x4816D4          # the list shown; the three lists end here
TOOLBAR_RECORD = 0x30
TOOLBAR_KINDS = {0: "end of list", 1: "gap", 2: "readout", 3: "button"}
TOOLBAR_FLAGS = [(0x8000, "toggle"), (0x4000, "disabled"), (0x0001, "pressed")]
TOOLBAR_COLUMNS = [
    ("record", "index in its list"), ("address", "address of the record"),
    ("help_entry", "+0x0 signed byte: Interface help entry shown on a right click (-1 none)"),
    ("name_pointer", "+0x2 32-bit address of the tooltip name"), ("name", "the text at name_pointer"),
    ("id", "+0x6 signed 16-bit: button id (-1 for a gap; the tutorial enables buttons by id)"),
    ("kind", "+0x8 signed 16-bit: 0 end of list, 1 gap, 2 readout, 3 button"), ("kind_name", "kind in words"),
    ("icon_frame", "+0xa signed 16-bit: frame of sprite group 4 or 5 (-1 none)"),
    ("flags", "+0xc 16-bit: 0x8000 toggle, 0x4000 disabled, 1 pressed"), ("flags_named", "flags in words"),
    ("width_units", "+0xe signed 16-bit: width in units (a unit is the toolbar height - 10 pixels)"),
    ("rectangle", "+0x10 four signed 16-bit numbers x, y, width, height: 0 in the file, filled at layout"),
    ("picture", "+0x18 32-bit picture pointer: 0 in the file, filled when the sprites are loaded (0x44c180)"),
    ("readout_text", "+0x1c 16 bytes: the readout text, ended by a 0 (the bytes after it are 0 in the file)"),
    ("routine", "+0x2c 32-bit address of the routine a click on the button calls (null: none)"),
    ("commands_calling_the_routine", "the menu or key commands whose case calls the same routine (commands)")]


def toolbars(exe, cmds):
    """The 55 records of the three toolbar lists, every byte of each read from the exe. The lists follow one another
    and each ends with a record of kind 0; the last ends at the cell 0x4816d4. The relocation table must hold, inside
    the lists, exactly the name pointer (+0x2) of every record and the routine (+0x2c) of every record whose routine
    is not 0, and, pointing into the lists, only the three list addresses; the script stops otherwise."""
    fx = fixups(exe)
    dw = lambda a: struct.unpack("<I", exe.read(a, 4))[0]
    by_routine = {}
    for c in cmds["cases"]:
        for k in c["calls"]:
            by_routine.setdefault(k["routine"], []).extend(c["commands"])
    lists, a, want_fx, n = [], TOOLBAR_LISTS[0][0], set(), 0
    for base, view in TOOLBAR_LISTS:
        if a != base:
            raise ValueError("toolbar list %s starts at 0x%x, the list before it ends at 0x%x" % (view, base, a))
        recs = []
        while True:
            r = exe.read(a, TOOLBAR_RECORD)
            help_, pad, name_p, ident, kind, frame, flags, width = struct.unpack_from("<bBIhhhHh", r, 0)
            rect = list(struct.unpack_from("<hhhh", r, 0x10))
            picture, routine = struct.unpack_from("<I", r, 0x18)[0], struct.unpack_from("<I", r, 0x2C)[0]
            text = r[0x1C:0x2C]
            z = text.find(b"\0")
            if pad or any(rect) or picture or z < 0 or any(text[z:]):
                raise ValueError("toolbar record 0x%x: bytes the file leaves 0 are not 0: %s" % (a, r.hex()))
            if kind not in TOOLBAR_KINDS or flags & ~sum(b for b, _ in TOOLBAR_FLAGS):
                raise ValueError("toolbar record 0x%x: kind %d, flags 0x%x" % (a, kind, flags))
            if name_p == 0 or a + 2 not in fx or (routine != 0) != (a + 0x2C in fx):
                raise ValueError("toolbar record 0x%x: name or routine pointer not relocated" % a)
            if routine and exe.read(routine, 3) != bytes([0x55, 0x8B, 0xEC]) and exe.read(routine - 1, 1) != b"\xc3":
                raise ValueError("toolbar record 0x%x: routine 0x%x is not a routine start" % (a, routine))
            want_fx |= {a + 2} | ({a + 0x2C} if routine else set())
            recs.append({"record": len(recs), "address": h(a), "help_entry": help_, "name_pointer": h(name_p),
                         "name": exe.cstr(name_p), "id": ident, "kind": kind, "kind_name": TOOLBAR_KINDS[kind],
                         "icon_frame": frame, "flags": h(flags),
                         "flags_named": [w for b, w in TOOLBAR_FLAGS if flags & b], "width_units": width,
                         "rectangle": rect, "picture": h(picture), "readout_text": text[:z].decode("cp1252"),
                         "routine": h(routine) if routine else None,
                         "commands_calling_the_routine": sorted(by_routine.get(h(routine), [])) if routine else []})
            a += TOOLBAR_RECORD
            if kind == 0:
                break
        lists.append({"view": view, "address": h(base), "records": len(recs),
                      "buttons": sum(1 for x in recs if x["kind"] == 3), "rows": recs})
        n += len(recs)
    if a != TOOLBAR_LIST_IN_USE:
        raise ValueError("toolbar lists end at 0x%x, not at the list cell 0x%x" % (a, TOOLBAR_LIST_IN_USE))
    lo = TOOLBAR_LISTS[0][0]
    inside = {x for x in fx if lo <= x < a}
    if inside != want_fx:
        raise ValueError("toolbar lists: relocated dwords %s not name or routine fields" % [
            h(x) for x in sorted(inside ^ want_fx)])
    held = {}
    for x in sorted(fx):
        v = dw(x)
        if lo <= v < a:
            if v not in [b for b, _ in TOOLBAR_LISTS]:
                raise ValueError("0x%x holds 0x%x, inside a toolbar list" % (x, v))
            code = exe.secs[0][0] <= x < exe.secs[0][0] + exe.secs[0][3]
            held.setdefault(v, []).append({"held_at": h(x), "routine": h(toolbar_routine_of(exe, x)) if code else None,
                                           **({} if code else {"data": "the cell of the list in use, %s at the "
                                                                       "start" % h(v)} if x == TOOLBAR_LIST_IN_USE
                                              else {"data": "a data cell"})})
    for L, (base, _) in zip(lists, TOOLBAR_LISTS):
        L["address_held_at"] = held.get(base, [])
    if n != 55:
        raise ValueError("toolbar records: %d, expected 55" % n)
    return {"notes": [
                "The three toolbar lists of the world, settlement and battle views, every record whole (48 bytes, "
                "layout in columns; UI U2.2). The list shown is the one whose address the cell 0x4816d4 holds "
                "(the settlement list in the file); 0x43be42 picks it by the view. Each list ends with a record of "
                "kind 0, whose other fields are not used.",
                "Gaps are named 'Nothing' (0x4816f6). rectangle and picture are 0 in the file: the layout "
                "(0x44bf9e) and the sprite loader (0x44c180) fill them in. A button's click calls its routine; "
                "commands_calling_the_routine names the menu and key commands whose case calls the same routine "
                "(the routines of the other buttons are reached from the toolbar only).",
                "The relocation table holds, inside the lists, exactly every record's name pointer and every "
                "routine that is not 0, and no relocated dword points inside a list but at its start "
                "(address_held_at)."],
            "record_size": TOOLBAR_RECORD, "list_in_use_cell": h(TOOLBAR_LIST_IN_USE),
            "kinds": {str(k): v for k, v in TOOLBAR_KINDS.items()},
            "flags": {h(b): w for b, w in TOOLBAR_FLAGS},
            "columns": [{"key": k, "what": w} for k, w in TOOLBAR_COLUMNS],
            "counts": {"records": n, "lists": len(lists), "buttons": sum(L["buttons"] for L in lists)},
            "lists": lists}


_STUBS = {}


def stubs_name(exe, t):
    if id(exe) not in _STUBS:
        _STUBS[id(exe)] = imports(exe)[1]
    n = _STUBS[id(exe)].get(t)
    return n.split("!")[1] if n else None


def build(exe, data_dir):
    res = Res(exe)
    menu = read_menu(exe, res)
    acc = read_accel(exe, res, menu)
    state = menu_state(exe, menu)
    cmds = commands(exe, menu, acc)
    return {"source": "DEADLOCK.exe v1.31 (GOG), SHA-256 c60867df...; made by rewrite/tools/menus_keys.py",
            "notes": ["Addresses are exe addresses (image base 0x400000). Command numbers are the WM_COMMAND "
                      "ids the main window gets; what each command does is in the rules spec, F37.1 and F37.2, "
                      "and the layout in the Original UI Spec, U3.",
                      "Texts are Windows-1252 as decoded from the resource's UTF-16; each keeps its address."],
            "menu": menu, "accelerators": acc, "menu_against_keys": against(menu, acc), "loading": loading(exe), "menu_state": state, "main_window": main_window(exe),
            "window_procedures": window_procedures(exe),
            "dialog_keys": dialog_keys(exe, os.path.join(data_dir, "dialogs.json")),
            "key_state": key_state(exe), "message_pump": message_pump(exe),
            "commands": cmds,
            "command_codes": command_codes(exe, os.path.join(data_dir, "dialogs.json"), cmds),
            "battle_keys": battle_keys(exe, acc, cmds, state),
            "toolbars": toolbars(exe, cmds)}


def dumps(data):
    """JSON with one item, table entry or call per line."""
    def line(x):
        return json.dumps(x, ensure_ascii=False)

    def block(v, ind):
        pad = " " * ind
        if isinstance(v, dict) and v and any(isinstance(x, (dict, list)) for x in v.values()):
            parts = ["%s%s: %s" % (pad + "  ", json.dumps(k), block(x, ind + 2)) for k, x in v.items()]
            return "{\n" + ",\n".join(parts) + "\n" + pad + "}"
        if isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            return "[\n" + ",\n".join(pad + "  " + (line(x) if len(line(x)) <= 700 else block(x, ind + 2))
                                      for x in v) + "\n" + pad + "]"
        if isinstance(v, list) and v and all(isinstance(x, str) for x in v) and len(line(v)) > 110:
            return "[\n" + ",\n".join(pad + "  " + line(x) for x in v) + "\n" + pad + "]"
        return line(v)

    return block(data, 0)


# ---------------------------------------------------------------- checks

def check_resdump(data, exe_path, resdump):
    """resdump.py as a second parser of both resources."""
    diffs = []

    def run(what):
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", resdump, exe_path, what], capture_output=True,
                           text=True, encoding="utf-8")
        if r.returncode:
            sys.exit("resdump.py failed: " + r.stderr.strip()[-300:])
        return [x.rstrip("\n") for x in r.stdout.splitlines()]

    mine = ["MENU %d" % data["menu"]["resource"]["id"]]
    for q in data["menu"]["popups"]:
        mine.append("POPUP %r" % q["text"])
        for i in q["items"]:
            mine.append("        ----" if i.get("separator") else "  %5d %r" % (i["command"], i["text"]))
    theirs = run("menu")
    n = len(mine)
    for a, b in zip(mine, theirs):
        if a != b:
            diffs.append("menu line: %r, resdump.py %r" % (a, b))
    if len(mine) != len(theirs):
        diffs.append("menu: %d lines, resdump.py %d" % (len(mine), len(theirs)))
    mine = ["ACCEL %d" % data["accelerators"]["resource"]["id"]]
    for e in data["accelerators"]["entries"]:
        mine.append("  %-12s -> %4d   (flags %s, key %s)" % (e["key_name"], e["command"], e["flags"], e["key"]))
    theirs = run("accel")
    n += len(mine)
    for a, b in zip(mine, theirs):
        if a != b:
            diffs.append("key table line: %r, resdump.py %r" % (a, b))
    if len(mine) != len(theirs):
        diffs.append("key table: %d lines, resdump.py %d" % (len(mine), len(theirs)))
    return n, diffs


NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}


def ui_form(s):
    """A text as the UI doc writes it: three dots as one character, a minus sign for the hyphen key."""
    return s.replace("...", "…")


def check_ui(data, ui_path):
    """Section U3 of the Original UI Spec: the menu table, the key table and their sentences."""
    text = open(ui_path, encoding="utf-8").read().split("\n")
    diffs, n = [], 0
    start = next(k for k, l in enumerate(text) if re.match(r"## \[\S+\] U3 ", l))
    stop = next(k for k in range(start + 1, len(text)) if text[k].startswith("## "))
    sec = text[start:stop]

    def rows(head):
        k = next((k for k, l in enumerate(sec) if l.split("] ", 1)[-1].startswith(head)), None)
        if k is None:
            raise ValueError("UI doc: no table row starting %r" % head)
        out = []
        for l in sec[k + 1:]:
            body = l.split("] ", 1)[-1]
            if not body.startswith("| "):
                break
            out.append((l.split("]")[0].lstrip("["), [c.strip() for c in body.strip().strip("|").split(" | ")]))
        return out

    menu, acc = data["menu"], data["accelerators"]
    # the opening sentence
    m = re.search(r"The menu bar has (\w+) menus \(menu resource (\d+)\) and (\d+) keys \(accelerator table (\d+)\)",
                  "\n".join(sec))
    if not m:
        diffs.append("U3: the opening sentence (menus, resource, keys, table) was not found")
    else:
        n += 4
        got = (NUMBER_WORDS.get(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)))
        want = (menu["counts"]["popups"], menu["resource"]["id"], acc["counts"]["entries"], acc["resource"]["id"])
        if got != want:
            diffs.append("U3 opening sentence: %s, the exe has %s" % (got, want))
    # U3.1: one row per menu
    r31 = rows("| Menu | Items in order (command) |")
    if len(r31) != len(menu["popups"]):
        diffs.append("U3.1: %d rows, %d menus" % (len(r31), len(menu["popups"])))
    for (rid, cells), q in zip(r31, menu["popups"]):
        parts = []
        for i in q["items"]:
            if i.get("separator"):
                parts.append("—")
                continue
            left = i["text"].split("\t")[0].rstrip(" ")
            key = i["key_text"]
            if key == "-":
                key = "−"
            parts.append(ui_form(left) + (" " + key if key else "") + " (%d)" % i["command"])
            n += 3
        want = [q["text"], " · ".join(parts)]
        n += 1
        if cells != want:
            diffs.append("U3.1 row %s (%s): the doc has %r, the exe gives %r" % (rid, q["label"], cells, want))
    # U3.2: keys in groups
    r32 = rows("| Key | Command | In the menu |")
    pairs, in_menu = [], {}
    for rid, cells in r32:
        if len(cells) != 3:
            diffs.append("U3.2 row %s: %d cells" % (rid, len(cells)))
            continue
        keys, cmds, where = cells
        m = re.fullmatch(r"(\S+)(\d) … \1(\d)", keys)
        ks = [m.group(1) + str(v) for v in range(int(m.group(2)), int(m.group(3)) + 1)] if m else keys.split(", ")
        cs = []
        for part in re.sub(r"\s*\(.*\)$", "", cmds).split(", "):
            m = re.fullmatch(r"(\d+)–(\d+)", part)
            if m:
                cs += list(range(int(m.group(1)), int(m.group(2)) + 1))
            elif part.isdigit():
                cs.append(int(part))
            else:
                diffs.append("U3.2 row %s: command %r not read" % (rid, part))
        if len(ks) != len(cs):
            diffs.append("U3.2 row %s: %d keys, %d commands" % (rid, len(ks), len(cs)))
            continue
        for k, c in zip(ks, cs):
            pairs.append((k.replace("−", "-"), c))
            in_menu[c] = where
    want = [(e["key_name"], e["command"]) for e in acc["entries"]]
    n += 2 * len(want)
    for p in sorted(set(want) - set(pairs)):
        diffs.append("U3.2: the key table's %s -> %d is not in the doc" % p)
    for p in sorted(set(pairs) - set(want)):
        diffs.append("U3.2: the doc's %s -> %d is not in the key table" % p)
    if len(pairs) != len(set(pairs)):
        diffs.append("U3.2: a key is listed twice")
    for e in acc["entries"]:
        if e["command"] in in_menu:
            n += 1
            want_where = e["menu"] if e["menu"] else "no"
            if in_menu[e["command"]] != want_where:
                diffs.append("U3.2: command %d, the doc says menu %r, the exe %r" % (
                    e["command"], in_menu[e["command"]], want_where))
    # the notes under the tables
    joined = "\n".join(sec)
    m = re.search(r"tax-level items \((\d+)–(\d+)\) are not in the resource", joined)
    n += 1
    if not m:
        diffs.append("U3.1 notes: the sentence on the tax-level items was not found")
    else:
        ids = set(range(int(m.group(1)), int(m.group(2)) + 1))
        have = {i["command"] for q in menu["popups"] for i in q["items"] if "command" in i}
        keyed = {e["command"] for e in acc["entries"]}
        if ids & have or not ids <= keyed:
            diffs.append("U3.1 notes: items %s: in the menu %s, in the key table %s" % (
                sorted(ids), sorted(ids & have), sorted(ids & keyed)))
    n += 1
    if "numeric-keypad keys only" not in joined:
        diffs.append("U3.1 notes: the sentence on the keypad + and - was not found")
    elif [x["command"] for x in data["menu_against_keys"]["different_wording"]] != [650, 651]:
        diffs.append("U3.1 notes: the keypad sentence no longer fits menu_against_keys")
    n += 1
    if "Alt+F4 but has no entry of its own in table 400" not in joined:
        diffs.append("U3.2: the sentence on Alt+F4 was not found")
    elif [x["command"] for x in data["menu_against_keys"]["key_text_without_a_table_entry"]] != [160]:
        diffs.append("U3.2: the Alt+F4 sentence no longer fits menu_against_keys")
    # every address the section gives for loading and use must be one this file lists
    known = set()
    for c in data["loading"]["calls"]:
        known |= {c["call"], c["routine"]}
    known |= set(data["loading"]["cells"].values())
    net = data["loading"]["key_table_passed_to_network_library"]
    known |= {net["call"], net["routine"], net["function_pointer"]}
    m = re.search(r"\[(\S+)\] Menu and key table in the code[^\n]*", joined)
    if m:
        for a in re.findall(r"0x[0-9a-f]{6}", m.group(0)):
            n += 1
            if a not in known:
                diffs.append("U3 %s: address %s is not in loading" % (m.group(1), a))
        for c in data["loading"]["calls"]:
            n += 1
            if c["call"] not in m.group(0):
                diffs.append("U3 %s: the call %s (%s) is not named" % (m.group(1), c["call"], c["import"]))
        n += 1
        if net["call"] not in m.group(0) or "NetInitDLLPtrs" not in m.group(0):
            diffs.append("U3 %s: the NetInitDLLPtrs call %s is not named" % (m.group(1), net["call"]))
    else:
        diffs.append("U3: no paragraph 'Menu and key table in the code'")
    return n, diffs


def check_state(data, spec_path, ui_path):
    """F37.2 of the rules spec and the menu state paragraph of U3 against menu_state."""
    st, diffs, n = data["menu_state"], [], 0
    line = [l for l in open(spec_path, encoding="utf-8") if re.match(r"\[\S+\] F37\.2 Menu state", l)]
    if len(line) != 1:
        return 0, ["spec: %d paragraphs start 'F37.2 Menu state'" % len(line)]
    t = line[0]

    def has(what, text, src=None):
        nonlocal n
        n += 1
        if text not in (src or t):
            diffs.append("%s: %r is not in the paragraph" % (what, text))

    for r in st["routines"]:
        has("F37.2 routine", r["routine"])
    has("F37.2 WM_INITMENU call", "0x4452cb")
    has("F37.2", "WM_INITMENU")
    both = [x["command"] for x in st["by_item"] if not x["stays_grayed"]]
    in_call_order = sorted(both, key=lambda c: next(x["grayed_by"][0] for x in st["by_item"] if x["command"] == c))
    has("F37.2 items grayed during a replay", "(%s) are grayed" % ", ".join(map(str, in_call_order)))
    stay = [x["command"] for x in st["by_item"] if x["stays_grayed"]]
    has("F37.2 items never enabled again", "these three items (%s) again" % ", ".join(map(str, stay)))
    absent = st["commands_that_are_not_menu_items"]
    runs = "%d\u2013%d" % (absent[0], absent[5]), "%d\u2013%d" % (absent[6], absent[9])
    if absent != list(range(absent[0], absent[0] + 6)) + list(range(absent[6], absent[6] + 4)):
        diffs.append("commands that are not menu items: %s" % absent)
    has("F37.2 check marks", "on %s for the tax level" % runs[0])
    has("F37.2 check marks", "on %s for the debug flags" % runs[1])
    never = st["items_never_grayed_one_by_one"]
    map_never = [c for c in never if any(c == i.get("command") for i in data["menu"]["popups"][1]["items"])]
    has("F37.2 Map item never grayed", "Show Flat Buildings (%s)" % ", ".join(map(str, map_never)))
    pos = {x["menu"]: x for x in st["by_position"] if x["menu"]}
    replay_spared = [m for m, x in pos.items() if "0x43578f" not in x["grayed_by"]]
    tutorial_spared = [m for m, x in pos.items() if "0x44d02d" not in x["grayed_by"]]
    has("F37.2 Combat Report replay", "every menu but %s (0x43576f" % " and ".join(replay_spared))
    has("F37.2 tutorial", "every menu but %s (0x44d018" % " and ".join(tutorial_spared))
    n += 1
    if any("0x4357c3" not in x["enabled_by"] for x in pos.values()) or len(pos) != 6 or "all six" not in t:
        diffs.append("F37.2: 0x4357a8 enables all six menus")
    cells = set()
    for r in st["routines"]:
        for c in r["calls"]:
            cells |= set(re.findall(r"0x4[0-9a-f]{5}", c.get("condition", "") + c.get("when", "")))
    # cells of the conditions that are rules: the paragraph must name them
    for c in ("0x4b4cac", "0x479338", "0x42fdf4", "0x478f44", "0x4d1d10", "0x4d1d1c"):
        if c not in cells:
            diffs.append("condition cell %s is in no call of menu_state" % c)
        has("F37.2 condition", c)
    # the network condition is given in words
    has("F37.2", "in a network game for every player but the host")
    if os.path.exists(ui_path):
        u = [l for l in open(ui_path, encoding="utf-8") if re.match(r"\[\S+\] Menu state in the code", l)]
        if len(u) != 1:
            diffs.append("UI doc: %d paragraphs start 'Menu state in the code'" % len(u))
        else:
            u = u[0]
            cn = st["counts"]
            has("U3 menu state", "%d EnableMenuItem, %d CheckMenuItem and %d DrawMenuBar calls in six routines" % (
                cn["EnableMenuItem"], cn["CheckMenuItem"], cn["DrawMenuBar"]), u)
            n += 1
            if cn["routines"] != 6:
                diffs.append("U3 menu state: %d routines" % cn["routines"])
            for r in st["routines"]:
                has("U3 menu state routine", r["routine"], u)
            for a in re.findall(r"0x[0-9a-f]{6}", u):
                n += 1
                if a not in [r["routine"] for r in st["routines"]]:
                    diffs.append("U3 menu state: address %s is not a menu_state routine" % a)
            bar = [q["label"] for q in data["menu"]["popups"]]
            has("U3 menu state", "(0 %s to %d %s)" % (bar[0], len(bar) - 1, bar[-1]), u)
            top = max(x["position"] for x in st["by_position"])
            has("U3 menu state", "places 0 to %d, but the bar has only six" % top, u)
    return n, diffs


def reach(exe, start, depth=2, seen=None):
    """Addresses a routine holds or calls, and those of the routines it calls, to the given depth: the targets
    of its E8 calls and every relocated dword in it. The routine ends before the next push ebp; mov ebp,esp
    that follows a return."""
    seen = set() if seen is None else seen
    if start in seen:
        return set()
    seen.add(start)
    d, fx = exe.data, fixups(exe)
    va, _, raw, rsize = exe.secs[0]
    if not va <= start < va + rsize or d[exe.off(start):exe.off(start) + 3] != bytes([0x55, 0x8B, 0xEC]):
        return set()
    o = exe.off(start) + 3
    while True:
        o = d.find(bytes([0x55, 0x8B, 0xEC]), o)
        if o < 0 or d[o - 1] == 0xC3 or d[o - 3] == 0xC2 or o >= raw + rsize:
            break
        o += 1
    end = va + (o - raw) if o > 0 else va + rsize
    out, a = set(), start
    while a < end:
        try:
            n = ilen(d, exe.off(a))
        except ValueError:
            break
        b = exe.read(a, n)
        if b[0] == 0xE8 and n == 5:
            t = a + 5 + struct.unpack("<i", b[1:5])[0]
            out.add(t)
            if depth > 1:
                out |= reach(exe, t, depth - 1, seen)
        for k in range(1, n - 3):
            if a + k in fx:
                out.add(struct.unpack("<I", b[k:k + 4])[0])
        a += n
    return out


def check_commands(data, exe, spec_path, ui_path):
    """F37.1 (the command table and its two paragraphs) and F37.3 (help topics) of the rules spec, and the
    commands paragraph of U3, against main_window and commands."""
    cm, diffs, n = data["commands"], [], 0
    L = open(spec_path, encoding="utf-8").read().split("\n")
    k0 = next((k for k, l in enumerate(L) if re.match(r"\[\S+\] F37\.1 Menu commands and keys", l)), None)
    if k0 is None:
        return 0, ["spec: F37.1 not found"]
    intro = L[k0]
    by_cmd = {i: c for c in cm["cases"] for i in c["commands"]}
    labels = {i["command"]: (q["label"], i["label"].rstrip().rstrip(".")) for q in data["menu"]["popups"]
              for i in q["items"] if "command" in i}
    keys = {e["command"]: e["key_name"] for e in data["accelerators"]["entries"]}
    menu_key_text = {i["command"]: i["key_text"] for q in data["menu"]["popups"] for i in q["items"]
                     if "command" in i}
    rows, k = [], k0 + 1
    while not L[k].split("] ", 1)[-1].startswith("| Command |"):
        k += 1
    k += 1
    while L[k].split("] ", 1)[-1].startswith("| "):
        rows.append([c.strip() for c in L[k].split("] ", 1)[-1].strip().strip("|").split(" | ")])
        k += 1
    tail = L[k]
    seen_cmds = set()
    reach_cache = {}
    for r in rows:
        if len(r) != 4:
            diffs.append("F37.1 row %r: %d cells" % (r[0], len(r)))
            continue
        m = re.fullmatch(r"(\d+)(?:–(\d+))?", r[0])
        ids = list(range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1))
        seen_cmds |= set(ids)
        for i in ids:
            n += 1
            if i not in by_cmd:
                diffs.append("F37.1 row %s: command %d has no case" % (r[0], i))
        if len(ids) == 1:
            i = ids[0]
            n += 2
            want = "%s: %s" % labels.get(i, ("?", "?"))
            if r[1] != want:
                diffs.append("F37.1 row %d: menu item %r, the menu has %r" % (i, r[1], want))
            wk = keys.get(i)
            wk = {"Num+": "keypad +", "Num-": "keypad −"}.get(wk, wk)
            if wk is None:
                wk = menu_key_text.get(i) or "—"          # Alt+F4 is the menu's text only
            if r[2] != wk:
                diffs.append("F37.1 row %d: key %r, the table has %r" % (i, r[2], wk))
        else:
            n += 2
            if not r[1].startswith(labels[ids[0]][0] + ":"):
                diffs.append("F37.1 row %s: menu %r" % (r[0], r[1]))
            wk = ", ".join(keys[i] for i in ids) if ids[0] in keys else "—"
            if r[2] != wk:
                diffs.append("F37.1 row %s: keys %r, the table has %r" % (r[0], r[2], wk))
        # every code address in the row: called by the case, or held or called within two levels of it
        ok = set()
        for i in ids:
            if i in by_cmd:
                for c in by_cmd[i]["calls"]:
                    t = int(c["routine"], 16)
                    if t not in reach_cache:
                        reach_cache[t] = reach(exe, t) | {t}
                    ok |= reach_cache[t]
        for a in re.findall(r"0x4[0-9a-f]{5}\b", r[3]):
            n += 1
            if int(a, 16) not in ok:
                diffs.append("F37.1 row %s: address %s is not reached from the case" % (r[0], a))
    n += 1
    menu_cmds = set(labels)
    if seen_cmds != menu_cmds:
        diffs.append("F37.1 table: rows for %s, menu items %s" % (sorted(seen_cmds - menu_cmds),
                                                                  sorted(menu_cmds - seen_cmds)))

    def has(what, text, src):
        nonlocal n
        n += 1
        if text not in src:
            diffs.append("%s: %r is not in the paragraph" % (what, text))

    has("F37.1", "command switch %s" % cm["switch"], intro)
    has("F37.1", "(%s)" % cm["called_from"].split(" ")[0], intro)
    has("F37.1", "The switch has %d cases" % cm["counts"]["cases"], intro)
    has("F37.1 gate", "%s–%s pass then" % (cm["gate"]["commands_that_pass"][0], cm["gate"]["commands_that_pass"][-1]),
        intro)
    has("F37.1 gate", cm["gate"]["busy_flag"], intro)
    has("F37.1 gate", cm["gate"]["game_running_flag"], intro)
    tests = {c["commands"][0]: c["test"] for c in cm["cases"] if c["test"]}
    want = {650: "only in the world view (0x47fa9c == 0)", 651: "only in the settlement view (0x47fa9c == 1)",
            807: "only in the settlement view (0x47fa9c == 1)", 120: "only in the full version"}
    n += 1
    if tests != want:
        diffs.append("tests made in the switch: %r" % tests)
    has("F37.1", "650 (world), 651 and 807 (settlement) and the version for 120", intro)
    for cmd in (401, 410, 513, 351, 352):
        has("F37.1 commands without a menu item, %d" % cmd, by_cmd[cmd]["calls"][0]["routine"], tail)
    has("F37.1", "Ctrl+M (%d) is handled by nothing" % cm["sent_with_no_case"][0], tail)
    dead = [x["command"] for x in cm["unreachable_routines"]]
    n += 1
    if dead != [351, 352, 806, 991, 992, 993, 994] or cm["cases_with_no_menu_item_and_no_key"] != [
            351, 352, 610, 806, 962, 963, 991, 992, 993, 994]:
        diffs.append("unreachable cases: %s" % dead)
    has("F37.1", "sends 351 or 352 and nothing else calls the two routines", tail)
    has("F37.1", "806 and 991–994 below have a case that nothing reaches, and so do 610, 962 and 963", tail)
    # every case is in the table or in the paragraph after it
    for i in sorted(by_cmd):
        if i in seen_cmds:
            continue
        n += 1
        named = re.search(r"\b%d\b" % i, tail) or any(
            int(a) <= i <= int(b) for a, b in re.findall(r"(\d{3})–(\d{3})", tail)) or (
            402 <= i <= 404 or i == 961)
        if not named:
            diffs.append("F37.1: command %d is in neither the table nor the paragraph after it" % i)
    # F37.3: the topic order
    t3 = [l for l in L if re.match(r"\[\S+\] F37\.3 Help dialog", l)]
    m = re.search(r"12 topics \(0x47efd4: ([^;)]+?)[;)]", t3[0]) if t3 else None
    if not m:
        diffs.append("F37.3: the list of the 12 topics was not found")
    else:
        topics = [x.strip() for x in m.group(1).split(",")]
        for c in cm["cases"]:
            i = c["commands"][0]
            if 901 <= i <= 912:
                n += 1
                arg = c["calls"][0]["arguments"][1]
                lab = labels[i][1]
                if not (0 <= arg < len(topics)) or not (topics[arg] in lab or lab in topics[arg]
                                                        or topics[arg].split()[0] in lab):
                    diffs.append("help command %d (%s) opens topic %d, which F37.3 calls %r" % (
                        i, lab, arg, topics[arg] if 0 <= arg < len(topics) else None))
    if os.path.exists(ui_path):
        u = [l for l in open(ui_path, encoding="utf-8") if re.match(r"\[\S+\] Commands in the code", l)]
        if len(u) != 1:
            diffs.append("UI doc: %d paragraphs start 'Commands in the code'" % len(u))
        else:
            u, mw = u[0], data["main_window"]
            has("U3 commands", "procedure %s" % mw["procedure"], u)
            names = [x["name"].replace("0x7b0 (the program's own message)", "the program's own 0x7b0")
                     for x in mw["messages"]]
            has("U3 commands", "handles thirteen messages: " + ", ".join(names[:-1]) + " and " + names[-1], u)
            n += 1
            if len(names) != 13:
                diffs.append("U3 commands: %d messages" % len(names))
            has("U3 commands", "command switch %s, which has %d cases in %d blocks" % (
                cm["switch"], cm["counts"]["cases"], cm["counts"]["blocks"]), u)
            has("U3 commands", "All %d menu items and all %d keys but Ctrl+M (%d) have a case" % (
                data["menu"]["counts"]["items"], data["accelerators"]["counts"]["entries"],
                cm["sent_with_no_case"][0]), u)
            has("U3 commands", "Ten cases have no menu item and no key: 351, 352, 610, 806, 962, 963 and "
                               "991–994", u)
            n += 3
            if len(cm["wm_command_sites"]["pushed"]) != 2 or "pushed in two places" not in u:
                diffs.append("U3 commands: places where 0x111 is pushed")
            if sum(1 for w in mw["windows_made"] if "standard_class" in w) != 2 or "two scroll bars" not in u:
                diffs.append("U3 commands: windows of a standard class")
            if len(cm["cases_with_no_menu_item_and_no_key"]) != 10:
                diffs.append("U3 commands: cases with no menu item and no key")
            has("U3 commands", "Those of 351, 352, 806 and 991–994 are reached by nothing", u)
        for dlg, cmd in ((13700, 351), (14200, 352)):
            hd = [l for l in open(ui_path, encoding="utf-8") if re.match(r"\[\S+\] %d " % dlg, l)]
            n += 1
            want = "(command %d, %s, which nothing sends, so the dialog never opens in play" % (
                cmd, by_cmd[cmd]["calls"][0]["routine"])
            if len(hd) != 1 or want not in hd[0]:
                diffs.append("UI doc: the heading of %d does not say %r" % (dlg, want))
    return n, diffs


MOUSE_WORDS = {"move": 0x200, "left down": 0x201, "left up": 0x202, "left double-click": 0x203,
               "right down": 0x204}
NUMBER_NAMES = {7: "seven", 4: "four", 11: "eleven"}


def check_wprocs(data, ui_path, dialogs_path):
    """window_procedures against dialogs.json (the subclassed controls) and against the U3 paragraph
    'Window procedures, keys and the mouse' of the Original UI Spec."""
    wp, diffs, n = data["window_procedures"], [], 0

    def same(what, a, b):
        nonlocal n
        n += 1
        if a != b:
            diffs.append("%s: %r in the JSON, %r in the document" % (what, a, b))

    dj = json.load(open(dialogs_path, encoding="utf-8"))
    by_call = {c["call"]: c for c in dj["control_calls"]["calls"]}
    kinds = {}
    for s in wp["subclassing"]["calls"]:
        c = by_call.get(s["control_from"])
        if c is None:
            diffs.append("dialogs.json has no control call %s" % s["control_from"])
            continue
        ctl = c["control"] if isinstance(c["control"], int) else {k: c["control"][k] for k in ("first", "last")}
        same("subclass %s controls (dialogs.json)" % s["call"], s["controls"], ctl)
        same("subclass %s dialogs (dialogs.json)" % s["call"], s["dialogs"], c["dialogs"])
        first, last = (ctl, ctl) if isinstance(ctl, int) else (ctl["first"], ctl["last"])
        for d in s["dialogs"]:
            for x in dj["dialogs"][str(d)]["controls"]:
                if first <= x["id"] <= last:
                    kinds.setdefault(s["procedure"], set()).add(x.get("class") or x.get("kind"))
    for p, k in sorted(kinds.items()):
        same("class of the controls %s is put on (dialogs.json)" % p, sorted(k), ["button"])
    if not os.path.exists(ui_path):
        return n, diffs, False
    line = [l for l in open(ui_path, encoding="utf-8") if re.match(r"\[\S+\] Window procedures, keys and the mouse", l)]
    if len(line) != 1:
        return n, diffs + ["UI doc: %d paragraphs start 'Window procedures, keys and the mouse'" % len(line)], True
    t = line[0]
    procs = wp["procedures"]
    cls = [p for p in procs if p["kind"] == "class"]
    sub = [p for p in procs if p["kind"] == "subclass"]
    for count, text in ((len(procs), "The exe has %s window procedures"), (len(cls), "those of its %s classes"),
                        (len(sub), "and %s that a dialog's init routine puts on button controls")):
        same("UI doc count", text % NUMBER_NAMES.get(count, count), (text % NUMBER_NAMES.get(count, count))
             if (text % NUMBER_NAMES.get(count, count)) in t else None)
    m = re.search(r"does not import ([^.]+)\.", t)
    same("UI doc imports absent", sorted(wp["imports_absent"]),
         sorted(re.findall(r"[A-Z]\w+", m.group(1))) if m else None)
    same("UI doc key messages", [], [p["procedure"] for p in procs if p["key_messages"]]
         if "None of the eleven has a case for a key message (0x100–0x107)" in t else None)
    # the sentence of each procedure: from its address to the next full stop
    mouse = {p["procedure"]: {int(x["message"], 16): x.get("calls") for x in p["messages"]
                              if int(x["message"], 16) in MOUSE_MESSAGES}
             for p in procs if isinstance(p["messages"], list)}
    mouse[h(MAIN_PROC)] = {}
    named = set()
    for p in procs:
        pa = p["procedure"]
        if pa == h(MAIN_PROC):
            same("UI doc main window", True, "The main window, the balloon window" in t)
            continue
        if p["kind"] == "class" and (p["name"] + " " + pa) not in t:
            diffs.append("UI doc: '%s %s' is not in the paragraph" % (p["name"], pa))
            continue
        k = t.find(pa)
        if k < 0:
            diffs.append("UI doc: procedure %s is not in the paragraph" % pa)
            continue
        named.add(pa)
        sent = t[k:t.find(". ", k)]
        got = {}
        for words, a in re.findall(r"((?:left|right|move)[a-z ,-]*?) (0x[0-9a-f]+)", sent):
            for w in re.split(r" and |, ", words):
                w = w.replace(" with the left button held", "").strip()
                if w:
                    if w not in MOUSE_WORDS:
                        diffs.append("UI doc %s: mouse word %r" % (pa, w))
                    else:
                        got[MOUSE_WORDS[w]] = a
        if "(0x201–0x206), all through" in sent:
            a = re.search(r"all through (0x[0-9a-f]+)", sent).group(1)
            got = {msg: a for msg in range(0x201, 0x207)}
        if "left up ends the drag" in sent:
            got[0x202] = None
        if not mouse[pa]:
            same("UI doc %s handles no mouse message" % pa, True, "handle no mouse message" in t[k:k + 200])
        else:
            same("UI doc mouse messages of %s" % pa, mouse[pa], got)
        sites = [s for s in wp["subclassing"]["calls"] if s["procedure"] == pa]
        if sites:
            m = re.search(r"controls (\d+)(?:–| and )(\d+) of ([0-9 and]+), set at ([0-9a-fx, and]+)\)", sent)
            if not m:
                diffs.append("UI doc %s: no 'controls ... of ..., set at ...'" % pa)
                continue
            lo = min(s["controls"] if isinstance(s["controls"], int) else s["controls"]["first"] for s in sites)
            hi = max(s["controls"] if isinstance(s["controls"], int) else s["controls"]["last"] for s in sites)
            same("UI doc controls of %s" % pa, [lo, hi], [int(m.group(1)), int(m.group(2))])
            same("UI doc dialogs of %s" % pa, sorted({d for s in sites for d in s["dialogs"]}),
                 sorted(int(x) for x in re.findall(r"\d+", m.group(3))))
            same("UI doc install calls of %s" % pa, sorted(s["call"] for s in sites),
                 sorted(re.findall(r"0x[0-9a-f]+", m.group(4))))
    same("UI doc procedures named", sorted(p["procedure"] for p in procs if p["procedure"] != h(MAIN_PROC)),
         sorted(named))
    handled = {int(x["message"], 16): {y["name"] for y in x["handled_by"]} for x in wp["mouse_messages"]}
    same("UI doc middle button", [], sorted(n_ for m_ in (0x207, 0x208, 0x209) for n_ in handled[m_])
         if "no procedure handles a middle-button message" in t else None)
    same("UI doc right button's release and double-click", [["XenoWinG"], ["XenoWinG"]],
         [sorted(handled[0x205]), sorted(handled[0x206])]
         if "only the picture window handles the right button's release or double-click" in t else None)
    busy = {p["name"]: sorted(x["name"] for x in p["messages"] if x.get("while_busy", "").startswith("the same"))
            for p in procs if "busy_test" in p}
    same("UI doc busy cell", True, "While the busy cell %s is not 0" % h(BUSY) in t)
    same("UI doc busy game view", ["WM_CREATE", "WM_DESTROY", "WM_HSCROLL", "WM_PAINT", "WM_SIZE", "WM_TIMER",
                                   "WM_VSCROLL"] if "the game view handles only create, destroy, size, paint, "
         "timer and the two scroll-bar messages" in t else None, busy.get("XenoBackground"))
    same("UI doc busy toolbar", ["WM_DESTROY", "WM_PAINT", "WM_SIZE"]
         if "the toolbar only destroy, size and paint" in t else None, busy.get("XenoSpeedBar"))
    same("UI doc procedures with a busy test", ["XenoBackground", "XenoSpeedBar"], sorted(busy))
    same("UI doc stored procedure", True, "stored in %s and never read" % h(OLD_PROCS[0]) in t and
         h(OLD_PROCS[0]) in wp["subclassing"]["old_procedure"])
    # every code address of the paragraph must be one the JSON gives
    known = {p["procedure"] for p in procs} | {s["call"] for s in wp["subclassing"]["calls"]} | {
        x["calls"] for p in procs if isinstance(p["messages"], list) for x in p["messages"] if "calls" in x} | {
        h(BUSY), h(OLD_PROCS[0]), "0x4aef8c", "0x100", "0x107", "0x201", "0x206"}
    same("UI doc addresses the JSON does not give", [], sorted(set(re.findall(r"0x[0-9a-f]+", t)) - known))
    return n, diffs, True


def check_dialog_keys(data, ui_path, dialogs_path):
    """dialog_keys against dialogs.json (messages, templates) and the U6 paragraph 'Keys in dialogs'."""
    dk, diffs, n = data["dialog_keys"], [], 0

    def same(what, a, b):
        nonlocal n
        n += 1
        if a != b:
            diffs.append("%s: %r in the JSON, %r in the document" % (what, a, b))

    dj = json.load(open(dialogs_path, encoding="utf-8"))
    # the messages of every procedure, as dialogs.json lists them
    seen = {}
    for p in dj["opening"]["procedures"] + dj["opening"]["procedures_not_used"]:
        for m in p["messages"]:
            seen[m["message"]] = seen.get(m["message"], 0) + 1
    same("messages handled (dialogs.json)", {m["message"]: m["procedures"] for m in dk["messages_handled"]}, seen)
    same("procedures (dialogs.json)", [p["procedure"] for p in dk["procedures"]],
         [p["address"] for p in dj["opening"]["procedures"] + dj["opening"]["procedures_not_used"]])
    for k, v in dk["by_dialog"].items():
        same("default buttons of %s (dialogs.json kinds)" % k, v["default_buttons"],
             [c["id"] for c in dj["dialogs"][k]["controls"] if c["kind"] == "default button"])
    if not os.path.exists(ui_path):
        return n, diffs, False
    line = [l for l in open(ui_path, encoding="utf-8") if re.match(r"\[\S+\] Keys in dialogs \(session 89", l)]
    if len(line) != 1:
        return n, diffs + ["UI doc: %d paragraphs start 'Keys in dialogs (session 89'" % len(line)], True
    t = line[0]

    def has(what, text):
        nonlocal n
        n += 1
        if text not in t:
            diffs.append("%s: %r is not in the paragraph" % (what, text))

    procs = dk["procedures"]
    unused = [p for p in procs if p.get("unused")]
    has("UI doc procedure counts", "None of the %d dialog procedures (%d in use, %d unused)" % (
        len(procs), len(procs) - len(unused), len(unused)))
    for m in dk["messages_handled"]:
        has("UI doc message handled", m["name"] if m["name"].startswith("WM_") and "CTLCOLOR" not in m["name"]
            else m["message"])
    for m in dk["messages_looked_for"]:
        if m["name"] in ("WM_GETDLGCODE", "WM_VKEYTOITEM", "WM_CHARTOITEM"):
            has("UI doc message not handled", m["name"])
    ones = [p for p in procs if p["init_returns"] == 1]
    zeros = [p for p in procs if p["init_returns"] == 0]
    other = [p for p in procs if p["init_returns"] not in (0, 1)]
    has("UI doc init blocks that return 1", "%d init blocks return 1" % len(ones))
    has("UI doc init blocks that return 0", "%s return 0" % {9: "Nine"}.get(len(zeros), len(zeros)))
    same("UI doc init blocks with a worked-out return", [("0x45ca9b", [9875])],
         [(p["procedure"], p["templates"]) for p in other])
    has("UI doc 9875", "9875 (0x45ca9b) returns 1 when the local player picks and 0 otherwise")
    for p in zeros + other + [p for p in ones if p["focus_calls"]]:
        tid = str(p["templates"][0]) if p["templates"] else p["procedure"]
        k = t.find(tid if tid != "10400" and tid != "10200" else p["procedure"])
        if k < 0:
            diffs.append("UI doc: %s (%s) is not in the paragraph" % (tid, p["procedure"]))
            continue
        near = t[max(0, k - 60):k + 260]
        if not p["focus_calls"]:
            n += 1
            if p["procedure"] not in near or "which set no focus" not in t[k:k + 200]:
                diffs.append("UI doc: %s sets no focus" % p["procedure"])
        for f in p["focus_calls"]:
            n += 1
            ctl = str(f["control"]).split(",")[0]
            if not re.search(r"control %s[^0-9][^;]{0,60}%s|%s[^;]{0,40}control %s[^0-9]" % (
                    ctl, f["call"], f["call"], ctl), near):
                diffs.append("UI doc: call %s with control %s near %s" % (f["call"], f["control"], tid))
    has("UI doc 8900's other control", "with control 14, or 15 when the cell 0x47fac4 is 0")
    for k, v in dk["by_dialog"].items():
        for letter, ids in v["letters_used_twice"].items():
            n += 1
            if not re.search(r"%s \(controls %d and %d\)[^.]*in %s" % (letter, ids[0], ids[1], k), t):
                diffs.append("UI doc: letter %s twice in %s (controls %s)" % (letter, k, ids))
        if len(v["default_buttons"]) > 1:
            has("UI doc several default buttons", "%s marks %s buttons as the default (%d–%d)" % (
                k, {4: "four"}.get(len(v["default_buttons"]), len(v["default_buttons"])),
                v["default_buttons"][0], v["default_buttons"][-1]))
            has("UI doc first tab stop of %s" % k,
                "its first tab stop is control %d" % v["first_tab_stop_shown_and_enabled"])
    twice = sum(len(v["letters_used_twice"]) for v in dk["by_dialog"].values())
    same("UI doc letters used twice", twice, len(re.findall(r"[A-Z0-9] \(controls \d+ and \d+\)", t)))
    known = {p["procedure"] for p in procs} | {f["call"] for p in procs for f in p["focus_calls"]} | {
        dk["default_button_routine"]["routine"], "0x47fac4", "0x132", "0x135", "0x136", "0x138", "0x1a0a"}
    same("UI doc addresses the JSON does not give", [], sorted(set(re.findall(r"0x[0-9a-f]+", t)) - known))
    return n, diffs, True


def check_key_state(data, ui_path, spec_path):
    """key_state and message_pump against the U3 paragraph 'Key state and the message pump', the pump paragraph
    of U3.2, and the rule paragraphs the calls name."""
    ks, mp, diffs, n = data["key_state"], data["message_pump"], [], 0
    if not os.path.exists(ui_path):
        return 0, [], False
    lines = open(ui_path, encoding="utf-8").read().split("\n")
    line = [l for l in lines if re.match(r"\[\S+\] Key state and the message pump \(session 89", l)]
    pump = [l for l in lines if re.match(r"\[\S+\] Message pump \(0x4411b8", l)]
    if len(line) != 1 or len(pump) != 1:
        return 0, ["UI doc: %d 'Key state and the message pump' and %d 'Message pump' paragraphs" % (
            len(line), len(pump))], True
    t, pt = line[0], pump[0]

    def has(what, text, src=None):
        nonlocal n
        n += 1
        if text not in (t if src is None else src):
            diffs.append("%s: %r is not in the paragraph" % (what, text))

    has("UI doc count of key-state calls", "in %s places" % {4: "four"}.get(len(ks["calls"]), len(ks["calls"])))
    for c in ks["calls"]:
        key = c["key_name"].split(" (")[0]
        n += 1
        if not re.search(r"%s \(%s %s\)" % (key, c["import"], c["key"]), t):
            diffs.append("UI doc: %s (%s %s)" % (key, c["import"], c["key"]))
        has("UI doc key-state call", "at %s in " % c["call"])
        has("UI doc key-state routine", c["routine"])
        for r in c["rule"].replace("UI ", "").split(", "):
            if not r.startswith("F37"):
                has("UI doc rule of %s" % c["call"], r)
    tut = [c["call"] for c in ks["calls"] if c["only_outside_the_tutorial"]]
    alt = [c["call"] for c in ks["calls"] if c["key"] == "0x12"]
    n += 1
    if [alt[0], alt[2]] != tut or "the first and the third only outside the tutorial (0x499c20)" not in t:
        diffs.append("UI doc: which Alt calls have the tutorial test (%s)" % tut)
    shift = [f for f in ks["mouse_flag_tests"] if f["flag"] == "MK_SHIFT"]
    n += 1
    if sorted(re.findall(r"0x[0-9a-f]+", t[t.find("Shift is never asked for"):t.find("Nothing reads Ctrl")])) != \
            sorted([f["instruction"] for f in shift] + [f["routine"] for f in shift if f["routine"] != "0x425b38"]):
        diffs.append("UI doc: the Shift tests and their routines")
    has("UI doc pump", "The message pump %s (U3.2)" % mp["routine"])
    for a in mp["imports_called_only_here"]:
        has("UI doc pump call", "%s (%s)" % (a["import"], a["call"]))
    has("UI doc pump callers", "%d calls in %d routines run it" % (
        mp["call_count"], len({c["routine"] for c in mp["calls"]})))
    steps = " ".join(s["does"] for s in mp["steps"])
    for a in ("0x45417a", "0x100", "0x201"):
        has("UI doc movie close", a)
        has("pump steps", a, steps)
    # the older pump paragraph of U3.2 must agree with the steps
    for a in ("0x4dd91c", "0x4dd918", "0x47fa8c", "0x45417a", "0x47816c", "0x42621e", "0x4dd908", "0x47fc8c"):
        has("UI doc U3.2 pump paragraph", a, pt)
        has("pump steps", a, steps)
    spec = open(spec_path, encoding="utf-8").read()
    for c in ks["calls"]:
        if c["key"] == "0x12":
            n += 1
            if not re.search(r"Alt[^\n]{0,400}%s|%s[^\n]{0,900}Alt" % (c["routine"], c["routine"]), spec):
                diffs.append("spec: no paragraph names Alt and %s together" % c["routine"])
    known = {c["call"] for c in ks["calls"]} | {c["routine"] for c in ks["calls"]} | {
        f["instruction"] for f in shift} | {f["routine"] for f in shift} | {
        a["call"] for a in mp["imports_called_only_here"]} | {mp["routine"], h(TUTORIAL), "0x45417a", "0x12",
                                                             "0x91", "0x100", "0x104", "0x201"}
    known |= {a for c in ks["calls"] for a in re.findall(r"0x[0-9a-f]+", c.get("also_tested", ""))}   # the Scroll Lock bit 0 test (session 153)
    n += 1
    extra = sorted(set(re.findall(r"0x[0-9a-f]+", t)) - known)
    if extra:
        diffs.append("UI doc addresses the JSON does not give: %s" % extra)
    return n, diffs, True


def _paragraph(path, pattern):
    lines = open(path, encoding="utf-8").read().split("\n")
    got = [l for l in lines if re.match(pattern, l)]
    return got[0] if len(got) == 1 else None


def check_codes(data, ui_path, spec_path):
    """command_codes against the UI doc paragraph 'How the code is read' under dialog 8800 and rule F37.8."""
    cc, diffs, n = data["command_codes"], [], 0
    if not os.path.exists(ui_path):
        return 0, [], False
    t = _paragraph(ui_path, r"\[\S+\] How the code is read \(session 90")
    s = _paragraph(spec_path, r"\[\S+\] F37\.8 Command codes")
    if t is None or s is None:
        return 0, ["the paragraph 'How the code is read' or F37.8 was not found once"], True

    def has(what, text, src=t):
        nonlocal n
        n += 1
        if text not in src:
            diffs.append("%s: %r is not in the paragraph" % (what, text))

    op, dl = cc["opener"], cc["dialog"]
    known = {op["routine"], op["jump_table"]["address"], dl["upper_case"]["routine"],
             dl["upper_case"]["character_routine"], dl["upper_case"]["flag_table"], cc["codes"][0]["text_address"],
             "0x47fab0", "0x479338", "0x42fdf4", "0x20", "0x441339"}
    known |= set(op["called_at"]) | {x["at"] for x in op["tests"]} | {x["at"] for x in dl["steps"]}
    known |= {h(int(e["call"], 16) - 3) for e in dl["end_dialog_calls"] if e["result"] == -1}   # their pushes
    for r in cc["results"]:
        known |= {r.get("calls"), r.get("opens_dialog", {}).get("call"), r.get("message_box", {}).get("call")}
    for a in sorted(set(re.findall(r"0x[0-9a-f]+", t))):
        n += 1
        if a not in known:
            diffs.append("UI doc: %s is not an address of command_codes" % a)
    for a in (op["routine"], op["called_at"][0], op["tests"][0]["at"], op["tests"][1]["at"],
              op["jump_table"]["address"], dl["upper_case"]["routine"], dl["upper_case"]["character_routine"],
              dl["upper_case"]["flag_table"], cc["codes"][0]["text_address"]):
        has("UI doc address", a)
    pairs = re.findall(r"([A-Z][A-Z ]+[A-Z]) \((?:result )?(\d)\)", t)
    n += 1
    if pairs != [(c["text"], str(c["result"])) for c in cc["codes"]]:
        diffs.append("UI doc codes and results: %s" % pairs)
    step = [x for x in dl["steps"] if "GetDlgItemTextA" in x["what"]][0]
    limit = int(step["bytes"][2:4], 16)
    has("UI doc text limit", "a limit of %d, so at most %d characters" % (limit, limit - 1))
    has("spec text limit", "the first %d characters" % (limit - 1), s)
    has("UI doc flag", "has bit %d, which is set for a to z only" % dl["upper_case"]["flag"])
    wrong = [e["call"] for e in dl["end_dialog_calls"] if e["result"] == -1]
    has("UI doc result of a wrong text", "with −1 when none is (%s)" % h(int(wrong[0], 16) - 3))
    has("UI doc result of id 2", "also ends it with −1 (%s)" % h(int(wrong[1], 16) - 3))
    res = {r["result"]: r for r in cc["results"]}
    has("UI doc results", "1 calls %s, 2 calls %s, 3 calls %s, 4 opens %s (%d, call %s) and 5 shows the message box "
        "of %s" % (res[1]["calls"], res[2]["calls"], res[3]["calls"], res[4]["opens_dialog"]["title"],
                   res[4]["opens_dialog"]["template"], res[4]["opens_dialog"]["call"], res[5]["message_box"]["call"]))
    # the rule
    at = [s.find(c["text"] + " ") for c in cc["codes"]]
    n += 1
    if -1 in at or at != sorted(at):
        diffs.append("spec F37.8: the codes are not named in the order of the code (%s)" % at)
    bounds = at + [s.find("any other text")]
    for i, (c, r) in enumerate(zip(cc["codes"], cc["results"])):
        seg = s[bounds[i]:bounds[i + 1]]
        if "calls" in r:
            has("spec routine of %s" % c["text"], r["calls"], seg)
        elif "opens_dialog" in r:
            has("spec dialog of %s" % c["text"], "%s (dialog %d)" % (r["opens_dialog"]["title"],
                                                                    r["opens_dialog"]["template"]), seg)
        else:
            has("spec message of %s" % c["text"], '"%s" (titled %s)' % (r["message_box"]["text"]["text"],
                                                                       r["message_box"]["title"]["text"]), seg)
    for r in cc["results"]:
        for x in r.get("command_with_the_same_routine") or []:
            has("spec command of %s" % r["code"], "%d (%s)" % (x, r["code"]), s)
    has("spec opener", "command %d, %s" % (cc["command"], op["routine"]), s)
    has("spec dialog", "dialog %d, proc %s" % (dl["template"], dl["procedure"]), s)
    return n, diffs, True


BK_UI_NAMES = {"Num-": "Num−", "Alt+1": "Alt+1 to Alt+6"}
BK_SPEC_NAMES = {"Left": "arrow keys", "Right": "arrow keys", "Up": "arrow keys", "Down": "arrow keys",
                 "PgUp": "Page Up", "PgDn": "Page Down", "Del": "Delete", "Num+": "keypad + and −",
                 "Num-": "keypad + and −", "Alt+1": "Alt+1 to Alt+6"}


def check_battle(data, ui_path, spec_path):
    """battle_keys against the U3 paragraph 'Keys in the battle view' and the rule paragraph of F37.1."""
    bk, diffs, n = data["battle_keys"], [], 0
    if not os.path.exists(ui_path):
        return 0, [], False
    t = _paragraph(ui_path, r"\[\S+\] Keys in the battle view \(session 90")
    s = _paragraph(spec_path, r"\[\S+\] Keys in the battle view \(Exe")
    if t is None or s is None:
        return 0, ["the paragraph 'Keys in the battle view' was not found once in the UI doc or the spec"], True

    def has(what, text, src=t):
        nonlocal n
        n += 1
        if text not in src:
            diffs.append("%s: %r is not in the paragraph" % (what, text))

    vc = bk["view_cell"]
    words = {5: "five", 9: "nine", 16: "16"}
    has("UI doc holders", "%d instructions hold that cell; %d compare it and %s write it" % (
        vc["instructions_holding_it"], vc["by_form"]["cmp d[cell],n"], words[len(vc["written_at"])]))
    for w in vc["written_at"]:
        has("UI doc writer of the view", w["at"])
        has("UI doc writer's routine", w["routine"])
    has("UI doc store of 2", "%s stores 2" % [w["at"] for w in vc["written_at"] if w["value"] == 2][0])
    has("UI doc saved view", vc["saved_view_cell"]["address"])
    has("UI doc replay calls", "called in %s places" % words[len(bk["replay_start_called_at"])])
    for r, x in bk["replay_routines"].items():
        has("UI doc %s" % x["what"], "%s %s" % (x["what"], r) if x["what"] != "Combat Report" else r)
        if x["what"] != "Combat Report":
            for a in x["address_stored_at"]:
                has("UI doc button table entry of %s" % x["what"], a)
            n += 1
            if len(x["address_stored_at"]) != 1 or (x["called_at"] and x["what"] != "Exit Battle Report"):
                diffs.append("%s is held or called elsewhere" % x["what"])
    for x in bk["steps"]:
        if "wait loop" in x["what"]:
            has("UI doc wait loop", x["at"])
    has("UI doc menus grayed", "File, Reports, Diplomacy, Taxes and Help grayed by place")
    n += 1
    if sorted(bk["menus_grayed_by_place_during_a_replay"]) != ["Diplomacy", "File", "Help", "Reports", "Taxes"]:
        diffs.append("menus grayed by place: %s" % bk["menus_grayed_by_place_during_a_replay"])
    has("UI doc Map items grayed", "%s Map items grayed at WM_INITMENU" % words[len(bk["map_items_grayed_during_a_replay"])])
    c = bk["counts"]["acts_in_the_battle_view"]
    marks = ["%d act." % c["yes"], "%d do nothing." % c["no"], "The other %d keys" % c["only if the command is sent"]]
    smarks = ["%d act in the battle view" % c["yes"], "%d do nothing" % c["no"],
              "The other %d keys" % c["only if the command is sent"]]
    for name, text, mk in (("UI doc", t, marks), ("spec", s, smarks)):
        pos = [text.find(m) for m in mk]
        n += 1
        if -1 in pos or pos != sorted(pos):
            diffs.append("%s: the three groups %s are not there in order" % (name, mk))
            continue
        end = text.find("The game view has no case") if name == "UI doc" else text.find("No key ends a replay")
        segs = {"yes": text[pos[0]:pos[1]], "no": text[pos[1]:pos[2]], "only if the command is sent": text[pos[2]:end]}
        names = BK_UI_NAMES if name == "UI doc" else BK_SPEC_NAMES
        for k in bk["keys"]:
            if re.match(r"Alt\+[2-6]$", k["key"]):
                continue
            kn = names.get(k["key"], k["key"])
            seg = segs[k["acts_in_the_battle_view"]]
            n += 1
            if not re.search(r"(?<![A-Za-z+])%s(?![A-Za-z0-9+])" % re.escape(kn), seg):
                diffs.append("%s: %s is not named among the keys of '%s'" % (name, kn, k["acts_in_the_battle_view"]))
            for other, oseg in segs.items():
                if other != k["acts_in_the_battle_view"] and kn not in ("F", "B", "C", "D", "N", "P") and \
                   re.search(r"(?<![A-Za-z+])%s(?![A-Za-z0-9+])" % re.escape(kn), oseg) and \
                   not (other == "no" and k["command_sent"].startswith("no:")):
                    diffs.append("%s: %s is also named among the keys of '%s'" % (name, kn, other))
            if name == "UI doc":
                for v in (k.get("view_tests", []) if k["key"] == "F" else k.get("view_tests", [])[:1]):
                    has("UI doc view test of %s" % k["key"], v["at"], seg)
                    if v["in"] != data["commands"]["switch"]:
                        has("UI doc routine of %s" % k["key"], v["in"], seg)
    grayed = [k["key"] for k in bk["keys"] if k["command_sent"].startswith("no:")]
    has("UI doc keys with a grayed item", "no command for these %s keys" % words[len(grayed)])
    for name, text in (("UI doc", t), ("spec", s)):
        for m in re.findall(r"(\d+) pixels (?:left or right|across)(?:,| and| or) (\d+) (?:up or )?down", text):
            n += 1
            if m != ("50", "25"):
                diffs.append("%s: scroll steps %s" % (name, m))
    arrow = [k for k in bk["keys"] if k["key"] == "Left"][0]
    n += 1
    if "50 pixels left or right, 25 up or down" not in arrow["in_the_battle_view"]:
        diffs.append("the arrow keys' steps in the JSON")
    has("spec store of 2", "%s in the replay start %s" % ([w["at"] for w in vc["written_at"] if w["value"] == 2][0],
                                                       [w["routine"] for w in vc["written_at"] if w["value"] == 2][0]), s)
    has("spec replay cell", "%s = 1" % bk["replay_cell"]["address"], s)
    has("spec saved view", vc["saved_view_cell"]["address"], s)
    has("spec key count", "Of the %d keys" % bk["counts"]["keys"], s)
    return n, diffs, True


def check_texts(data, exe, strings_path):
    """Every text the file gives with its address: the menu texts against the resource bytes (UTF-16), the literals
    of the data section (window class names, the five command codes, the message box title and text) against the exe
    bytes and against the strings.json beside --out, which must hold a record with the same address and text and a
    site at the instruction this file names as the reader."""
    if not os.path.exists(strings_path):
        return 0, [], False
    T = json.load(open(strings_path, encoding="utf-8"))["tables"]
    recs = {}

    def index(o):
        if isinstance(o, dict):
            if isinstance(o.get("address"), str) and isinstance(o.get("text"), str):
                recs.setdefault(o["address"], []).append(o)
            for v in o.values():
                index(v)
        elif isinstance(o, list):
            for v in o:
                index(v)
    index({k: v for k, v in T.items() if k != "elsewhere"})
    pairs = []                                      # (address, text, the dict, its place)

    def find(o, path):
        if isinstance(o, dict):
            for ak, tk in (("text_address", "text"), ("name_address", "name"), ("class_name_address", "class"),
                           ("address", "text")):
                if isinstance(o.get(ak), str) and isinstance(o.get(tk), str):
                    pairs.append((o[ak], o[tk], o, "/".join(path)))
                    break
            for k, v in o.items():
                find(v, path + [k])
        elif isinstance(o, list):
            for i, v in enumerate(o):
                find(v, path + [str(i)])
    find(data, [])
    n, diffs = 0, []
    res_lo = int(data["menu"]["resource"]["address"], 16)
    res_hi = res_lo + data["menu"]["resource"]["size"]
    seen = dict(resource=0, literal=0)
    # the reader each kind of record names, and how far before it the instruction holding the text may be
    box = data["command_codes"]["results"][4]["message_box"]
    for a, t, o, where in pairs:
        addr = int(a, 16)
        if res_lo <= addr < res_hi:
            seen["resource"] += 1
            off = end = exe.off(addr)
            while exe.data[end:end + 2] != b"\0\0":
                end += 2
            n += 1
            if exe.data[off:end].decode("utf-16-le") != t:
                diffs.append("%s %s: the resource holds %r, the file %r" % (where, a, exe.data[off:end].decode("utf-16-le"), t))
            continue
        seen["literal"] += 1
        n += 2
        if exe.cstr(addr) != t:
            diffs.append("%s %s: the exe holds %r, the file %r" % (where, a, exe.cstr(addr), t))
        same = [r for r in recs.get(a, []) if r["text"] == t]
        if not same:
            diffs.append("%s %s %r: strings.json has no record with this address and text" % (where, a, t))
            continue
        if "compared_at" in o:                      # lea eax,[ebp-0x40] (3 bytes), then mov edx,text
            reader, span = int(o["compared_at"], 16) + 3, 0
        elif "registered_at" in o:
            reader, span = int(o["registered_at"], 16), 16
        elif "call" in o:
            reader, span = int(o["call"], 16), 16
        elif o is box["title"] or o is box["text"]:
            reader, span = int(box["call"], 16), 16
        else:
            diffs.append("%s %s: a text with no reader named beside it" % (where, a))
            continue
        sites = [int(x[0], 16) for r in same for x in r.get("sites", [])]
        n += 1
        if not any(0 <= reader - x <= span for x in sites):
            diffs.append("%s %s: strings.json has no site at or up to %d bytes before 0x%x (its sites: %s)" % (
                where, a, span, reader, ", ".join("0x%x" % x for x in sites) or "none"))
    mc = data["menu"]["counts"]
    n += 2
    if seen["resource"] != mc["popups"] + mc["items"]:
        diffs.append("%d menu texts compared, the menu has %d popups and %d items" % (
            seen["resource"], mc["popups"], mc["items"]))
    codes = [c["text_address"] for c in data["command_codes"]["codes"]]
    cheat = [r["address"] for r in T["code_literals"]["strings"]
             if any(x[4] and x[4].startswith("cheat code") for x in r["sites"])]
    if codes != cheat:
        diffs.append("command codes at %s, strings.json's cheat codes at %s" % (codes, cheat))
    n += 1
    if "menus_keys.json" not in T["elsewhere"]["data_files_read"]:
        diffs.append("strings.json's elsewhere object did not read menus_keys.json: rebuild strings.json")
    return n, diffs, True


UI_TOOLBAR_TABLE = "mghqw6rscwp.46272"
UI_TOOLBAR_HEAD = ["Item (tooltip name)", "Kind", "Units", "Icon frame", "Id", "World", "Settlement"]


def check_toolbars(data, ui_path, spec_path):
    """toolbars against the UI doc (U2.2 paragraph .45443: list addresses, record size, kinds and flags; table .46272
    of the world and settlement toolbars; .47407 the gap name; .47499 the battle toolbar) and against the rules spec
    F37.6 (table .400844: the routine of each button; .402156: the battle buttons' routines, help entries 11-16)."""
    TB, diffs, n = data["toolbars"], [], [0]
    if not os.path.exists(ui_path):
        return 0, [], False

    def same(what, got, want):
        n[0] += 1
        if got != want:
            diffs.append("%s: file %r, doc %r" % (what, got, want))

    lines = open(ui_path, encoding="utf-8").read().split("\n")
    para = lambda bid: next((l for l in lines if re.match(r"\[[a-z0-9]+\.%s\] " % bid, l)), "")
    L = {x["view"]: x for x in TB["lists"]}
    p = para("45443")
    m = re.search(r"lists (0x[0-9a-f]+) world, (0x[0-9a-f]+) settlement, (0x[0-9a-f]+) battle", p)
    same("U2.2 list addresses (.45443)", [L[v]["address"] for v in ("world", "settlement", "battle")],
         list(m.groups()) if m else None)
    m = re.search(r"(\d+)-byte records", p)
    same("U2.2 record size (.45443)", TB["record_size"], int(m.group(1)) if m else None)
    m = re.search(r"the kind \(\+8: ([^)]+)\)", p)
    same("U2.2 kinds (.45443)", TB["kinds"], {k: v.strip() for k, v in re.findall(r"(\d+) ([a-z ]+)", m.group(1))}
         if m else None)
    m = re.search(r"flags \(\+0xc: ([^)]+)\)", p)
    same("U2.2 flags (.45443)", {int(k, 16): v for k, v in TB["flags"].items()},
         {int(k, 0): v for k, v in re.findall(r"(0x[0-9a-f]+|\d+) (\w+)", m.group(1))} if m else None)
    m = re.search(r"""The gap names read ["“](\w+)["”]""", para("47407"))
    gap = m.group(1) if m else None
    same("U2.2 gap name (.47407)", sorted({r["name"] for x in TB["lists"] for r in x["rows"] if r["kind"] == 1}),
         [gap])
    # the world and settlement table
    i = next((k for k, l in enumerate(lines) if l.strip() == "{table %s}" % UI_TOOLBAR_TABLE), None)
    if i is None:
        diffs.append("UI table %s not found" % UI_TOOLBAR_TABLE)
        return n[0], diffs, True
    rows = []
    for l in lines[i + 1:]:
        if not re.match(r"\[[^\]]*\] \|", l):
            break
        rows.append([c.strip() for c in re.sub(r"^\[[^\]]*\] ", "", l).strip()[1:-1].split(" | ")])
    same("UI .46272 header", rows[0], UI_TOOLBAR_HEAD)
    num = lambda s: int(s.replace("−", "-"))
    for view, col in (("world", 5), ("settlement", 6)):
        want = [r for r in rows[1:] if r[col] == "Yes"]
        recs = L[view]["rows"]
        same("U2.2 %s toolbar items (.46272) and the end record" % view, len(recs), len(want) + 1)
        same("U2.2 %s toolbar: the last record ends the list" % view, recs[-1]["kind_name"], "end of list")
        for r, x in zip(want, recs):
            item, kind, units, frame, ident = r[:5]
            where = "U2.2 %s record %d" % (view, x["record"])
            toggle = item.endswith(" (toggle)")
            item = item[:-len(" (toggle)")] if toggle else item
            m = re.match(r"(.+) \(world\) / (.+) \(settlement\)$", item)
            if m:
                item = m.group(1) if view == "world" else m.group(2)
            if item == "gap":
                same(where + " gap kind", x["kind_name"], "gap")
                same(where + " gap name", x["name"], gap)
            else:
                same(where + " name", x["name"], item)
                same(where + " kind", x["kind_name"], kind)
            same(where + " toggle", "toggle" in x["flags_named"], toggle)
            same(where + " width units", x["width_units"], num(units))
            m = re.match(r"(\S+)( \(double width\))?$", frame)
            same(where + " icon frame", x["icon_frame"], -1 if frame in ("", "—") else num(m.group(1)) if m else frame)
            if m and m.group(2):
                same(where + " double width: 2 units", x["width_units"], 2)
            if ident == "":
                same(where + " id of a gap", x["id"], -1)
            else:
                m = re.match(r"(\d+) world, (\d+) settlement$", ident)
                same(where + " id", x["id"], int(m.group(1 if view == "world" else 2)) if m else num(ident))
    # the battle toolbar (.47499)
    p = para("47499")
    m = re.search(r"left to right: (.+?)\. No battle button has a help entry", p)
    if not m:
        diffs.append("U2.2 .47499: battle toolbar sentence not found")
    else:
        items = m.group(1).split("; ")
        recs = L["battle"]["rows"]
        same("U2.2 battle toolbar items (.47499) and the end record", len(recs), len(items) + 1)
        for it, x in zip(items, recs):
            where = "U2.2 battle record %d" % x["record"]
            g = re.match(r"(?:a lead )?gap(?: of (\d+) units)?$", it)
            if g:
                same(where + " gap kind", x["kind_name"], "gap")
                same(where + " gap width units", x["width_units"], int(g.group(1) or 1))
                continue
            g = re.match(r"(.+?) \((.+)\)$", it)
            same(where + " name", x["name"], g.group(1) if g else it)
            same(where + " kind", x["kind_name"], "button")
            parts = g.group(2).split(", ") if g else []
            same(where + " toggle", "toggle" in x["flags_named"], "toggle" in parts)
            for q in parts:
                if re.match(r"(?:frame )?(\d+)$", q):
                    same(where + " icon frame", x["icon_frame"], int(q.split()[-1]))
                elif q.startswith("id "):
                    same(where + " id", x["id"], int(q[3:]))
                elif re.match(r"\d+ units$", q):
                    same(where + " width units", x["width_units"], int(q.split()[0]))
                elif q == "double width":
                    same(where + " double width: 2 units", x["width_units"], 2)
                elif q != "toggle":
                    diffs.append("%s: part %r not read" % (where, q))
        same("U2.2 battle buttons have no help entry (.47499)",
             sorted({x["help_entry"] for x in recs if x["kind"] == 3}), [-1])
    # routines: the rules spec F37.6
    if os.path.exists(spec_path):
        sl = open(spec_path, encoding="utf-8").read().split("\n")
        i = next((k for k, l in enumerate(sl) if l.strip() == "{table .400844}"), None)
        if i is None:
            diffs.append("spec table .400844 (F37.6 buttons) not found")
        else:
            srows = []
            for l in sl[i + 1:]:
                if not re.match(r"\[[^\]]*\] \|", l):
                    break
                srows.append([c.strip() for c in re.sub(r"^\[[^\]]*\] ", "", l).strip()[1:-1].split(" | ")])
            same("F37.6 table header", srows[0][:4], ["Button", "World", "Settlement", "Routine"])
            readouts = [r for r in srows[1:] if r[3] == "—"]
            same("F37.6 rows without a routine: the readouts of the world toolbar", len(readouts),
                 sum(1 for x in L["world"]["rows"] if x["kind_name"] == "readout"))
            same("F37.6 readouts have no routine", sorted({str(x["routine"]) for y in TB["lists"] for x in y["rows"]
                                                         if x["kind_name"] == "readout"}), ["None"])
            for r in srows[1:]:
                m = re.match(r"(0x[0-9a-f]+)", r[3])
                if not m:
                    continue
                for view, col in (("world", 1), ("settlement", 2)):
                    if r[col] != "Yes":
                        continue
                    x = [x for x in L[view]["rows"] if x["name"] == r[0]]
                    same("F37.6 %s button %r" % (view, r[0]), len(x), 1)
                    if x:
                        same("F37.6 %s %s routine" % (view, r[0]), x[0]["routine"], m.group(1))
            p = next((l for l in sl if l.startswith("[.402156] ")), "")
            m = re.search(r"their entry numbers \((\d+)\D(\d+)\)", p)
            last = srows[-6:]
            got = sorted({x["help_entry"] for y in ("world", "settlement") for x in L[y]["rows"]
                          if any(x["name"] == r[0] for r in last)})
            same("F37.6 help entries of the last six buttons (.402156)", got,
                 list(range(int(m.group(1)), int(m.group(2)) + 1)) if m else None)
            want = dict(re.findall(r"(Replay Battle|End Battle|Pause Battle|Exit Battle Report) \((0x[0-9a-f]+)", p))
            m = re.search(r"Previous Battle and Next Battle \((0x[0-9a-f]+), (0x[0-9a-f]+)\)", p)
            if m:
                want.update({"Previous Battle": m.group(1), "Next Battle": m.group(2)})
            got = {x["name"]: x["routine"] for x in L["battle"]["rows"] if x["kind_name"] == "button"}
            same("F37.6 battle button routines (.402156)", got, want)
    return n[0], diffs, True


def check_forms(data, exe):
    """The machine-readable forms against the phrases beside them: commands' argument_forms against arguments, and
    menu_state's when_form and condition_form against when and condition (the data addresses a phrase names, with
    the phrase of the call before it where it says 'same condition', 'same loop' or 'after that loop', are the
    globals of the form; the routine addresses of a form are in the phrase; a field's offset is in the phrase)."""
    diffs, n = [], 0
    for c in data["commands"]["cases"]:
        for k in c["calls"]:
            n += 1
            forms = k.get("argument_forms")
            if forms is None or len(forms) != len(k["arguments"]):
                diffs.append("command %s call %s: argument_forms %r" % (c["commands"], k["routine"], forms))
                continue
            for a, f in zip(k["arguments"], forms):
                n += 1
                if isinstance(a, int):
                    ok = f == {"value": a}
                elif a == "the main window":
                    ok = f.get("global") == h(MAIN_WINDOW)
                elif a == "the window":
                    ok = f.get("switch_argument") == 1
                else:
                    m = re.match(r"the command(?: - (\d+))?$", a)
                    ok = bool(m) and f.get("switch_argument") == 2 and f.get("plus", 0) == -int(m.group(1) or 0)
                if not ok:
                    diffs.append("command %s call %s: argument %r, form %r" % (c["commands"], k["routine"], a, f))
    va, _, _, size = exe.secs[0]
    code = lambda a: va <= a < va + size
    for r in data["menu_state"]["routines"]:
        prev = ""
        for c in r["calls"]:
            for pk, fk in (("when", "when_form"), ("condition", "condition_form")):
                if pk not in c:
                    continue
                n += 1
                phrase = c[pk]
                if re.search(r"same condition|same loop|after that loop", phrase):
                    phrase = prev + " " + phrase
                prev = phrase
                if fk not in c:
                    diffs.append("menu state call %s: %s without %s" % (c["call"], pk, fk))
                    continue
                fa = set(form_addresses(c[fk]))
                pa = {int(x, 16) for x in re.findall(r"0x[0-9a-f]{6}\b", phrase)}
                if {a for a in fa if not code(a)} != {a for a in pa if not code(a)}:
                    diffs.append("menu state call %s: the form names %s, the phrase %s" % (
                        c["call"], sorted(h(a) for a in fa if not code(a)), sorted(h(a) for a in pa if not code(a))))
                if not {a for a in fa if code(a)} <= pa:
                    diffs.append("menu state call %s: routines of the form not in the phrase" % c["call"])
                for off in re.findall(r'"offset": "(0x[0-9a-f]+)"', json.dumps(c[fk])):
                    n += 1
                    if "+" + off not in phrase:
                        diffs.append("menu state call %s: field +%s not in the phrase" % (c["call"], off))
    return n, diffs


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "menus_keys.json"))
    ap.add_argument("--resdump", default=os.path.join(TOOLS, "resdump.py"))
    ap.add_argument("--ui", default=os.path.join(TOOLS, "ui.txt"),
                    help="text copy of the Original UI Spec (spec_text.py); skipped when the file is missing")
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    data = build(Exe(a.exe), os.path.dirname(os.path.abspath(a.out)))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    if json.load(open(a.out, encoding="utf-8")) != data:     # the file written must parse to the same data
        sys.exit("the JSON written does not read back as the data")
    mc, ac = data["menu"]["counts"], data["accelerators"]["counts"]
    print("wrote %d menus with %d items and %d separators, %d keys (%d in the menu), %d loading calls, %d menu "
          "state calls, %d command cases to %s" % (
              mc["popups"], mc["items"], mc["separators"], ac["entries"], ac["in_the_menu"],
              len(data["loading"]["calls"]), sum(len(r["calls"]) for r in data["menu_state"]["routines"]),
              data["commands"]["counts"]["cases"], os.path.normpath(a.out)))
    if a.check:
        n, diffs = check_resdump(data, a.exe, a.resdump)
        for d in diffs:
            print("DIFF resdump.py:", d)
        print("checked %d menu and key-table lines against %s: %d difference(s)" % (
            n, os.path.normpath(a.resdump), len(diffs)))
        ok = not diffs
        if os.path.exists(a.ui):
            n, diffs = check_ui(data, a.ui)
            for d in diffs:
                print("DIFF UI doc:", d)
            print("checked %d values of U3 against %s (%s): %d difference(s)" % (
                n, os.path.normpath(a.ui), open(a.ui, encoding="utf-8").readline().strip(), len(diffs)))
            ok = ok and not diffs
        else:
            print("no UI doc text at %s: U3 was not compared" % os.path.normpath(a.ui))
        n, diffs = check_commands(data, Exe(a.exe), a.spec, a.ui)
        for d in diffs:
            print("DIFF commands:", d)
        print("checked %d statements on the commands against %s (%s): %d difference(s)" % (
            n, os.path.normpath(a.spec), open(a.spec, encoding="utf-8").readline().strip(), len(diffs)))
        ok = ok and not diffs
        n, diffs = check_state(data, a.spec, a.ui)
        for d in diffs:
            print("DIFF menu state:", d)
        print("checked %d statements on the menu state against %s (%s): %d difference(s)" % (
            n, os.path.normpath(a.spec), open(a.spec, encoding="utf-8").readline().strip(), len(diffs)))
        ok = ok and not diffs
        n, diffs, ui_read = check_wprocs(data, a.ui, os.path.join(os.path.dirname(a.out), "dialogs.json"))
        for d in diffs:
            print("DIFF window procedures:", d)
        print("checked %d statements on the window procedures against dialogs.json%s: %d difference(s)" % (
            n, " and the UI doc" if ui_read else " (no UI doc text)", len(diffs)))
        ok = ok and not diffs
        n, diffs, ui_read = check_dialog_keys(data, a.ui, os.path.join(os.path.dirname(a.out), "dialogs.json"))
        for d in diffs:
            print("DIFF keys in dialogs:", d)
        print("checked %d statements on the keys in dialogs against dialogs.json%s: %d difference(s)" % (
            n, " and the UI doc" if ui_read else " (no UI doc text)", len(diffs)))
        ok = ok and not diffs
        n, diffs, ui_read = check_key_state(data, a.ui, a.spec)
        for d in diffs:
            print("DIFF key state and pump:", d)
        print("checked %d statements on the key state and the message pump against the UI doc and the spec%s: "
              "%d difference(s)" % (n, "" if ui_read else " (no UI doc text)", len(diffs)))
        ok = ok and not diffs
        n, diffs, ui_read = check_codes(data, a.ui, a.spec)
        for d in diffs:
            print("DIFF command codes:", d)
        print("checked %d statements on the command codes against the UI doc and the spec%s: "
              "%d difference(s)" % (n, "" if ui_read else " (no UI doc text)", len(diffs)))
        ok = ok and not diffs
        n, diffs, ui_read = check_battle(data, a.ui, a.spec)
        for d in diffs:
            print("DIFF battle keys:", d)
        print("checked %d statements on the keys in the battle view against the UI doc and the spec%s: "
              "%d difference(s)" % (n, "" if ui_read else " (no UI doc text)", len(diffs)))
        ok = ok and not diffs
        n, diffs, ui_read = check_toolbars(data, a.ui, a.spec)
        for d in diffs:
            print("DIFF toolbars:", d)
        print("checked %d statements on the toolbar records against the UI doc and the spec%s: %d difference(s)" % (
            n, "" if ui_read else " (no UI doc text)", len(diffs)))
        ok = ok and not diffs
        n, diffs = check_forms(data, Exe(a.exe))
        for d in diffs:
            print("DIFF machine-readable forms:", d)
        print("checked %d machine-readable forms against their phrases: %d difference(s)" % (n, len(diffs)))
        ok = ok and not diffs
        n, diffs, read = check_texts(data, Exe(a.exe), os.path.join(os.path.dirname(a.out), "strings.json"))
        for d in diffs:
            print("DIFF texts:", d)
        print("checked %d statements on the texts given with an address against the exe and strings.json%s: "
              "%d difference(s)" % (n, "" if read else " (no strings.json beside --out: not compared)", len(diffs)))
        ok = ok and not diffs and read
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
