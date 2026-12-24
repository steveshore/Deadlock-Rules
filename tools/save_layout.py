"""save_layout.py - write rewrite/data/save_layout.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 15. The layout of a saved game (.SAV) as the save routine 0x43846e writes it
and the load routine 0x438579 reads it back. The spec Appendix "Save file layout" (.498015) is the
master copy; this file is built from the exe and --check compares it with the Appendix.

What the script reads from the exe (each routine kept by a SHA-256 of its bytes):
- file level: the save and load routines, their block calls in order, the CreateFileA arguments,
  the error boxes, every caller of both with its arguments, the file dialog 0x43834f and its
  OPENFILENAME fields;
- per block: every ReadFile / WriteFile / memcpy / memset / strncmp call of the writer and the
  reader with its decoded arguments (buffer, size);
- per record: the field map, from the copy instructions where the code copies field by field
  (id block, game header), else from the script's own table checked against the code that uses
  each field: every instruction that holds a field's address (relocation table; the routines are
  decoded by the script, jump tables skipped by the relocation table) and every access through a
  register loaded with the record's address.

Usage (any Python 3.8+, no packages):
  python -I save_layout.py [--exe PATH] [--data DIR] [--out PATH] [--hashes]
  python -I save_layout.py --check [--spec spec.txt] [--ui ui.txt] [--data DIR] [--saves FILE...] [--prf FILE]
  python -I save_layout.py --dump [FILE.SAV...] [--prf DEADLOCK.PRF] [--data DIR]   (prints each file by the layout)
Defaults: exe = the GOG install, data = ../data,
out = ../data/save_layout.json. Every file is opened read only; the exe's SHA-256 must start c60867df.
"""
import argparse, bisect, hashlib, json, os, re, struct, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from buildings import Exe, DEF_EXE, TOOLS                      # noqa: E402
from computer_players import calls_of, fixups, dword_hits      # noqa: E402
from strings import imports                                    # noqa: E402
from dialogs import ilen, modrm, mem_text, jump_target, is_jump, _writes, _PFX, _MRM, _MRM_I8, _MRM_IZ, _0F_ONE  # noqa: E402

SAVE, LOAD, FILE_DIALOG, LOAD_CMD = 0x43846E, 0x438579, 0x43834F, 0x4387FC
MEMCPY, MEMSET, MEMCMP, SPRINTF, MSGBOX = 0x45F2DC, 0x45F34C, 0x45F480, 0x461E8C, 0x45A5FC
STRNCMP, STRNCPY = 0x45F44C, 0x45F4C4
CRT = {MEMCPY: "memcpy(dst, src, n)", MEMSET: "memset(dst, value, n)", MEMCMP: "memcmp(a, b, n)",
       STRNCMP: "strncmp(a, b, n)", STRNCPY: "strncpy(dst, src, n)",
       SPRINTF: "sprintf(buffer, format, ...)", MSGBOX: "message box 0x45a5fc"}

# The twelve blocks in file order: (number, name, writer, reader). The save and load routines must
# call them in this order (checked by decoding both).
BLOCKS = [
    (1, "Id block", 0x4373DC, 0x43746C),
    (2, "Game header", 0x4374C9, 0x4375A8),
    (3, "World seeds", 0x43768A, 0x4376A8),
    (4, "Player records", 0x4376C6, 0x4376ED),
    (5, "Race table", 0x437721, 0x437742),
    (6, "Technologies", 0x437763, 0x4377CA),
    (7, "Message log", 0x437831, 0x4378F0),
    (8, "World cells", 0x437992, 0x4379F5),
    (9, "Buildings", 0x437A58, 0x437B3C),
    (10, "Units", 0x437BE7, 0x437D05),
    (11, "Territories", 0x437DBE, 0x437EA3),
    (12, "Computer players", 0x4380D8, 0x43817A),
]

# Hand-read routines: start -> (SHA-256 prefix of the bytes from start to the end found by
# routine_span, what it is). --hashes prints them.
ROUTINES = {
    SAVE: ("d729428a976be32b", "save routine (name or 0 for the file dialog, retry flag)"),
    LOAD: ("b7130a615e0ab078", "load routine (name, Load Game flag)"),
    FILE_DIALOG: ("817fe29fd3d6a892", "file dialog (1 save, 0 load); returns the name buffer or 0"),
    LOAD_CMD: ("69ba6a9760c8aae7", "load command: File menu 120 and the start menu's Load Game"),
    0x4373DC: ("80323eb7f2387ad0", "block 1 writer"), 0x43746C: ("8fa11b29dd3d3a6d", "block 1 reader and check"),
    0x4374C9: ("7429e91c67db5583", "block 2 writer"), 0x4375A8: ("70435049b8f95a93", "block 2 reader"),
    0x43768A: ("db595cac0887ca29", "block 3 writer"), 0x4376A8: ("f14f2f1e5c6333e7", "block 3 reader"),
    # blocks 4-8 (step 2; pinned in session 107)
    0x4376C6: ("108c9b58d9345240", "block 4 writer"), 0x4376ED: ("097c84f66e526f76", "block 4 reader"),
    0x437721: ("0b256873c4bd145b", "block 5 writer"), 0x437742: ("53e813825480eec9", "block 5 reader"),
    0x437763: ("beca1be9df172bd5", "block 6 writer"), 0x4377CA: ("7f4a73ec576efa34", "block 6 reader"),
    0x437831: ("9e5973ce3d62e31a", "block 7 writer"), 0x4378F0: ("7119d3c42977522b", "block 7 reader"),
    0x437992: ("df195db33fc7ae53", "block 8 writer"), 0x4379F5: ("d140d01a228b4cfb", "block 8 reader"),
    0x4371AA: ("c743e1b33b3a8acb", "message log cleared (block 7 reader)"),
    0x436F73: ("5385b3cf08540558", "message log add (text, number, L) (block 7 reader)"),
}

# Every call of the save and load routines: call -> (routine holding it, what it is). The script
# stops on a call not listed; the arguments are read from the pushes.
SAVE_CALLS = {
    0x435D24: (0x435C8F, "Save Game prompt 10500 (Yes) before a new game, command 110"),
    0x43855D: (SAVE, "Save Game Error box answered Yes: the save is tried again"),
    0x4422AE: (0x44214A, "Save Game prompt 10500 (Yes) in the Re-synching box procedure 0x44214a"),
    0x4432EB: (0x442DD1, "autosave before each turn's resolve (main routine)"),
    0x444403: (0x4443B5, "Save Game prompt 10500 (Yes) when the window is closed"),
    0x444E19: (0x444B09, "Save Game prompt 10500 (Yes) before Load Game, command 120"),
    0x444E34: (0x444B09, "Save Game, command 130"),
}
LOAD_CALLS = {
    0x410578: (0x410565, "network rejoin load (flag 0: the local slot is kept)"),
    0x438833: (LOAD_CMD, "Load Game (flag 1)"),
}
# Every call of an import that moves in a file or deletes one (SetEndOfFile is not imported):
# call -> (api, routine, what). None is on the save path.
FILE_SIZE_API = ("SetFilePointer", "DeleteFileA", "SetEndOfFile")
FILE_SIZE_CALLS = {
    0x410A37: ("DeleteFileA", 0x410A20, "deletes NetGame.Sav (0x470078) after the network rejoin load 0x410565"),
    0x4631D3: ("DeleteFileA", 0x4631CC, "runtime library remove()"),
    0x43886F: ("SetFilePointer", 0x43883B, "the unused save peek 0x43883b (UI .192186)"),
    0x4388FE: ("SetFilePointer", 0x43883B, "the unused save peek 0x43883b (UI .192186)"),
    0x44C99C: ("SetFilePointer", 0x44C971, "SPRITELG.DAT frame reader"),
    0x44CA12: ("SetFilePointer", 0x44C9E3, "SPRITELG.DAT reader of a cut group"),
    0x462FC4: ("SetFilePointer", 0x462F64, "runtime library lseek()"),
}
AUTOSAVE_NAME = 0x47FF3B       # 'AUTOSAVE.SAV' = 0x47fcf4 + 0x247, the main routine's register base

# Names of the game header fields by offset (Appendix .506906), with the spec ref of each.
HEADER_NAMES = {
    0x00: ("Turn number", "F23.2"), 0x04: ("Game seed", "F18.2"), 0x08: ("Unused", ""),
    0x0C: ("Player count", "Setup option"), 0x10: ("City Centers to win", "F25.4"),
    0x14: ("Fast Production", "F7.1"), 0x18: ("Random Events", "F10.1"), 0x1C: ("Computer skill", "F29.1"),
    0x20: ("Serial counters", "Formulas 23, F12.3"), 0x30: ("World flags", "F15.5"),
    0x34: ("Local player", ""), 0x38: ("Continent count", "F33"), 0x3C: ("Message log count", ""),
    0x40: ("Auto End on", ""), 0x44: ("Send Message recipients", ""), 0x48: ("Auto End seconds", ""),
    0x4C: ("Last Player on", ""), 0x50: ("Last Player seconds", ""), 0x54: ("Racial abilities", "Formulas 29"),
    0x58: ("Computer flags", "F33.16"), 0x5C: ("Reached target last turn", "F25.4"),
}

# Block 3, world seeds: 0x14 bytes copied whole from 0x47fb60. (offset, size, name, spec ref)
WORLD_SEEDS = 0x47FB60
SEED_FIELDS = [
    (0x00, 4, "World seed 1", "F18.2"), (0x04, 4, "World seed 2", "F18.2"),
    (0x08, 2, "Territory count", "F18.2"), (0x0A, 1, "Map width", "F18.2"), (0x0B, 1, "Map height", "F18.2"),
    (0x0C, 1, "Planet colour", "Planet Type"), (0x0D, 5, "Terrain percentages", "F18.2"),
    (0x12, 1, "Territory size", "F18.2"), (0x13, 1, "Unused", ""),
]


# Block 4: the player records, 7 x 0x25E bytes from 0x4ed50c (Appendix .508973): (offset, size, name, spec ref).
PLAYERS, PLAYER_SIZE, N_PLAYERS = 0x4ED50C, 0x25E, 7
PLAYER_FIELDS = [
    (0x00, 1, "Slot number", ""), (0x01, 1, "Type", "F33"), (0x02, 1, "Race", ""), (0x03, 1, "Unused", ""),
    (0x04, 2, "Network id", ""), (0x06, 2, "Home territory", ""), (0x08, 1, "Turn done", "T8"), (0x09, 1, "Unpaid", "Formulas 32"),
    (0x0A, 1, "Deal count", "Formulas 14"), (0x0B, 1, "Tax level", ""), (0x0C, 4, "Treasury", ""), (0x10, 0x28, "Unused", ""),
    (0x38, 1, "Send Message recipients", ""), (0x39, 1, "Send Message type", ""), (0x3A, 1, "Current research", ""),
    (0x3B, 1, "Unused", ""), (0x3C, 2, "Research points", "F23.5"), (0x3E, 4, "Mercenaries bought", "Formulas 14"),
    (0x42, 24, "Personality", "F33"), (0x5A, 6 * 0x56, "Minister slots", "F33"),
]
SLOT_BASE, SLOT_SIZE = 0x5A, 0x56
SLOT_FIELDS = [
    (0x00, 1, "Position", ""), (0x01, 1, "Weight", ""), (0x02, 4, "Score routine", ""), (0x06, 4, "Orders routine", ""),
    (0x0A, 4, "Follow-up routine", ""), (0x0E, 24, "Granted", ""), (0x26, 24, "Requested", ""), (0x3E, 2, "Power share", ""),
    (0x40, 2, "Upkeep copy", ""), (0x42, 2, "Labor", ""), (0x44, 2, "Wanted building", ""), (0x46, 2, "First tried", ""),
    (0x48, 14, "Unused", ""),
]

def h(v):
    return "0x%x" % v


def hx(v, w=2):
    if v < 0:
        return "-" + hx(-v, w)
    return "0x%0*X" % (w, v)


# ---- the code: routines decoded by the script itself (dialogs.Routine: jump tables skipped by the relocation table)
# Routine starts without push ebp; mov ebp,esp, each checked by its first bytes: start -> (bytes, what).
EXTRA_STARTS = {
    0x426460: ("53b960fb4700", "push ebx; mov ecx,0x47fb60 after padding (called at 0x426517)"),
    0x437FFE: ("535657be04694b00", "task-force destinations to territory indexes (called at 0x43810a)"),
    0x43806E: ("535657b904694b00", "task-force destinations back to pointers (called at 0x438168, 0x43832e)"),
    0x428A36: ("53ba3e1e5200", "building list rebuild after a load (called at 0x438343)"),
}


class Code:
    def __init__(self, exe):
        from dialogs import _starts, Routine
        for a, (hexb, what) in EXTRA_STARTS.items():
            if exe.read(a, len(hexb) // 2).hex() != hexb:
                raise SystemExit("routine start %s (%s): bytes %s" % (h(a), what, exe.read(a, len(hexb) // 2).hex()))
        self.exe, self.fx, self.Routine = exe, fixups(exe), Routine
        self.st = sorted(set(_starts(exe)) | set(EXTRA_STARTS))
        self.end = exe.secs[0][0] + exe.secs[0][3]
        self.cache = {}

    def routine(self, a):
        i = bisect.bisect_right(self.st, a) - 1
        s = self.st[i]
        if s not in self.cache:
            R = self.Routine(self.exe, s, self.st[i + 1] if i + 1 < len(self.st) else self.end, self.fx)
            R.starts = [x for x, _ in R.ins]
            self.cache[s] = R
        return self.cache[s]

    def at(self, x):
        """(routine, index) of the instruction whose bytes hold the dword at x; None if no decoded instruction does."""
        R = self.routine(x)
        i = bisect.bisect_right(R.starts, x) - 1
        if i < 0:
            return None
        a, b = R.ins[i]
        return (R, i) if a <= x and x + 4 <= a + len(b) else None


def _op(b):
    """(opcode, second opcode or None, offset of the ModRM byte or None)."""
    i = 0
    while b[i] in _PFX:
        i += 1
    op = b[i]
    if op == 0x0F:
        op2 = b[i + 1]
        has = not (0x80 <= op2 < 0x90) and op2 not in _0F_ONE
        return op, op2, (i + 2 if has else None)
    has = op in _MRM or op in _MRM_I8 or op in _MRM_IZ or op in (0xF6, 0xF7)
    return op, None, (i + 1 if has else None)


WRITE_OPS = {0x88, 0x89, 0xC6, 0xC7, 0x00, 0x01, 0x08, 0x09, 0x10, 0x11, 0x18, 0x19, 0x20, 0x21, 0x28, 0x29, 0x30, 0x31,
             0x86, 0x87, 0xC0, 0xC1, 0xD0, 0xD1, 0xD2, 0xD3}


def access(op, op2, m):
    """read / write / address for a memory operand m of an instruction."""
    if op == 0x8D:
        return "address"
    if op in WRITE_OPS or (op in (0x80, 0x81, 0x83) and m["reg"] != 7) or (op in (0xFE, 0xFF) and m["reg"] in (0, 1)) \
            or (op in (0xF6, 0xF7) and m["reg"] in (2, 3)) or (op == 0x0F and 0x90 <= op2 <= 0x9F):
        return "write"
    return "read"


def kind_of(b, v):
    """How an instruction holds the address v: read / write (a memory operand at v) or address (an immediate)."""
    op, op2, mo = _op(b)
    if op in (0xA0, 0xA1):
        return "read"
    if op in (0xA2, 0xA3):
        return "write"
    if mo is not None:
        m = modrm(b, mo)
        if m["mod"] != 3 and (m["disp"] & 0xFFFFFFFF) == v and (m["abs"] or m["mod"] == 2):
            return access(op, op2, m)
    return "address"


def ins_text(b):
    op, op2, mo = _op(b)
    if 0xB8 <= op <= 0xBF:
        return "mov %s,0x%x" % (REG32[op - 0xB8], struct.unpack_from("<I", b, 1)[0])
    if op == 0x68:
        return "push 0x%x" % struct.unpack_from("<I", b, 1)[0]
    if op == 0x8D:
        m = modrm(b, mo)
        return "lea %s,%s" % (REG32[m["reg"]], mem_text(m))
    if op == 0x81 and b[1] >> 6 == 3 and (b[1] >> 3) & 7 == 0:
        return "add %s,0x%x" % (REG32[b[1] & 7], struct.unpack_from("<I", b, 2)[0])
    return "bytes " + b.hex()


def window(code, call, n=16):
    """The n instructions before a call and the call."""
    R = code.routine(call)
    i = R.at[call]
    return R.ins[max(0, i - n):i + 1]


# ---- routines --------------------------------------------------------------------------------------------
def routine_span(exe, start):
    """End of a routine: decode from start; the end is after the last ret that no jump goes past."""
    a, far, d = start, start, exe.data
    while True:
        o = exe.off(a)
        n = ilen(d, o)
        b = d[o:o + n]
        t = None
        if 0x70 <= b[0] <= 0x7F or b[0] == 0xEB:
            t = a + 2 + (b[1] - 256 if b[1] > 127 else b[1])
        elif b[0] in (0xE9,):
            t = a + 5 + struct.unpack_from("<i", b, 1)[0]
        elif b[0] == 0x0F and 0x80 <= b[1] <= 0x8F:
            t = a + 6 + struct.unpack_from("<i", b, 2)[0]
        if t is not None and t > far:
            far = t
        a += n
        if b[0] in (0xC3, 0xC2) and a > far:
            return a


def decode(exe, start, end=None):
    end = end or routine_span(exe, start)
    out, a = [], start
    while a < end:
        o = exe.off(a)
        n = ilen(exe.data, o)
        out.append((a, bytes(exe.data[o:o + n])))
        a += n
    return out


def routine_hash(exe, a):
    end = routine_span(exe, a)
    return hashlib.sha256(exe.read(a, end - a)).hexdigest()[:16], end


def check_routines(exe):
    out = {}
    for a, (want, what) in ROUTINES.items():
        got, end = routine_hash(exe, a)
        if want and got != want:
            raise SystemExit("routine %s (%s): hash %s, expected %s" % (h(a), what, got, want))
        out[a] = {"start": h(a), "end": h(end), "sha256_16": got, "what": what}
    return out


def e8_target(a, b):
    return a + 5 + struct.unpack_from("<i", b, 1)[0] if b[0] == 0xE8 else None


# ---- pushes before a call ------------------------------------------------------------------------------
REG32 = ["eax", "ecx", "edx", "ebx", "esp", "ebp", "esi", "edi"]


def _mem(b, o):
    """(base register or None, disp) of a ModRM memory operand without index; None if another form."""
    m = b[o]
    mod, rm = m >> 6, m & 7
    if mod == 3 or rm == 4:
        return None
    if mod == 0 and rm == 5:
        return (None, struct.unpack_from("<I", b, o + 1)[0])
    d = 0
    if mod == 1:
        d = b[o + 1] - 256 if b[o + 1] > 127 else b[o + 1]
    elif mod == 2:
        d = struct.unpack_from("<i", b, o + 1)[0]
    return (REG32[rm], d)


def _is_arith(b):
    """add, sub, imul with a constant, shl or movsx: an instruction whose result is worked out by _linear."""
    if b[0] in (0x03, 0x2B, 0x05, 0x2D, 0x69, 0x6B) or b[:2] == b"\x0f\xbf":
        return True
    if b[0] in (0x01, 0x29, 0x81, 0x83, 0xC1) and b[1] >> 6 == 3:
        return b[0] in (0x01, 0x29) or (b[1] >> 3) & 7 in {0xC1: (4,)}.get(b[0], (0, 5))
    return False


def _scaled(t, k):
    return {x: c * k for x, c in t.items()}


def _plus(t, u):
    out = dict(t)
    for x, c in u.items():
        out[x] = out.get(x, 0) + c
    return {x: c for x, c in out.items() if c}


def _linear(ins, i, r):
    """Register number r before instruction i as a sum: {text of a term, or "" for the constant: factor}.
    ebx, esi, edi: their constant when the routine sets them once, else the register itself (a loop counter)."""
    if r in (3, 4, 5, 6, 7):
        w = [b for _, b in ins if b[0] != 0x58 + r and _writes(b, r)]
        if len(w) == 1 and w[0][0] == 0xB8 + r:
            return {"": struct.unpack_from("<I", w[0], 1)[0]}
        return {REG32[r]: 1}
    j = i - 1
    while j >= 0 and _writes(ins[j][1], r) is False:
        j -= 1
    if j < 0:
        raise SystemExit("0x%x: %s is not set before it is used" % (ins[i][0], REG32[r]))
    a, b = ins[j]

    def operand(o):
        m = modrm(b, o)
        return _linear(ins, j, m["rm"]) if m["mod"] == 3 else {"d" + mem_text(m): 1}
    op = b[0]
    if op == 0xB8 + r:
        return {"": struct.unpack_from("<I", b, 1)[0]}
    if op == 0x8B:
        return operand(1)
    if op == 0x03:
        return _plus(_linear(ins, j, r), operand(1))
    if op == 0x2B:
        return _plus(_linear(ins, j, r), _scaled(operand(1), -1))
    if op in (0x01, 0x29):
        return _plus(_linear(ins, j, r), _scaled(_linear(ins, j, (b[1] >> 3) & 7), 1 if op == 0x01 else -1))
    if op in (0x05, 0x2D):
        return _plus(_linear(ins, j, r), {"": struct.unpack_from("<I", b, 1)[0] * (1 if op == 0x05 else -1)})
    if op in (0x81, 0x83):
        v = struct.unpack_from("<i" if op == 0x81 else "<b", b, 2)[0]
        return _plus(_linear(ins, j, r), {"": v * (1 if (b[1] >> 3) & 7 == 0 else -1)})
    if op in (0x69, 0x6B):
        return _scaled(operand(1), struct.unpack_from("<i", b, len(b) - 4)[0] if op == 0x69 else struct.unpack_from("<b", b, len(b) - 1)[0])
    if op == 0xC1:
        return _scaled(_linear(ins, j, r), 1 << b[2])
    if op == 0x0F and b[1] == 0xBF and b[2] >> 6 != 3:
        return {"sx16(w%s)" % mem_text(modrm(b, 2)): 1}
    if op == 0x8D:
        m = modrm(b, 1)
        t = {"": m["disp"]} if m["disp"] else {}
        for x, k in ((m["base"], 1), (m["index"], m["scale"])):
            if x is not None:
                t = _plus(t, _scaled(_linear(ins, j, x), k))
        return t
    raise SystemExit("0x%x: a way to set %s that _linear does not know" % (a, REG32[r]))


def _linear_text(t):
    """The sum as text, the constant first: 0x521e3e+ebx*0x114."""
    out = [h(t[""])] if t.get("") else []
    for x, c in sorted(t.items()):
        if x:
            out.append(("-" if c < 0 else "+" if out else "") + x + ("*0x%x" % abs(c) if abs(c) != 1 else ""))
    return "".join(out)


def _reg_source(ins, i, r):
    """Value of register r before instruction i: the nearest earlier lea / mov that sets it, or the sum worked out in eax, ecx, edx."""
    for j in range(i - 1, -1, -1):
        a, b = ins[j]
        if r in ("eax", "ecx", "edx") and _is_arith(b) and _writes(b, REG32.index(r)):
            return ("text", _linear_text(_linear(ins, j + 1, REG32.index(r))))
        if b[0] == 0x8D and (b[1] >> 3) & 7 == REG32.index(r):
            m = _mem(b, 1)
            if m:
                return ("lea", m[0], m[1]) if m[0] else ("imm", m[1])
        if b[0] == 0xB8 + REG32.index(r):
            return ("imm", struct.unpack_from("<I", b, 1)[0])
        if b[0] == 0x8B and (b[1] >> 3) & 7 == REG32.index(r):
            m = _mem(b, 1)
            if m:
                return ("load", m[0], m[1])
            return ("reg", REG32[b[1] & 7])
        if b[0] == 0xA1 and r == "eax":
            return ("load", None, struct.unpack_from("<I", b, 1)[0])
        if b[0] == 0xE8 and r in ("eax", "ecx", "edx"):
            return ("result", e8_target(a, b))
    return ("reg", r)


def pushes(ins, i, n):
    """The n values pushed before the call at ins[i], first argument first."""
    out, j = [], i - 1
    while len(out) < n:
        if j < 0:
            raise SystemExit("call %s: fewer than %d pushes" % (h(ins[i][0]), n))
        a, b = ins[j]
        if b[0] == 0x6A:
            out.append(("imm", b[1]))
        elif b[0] == 0x68:
            out.append(("imm", struct.unpack_from("<I", b, 1)[0]))
        elif b[0] == 0xFF and (b[1] >> 3) & 7 == 6:
            m = _mem(b, 1)
            out.append(("load", m[0], m[1]) if m else ("text", "d" + mem_text(modrm(b, 1))))
        elif 0x50 <= b[0] <= 0x57:
            r = REG32[b[0] - 0x50]
            src = _reg_source(ins, j, r)
            k = j
            while src[0] == "reg" and src[1] != r and k > 0:          # mov r,r2: follow r2
                r, k = src[1], k - 1
                while k > 0 and not (ins[k][1][0] == 0x8B and ins[k][1][1] >> 6 == 3):
                    k -= 1
                src = _reg_source(ins, k, r)
            out.append(src)
        elif b[0] in (0x83, 0x81) and b[1] == 0xC4:          # add esp,n: the previous call's cleanup
            pass
        elif b[0] in (0xE8,):
            raise SystemExit("call %s: another call before its %d pushes" % (h(ins[i][0]), n))
        j -= 1
    return out


def arg_text(v):
    k = v[0]
    if k == "imm":
        return h(v[1])
    if k == "load":
        base, d = v[1], v[2]
        if base is None:
            return "d[%s]" % h(d)
        if base == "ebp" and d > 0:
            return "arg %d" % ((d - 8) // 4 + 1)
        return "d[%s%s%s]" % (base, "+" if d >= 0 else "-", h(abs(d)))
    if k == "lea":
        return "%s%s%s" % (v[1], "+" if v[2] >= 0 else "-", h(abs(v[2])))
    if k == "text":
        return v[1]
    if k == "result":
        return "result of %s" % h(v[1])
    return v[1]


# ---- file level ----------------------------------------------------------------------------------------
def api_stubs(exe):
    _, stubs = imports(exe)
    return {a: n.split("!")[1] for a, n in stubs.items()}


def call_list(exe, start, stubs):
    ins = decode(exe, start)
    out = []
    for i, (a, b) in enumerate(ins):
        t = e8_target(a, b)
        if t is not None:
            out.append((i, a, t, stubs.get(t)))
    return ins, out


def file_level(exe, code, stubs):
    api = {v: k for k, v in stubs.items()}
    res = {}
    for key, start, blk_index, op in (("save", SAVE, 2, "WriteFile"), ("load", LOAD, 3, "ReadFile")):
        ins, calls = call_list(exe, start, stubs)
        order = [t for i, a, t, n in calls if t in {b[blk_index] for b in BLOCKS}]
        want = [b[blk_index] for b in BLOCKS]
        if order != want:
            raise SystemExit("%s routine: block calls %s, expected %s" % (key, list(map(h, order)), list(map(h, want))))
        # each block call: push handle (and the flag for the two readers with two arguments); test eax,eax; je fail
        blocks = []
        for i, a, t, n in calls:
            if t in want:
                nxt = ins[i + 1][1]
                if nxt != b"\x85\xc0":
                    raise SystemExit("%s: block call %s is not followed by test eax,eax" % (key, h(a)))
                blocks.append({"call": h(a), "routine": h(t)})
        cf = [(i, a) for i, a, t, n in calls if n == "CreateFileA"]
        if len(cf) != 1:
            raise SystemExit("%s routine: %d CreateFileA calls" % (key, len(cf)))
        args = pushes(ins, cf[0][0], 7)
        res[key] = {"routine": h(start), "create_file": {"call": h(cf[0][1]), "name": arg_text(args[0]),
                    "access": h(args[1][1]), "share": args[2][1], "disposition": args[4][1],
                    "flags": h(args[5][1])},
                    "block_calls": blocks,
                    "closes": [h(a) for i, a, t, n in calls if n == "CloseHandle"],
                    "boxes": [h(a) for i, a, t, n in calls if t == MSGBOX]}
    if res["save"]["create_file"]["disposition"] != 4 or res["load"]["create_file"]["disposition"] != 3:
        raise SystemExit("CreateFileA dispositions changed")
    found = {}
    for a, n in stubs.items():
        if n in FILE_SIZE_API:
            for c in calls_of(exe, a):
                found[c] = n
    if set(found) != set(FILE_SIZE_CALLS) or any(FILE_SIZE_CALLS[c][0] != n for c, n in found.items()):
        raise SystemExit("calls of %s: %s, listed %s" % (sorted(FILE_SIZE_API), sorted(map(h, found)), sorted(map(h, FILE_SIZE_CALLS))))
    if any(n not in stubs.values() for n in ("SetFilePointer", "DeleteFileA")) or "SetEndOfFile" in stubs.values():
        raise SystemExit("file size imports changed")
    res["save"]["create_file"]["meaning"] = ("GENERIC_WRITE, no sharing, OPEN_ALWAYS, FILE_FLAG_SEQUENTIAL_SCAN: an existing file is "
                                             "opened, not emptied; the exe imports no SetEndOfFile, and no call of SetFilePointer or "
                                             "DeleteFileA is on the save path, so a save written over a longer file keeps the old "
                                             "file's bytes after its own end")
    res["save"]["file_size_calls"] = [{"call": h(c), "api": n, "routine": h(r), "what": w}
                                      for c, (n, r, w) in sorted(FILE_SIZE_CALLS.items())]
    res["load"]["create_file"]["meaning"] = "GENERIC_READ, no sharing, OPEN_EXISTING, FILE_FLAG_SEQUENTIAL_SCAN"
    # callers
    for key, target, listed, nargs in (("save", SAVE, SAVE_CALLS, 2), ("load", LOAD, LOAD_CALLS, 2)):
        found = set(calls_of(exe, target))
        if found != set(listed):
            raise SystemExit("calls of %s: %s, listed %s" % (h(target), sorted(map(h, found)), sorted(map(h, listed))))
        rows = []
        for c in sorted(listed):
            r, what = listed[c]
            ins = window(code, c)
            args = pushes(ins, len(ins) - 1, nargs)
            rows.append({"call": h(c), "routine": h(r), "args": [arg_text(v) for v in args], "what": what})
        res[key]["callers"] = rows
    name = exe.cstr(AUTOSAVE_NAME)
    if name != "AUTOSAVE.SAV":
        raise SystemExit("autosave name %r" % name)
    res["save"]["autosave_name"] = {"address": h(AUTOSAVE_NAME), "text": name}
    res["save"]["after_failure"] = ("any failure (open or a block writer returning 0) closes the file; with the second argument 0 "
                                    "(the autosave) the routine returns 0; otherwise the Save Game Error box (Yes/No) opens and Yes "
                                    "calls the save again with the same name (0: the file dialog opens again)")
    res["file_dialog"] = file_dialog(exe, stubs)
    return res


def file_dialog(exe, stubs):
    ins = decode(exe, FILE_DIALOG)
    # the OPENFILENAME structure at ebp-0x4c: every mov d[ebp+x],imm32 after the memset
    ofn = {0x00: "lStructSize", 0x04: "hwndOwner", 0x0C: "lpstrFilter", 0x1C: "lpstrFile", 0x20: "nMaxFile",
           0x24: "lpstrFileTitle", 0x28: "nMaxFileTitle", 0x34: "Flags", 0x3C: "lpstrDefExt"}
    fields = {}
    for a, b in ins:
        if b[:2] == b"\xc7\x45":
            off = (b[2] - 256) + 0x4C
            fields[ofn.get(off, hx(off))] = struct.unpack_from("<I", b, 3)[0]
        if b[:2] == b"\x89\x45" and b[2] == 0xB8:       # mov d[ebp-0x48],eax: the owner
            fields["hwndOwner"] = "d[0x4dd8c4], the main window"
    want = {"lStructSize", "hwndOwner", "lpstrFilter", "lpstrFile", "nMaxFile", "lpstrFileTitle", "nMaxFileTitle", "Flags", "lpstrDefExt"}
    if set(fields) != want:
        raise SystemExit("file dialog: OPENFILENAME fields %s" % sorted(fields))
    filt, parts, a = fields["lpstrFilter"], [], fields["lpstrFilter"]
    while True:
        s = exe.cstr(a)
        if not s:
            break
        parts.append(s)
        a += len(s) + 1
    apis = [stubs.get(e8_target(a, b)) for a, b in ins if b[0] == 0xE8]
    return {"routine": h(FILE_DIALOG), "apis": [x for x in apis if x],
            "argument": "1 save (GetSaveFileNameA), 0 load (GetOpenFileNameA)",
            "ofn": {k: (h(v) if isinstance(v, int) else v) for k, v in fields.items()},
            "filter": [parts[i:i + 2] for i in range(0, len(parts), 2)],
            "flags_meaning": "0xa = OFN_OVERWRITEPROMPT | OFN_NOCHANGEDIR" if fields["Flags"] == 0xA else None,
            "default_extension": exe.cstr(fields["lpstrDefExt"]),
            "name_buffer": {"address": h(fields["lpstrFile"]), "size": fields["nMaxFile"],
                            "note": "emptied (byte 0 = 0, 0x4383f3) before the dialog opens; returned as the name"},
            "title_buffer": {"address": h(fields["lpstrFileTitle"]), "size": fields["nMaxFileTitle"],
                             "note": "'*.sav' (0x47d4b3) is copied in before the dialog (0x4383d4); Windows writes the bare name "
                                     "there; nothing else in the exe holds the address"},
            "dead_name_code": {"at": "0x43835b", "bytes": exe.read(0x43835B, 8).hex(),
                               "note": "test ebx,ebx; je; test ebx,ebx; jne jumps past the '%s%03d' name code (0x47d4a7: short "
                                       "race name 0x4a17c5 + 6 x race, turn 0x4ed500) for every argument"}}


# ---- what the block routines read and write ------------------------------------------------------------
def io_calls(exe, start, stubs):
    ins, calls = call_list(exe, start, stubs)
    out = []
    for i, a, t, n in calls:
        if n in ("WriteFile", "ReadFile"):
            v = pushes(ins, i, 5)
            out.append({"call": h(a), "api": n, "buffer": arg_text(v[1]), "size": arg_text(v[2])})
        elif t in (MEMCPY, MEMSET, MEMCMP, STRNCMP, STRNCPY):
            v = pushes(ins, i, 3)
            out.append({"call": h(a), "api": CRT[t].split("(")[0], "args": [arg_text(x) for x in v]})
        elif n or t in CRT:
            out.append({"call": h(a), "api": n or CRT[t]})
        else:
            out.append({"call": h(a), "routine": h(t)})
    return out


def header_copies(exe):
    """The game header's fields from the writer's and the reader's copy instructions (buffer at ebx = ebp-0x70)."""
    def walk(start, writer):
        ins = decode(exe, start)
        if ins[4][1] != b"\x8d\x5d\x90":
            raise SystemExit("header routine %s: lea ebx,[ebp-0x70] not at %s" % (h(start), h(ins[4][0])))
        fields, cond, until = {}, None, None
        for i, (a, b) in enumerate(ins):
            if until and a >= until:
                cond, until = None, None
            if b[:3] == b"\x83\x7d\x0c" and b[3] == 0 and ins[i + 1][1][0] == 0x74:      # cmp d[ebp+0xc],0; je
                nb = ins[i + 1]
                cond, until = "only when the second argument is not 0", nb[0] + 2 + nb[1][1]
            if writer and b[0] == 0x89 and (b[1] & 0xC7) in (0x03, 0x43) and (b[1] >> 3) & 7 == 0:
                off = b[2] if b[1] & 0xC0 == 0x40 else 0
                p = ins[i - 1][1]
                if p[0] != 0xA1:
                    raise SystemExit("header writer %s: source form %s" % (h(a), p.hex()))
                fields[off] = (4, struct.unpack_from("<I", p, 1)[0], a, cond)
            if not writer and b[0] == 0xA3:
                p = ins[i - 1][1]
                if not (p[0] == 0x8B and (p[1] & 0xC7) in (0x03, 0x43) and (p[1] >> 3) & 7 == 0):
                    raise SystemExit("header reader %s: source form %s" % (h(a), p.hex()))
                off = p[2] if p[1] & 0xC0 == 0x40 else 0
                fields[off] = (4, struct.unpack_from("<I", b, 1)[0], a, cond)
            if b[0] == 0xE8 and e8_target(a, b) == MEMCPY:
                v = pushes(ins, i, 3)
                dst, src, n = v
                buf, mem = (dst, src) if writer else (src, dst)
                if buf[0] != "lea" or buf[1] != "ebx" or mem[0] != "imm" or n[0] != "imm":
                    raise SystemExit("header copy %s: arguments %s" % (h(a), v))
                fields[buf[2]] = (n[1], mem[1], a, cond)
            if b[0] == 0xE8 and stubs_of(exe).get(e8_target(a, b)) in ("WriteFile", "ReadFile"):
                v = pushes(ins, i, 5)
                size = v[2][1]
        return fields, size
    w, wsize = walk(0x4374C9, True)
    r, rsize = walk(0x4375A8, False)
    if wsize != rsize:
        raise SystemExit("header: written %s, read %s" % (wsize, rsize))
    rows, pos = [], 0
    for off in sorted(w):
        size, mem, at, _ = w[off]
        if off != pos:
            raise SystemExit("header: gap or overlap at %s" % h(off))
        pos = off + size
        name, ref = HEADER_NAMES[off]
        row = {"offset": hx(off), "size": size, "memory": h(mem), "name": name, "spec": ref, "written_at": h(at)}
        if off in r:
            rsize_, rmem, rat, cond = r[off]
            if (rsize_, rmem) != (size, mem):
                raise SystemExit("header %s: written from %s (%d), read into %s (%d)" % (h(off), h(mem), size, h(rmem), rsize_))
            row["read_back_at"] = h(rat)
            if cond:
                row["read_back"] = cond
        else:
            row["read_back"] = "no: written but not read back"
        rows.append(row)
    if pos != wsize or set(r) - set(w):
        raise SystemExit("header: fields end at %s of %s; read only %s" % (h(pos), h(wsize), sorted(set(r) - set(w))))
    return rows, wsize


_STUBS = {}


def stubs_of(exe):
    if not _STUBS:
        _STUBS.update(api_stubs(exe))
    return _STUBS


def id_block(exe):
    """Block 1 from the writer's stack stores (buffer ebp-0x80) and the checker's compares."""
    ins = decode(exe, 0x4373DC)
    need = {0x4373E4: "8d7580", 0x4373E7: "bf14d44700", 0x43741E: "c745c2ffffffff", 0x437425: "837dc2ff",
            0x43742B: "6a14", 0x43742D: "6a00", 0x43742F: "8d45c6"}
    for a, want in need.items():
        got = exe.read(a, len(want) // 2).hex()
        if got != want:
            raise SystemExit("id block writer %s: bytes %s, expected %s" % (h(a), got, want))
    text = exe.cstr(0x47D414)
    fields = [{"offset": "0x00", "size": len(text) + 1, "name": "Copyright text", "value": text,
               "source": "0x47d414 with its terminating 0", "check": "compared in full (strncmp 0x36 bytes, 0x437495)"}]
    for i, (a, b) in enumerate(ins):
        if b[:2] == b"\x89\x45":
            off = b[2] - 256 + 0x80
            p = ins[i - 1][1]
            src = ("d[%s]" % h(struct.unpack_from("<I", p, 1)[0])) if p[0] == 0xA1 else ("0" if p == b"\x33\xc0" else p.hex())
            fields.append({"offset": hx(off), "size": 4, "source": src, "written_at": h(a)})
        if b[:2] == b"\xc7\x45":
            off = b[2] - 256 + 0x80
            fields.append({"offset": hx(off), "size": 4, "source": h(struct.unpack_from("<I", b, 3)[0]), "written_at": h(a)})
    fields.append({"offset": "0x46", "size": 0x14, "source": "memset 0 (0x437433): the switch at +0x42 is always -1, so the "
                   "copy of 0x47d450 'If you read this...' (0x437448) never runs"})
    names = {"0x36": ("Version", "d[0x47fb44] = 0x%x; must equal the program's (0x4374aa)" % struct.unpack("<I", exe.read(0x47FB44, 4))[0]),
             "0x3A": ("Zero", "must be 0 (0x4374a1)"),
             "0x3E": ("Saved flag", "d[0x4d2adc], set to 1 by the save routine (0x43848e); read back into 0x4d2adc (0x4374b9), read by nothing else"),
             "0x42": ("Switch", "always -1 (0x43741e), tested at 0x437425; not read back")}
    for f in fields:
        if f["offset"] in names:
            f["name"], f["note"] = names[f["offset"]]
    fields[-1]["name"] = "Zeros"
    fields.append({"offset": "0x5A", "size": 0x20, "name": "Stack bytes",
                   "source": "never set: whatever the stack held (ebp-0x26 to ebp-0x7); not read back"})
    pos = 0
    for f in fields:
        if int(f["offset"], 16) != pos:
            raise SystemExit("id block: gap at %s" % h(pos))
        pos += f["size"]
    if pos != 0x7A:
        raise SystemExit("id block: fields end at %s" % h(pos))
    return fields


# ---- uses of fixed-address fields in the code ----------------------------------------------------------
WRITE_MN = {"mov", "add", "sub", "inc", "dec", "or", "and", "xor", "neg", "not", "shl", "shr", "sar", "sal", "adc", "sbb",
            "xchg", "movs", "stos", "rol", "ror"}


_SPANS = []


def in_save_code(exe, a):
    """True inside the save or load routine or a block writer or reader."""
    if not _SPANS:
        for r in [SAVE, LOAD] + [b[2] for b in BLOCKS] + [b[3] for b in BLOCKS]:
            _SPANS.append((r, routine_span(exe, r)))
    return any(lo <= a < hi for lo, hi in _SPANS)


def holders(exe, lo, hi):
    fx = fixups(exe)
    return sorted(x for x in dword_hits(exe, lo, hi) if x in fx)


def field_uses(exe, code, lo, hi):
    """Every relocated holder of an address in lo..hi-1: {target: {kind: [instructions]}} and the register bases."""
    code_lo, code_size = exe.secs[0][0], exe.secs[0][1]
    out, bases = {}, []
    for x in holders(exe, lo, hi):
        v = struct.unpack("<I", exe.read(x, 4))[0]
        if not code_lo <= x < code_lo + code_size:
            out.setdefault(v, {}).setdefault("table", []).append(h(x))
            continue
        hit = code.at(x)
        if hit is None:
            raise SystemExit("holder %s is inside no decoded instruction" % h(x))
        R, i = hit
        s, b = R.ins[i]
        k = kind_of(b, v)
        if in_save_code(exe, s):
            k = "save_file_" + k
        out.setdefault(v, {}).setdefault(k, []).append(h(s))
        if k.endswith("address"):
            bases.append((R, i, v))
    return out, bases


def base_uses(code, R, i, v, lo):
    """Accesses through a register loaded with address v (mov reg,v or lea reg,[..v]) up to the register's next
    change; for push v the call it feeds."""
    s, b = R.ins[i]
    op, op2, mo = _op(b)
    text = ins_text(b)
    if op == 0x68:
        for a2, b2 in R.ins[i + 1:i + 13]:
            if b2[0] == 0xE8:
                return {"at": h(s), "form": text, "feeds": h(e8_target(a2, b2))}
            if b2[0] == 0xFF and (b2[1] >> 3) & 7 == 2:
                m = modrm(b2, 1)
                return {"at": h(s), "form": text, "feeds": "call " + mem_text(m)}
        return {"at": h(s), "form": text}
    if 0xB8 <= op <= 0xBF:
        r = op - 0xB8
    elif op == 0x8D:
        r = modrm(b, mo)["reg"]
    elif op == 0x81 and b[1] >> 6 == 3 and (b[1] >> 3) & 7 == 0:      # add reg,v: reg held an index times the size
        r = b[1] & 7
    else:
        return {"at": h(s), "form": text}
    uses, why = walk(R, i, r, v - lo)
    return {"at": h(s), "form": text, "register": REG32[r], "uses": uses, "until": why or "routine end"}


def walk(R, i, r, rel):
    """Accesses [r+d] after instruction i while r keeps its value: [[instruction, rel + d, kind]], why it ended.
    A push r is either a call argument (r keeps its value) or a save: when r is written while a push of it is
    outstanding, the walk waits for the pop r that restores it."""
    uses, far, pushed, held, why = [], R.ins[i][0], 0, False, None
    for a, b2 in R.ins[i + 1:]:
        t = jump_target(a, b2)
        if t is not None:
            far = max(far, t)
        if b2[0] == 0x50 + r:
            if not held:
                pushed += 1
            continue
        if b2[0] == 0x58 + r and pushed:
            pushed -= 1
            held = False
            continue
        if held:
            continue
        o2, o22, mo2 = _op(b2)
        if mo2 is not None:
            m = modrm(b2, mo2)
            if m["mod"] != 3 and (m["base"] == r or m["index"] == r):
                d = m["disp"]
                k = "indexed" if (m["index"] is not None) else access(o2, o22, m)
                uses.append([h(a), hx(rel + d), k])
        if b2[0] in (0xC3, 0xC2):
            if a >= far:
                why = "ret"
                break
            continue
        if is_jump(b2):
            continue
        w = _writes(b2, r)
        if w is None:
            why = "instruction %s not known to keep %s" % (h(a), REG32[r])
            break
        if w and pushed:
            held = True
            continue
        if w:
            why = "%s changed at %s" % (REG32[r], h(a))
            break
    return uses, why


def world_seeds(exe, code):
    uses, bases = field_uses(exe, code, WORLD_SEEDS, WORLD_SEEDS + 0x14)
    b = [base_uses(code, R, i, v, WORLD_SEEDS) for R, i, v in bases]
    rows = []
    for off, size, name, ref in SEED_FIELDS:
        u = {}
        for v, kinds in uses.items():
            if WORLD_SEEDS + off <= v < WORLD_SEEDS + off + size and v != WORLD_SEEDS or (v == WORLD_SEEDS and off == 0):
                for k, lst in kinds.items():
                    if v == WORLD_SEEDS and k == "address":
                        continue                           # the whole-block holders are listed under bases
                    u.setdefault(k, []).extend(lst)
        via = [[x["at"], use[0], use[2]] for x in b for use in x.get("uses", []) if off <= int(use[1], 16) < off + size]
        row = {"offset": hx(off), "size": size, "memory": h(WORLD_SEEDS + off), "name": name, "spec": ref}
        row.update({k: sorted(v) for k, v in sorted(u.items())})
        if via:
            row["through_base"] = via
        if not u and not via:
            row["uses"] = "none"
        rows.append(row)
    for x in b:
        for use in x.get("uses", []):
            if int(use[1], 16) >= 0x14:
                raise SystemExit("base use %s at %s is outside the block" % (use[1], use[0]))
    return rows, b


def header_uses(exe, code, rows):
    for r in rows:
        lo = int(r["memory"], 16)
        u, bases = field_uses(exe, code, lo, lo + r["size"])
        kinds = {}
        for v, ks in u.items():
            for k, lst in ks.items():
                kinds.setdefault(k, []).extend(lst)
        r["uses"] = {k: sorted(v, key=lambda s: int(s, 16)) for k, v in sorted(kinds.items())}
        r["counts"] = {k: len(v) for k, v in r["uses"].items()}


def id_uses(exe, code, fields):
    for f in fields:
        m = re.match(r"d\[(0x[0-9a-f]+)\]$", f.get("source", ""))
        if m:
            lo = int(m.group(1), 16)
            u, _ = field_uses(exe, code, lo, lo + 4)
            kinds = {}
            for v, ks in u.items():
                for k, lst in ks.items():
                    kinds.setdefault(k, []).extend(lst)
            f["uses"] = {k: sorted(v, key=lambda x: int(x, 16)) for k, v in sorted(kinds.items())}
    return fields


# ---- records reached through the code: blocks 4 to 8 ---------------------------------------------------
# Instructions whose address lies inside a record array but which belong to another table: at -> why.
NOT_RECORD = {
    0x43897B: "world cells: lea edi,[edi*8+0x4ee596] with edi = 0x32 x row, then [edi+10x] (8 bytes before the cell array 0x4ee59e)",
    0x438A90: "world cells: the same form as 0x43897b",
    0x438999: "world cells: [row x 400 + 0x4ee410 + 10x], the territory of the cell above",
    0x4389F3: "world cells: [row x 400 + 0x4ee406 + 10x], the territory of the cell above to the west",
    0x438A5A: "world cells: [row x 400 + 0x4ee41a + 10x], the territory of the cell above to the east",
    0x438AB0: "world cells: the same form as 0x438999",
    0x4392BE: "world cells: the same form as 0x438999",
    0x439288: "world cells: lea ebx,[ebx*8+0x4ee596], the same form",
}
# Fields the code reaches only through a pointer passed in: offset -> [(instruction, kind)], each decoded:
# its memory operand must have this displacement and do this kind of access.
PLAYER_CHECKS = {
    0x0A: [(0x44861C, "read")], 0x38: [(0x45CFCC, "read"), (0x45D095, "write")],
    0x39: [(0x45CFDA, "read"), (0x45D0A3, "write")], 0x3E: [(0x427A7C, "read"), (0x42806F, "write")],
}
SLOT_CHECKS = {
    0x24: [(0x4138B4, "write")], 0x3C: [(0x41897A, "write"), (0x4125F9, "read")], 0x3E: [(0x4138A5, "write")],
    0x40: [(0x4125F5, "read"), (0x417F77, "write")], 0x46: [(0x41379A, "read"), (0x4137A7, "write")],
}
PERSONALITY = ["name", "setup", "per_turn", "clip_reply", "custom_message", "message_reaction"]   # computer_players.json


def check_site(code, at, disp, kind):
    R = code.routine(at)
    b = R.ins[R.at[at]][1]
    op, op2, mo = _op(b)
    m = modrm(b, mo) if mo is not None else None
    if m is None or m["mod"] == 3 or m["abs"] or m["disp"] != disp or access(op, op2, m) != kind:
        raise SystemExit("check site %s: %s, expected a %s of [reg+%s]" % (h(at), b.hex(), kind, h(disp)))
    return [h(at), kind, mem_text(m)]


def record_hits(exe, code, lo, size, count):
    """Every use of the record array lo, count x size: [(offset in record, kind, instruction, base holder)], holders."""
    u, bases = field_uses(exe, code, lo, lo + size * count)
    hits, held = [], []
    for v, ks in u.items():
        for k, lst in ks.items():
            if k.endswith("address") or k == "table":
                continue
            hits += [((v - lo) % size, k, at, None) for at in lst if int(at, 16) not in NOT_RECORD]
    for R, i, v in bases:
        s = R.ins[i][0]
        if s in NOT_RECORD:
            held.append({"at": h(s), "not_this_array": NOT_RECORD[s]})
            continue
        x = base_uses(code, R, i, v, lo)
        x["record_offset"] = hx((v - lo) % size)
        held.append(x)
        hits += [((int(use[1], 16)) % size, use[2], use[0], x["at"]) for use in x.get("uses", [])]
    return hits, held


def map_fields(fields, hits, checks, code, what, unused_ok=None):
    """unused_ok: {offset: {instruction: why}} for an Unused field that is only cleared (written, never read)."""
    unused_ok = unused_ok or {}
    pos, out = 0, []
    for o, z, name, ref in fields:
        if o != pos:
            raise SystemExit("%s: field %s at %s, expected %s" % (what, name, h(o), h(pos)))
        pos += z
        mine = [x for x in hits if o <= x[0] < o + z]
        kinds = {}
        for off, k, at, via in mine:
            kinds.setdefault(k, set()).add(at)
        f = {"offset": hx(o), "size": z, "name": name}
        if ref:
            f["spec"] = ref
        if kinds:
            f["uses"] = {k: sorted(v, key=lambda a: int(a, 16)) for k, v in sorted(kinds.items())}
        if o in checks:
            f["checked_at"] = [check_site(code, at, o, k) for at, k in checks[o]]
        ok = unused_ok.get(o, {})
        for at, why in ok.items():
            if not any(x[2] == h(at) and x[1].endswith("write") for x in mine):
                raise SystemExit("%s: listed clear of %s at %s is not a write there" % (what, h(o), h(at)))
        if ok:
            f["cleared_only"] = [[h(at), why] for at, why in sorted(ok.items())]
        direct = [x for x in mine if x[1] != "indexed" and int(x[2], 16) not in ok]
        if name in ("Unused", "Unlisted") and direct:
            raise SystemExit("%s: field %s %s is used at %s" % (what, name, h(o), sorted({x[2] for x in direct})))
        if name not in ("Unused", "Unlisted") and not mine and o not in checks:
            raise SystemExit("%s: field %s %s has no use and no check site" % (what, name, h(o)))
        if name in ("Unused", "Unlisted"):
            f["uses"] = f.get("uses") or "none"
        out.append(f)
    return out, pos


def player_records(exe, code):
    need = {0x4376D0: "6905" + "48fb4700" + "92100000", 0x4376F7: "6905" + "48fb4700" + "92100000",
            0x4376DB: "68" + "0cd54e00", 0x437702: "68" + "0cd54e00"}
    for a, x in need.items():
        if exe.read(a, len(x) // 2).hex() != x:
            raise SystemExit("player block %s: bytes %s" % (h(a), exe.read(a, len(x) // 2).hex()))
    if PLAYER_SIZE * N_PLAYERS != 0x1092:
        raise SystemExit("0x1092 is not 7 player records")
    hits, held = record_hits(exe, code, PLAYERS, PLAYER_SIZE, N_PLAYERS)
    fields, end = map_fields(PLAYER_FIELDS, hits, PLAYER_CHECKS, code, "player record")
    if end != PLAYER_SIZE:
        raise SystemExit("player fields end at %s" % h(end))
    slot_hits = [((off - SLOT_BASE) % SLOT_SIZE, k, at, via) for off, k, at, via in hits
                 if SLOT_BASE <= off < SLOT_BASE + 6 * SLOT_SIZE]
    slots, send = map_fields(SLOT_FIELDS, slot_hits, SLOT_CHECKS, code, "minister slot")
    if send != SLOT_SIZE or SLOT_BASE + 6 * SLOT_SIZE != PLAYER_SIZE:
        raise SystemExit("minister slots do not fill the record")
    for f in fields:
        if f["name"] == "Minister slots":
            f["slot_size"], f["slots"], f["slot_fields"] = SLOT_SIZE, 6, slots
            f.pop("uses", None)
        if f["name"] == "Personality":
            f["dwords"] = PERSONALITY
    after = [{"players": n, "extra_bytes": h((n - 1) * 0x1092), "covers": cover_after(PLAYERS + 0x1092, (n - 1) * 0x1092)}
             for n in range(2, 8)]
    return {"memory": h(PLAYERS), "record_size": PLAYER_SIZE, "records": N_PLAYERS,
            "block_size": "player count x 0x1092 (0x4376d0): all 7 records, then (count - 1) x 0x1092 bytes of the memory after them",
            "after_records": after, "fields": fields, "holders": held}


def cover_after(a, n):
    """What the bytes a .. a+n-1 after the player records are."""
    cells, terr = 0x4EE59E, 0x4F241E
    out = []
    if n > 0:
        out.append("world cells %s-%s" % (h(cells), h(min(a + n, terr) - 1)))
    if a + n > terr:
        out.append("territory array from %s, %s bytes" % (h(terr), h(a + n - terr)))
    return out


TECHS, TECH_SIZE, N_TECHS = 0x498BE4, 0x28, 36
LOG, LOG_SIZE, LOG_N, LOG_TEXT, LOG_TEXT_SIZE = 0x571DB8, 16, 50, 0x4D1ED4, 0xC00
CELLS, CELL_SIZE, CELL_ROW, CELL_ROWS = 0x4EE59E, 10, 0x190, 40
RACE_WORK, RACE_ROWS = 0x4B8600, 54
CELL_FIELDS = [(0, 1, "x", ""), (1, 1, "y", ""), (2, 2, "Territory number", ""), (4, 1, "Border mask", "F18.2"),
               (5, 1, "Ground kind", "W4"), (6, 1, "Road links", "W4"), (7, 1, "Unused", ""), (8, 2, "Road distance", "W4")]
LOG_FIELDS = [(0, 2, "Message number", ""), (2, 2, "Unused", ""), (4, 4, "Text pointer", ""), (8, 4, "Value 1", ""),
              (0xC, 4, "Value 2", "")]
TECH_FIELDS = [(0, 2, "Known by player bits", ""), (2, 2, "Visible to player bits", ""), (4, 2, "Research dialog list row", "written when the dialog fills its list (0x45ade8, 0x45ae38); not saved"),
               (6, 14, "Research progress", ""), (0x14, 0x14, "Fixed data", "")]


def small_blocks(exe, code, stubs):
    out = {}
    # 5 race table
    hits, held = record_hits(exe, code, RACE_WORK, 14, RACE_ROWS)
    w = [x for x in hits if x[1] in ("write", "save_file_write")]
    out["race_table"] = {"block": 5, "memory": h(RACE_WORK), "size": 0x2F4, "rows": RACE_ROWS, "row_bytes": 14,
                         "layout": "row r, race k at 14r + 2k (word)", "reads": len([x for x in hits if x[1] in ("read", "indexed")]),
                         "writes": sorted({x[2] for x in w}, key=lambda a: int(a, 16)), "holders": held}
    if RACE_ROWS * 14 != 0x2F4:
        raise SystemExit("race table size")
    # 6 technologies: the writer's and reader's copies, checked by their bytes
    for a, x in {0x437778: "81c2e48b4900", 0x43777E: "668b02", 0x437784: "668b4202", 0x43778E: "668b4c4206",
                 0x437793: "66894c4604", 0x437799: "83f807", 0x4377B8: "83fb24", 0x4377A4: "6a12",
                 0x4377F8: "81c2e48b4900", 0x437813: "66894c4206", 0x43780E: "668b4c4604", 0x437822: "7cb3"}.items():
        if exe.read(a, len(x) // 2).hex() != x:
            raise SystemExit("technology block %s: bytes %s" % (h(a), exe.read(a, len(x) // 2).hex()))
    hits, held = record_hits(exe, code, TECHS, TECH_SIZE, N_TECHS)
    tf, _ = map_fields([(o, z, n, r) for o, z, n, r in TECH_FIELDS], hits, {}, code, "technology record")
    for f in tf:
        if f["name"] == "Fixed data" and any(k.endswith("write") for k in f.get("uses", {})):
            raise SystemExit("technology %s is written in play" % f["offset"])
        if int(f["offset"], 16) == 4 or int(f["offset"], 16) >= 0x14:
            f["saved"] = False                             # the block holds +0, +2 and +6 to +0x13 only (0x437763)
    out["technologies"] = {"block": 6, "memory": h(TECHS), "record_size": TECH_SIZE, "records": N_TECHS,
                           "saved_per_record": [["0x00", 2, "record +0"], ["0x02", 2, "record +2"], ["0x04", 14, "record +6 to +0x13: players 0-6"]],
                           "file_bytes": 0x12 * N_TECHS, "fields": tf, "holders": held}
    # 7 message log
    for a, x in {0x43783D: "bfb81d5700", 0x437867: "c745f8ff030000", 0x4378A3: "6a0c", 0x4378D6: "3b1dd8205700",
                 0x437916: "6a0c", 0x437931: "8d85f0fbffff", 0x43794E: "8990c01d5700", 0x43795C: "8990c41d5700",
                 0x437973: "e8fbf5ffff", 0x436FB3: "3dd32a4d00", 0x4371AD: "6820030000", 0x4371D2: "68000c0000"}.items():
        if exe.read(a, len(x) // 2).hex() != x:
            raise SystemExit("message log %s: bytes %s" % (h(a), exe.read(a, len(x) // 2).hex()))
    hits, held = record_hits(exe, code, LOG, LOG_SIZE, LOG_N)
    lf, _ = map_fields(LOG_FIELDS, hits, {}, code, "message log entry")
    out["message_log"] = {"block": 7, "memory": h(LOG), "entry_size": LOG_SIZE, "entries": LOG_N, "count": "header +0x3C (0x5720d8)",
                          "text_area": {"address": h(LOG_TEXT), "size": LOG_TEXT_SIZE, "next_free": "0x47a85c"},
                          "file_entry": [["0x00", 2, "message number (entry +0)"], ["0x02", 2, "text length L = min(lstrlen, 0x3ff)"],
                                         ["0x04", 4, "entry +8"], ["0x08", 4, "entry +0xc"], ["0x0C", "L", "the text, no terminating 0"]],
                          "reader": ("0x4378f0 keeps the count, clears the log (0x4371aa), then per entry reads the head and L bytes into "
                                     "a 0x400-byte stack buffer, stores the two values in slot i (0x43794e, 0x43795c) and adds the text "
                                     "with 0x436f73(text, number, L), which fills slot 'count' and drops old entries while the 0xc00-byte "
                                     "text area lacks L + 1 bytes; the texts of a save fitted in play, so nothing is dropped and slot i "
                                     "is slot 'count'; the count is not checked against 50; a failed add (-1) fails the load"),
                          "fields": lf, "holders": held}
    # 8 world cells
    for a, x in {0x4379AA: "6a0a", 0x4379AC: "69c690010000", 0x4379BB: "81c09ee54e00", 0x4379D1: "0fbe056afb4700",
                 0x4379DD: "0fbe056bfb4700", 0x437A1E: "81c09ee54e00"}.items():
        if exe.read(a, len(x) // 2).hex() != x:
            raise SystemExit("world cells %s: bytes %s" % (h(a), exe.read(a, len(x) // 2).hex()))
    hits, held = record_hits(exe, code, CELLS, CELL_SIZE, CELL_ROWS * CELL_ROWS)
    cf, _ = map_fields(CELL_FIELDS, hits, {}, code, "world cell")
    out["world_cells"] = {"block": 8, "memory": h(CELLS), "cell_size": CELL_SIZE, "row_bytes": CELL_ROW, "grid": "40 x 40",
                          "saved": "width x height cells (block 3 +0x0A, +0x0B), row by row, one 10-byte write each",
                          "fields": cf, "holders": held}
    return out


# ---- blocks 9 to 12: buildings, units, territories and squares, computer players (step 3) -------------------
BLDGS, BLDG_SIZE, N_BLDG = 0x521E3E, 0x114, 1000
UNITS, UNIT_SIZE, N_UNIT = 0x56545E, 0x5C, 560
TERRS, TERR_SIZE, N_TERR = 0x4F241E, 0x6CE, 112          # 0x2FA20 bytes, cleared by the reader
TERR_UNSAVED_CELL = 0x47D44C                               # dword 0xF6, held only by the two sub instructions
SQ_BASE, SQ_SIZE, N_SQ = 0x140, 32, 36
TFS, TF_SIZE, N_TF = 0x4B6904, 0x84, 56                    # 7 players x 8, 0x420 a player
ENEMY, ODDS, SCRIPT_FLAGS = 0x4B5330, 0x4B526C, 0x4B56FC

BLDG_FIELDS = [
    (0x00, 2, "Number", "F12.3"), (0x02, 2, "Flags", "B3, B5, B8"), (0x04, 1, "Type", "Formulas 31"), (0x05, 1, "Family", ""),
    (0x06, 1, "Race", "Assets"), (0x07, 1, "Square", ""), (0x08, 2, "Territory", ""), (0x0A, 2, "Unused", ""),
    (0x0C, 2, "City Center number", "Formulas 17"), (0x0E, 1, "Minister", "F33.3"), (0x0F, 1, "Unused", ""),
    (0x10, 2, "Launch ocean", "B15"), (0x12, 2, "Tried mark", "F33"), (0x14, 2, "Labor left", ""),
    (0x16, 2, "Upgrade progress", "Formulas 31"), (0x18, 1, "Workers", ""), (0x19, 5, "Bar shares", ""), (0x1E, 5, "Bar codes", ""),
    (0x23, 4, "Queue", ""), (0x27, 1, "Unused", ""), (0x28, 8, "Queue labor", ""), (0x30, 0x2C, "Materials received", "G9"),
    (0x5C, 0xB0, "Queue materials", ""), (0x10C, 4, "Next", "G12"), (0x110, 4, "Previous", "G12"),
]
UNIT_FIELDS = [
    (0x00, 2, "Number", "F12.3"), (0x02, 2, "Covert hit mark", ""), (0x04, 2, "Unused", ""), (0x06, 1, "Type", ""),
    (0x07, 1, "Class", "F12.2"), (0x08, 1, "Owner", ""), (0x09, 1, "Unused", ""), (0x0A, 1, "Move points left", ""), (0x0B, 25, "Name", "U10"),
    (0x24, 1, "Order", "U10"), (0x25, 1, "Mission", "F27"), (0x26, 1, "Retreat %", "F20"), (0x27, 1, "Unused", ""),
    (0x28, 2, "Experience", "F11"), (0x2A, 2, "Rank", ""), (0x2C, 2, "Damage", "F20.4"), (0x2E, 8, "Unused", ""),
    (0x36, 2, "Task force", "F33"), (0x38, 4, "Start territory", "F12.1"), (0x3C, 4, "Territory", ""), (0x40, 4, "Came-from territory", "F12"),
    (0x44, 4, "Destination", "M6"), (0x48, 12, "Cargo", "F12.2"), (0x54, 4, "Next", "F12.3"), (0x58, 4, "Previous", "F12.3"),
]
TERR_FIELDS = [
    (0x00, 0x1A, "Name", ""), (0x1A, 2, "Number", ""), (0x1C, 4, "Flags", "F25.2"),
    (0x20, 1, "Owner", ""), (0x21, 1, "Terrain", ""), (0x22, 1, "Continent", ""), (0x23, 1, "Unused", ""),
    (0x24, 2, "Picker value", "UI U4.5"), (0x26, 1, "Tax adjustment", "P10"), (0x27, 1, "Morale", ""), (0x28, 1, "Unused", ""),
    (0x29, 1, "Starvation", ""), (0x2A, 2, "Trade income", "Formulas 2"), (0x2C, 2, "Culture", ""), (0x2E, 2, "Research points", ""),
    (0x30, 2, "Population", ""), (0x32, 2, "Growth %", ""), (0x34, 1, "Unused", ""), (0x35, 1, "Energy %", ""),
    (0x36, 1, "Unhappy icons", "F23.4"), (0x37, 1, "Unused", ""), (0x38, 2, "Last turn's colonists", "F23.4"),
    (0x3A, 44, "Stock", ""), (0x66, 7, "Seen level", "F23.6"), (0x6D, 7, "Refuel mark", "F20.4"),
    (0x74, 1, "Marker cell", ""), (0x75, 1, "Label cell", ""), (0x76, 4, "Defenders", ""), (0x7A, 4, "Invaders", ""),
    (0x7E, 1, "Cell count", ""), (0x7F, 1, "Unused", ""), (0x80, 0xC0, "Cells", ""), (0x140, N_SQ * SQ_SIZE, "Squares", ""),
    (0x5C0, 14, "Neighbors", ""), (0x5CE, 1, "Unused", ""), (0x5CF, 1, "Usable squares", "Formulas 1"),
    (0x5D0, 4, "Neighbor continents", "F33"), (0x5D4, 4, "Coast mask", "F33"), (0x5D8, 0xF6, "Not saved", ""),
]
SQ_FIELDS = [
    (0x00, 1, "x", ""), (0x01, 1, "y", ""), (0x02, 2, "Kind and marks", "Formulas 1, W4"), (0x04, 1, "Bonus", ""),
    (0x05, 1, "Unused", ""), (0x06, 2, "Energy value", "Formulas 1"), (0x08, 2, "Food value", "Formulas 1"),
    (0x0A, 2, "Wood value", "Formulas 1"), (0x0C, 2, "Iron value", "Formulas 1"), (0x0E, 2, "Endurium value", "Formulas 1"),
    (0x10, 1, "Road links", "W4"), (0x11, 1, "Unused", ""), (0x12, 2, "Path cost", "W4"),
    (0x14, 4, "Building", ""), (0x18, 1, "Battle copy: type", ""), (0x19, 1, "Remembered race", "F23.4"),
    (0x1A, 1, "Remembered type", "F23.4"), (0x1B, 1, "Remembered labor", "F23.4"), (0x1C, 1, "Remembered roads", "F23.4"),
    (0x1D, 1, "Remembered workers", "F23.4"), (0x1E, 2, "Remembered kind", "F23.4"),
]
TF_FIELDS = [
    (0x00, 4, "Kind", "F33.8"), (0x04, 4, "Purpose", "F33.8"), (0x08, 2, "Enemy", ""), (0x0A, 2, "Player", ""),
    (0x0C, 2, "Region", ""), (0x0E, 2, "Weight", "F33.8"), (0x10, 4, "Destination", ""), (0x14, 4, "Target continent", ""),
    (0x18, 4, "Counter", ""), (0x1C, 4, "Value", ""), (0x20, 4, "Wait turns", "F33.15"), (0x24, 32, "Members", "F33.15"),
    (0x44, 64, "Member pointers", "F33.15"),
]

# Registers loaded with a record's address that the relocation table cannot show (a pointer argument, a call's
# result, a computed square): instruction -> (record, what). The instruction must write one register; the walk
# then lists its [reg+d] uses as for a fixed base.
POINTER_WALKS = {
    0x4290F4: ("building", "the building maker 0x4290eb: mov ebx,[ebp+0xc], the new record"),
    0x4290F7: ("territory", "the building maker 0x4290eb: mov edi,[ebp+8], the territory"),
    0x4226AB: ("unit", "the unit maker 0x422656: mov ebx,eax, the record from 0x422204"),
    0x422665: ("territory", "the unit maker 0x422656: mov esi,[ebp+8], the territory"),
    0x43F3C1: ("territory", "0x43f3b8: mov ebx,[ebp+8]"),
    0x43FD35: ("territory", "the morale step 0x43fd2c: mov ebx,[ebp+8]"),
    0x441FF5: ("square", "step 7 0x441fd2: add eax,0x140, square edx of territory ebx"),
    0x43C5A6: ("square", "the square roll 0x43c563: add ebx,0x140, square esi of territory edi"),
    0x42F372: ("square", "the battle copy 0x42f361: add eax,0x140, square edx of territory esi"),
    0x448D4E: ("square", "the road search 0x448cc1: add eax,0x140"),
    0x448E74: ("square", "the road search 0x448e01: add edx,0x140"),
    0x41C0BC: ("task force", "the member check 0x41c0b8: mov edx,[ebp+8]"),
    0x41BCAF: ("task force", "0x41bc04 after the maker 0x41cec4: mov edi,eax, the new Expand task force"),
    0x41E30E: ("task force", "the Soften handler 0x41e307 (kind 7): mov ebx,[ebp+8]"),
}
# Fields no walk reaches: offset -> [(instruction, read or write)], each decoded (displacement and access checked).
BLDG_CHECKS = {}
UNIT_CHECKS = {}
TERR_CHECKS = {}
# The five square values are written by the square grid 0x43c64d (edi = the square) and read by the output of a
# building square 0x429c1e (edx = the square; a jump table on the bar code), both through a computed square pointer.
SQ_CHECKS = {0x06: [(0x43C7EE, "write"), (0x429CF3, "read")], 0x08: [(0x43C759, "write"), (0x429CE0, "read")],
             0x0A: [(0x43C7A4, "write"), (0x429CCB, "read")], 0x0C: [(0x43C82C, "write"), (0x429CB6, "read")],
             0x0E: [(0x43C86E, "write"), (0x429CA1, "read")]}
# +0x20 counts turns: Transport Units 0x41da1e waits up to 3 turns after its member count changed; the Attack split
# 0x450b7e runs 3-10 turns (3 + random & 7) before it splits; the Attack tail 0x450d1b tests it.
TF_CHECKS = {0x20: [(0x41DBA5, "write"), (0x41DBAE, "write"), (0x41DBB1, "read"), (0x450B8A, "read"), (0x450B9B, "write"),
                    (0x450BA3, "write"), (0x450EDC, "read")]}
# Unused fields that only get cleared: offset -> {instruction: why}.
BLDG_CLEARED = {0x0A: {0x429120: "the building maker sets it to 0"}}
UNIT_CLEARED = {}

# Constants of the block routines, checked by their bytes: instruction -> (hex, what).
BLOCK_BYTES = {
    0x437A76: ("807c860400", "block 9 writer: in use while type byte +4 is not 0"),
    0x437A81: ("81fbe8030000", "block 9 writer: 1,000 records"),
    0x437AC6: ("6814010000", "block 9 writer: 0x114 bytes a record"),
    0x437AB5: ("66833c8600", "block 9 writer: number word +0 tested for 0 (debug line only)"),
    0x437B4C: ("6820360400", "block 9 reader: clears 0x43620 = 1,000 x 0x114 bytes"),
    0x437B78: ("6945fc14010000", "block 9 reader: reads count x 0x114 bytes, count not checked"),
    0x437C02: ("807c870600", "block 10 writer: in use while type byte +6 is not 0"),
    0x437C0D: ("81fb30020000", "block 10 writer: 560 records"),
    0x437C58: ("6a5c", "block 10 writer: 0x5c bytes a record"),
    0x437D16: ("6840c90000", "block 10 reader: clears 0xc940 = 560 x 0x5c bytes"),
    0x437D42: ("6b45fc5c", "block 10 reader: reads count x 0x5c bytes, count not checked"),
    0x437D98: ("33c0", "block 10 reader: destination cleared"), 0x437D9A: ("894644", "block 10 reader: +0x44 = 0"),
    0x437D9D: ("66c746360000", "block 10 reader: task force +0x36 = 0"),
    0x437DCF: ("be01000000", "block 11 writer: from territory 1"),
    0x437E69: ("b8ce060000", "block 11 writer: 0x6ce"), 0x437E6E: ("2b054cd44700", "block 11 writer: less d[0x47d44c]"),
    0x437E87: ("0fbf0568fb4700", "block 11 writer: to the territory count 0x47fb68"),
    0x437E5E: ("83f824", "block 11 writer: 36 squares"),
    0x437EAA: ("6820fa0200", "block 11 reader: clears 0x2fa20 = 112 x 0x6ce bytes"),
    0x437ECE: ("b8ce060000", "block 11 reader: 0x6ce"), 0x437ED3: ("2b054cd44700", "block 11 reader: less d[0x47d44c]"),
    0x437F2E: ("69d290010000", "block 11 reader: cell row 0x190"), 0x437F3B: ("81c29ee54e00", "block 11 reader: cell array 0x4ee59e"),
    0x437FA3: ("744c", "unit territory fix-up: stops at the first free record"),
    0x438115: ("68e01c0000", "block 12 writer: 0x1ce0 task-force bytes"), 0x438131: ("6a1c", "block 12 writer: 0x1c enemy-mask bytes"),
    0x43814E: ("68c4000000", "block 12 writer: 0xc4 attack-odds bytes"),
    0x4381E9: ("6a1c", "block 12 reader: clears 0x1c bytes of opening-script flags"), 0x4381ED: ("68fc564b00", "at 0x4b56fc"),
    0x43825A: ("833d28d94d0000", "block 12 reader: network test, always 0 here (0x44195c(1) at 0x43862f cleared 0x4dd928)"),
    0x438268: ("b905000000", "block 12 reader: random number % 5"), 0x438271: ("80c203", "plus 3: personality type 3-7"),
    0x4382B4: ("66833c5800", "block 12 reader: member word tested"), 0x4382B9: ("7e3d", "jle: only a word above 0 is a unit number"),
}

# Pointers saved as numbers: one row per pointer field. Each site is decoded: [instruction, displacement] must be a
# memory operand with that displacement; [instruction, "call", target] an E8 call of target.
CONVERSIONS = [
    {"block": 9, "record": "building", "field": "0x10C Next, 0x110 Previous", "saved_as": "the number (word +0) of the record pointed to, 0 for none",
     "writer": [[0x437AE3, -0x10], [0x437AEC, 0], [0x437AF2, -0xC], [0x437AFB, 0]],
     "reader": [[0x437B93, 0x10C], [0x437BA2, "call", 0x445487], [0x437BAD, 0x110], [0x437BBC, "call", 0x445487]],
     "restore": "0x445487(number): the first of the 1,000 records whose word +0 equals it, else 0 and a DEBUG.TXT line"},
    {"block": 10, "record": "unit", "field": "0x38, 0x3C, 0x40 territory pointers", "saved_as": "the territory's number (signed word +0x1A), 0 for none",
     "writer": [[0x437C69, 0x38], [0x437C72, 0x1A], [0x437C79, 0x3C], [0x437C82, 0x1A], [0x437C89, 0x40], [0x437C92, 0x1A]],
     "reader": [[0x437FA5, 0x38], [0x437FAB, 0x38], [0x437FBB, 0x3C], [0x437FC1, 0x3C], [0x437FD1, 0x40], [0x437FD7, 0x40]],
     "restore": "0x437f98 in the territory reader, after the territories: 0x4f241e + 0x6ce x number (the number is the territory's index)"},
    {"block": 10, "record": "unit", "field": "0x54 Next, 0x58 Previous, 0x48 + 4i cargo", "saved_as": "the unit's number (word +0), 0 for none",
     "writer": [[0x437C99, 0x54], [0x437CA2, 0], [0x437CA8, 0x58], [0x437CB1, 0], [0x437CB9, 0x48], [0x437CC4, 0]],
     "reader": [[0x437D5A, 0x54], [0x437D63, "call", 0x4454CD], [0x437D6B, 0x58], [0x437D74, "call", 0x4454CD],
                [0x437D7E, 0x48], [0x437D89, "call", 0x4454CD]],
     "restore": "0x4454cd(number): the first of the 560 records whose word +0 equals it, else 0 and a DEBUG.TXT line"},
    {"block": 10, "record": "unit", "field": "0x44 Destination", "saved_as": "the raw memory address (not converted)",
     "writer": [], "reader": [[0x437D9A, 0x44]], "restore": "none: the reader sets it to 0 (M6)"},
    {"block": 10, "record": "unit", "field": "0x36 Task force", "saved_as": "as it is",
     "writer": [], "reader": [[0x437D9D, 0x36]], "restore": "none: the reader sets it to 0"},
    {"block": 11, "record": "territory", "field": "0x76 Defenders, 0x7A Invaders", "saved_as": "the first unit's number (word +0), 0 for none",
     "writer": [[0x437DF4, 0x76], [0x437DFD, 0], [0x437E03, 0x7A], [0x437E0C, 0]],
     "reader": [[0x437EEE, 0x76], [0x437EF7, "call", 0x4454CD], [0x437EFF, 0x7A], [0x437F08, "call", 0x4454CD]],
     "restore": "0x4454cd"},
    {"block": 11, "record": "territory", "field": "0x80 + 4i cells (i < cell count +0x7E)", "saved_as": "x | y << 16 from the cell's bytes +0 and +1",
     "writer": [[0x437E16, 0x80], [0x437E1D, 0], [0x437E23, 1], [0x437E37, 0x7E]],
     "reader": [[0x437F14, 0x80], [0x437F1C, 0x80], [0x437F49, 0x7E]],
     "restore": "0x4ee59e + 0x190 x y + 10 x x (0x437f14-0x437f41)"},
    {"block": 11, "record": "square", "field": "0x14 Building of each of the 36 squares (territory +0x154 + 32i)", "saved_as": "the building's number (word +0), 0 for none",
     "writer": [[0x437E4E, 0x14], [0x437E57, 0]],
     "reader": [[0x437F60, 0x14], [0x437F69, "call", 0x445487]],
     "restore": "0x445487"},
    {"block": 12, "record": "task force", "field": "0x10 Destination", "saved_as": "the territory index (pointer - 0x4f241e) / 0x6ce",
     "writer": [[0x43810A, "call", 0x437FFE], [0x438168, "call", 0x43806E]],
     "reader": [[0x43832E, "call", 0x43806E]],
     "restore": "0x43806e: 0x4f241e + 0x6ce x index; the writer turns them back after writing; an index of 0 stays 0 (territory 0 is never a destination)"},
    {"block": 12, "record": "task force", "field": "0x1C Value of kind 13 (OwnSeas)",
     "saved_as": "the raw memory address of the Sea Transport escorted last time (not converted), 0 for none",
     "writer": [], "reader": [],
     "restore": "none: the old address stays and can name another unit's record or an empty one, because the unit reader packs the "
                "records into slots 0 to count - 1 (0x437d05; F33.15); for the other kinds the field is a number"},
    {"block": 12, "record": "task force", "field": "0x44 + 4i member pointers", "saved_as": "the raw memory addresses",
     "writer": [[0x4380F9, "call", 0x41C0B8]],
     "reader": [[0x4382D7, "call", 0x4454CD], [0x438311, 0]],
     "restore": "from the member word +0x24 + 2i: above 0 -> 0x4454cd(word), else 0 (0x43829d-0x438311)"},
]

# What the load routine calls after the last block, in order (UI .192186): call -> (target, what).
AFTER_LOAD = [
    (0x4386F1, 0x46590B, "CloseHandle"),
    (0x4386F6, 0x448525, "deal log 0x574c5c cleared (0x578 bytes, entries 0xffff): not saved (Formulas 14)"),
    (0x4386FD, 0x42B445, "black market schedule reset (argument 1): the next-visit turn 0x478eb4 is not saved"),
    (0x438702, 0x438340, "building lists 0x428a36 and unit free list 0x422191 rebuilt (G12, F12.3)"),
    (0x438712, MEMCMP, "world settings 0x47fb60 (block 3) compared with the copy taken before the load"),
    (0x438720, 0x440FAC, "settings differ: the old game is closed (argument 0)"),
    (0x438725, 0x43BE88, "settings differ: start-up graphics again"),
    (0x438742, None, "settings differ: progress box 9850 (CreateDialogParamA, proc 0x457b5c)"),
    (0x438759, 0x4636CC, "settings differ: srand(world seed 2 0x47fb64)"),
    (0x43875F, 0x43F115, "settings differ: the world picture made again"),
    (0x43876A, None, "settings differ: the box destroyed (DestroyWindow)"),
    (0x438778, 0x43965C, "settings differ, not quitting: Terrain Color palette loaded"),
    (0x43877D, 0x44279A, "settings differ, not quitting: the view centred"),
    (0x43878D, MEMSET, "settings differ, quitting: the copy 0x47fb60 cleared"),
    (0x4387A1, 0x4120A4, "not quitting: every slot 0-6 set up again by its personality (F33)"),
    (0x4387AE, 0x441FD2, "not quitting: territory refresh with 1 (F23.4)"),
    (0x4387E0, 0x4360F7, "Auto End on: the turn timer restarted with 0x47fb7c (T2)"),
    (0x4387E5, 0x4361EB, "the Last Player countdown checked"),
]
AFTER_LOAD_STORES = {
    0x4387B8: ("a370e85700", "City Centers to win 0x57e870 = 0x47fb4c (F25.4)"),
    0x4387BD: ("c70518a7470001000000", "0x47a718 = 1"),
    0x4387C7: ("c705a0fa470001000000", "game-running flag 0x47faa0 = 1"),
}
# What a saved game does not hold (spec .958866): (memory, size, name, after a load during play, after a load from the
# start menu, at the start of a new game, instructions that set or clear it there). "kept" = the value of the game played
# before in the same run of the program (0 when the program has just started, unless the name says otherwise).
KEPT = "kept"
NOT_SAVED = [
    (0x5749A0, 0x578, "running random events, 50 records of 28 bytes (from record 25 on the same bytes as the deal log)", KEPT, KEPT, KEPT, []),
    (0x4B8F78, 0x29C0, "continent records, 32 of 0x14e bytes: + 0x2 land, + 0x4 terrain kinds, + 0x8 continents next to it, + 0xc two steps away "
     "(all written only by 0x41fbd8), + 0x6 territory count (from 0x4b8f7e; 0x41f462); the other fields are counted anew in every computer turn (0x41fe57)",
     KEPT, KEPT, "worked out for the new world", [0x43C28F, 0x45CB49]),
    (0x4B5368, 0x54, "power-share counters, 6 x i16 for each of the 7 players", KEPT, KEPT, KEPT, []),
    (0x4B58C8, 0x1C, "short-of-food marks, 7 x u32", KEPT, KEPT, KEPT, []),
    (0x4B5718, 0x3C, "Defense building counts by family, 15 x u32, one set for all colonies", KEPT, KEPT, KEPT, []),
    (0x4B6804, 0x1C, "War's building site, 7 territory pointers", KEPT, KEPT, KEPT, []),
    (0x4B6820, 0xC8, "route list, room for 50 territory pointers, one for all colonies (0x422c72 tests no limit, .323376); the warhead launch site can read old entries past a route of one entry (.341202)", KEPT, KEPT, KEPT, []),
    (0x4B53C0, 7, "patrol flags, 7 x u8 (cleared by the colony's next orders)", KEPT, KEPT, KEPT, [0x413EE2]),
    (0x4B53C8, 0x1C, "message reaction flags, 7 x u32", KEPT, "0", "0", [0x4432F0]),
    (0x4BF91C, 0x498, "computer players' message ring, 42 entries of 28 bytes; read and write positions 0x478ea8 and 0x478eac", KEPT, "emptied", "emptied", [0x44316A]),
    (0x4A7590, 0x1C, "territory count of each colony, 7 x u32", KEPT, "counted", "counted", [0x443120]),
    (0x57E854, 0x1C, "City Center count of each colony, 7 x u32", KEPT, "counted", "counted", [0x443120]),
    (0x57E874, 0xE, "reached the target last turn, 7 x u16 (in the header at + 0x5c, not read back)", KEPT, "0", "0", [0x443108]),
    (0x57E882, 0xE, "has won, 7 x u16", KEPT, "0", "0", [0x443108]),
    (0x57E850, 4, "game won", KEPT, "0", "0", [0x443108]),
    (0x47A748, 4, "turn countdown running; start time 0x4d1e88", "started again when Auto End is on, else kept", "0, then as a new turn", "0, then as a new turn", [0x4387E0, 0x43640F]),
    (0x47823C, 4, "turn of the last Skirineen technology list; the list 0x4bf7dc and its count 0x4bf85c", KEPT, KEPT, KEPT, []),
    (0x5720EC, 0x7D0, "shipment log, 100 entries of 20 bytes; its count 0x47ff74", "kept, cleared by the next L-1, never reported", "kept and reported (message 48)",
     "kept and reported (message 48)", [0x443207]),
    (0x4A7724, 0x2DC0, "play counts of the diplomacy clips: the first 16-bit value of each 8-byte clip entry", KEPT, KEPT, KEPT, []),
    (0x478EA4, 4, "player named by the last diplomatic notice of its kind (-1 when the program starts)", KEPT, KEPT, KEPT, []),
    (0x4D1E70, 4, "selected unit, a record pointer", KEPT, KEPT, KEPT, []),
    (0x4DD924, 4, "first random-number generator (seeded when the program starts)", KEPT, KEPT, KEPT, []),
    (0x4B3E44, 8, "second random-number generator", "one draw, then seeded with world seed 2 when the world settings differ, else goes on",
     "one draw, then seeded with world seed 2 when the world settings differ, else goes on", "seeded with the game seed", [0x44196A, 0x438759]),
    (0x478EB4, 4, "next visit of the black market", "scheduled anew", "scheduled anew", "scheduled anew", [0x4386FD, 0x441A76]),
    (0x574C5C, 0x578, "Skirineen deal log", "emptied", "emptied", "emptied", [0x4386F6, 0x441A40]),
    (0x4B56FC, 0x1C, "opening scripts running; script numbers 0x4b56e0, positions 0x4b56c4", "chosen anew", "chosen anew", "chosen anew", [0x4387A1]),
    (0x4B58F0, 0xA8, "research wishes, 7 x 6 x u32 (starting values set by 0x419a81)", "starting values", "starting values", "starting values", [0x441A45]),
    (0x4B5998, 0x54, "research counters, 7 x 6 x i16", "0", "0", "0", [0x441A45]),
    (0x4B5218, 0x1C, "research lists, 7 pointers", "set by the personality", "set by the personality", "set by the personality", [0x4387A1]),
    (0x470C30, 0x1C, "research-building caps, 7 x u32", "set by the personality", "set by the personality", "set by the personality", [0x4387A1]),
    (0x4B5234, 0x1C, "defense levels, 7 x i32", "set by the personality", "set by the personality", "set by the personality", [0x441A45, 0x4387A1]),
    (0x4B534C, 0x1C, "extra worker masks, 7 x u32", "0, or set by the personality", "0, or set by the personality", "0, or set by the personality", [0x441A45, 0x4387A1]),
    (0x4B85E4, 0x1C, "Ghosts flags of the enemy choice, 7 x u32 (written by 0x4140a9 and 0x411ab0)", "0", "0", "0", [0x441A45]),
    (0x4BFDB8, 4, "number of battle records of the last worked-out turn (records from 0x4d03c4; cleared by 0x42fb6c)", "0", "0", "0", [0x441A4A]),
    (0x57E870, 4, "City Center target", "the City Centers setting", "the City Centers setting", "the City Centers setting", [0x4387B8, 0x443108]),
    (0x499C20, 4, "tutorial runs (the menus it grayed are enabled only by its end 0x44d0f5 and by the end of a Combat Report 0x4357a8)", "0", "0", "1 for the tutorial, else 0", [0x4419C0]),
    (0x4AF288, 4, "Show All of the Select Building dialog", KEPT, KEPT, KEPT, []),
    (0x480890, 4, "Show All of the Build Unit dialog", KEPT, KEPT, KEPT, []),
    (0x478020, 4, "zoom step (starts at 4)", KEPT, KEPT, KEPT, []),
    (0x47FA98, 4, "map shows stockpiles (cleared at the start of every orders step by 0x44c899)", "0", "0", "0", [0x4362E3]),
    (0x4AF04C, 4, "Statistics race filter", KEPT, KEPT, KEPT, []),
    (0x4AF050, 4, "Statistics view options", KEPT, KEPT, KEPT, []),
]


def not_saved(code):
    """The table above, each memory range checked against the saved ranges and each site against the code."""
    saved = [(BLDGS, N_BLDG * BLDG_SIZE), (UNITS, N_UNIT * UNIT_SIZE), (TERRS, N_TERR * TERR_SIZE), (TFS, 0x1CE0),
             (ENEMY, 0x1C), (ODDS, 0xC4), (WORLD_SEEDS, 0x14), (0x4ED50C, 7 * 0x25E), (0x4EE59E, 1600 * 10), (0x4B8600, 0x2F4)]
    rows = []
    for m, size, name, play, menu, new, sites in NOT_SAVED:
        if any(m < a + n and a < m + size for a, n in saved):
            raise SystemExit("not saved %s: inside a saved range" % h(m))
        for s in sites:
            if s not in code.routine(s).starts:
                raise SystemExit("not saved %s: %s is not an instruction" % (h(m), h(s)))
        rows.append({"memory": h(m), "size": hx(size), "name": name, "load_during_play": play, "load_from_start_menu": menu,
                     "new_game": new, "sites": [h(s) for s in sites]})
    return rows


# Routines of step 3, kept by a hash (--hashes prints them).
STEP3_ROUTINES = {
    0x437A58: "block 9 writer", 0x437B3C: "block 9 reader", 0x437BE7: "block 10 writer", 0x437D05: "block 10 reader",
    0x437DBE: "block 11 writer", 0x437EA3: "block 11 reader (with the unit territory fix-up 0x437f98)",
    0x4380D8: "block 12 writer", 0x43817A: "block 12 reader (flag: 1 Load Game)",
    0x437FFE: "task-force destinations to indexes", 0x43806E: "task-force destinations to pointers",
    0x445487: "FindBuildingByGlobalID", 0x4454CD: "FindArmyByGlobalID", 0x41C0B8: "task-force member check",
    0x438340: "after-load list rebuild", 0x428A36: "building lists rebuilt", 0x422191: "unit free list rebuilt",
    0x448525: "deal log cleared",
}
STEP3_HASHES = {
    0x437A58: "5f4d04fc911463ba", 0x437B3C: "3b682fa11d7b2c92", 0x437BE7: "c8632564facc87a2", 0x437D05: "d90bf9dd1e5e4bea",
    0x437DBE: "c493a95d694a20e5", 0x437EA3: "69aea4f4b887d3be", 0x4380D8: "b9346da412d7d354", 0x43817A: "79d373f288e683be",
    0x437FFE: "5d73f2f2187f2542", 0x43806E: "29b0cd4fb66ca1e1", 0x445487: "5a5c12a65b91ac4e", 0x4454CD: "358e0ca7798a0984",
    0x41C0B8: "d64e68213bd1d8cf", 0x438340: "a337626abbecd990", 0x428A36: "2c1c71411d0107a6", 0x422191: "894c5a99bfc6c1e8",
    0x448525: "0dd003c9d34b1a3c",
}
for _a, _w in STEP3_ROUTINES.items():
    ROUTINES.setdefault(_a, (STEP3_HASHES[_a], _w))


def check_bytes(exe, table, what):
    for a, (x, why) in table.items():
        got = exe.read(a, len(x) // 2).hex()
        if got != x:
            raise SystemExit("%s %s (%s): bytes %s, expected %s" % (what, h(a), why, got, x))
    return [[h(a), x, why] for a, (x, why) in sorted(table.items())]


def ptr_walk(code, at):
    """The register the instruction at 'at' writes, and its [reg+d] uses after it."""
    R = code.routine(at)
    i = R.at[at]
    b = R.ins[i][1]
    op, op2, mo = _op(b)
    if op in (0x8B, 0x8D):
        r = modrm(b, mo)["reg"]
    elif op == 0x81 and b[1] >> 6 == 3 and (b[1] >> 3) & 7 == 0:
        r = b[1] & 7
    elif op == 0x05:
        r = 0
    else:
        raise SystemExit("pointer walk %s: instruction %s writes no register this script knows" % (h(at), b.hex()))
    uses, why = walk(R, i, r, 0)
    return {"at": h(at), "register": REG32[r], "uses": uses, "until": why or "routine end"}


def site(code, at, disp=None, target=None):
    R = code.routine(at)
    if at not in R.at:
        raise SystemExit("site %s is not an instruction start" % h(at))
    b = R.ins[R.at[at]][1]
    if target is not None:
        if e8_target(at, b) != target:
            raise SystemExit("site %s: not a call of %s (%s)" % (h(at), h(target), b.hex()))
        return [h(at), "call " + h(target)]
    op, op2, mo = _op(b)
    m = modrm(b, mo) if mo is not None else None
    if m is None or m["mod"] == 3 or m["disp"] != disp:
        raise SystemExit("site %s: %s has no memory operand with displacement %s" % (h(at), b.hex(), h(disp)))
    return [h(at), mem_text(m)]


def conversions(code):
    out = []
    for c in CONVERSIONS:
        row = dict(c)
        for k in ("writer", "reader"):
            row[k] = [site(code, s[0], target=s[2]) if len(s) == 3 else site(code, s[0], s[1]) for s in c[k]]
        out.append(row)
    return out


def walk_hits(code, record):
    held, hits = [], []
    for at, (rec, why) in sorted(POINTER_WALKS.items()):
        if rec != record:
            continue
        x = ptr_walk(code, at)
        x["what"] = why
        held.append(x)
        hits += [(int(u[1], 16), u[2], u[0], x["at"]) for u in x["uses"]]
    return hits, held


def record_block(exe, code, record, lo, size, count, fields, checks, cleared=None):
    hits, held = record_hits(exe, code, lo, size, count)
    wh, wheld = walk_hits(code, record)
    bad = [x for x in wh if not 0 <= x[0] < size]
    if bad:
        raise SystemExit("%s walk use outside the record: %s" % (record, bad[:3]))
    fmap, end = map_fields(fields, hits + wh, checks, code, record + " record", cleared)
    if end != size:
        raise SystemExit("%s fields end at %s, record is %s" % (record, h(end), h(size)))
    return fmap, held, wheld, hits + wh


def after_load(exe, code, stubs):
    ins = decode(exe, LOAD)
    at = {a: b for a, b in ins}
    rows = []
    for a, t, what in AFTER_LOAD:
        b = at.get(a)
        if b is None or b[0] != 0xE8 or (t is not None and e8_target(a, b) != t):
            raise SystemExit("after load %s: not a call of %s" % (h(a), h(t) if t else "?"))
        tt = e8_target(a, b)
        rows.append({"call": h(a), "target": h(tt), "api": stubs.get(tt), "what": what})
    listed = {a for a, _, _ in AFTER_LOAD}
    for a, b in ins:
        if a > 0x4386F0 and b[0] == 0xE8 and a not in listed:
            raise SystemExit("after load: call %s to %s not listed" % (h(a), h(e8_target(a, b))))
    return {"calls": rows, "stores": check_bytes(exe, AFTER_LOAD_STORES, "after load")}


def step3(exe, code, stubs):
    out = {"block_bytes": check_bytes(exe, BLOCK_BYTES, "block")}
    if struct.unpack("<I", exe.read(TERR_UNSAVED_CELL, 4))[0] != 0xF6 or holders(exe, TERR_UNSAVED_CELL, TERR_UNSAVED_CELL + 4) != [0x437E70, 0x437ED5]:
        raise SystemExit("0x47d44c: not 0xf6 held only by the two sub instructions")
    if N_TERR * TERR_SIZE != 0x2FA20 or N_BLDG * BLDG_SIZE != 0x43620 or N_UNIT * UNIT_SIZE != 0xC940 or N_TF * TF_SIZE != 0x1CE0:
        raise SystemExit("record array sizes")
    bf, bh, bw, _ = record_block(exe, code, "building", BLDGS, BLDG_SIZE, N_BLDG, BLDG_FIELDS, BLDG_CHECKS, BLDG_CLEARED)
    uf, uh, uw, _ = record_block(exe, code, "unit", UNITS, UNIT_SIZE, N_UNIT, UNIT_FIELDS, UNIT_CHECKS, UNIT_CLEARED)
    tf_, th, tw, thits = record_block(exe, code, "territory", TERRS, TERR_SIZE, N_TERR, TERR_FIELDS, TERR_CHECKS)
    unsaved = struct.unpack("<I", exe.read(TERR_UNSAVED_CELL, 4))[0]   # 0x47d44c: the bytes the territory writer leaves off
    for f in tf_:
        if int(f["offset"], 16) >= TERR_SIZE - unsaved:
            f["saved"] = False
    if sum(f["size"] for f in tf_ if f.get("saved") is False) != unsaved:
        raise SystemExit("territory: the fields from %s do not end the record" % h(TERR_SIZE - unsaved))
    sq_hits = [((off - SQ_BASE) % SQ_SIZE, k, at, via) for off, k, at, via in thits if SQ_BASE <= off < SQ_BASE + N_SQ * SQ_SIZE]
    swh, swheld = walk_hits(code, "square")
    other = [[at, hx(o)] for o, k, at, via in swh if not 0 <= o < SQ_SIZE]
    if any(int(o, 16) % SQ_SIZE != 0x14 for at, o in other):
        raise SystemExit("square walks: a use of another square that is not its building pointer: %s" % other)
    swh = [(o % SQ_SIZE, k, at, via) for o, k, at, via in swh]
    sq, send = map_fields(SQ_FIELDS, sq_hits + swh, SQ_CHECKS, code, "square")
    if send != SQ_SIZE:
        raise SystemExit("square fields end at %s" % h(send))
    for f in tf_:
        if f["name"] == "Squares":
            f["square_size"], f["squares"], f["square_fields"], f["square_walks"] = SQ_SIZE, N_SQ, sq, swheld
            f["other_square_uses"] = {"uses": other, "why": "square + 0xb4 = the building pointer (+0x14) of square i + 5, "
                                      "for a square of a 2 x 2 building that is not its anchor (kind bit 0x8000)"}
            f.pop("uses", None)
    kf, kh, kw, _ = record_block(exe, code, "task force", TFS, TF_SIZE, N_TF, TF_FIELDS, TF_CHECKS)
    eh, eb = record_hits(exe, code, ENEMY, 4, 7)
    oh, ob = record_hits(exe, code, ODDS, 4, 49)
    out["buildings"] = {"block": 9, "memory": h(BLDGS), "record_size": BLDG_SIZE, "records": N_BLDG,
                        "file": "dword count of records in use (type +4 not 0), then those records in array order, 0x114 bytes each",
                        "reader": "clears all 1,000, reads the count and count x 0x114 bytes into slots 0 to count - 1 (count not checked)",
                        "fields": bf, "holders": bh, "pointer_walks": bw}
    out["units"] = {"block": 10, "memory": h(UNITS), "record_size": UNIT_SIZE, "records": N_UNIT,
                    "file": "dword count of records in use (type +6 not 0), then those records in array order, 0x5c bytes each",
                    "reader": "clears all 560, reads the count and count x 0x5c bytes into slots 0 to count - 1 (count not checked)",
                    "fields": uf, "holders": uh, "pointer_walks": uw}
    out["territories"] = {"block": 11, "memory": h(TERRS), "record_size": TERR_SIZE, "records": N_TERR,
                          "file": "territories 1 to the count 0x47fb68, 0x6ce - d[0x47d44c] = 0x5d8 bytes each (the last 0xf6 not saved)",
                          "reader": "clears the whole array (0x2fa20 bytes), then reads territories 1 to the count",
                          "fields": tf_, "holders": th, "pointer_walks": tw}
    out["computer_players"] = {"block": 12, "pieces": [
        {"memory": h(TFS), "size": 0x1CE0, "what": "task forces, 7 players x 8 records of 0x84 (0x420 a player)", "record_fields": kf,
         "holders": kh, "pointer_walks": kw},
        {"memory": h(ENEMY), "size": 0x1C, "what": "enemy masks, one dword per player, bit q = at war with q",
         "uses": len(eh), "holders": eb},
        {"memory": h(ODDS), "size": 0xC4, "what": "attack odds, 7 x 7 dwords, player p, enemy q at 28p + 4q",
         "uses": len(oh), "holders": ob}],
        "writer": "0x41c0b8 on each of the 56 task forces, destinations to indexes (0x437ffe), the three pieces, destinations back (0x43806e)",
        "reader": ("the three pieces; the opening-script flags 0x4b56fc cleared (7 dwords); with flag 1 (Load Game): the local slot "
                   "0x4dd920 gets type 1 and becomes the host (0x47fab8) and 0x47fa78 its record; every other slot of type 1 or 2 "
                   "gets type 3 + random % 5 (0x440696) and its personality (0x4120a4), its script flag 0; the network test at "
                   "0x43825a always passes; then the member pointers from the words and the destinations (0x43806e)")}
    out["conversions"] = conversions(code)
    out["after_load"] = after_load(exe, code, stubs)
    return out



# ---- DEADLOCK.PRF (step 4, Q1) ---------------------------------------------------------------------------
PRF_READ, PRF_WRITE, PRF_FILL, PRF_APPLY, PRF_BUF, PRF_NAME_TEXT = 0x43CFC9, 0x43D049, 0x43CCF8, 0x43CE4F, 0x4DD7F4, 0x47F3CC
PRF_ROUTINES = {PRF_READ: ("1b3081fd89f09609", "read DEADLOCK.PRF into 0x4dd7f4 and apply it"), PRF_WRITE: ("d1a05d356def3519", "fill 0x4dd7f4 and write DEADLOCK.PRF"),
                PRF_FILL: ("a1f28ccdff484533", "fill the record from the settings"), PRF_APPLY: ("c4ff0120a54aa1b1", "check DEAD and the version, then set the settings")}
# (offset, size, name, memory, how: 'both' written and read back, 'write' written only, 'none' never touched)
PRF_FIELDS = [
    (0x00, 4, "Magic 'DEAD'", None, "both"), (0x04, 2, "Version", 0x47FB44, "both"),
    (0x06, 1, "Use Large Cinematics", 0x47FAE0, "both"), (0x07, 1, "Use Enlarged Talking Heads", 0x47FADC, "write"),
    (0x08, 1, "Force Small Sprites", 0x47FAC8, "both"), (0x09, 1, "Video Playback On", 0x47FACC, "both"),
    (0x0A, 1, "Background Music On", 0x47FAD0, "both"), (0x0B, 1, "Sound Effects On", 0x47FAD4, "both"),
    (0x0C, 1, "Settlement Detail", 0x47FAD8, "both"), (0x0D, 1, "Setting 0x47fae4 (control 0x12)", 0x47FAE4, "both"),
    (0x0E, 1, "Video Subtitles On", 0x47FAE8, "both"), (0x0F, 1, "Balloon Help Enabled", 0x47FAEC, "both"),
    (0x10, 1, "View Stats Bar (bit 0)", 0x47FAF0, "both"), (0x11, 1, "World view (1 isometric, 0 top-down)", 0x47FAF4, "both"),
    (0x12, 16, "Message switches (low byte of each dword)", 0x47FAFC, "both"), (0x22, 2, "Music volume", 0x47FB3C, "both"),
    (0x24, 2, "Sound volume", 0x47FB40, "both"), (0x26, 0x38, "Player name", 0x4A1660, "both"),
    (0x5E, 1, "Tutorial done", 0x47FAC4, "both"), (0x5F, 1, "Map width", 0x47FB6A, "both"), (0x60, 1, "Map height", 0x47FB6B, "both"),
    (0x61, 5, "Terrain percentages", 0x47FB6D, "both"), (0x66, 1, "Player count", 0x47FB48, "both"),
    (0x67, 1, "City Centers to win", 0x47FB4C, "both"), (0x68, 1, "Random Events", 0x47FB50, "both"),
    (0x69, 1, "Fast Production", 0x47FB54, "both"), (0x6A, 1, "Computer skill", 0x47FB58, "both"),
    (0x6B, 1, "Auto End on", 0x47FB78, "both"), (0x6C, 2, "Auto End seconds", 0x47FB7C, "both"), (0x6E, 1, "Last Player on", 0x47FB80, "both"),
    (0x6F, 1, "Unused", None, "none"), (0x70, 2, "Last Player seconds", 0x47FB84, "both"), (0x72, 1, "Racial abilities", 0x47FB88, "both"),
    (0x73, 1, "Unused", None, "none"), (0x74, 2, "Territory size (word written, low byte read)", 0x47FB72, "both"),
    (0x76, 16, "Unused", None, "none"),
]
PRF_SIZE = 0x86
PRF_BYTES = {
    0x43CFD8: ("6a03", "read: OPEN_EXISTING"), 0x43CFFA: ("6886000000", "read: 0x86 bytes"),
    0x43D00A: ("817dfc86000000", "read: the count must be 0x86 (a longer file is read only to 0x86)"),
    0x43D013: ("813df4d74d0044454144", "read: 'DEAD' tested before the apply"),
    0x43D029: ("be01000000", "read: returns 1 even when the apply refuses the version"),
    0x43CE58: ("813b44454144", "apply: 'DEAD'"), 0x43CE64: ("0fbf4304", "apply: version word"), 0x43CE68: ("3b0544fb4700", "== 0x47fb44"),
    0x43CFBB: ("e838fdffff", "apply refused: the record is refilled from the settings (0x43ccf8)"),
    0x43D05F: ("6a02", "write: CREATE_ALWAYS"), 0x43D081: ("6886000000", "write: 0x86 bytes"),
}


def prf_sites(code, start, write):
    """[(offset, instruction, size)] of the accesses [ebx+d] (write or read) in a PRF routine."""
    R = code.routine(start)
    out = []
    for a, b in R.ins:
        op, op2, mo = _op(b)
        if mo is None:
            continue
        m = modrm(b, mo)
        if m["mod"] == 3 or m["base"] != 3:
            continue
        k = access(op, op2, m)
        if (k == "write") == write and k != "address":
            out.append((m["disp"], a))
    return out


def prf(exe, code):
    for a, (want, what) in PRF_ROUTINES.items():
        got, end = routine_hash(exe, a)
        if want and got != want:
            raise SystemExit("PRF routine %s: hash %s" % (h(a), got))
    consts = check_bytes(exe, PRF_BYTES, "PRF")
    fills, applies = prf_sites(code, PRF_FILL, True), prf_sites(code, PRF_APPLY, False)
    pos, rows = 0, []
    for o, z, name, mem, how in PRF_FIELDS:
        if o != pos:
            raise SystemExit("PRF field %s at %s, expected %s" % (name, h(o), h(pos)))
        pos += z
        w = [h(a) for d, a in fills if o <= d < o + z]
        r = [h(a) for d, a in applies if o <= d < o + z]
        if o == 0x26:                                       # the name: rep movs through esi / edi
            w, r = ["0x43cd16 lea eax,[ebx+0x26] (strcpy)"], ["0x43ce74 lea eax,[ebx+0x26] (strcpy, no length limit)"]
        want_w, want_r = how != "none", how == "both"
        if bool(w) != want_w or bool(r) != want_r:
            raise SystemExit("PRF field %s %s: fill %s, apply %s, expected %s" % (h(o), name, w, r, how))
        row = {"offset": hx(o), "size": z, "name": name, "fill": w, "apply": r}
        if mem:
            row["memory"] = h(mem)
            held = mem if not 0x47FB60 <= mem < 0x47FB74 else 0x47FB60      # world settings through esi = 0x47fb60
            if mem != 0x4A1660 and not any(struct.pack("<I", held) in b for a, b in code.routine(PRF_FILL).ins):
                raise SystemExit("PRF field %s: fill holds no %s" % (h(o), h(mem)))
        rows.append(row)
    if pos != PRF_SIZE:
        raise SystemExit("PRF fields end at %s" % h(pos))
    if exe.read(PRF_NAME_TEXT, 13) != b"DEADLOCK.PRF\x00":
        raise SystemExit("PRF name text")
    callers = {h(c): h(routine_of_call(code, c)) for t in (PRF_READ, PRF_WRITE) for c in calls_of(exe, t)}
    return {"file": "DEADLOCK.PRF in the current folder (0x47f3cc)", "size": PRF_SIZE, "buffer": h(PRF_BUF),
            "read": h(PRF_READ), "write": h(PRF_WRITE), "fill": h(PRF_FILL), "apply": h(PRF_APPLY), "callers": callers,
            "constants": consts, "fields": rows,
            "unused_bytes": "the static buffer 0x4dd7f4 is not cleared: unused bytes and the bytes after the name's 0 hold what the last read file had there, else 0",
            "routines": [{"start": h(a), "sha256_16": routine_hash(exe, a)[0], "what": w} for a, (_, w) in PRF_ROUTINES.items()]}


def routine_of_call(code, c):
    return code.routine(c).ins[0][0]


# ---- build -----------------------------------------------------------------------------------------------
def build(exe, code):
    stubs = stubs_of(exe)
    routines = check_routines(exe)
    fl = file_level(exe, code, stubs)
    header, hsize = header_copies(exe)
    header_uses(exe, code, header)
    seeds, seed_bases = world_seeds(exe, code)
    blocks = []
    for n, name, w, r in BLOCKS[:3]:
        blocks.append({"block": n, "name": name, "writer": h(w), "reader": h(r),
                       "writer_calls": io_calls(exe, w, stubs), "reader_calls": io_calls(exe, r, stubs)})
    for n, name, w, r in BLOCKS[3:8]:
        blocks.append({"block": n, "name": name, "writer": h(w), "reader": h(r),
                       "writer_calls": io_calls(exe, w, stubs), "reader_calls": io_calls(exe, r, stubs)})
    for n, name, w, r in BLOCKS[8:]:
        blocks.append({"block": n, "name": name, "writer": h(w), "reader": h(r),
                       "writer_calls": io_calls(exe, w, stubs), "reader_calls": io_calls(exe, r, stubs)})
    small = small_blocks(exe, code, stubs)
    big = step3(exe, code, stubs)
    data = {
        "about": {"file": "save_layout.json", "plan": "rewrite data file 15", "source": "DEADLOCK.exe v1.31 (GOG), SHA-256 c60867df...",
                  "made_by": "rewrite/tools/save_layout.py", "master": "spec Appendix 'Save file layout' (.498015)",
                  "byte_order": "little-endian", "text": "Windows-1252"},
        "file": fl,
        "blocks": blocks,
        "records": {
            "id_block": {"block": 1, "size": 0x7A, "fields": id_uses(exe, code, id_block(exe))},
            "game_header": {"block": 2, "size": hsize, "fields": header},
            "world_seeds": {"block": 3, "memory": h(WORLD_SEEDS), "size": 0x14, "fields": seeds, "block_holders": seed_bases},
            "player": dict(block=4, **player_records(exe, code)),
            **small,
            "buildings": big["buildings"], "units": big["units"], "territories": big["territories"],
            "computer_players": big["computer_players"],
        },
        "settings_file": prf(exe, code),
        "pointer_conversions": big["conversions"],
        "after_load": big["after_load"],
        "not_saved": not_saved(code),
        "block_constants": big["block_bytes"],
        "routines": list(routines.values()),
    }
    doc_sites(code, data)
    return data


# ---- sites the Appendix rows cite that the field walks do not reach (a pointer passed in, an indexed form) --
# (record, field offset) -> [(site, what)]. A site that is a routine start must hold a memory operand whose
# displacement lies in the field (in a square: territory +0x140 + 32i + the square offset); any other site must be
# such an instruction. Each is written into the field as doc_sites: [site, instruction found, its operand].
DOC_SITES = {
    ("buildings", 0x07): [(0x42A21D, "set again after an upgrade")],
    ("buildings", 0x0C): [(0x429671, "read by the City Center price (Formulas 17)")],
    ("buildings", 0x19): [(0x4284EB, "command 25 sets the shares")],
    ("buildings", 0x1E): [(0x412E57, "bar codes read")],
    ("buildings", 0x5C): [(0x4297CC, "refunded when a unit leaves the queue")],
    ("units", 0x0A): [(0x4229D2, "less the cost of the way from the turn's start")],
    ("units", 0x28): [(0x451086, "Give Experience event")],
    ("units", 0x3C): [(0x422383, "stored by the list move 0x422318")],
    ("territories", 0x00): [(0x44E07E, "territory name text")],
    ("territories", 0x74): [(0x43C02E, "set at world creation")],
    ("square", 0x02): [(0x428C0E, "marks cleared"), (0x429057, "2 x 2 marks set"), (0x43C39E, "kind 0xFFF tested")],
    ("square", 0x10): [(0x448EDC, "road links rebuilt")],
}


def doc_sites(code, data):
    R = data["records"]
    terr = R["territories"]["fields"]
    sq = [f for f in terr if f["offset"] == "0x140"][0]["square_fields"]
    lists = {"buildings": R["buildings"]["fields"], "units": R["units"]["fields"], "territories": terr, "square": sq}
    for (rec, o), sites in DOC_SITES.items():
        f = [x for x in lists[rec] if int(x["offset"], 16) == o][0]
        lo, hi = o, o + f["size"]
        if rec == "square":
            ok = lambda d: d >= 0x140 and lo <= (d - 0x140) % 32 < hi and d < 0x5C0
        else:
            ok = lambda d: lo <= d < hi
        out = []
        for at, what in sites:
            R_ = code.routine(at)
            ins = R_.ins if at == R_.ins[0][0] else [x for x in R_.ins if x[0] == at]
            if not ins:
                raise SystemExit("doc site %s is not an instruction" % h(at))
            found = None
            for a, b in ins:
                op, op2, mo = _op(b)
                m = modrm(b, mo) if mo is not None else None
                if m and m["mod"] != 3 and not m["abs"] and ok(m["disp"]):
                    found = [h(a), mem_text(m)]
                    break
            if not found:
                raise SystemExit("doc site %s (%s %s): no operand in the field" % (h(at), rec, h(o)))
            out.append([h(at), what] + found)
        f["doc_sites"] = out


# ---- reading saved games by the layout (--check --saves FILE...; read only) --------------------------------
def _flds(fields):
    return [(int(f["offset"], 16), f["size"], f["name"], f) for f in fields]


def _unused(fields):
    return [(o, z) for o, z, n, _ in _flds(fields) if n == "Unused"]


def read_save(data, path):
    """Split a .SAV into its blocks by the layout; return (blocks, notes). notes: things that do not fit the layout."""
    b = open(path, "rb").read()
    R, notes, pos, out = data["records"], [], 0, {}
    u8 = lambda o: b[o]
    u16 = lambda o: struct.unpack_from("<H", b, o)[0]
    s16 = lambda o: struct.unpack_from("<h", b, o)[0]
    u32 = lambda o: struct.unpack_from("<I", b, o)[0]
    s32 = lambda o: struct.unpack_from("<i", b, o)[0]

    def take(n, what):
        nonlocal pos
        if pos + n > len(b):
            raise ValueError("%s: block %s needs %d bytes at %d, file is %d" % (path, what, n, pos, len(b)))
        out[what] = (pos, n)
        pos += n
        return pos - n

    def zero(base, spans, what):
        for o, z in spans:
            if any(b[base + o:base + o + z]):
                notes.append("%s +0x%X (%d bytes, Unused) = %s" % (what, o, z, b[base + o:base + o + z].hex()))

    # 1 id block
    o = take(0x7A, "1 id")
    text = R["id_block"]["fields"][0]["value"].encode("cp1252") + b"\0"
    if b[o:o + 0x36] != text[:0x36]:
        notes.append("id text differs")
    if u32(o + 0x36) != 0x131 or u32(o + 0x3A) != 0 or s32(o + 0x42) != -1 or any(b[o + 0x46:o + 0x5A]):
        notes.append("id block: version %x, +0x3A %x, +0x42 %x, +0x46 %s" % (u32(o + 0x36), u32(o + 0x3A), s32(o + 0x42),
                                                                         b[o + 0x46:o + 0x5A].hex()))
    saved_flag = u32(o + 0x3E)
    # 2 header
    hd = take(0x6A, "2 header")
    H = {f["name"]: (s32(hd + int(f["offset"], 16)) if f["size"] == 4 else None) for f in R["game_header"]["fields"]}
    players, logn = H["Player count"], H["Message log count"]
    for name, ok in [("Unused", H["Unused"] == 0), ("Player count", 2 <= players <= 7),
                     ("City Centers to win", H["City Centers to win"] in (2, 3, 5, 7, 10)),
                     ("Fast Production", H["Fast Production"] in (0, 1)), ("Random Events", H["Random Events"] in (0, 1)),
                     ("Computer skill", 0 <= H["Computer skill"] <= 5), ("World flags", H["World flags"] in (0, 1)),
                     ("Local player", 0 <= H["Local player"] < players), ("Message log count", 0 <= logn <= 50),
                     ("Auto End on", H["Auto End on"] in (0, 1)), ("Auto End seconds", 3 <= H["Auto End seconds"] <= 960),
                     ("Last Player on", H["Last Player on"] in (0, 1)),
                     ("Last Player seconds", 3 <= H["Last Player seconds"] <= 960)]:
        if not ok:
            notes.append("header %s = %d" % (name, H[name]))
    serial = struct.unpack_from("<8H", b, hd + 0x20)
    # 3 world seeds
    ws = take(0x14, "3 seeds")
    tcount, width, height = u16(ws + 8), u8(ws + 0xA), u8(ws + 0xB)
    if b[ws + 0x13]:
        notes.append("seeds +0x13 Unused = %d" % b[ws + 0x13])
    if not (u8(ws + 0xC) <= 4 and sum(b[ws + 0xD:ws + 0x12]) == 100 and 1 <= width <= 40 and 1 <= height <= 40
            and 1 <= tcount < 112):
        notes.append("seeds: colour %d, terrain %s (sum %d), map %d x %d, territories %d" % (
            u8(ws + 0xC), list(b[ws + 0xD:ws + 0x12]), sum(b[ws + 0xD:ws + 0x12]), width, height, tcount))
    # 4 players
    pl = take(players * 0x1092, "4 players")
    P = R["player"]
    slots = [f for f in P["fields"] if f["offset"] == "0x5A"][0]["slot_fields"]
    for p in range(7):
        base = pl + 0x25E * p
        typ = u8(base + 1)
        if u8(base) != p and typ:
            notes.append("player %d slot number %d" % (p, u8(base)))
        if typ and (typ > 7 or u8(base + 2) > 6):
            notes.append("player %d type %d race %d" % (p, typ, u8(base + 2)))
        zero(base, _unused(P["fields"]), "player %d" % p)
        for i in range(6):
            zero(base + 0x5A + 0x56 * i, _unused(slots), "player %d slot %d" % (p, i))
    extra = pl + 0x1092              # (count - 1) x 0x1092 bytes of the memory after the records
    # 5 race table, 6 technologies
    take(0x2F4, "5 race table")
    take(36 * 0x12, "6 technologies")
    # 7 message log
    lg0 = pos
    texts = []
    for i in range(logn):
        h0 = take(0xC, "7 log head %d" % i)
        L = u16(h0 + 2)
        if L > 0x3FF:
            notes.append("log entry %d length %d" % (i, L))
        t = take(L, "7 log text %d" % i)
        texts.append((u16(h0), b[t:t + L].decode("cp1252")))
    out["7 log"] = (lg0, pos - lg0)
    # 8 world cells
    cl = take(width * height * 10, "8 cells")
    cellmap = {}
    for y in range(height):
        for x in range(width):
            c = cl + 10 * (width * y + x)
            if (u8(c), u8(c + 1)) != (x, y):
                notes.append("cell %d,%d holds x,y %d,%d" % (x, y, u8(c), u8(c + 1)))
            if u8(c + 7):
                notes.append("cell %d,%d +7 Unused = %d" % (x, y, u8(c + 7)))
            cellmap[(x, y)] = b[c:c + 10]
            # the same cell in block 4's extra bytes (memory after the player records)
            m = 0x190 * y + 10 * x
            if m + 10 <= (players - 1) * 0x1092 and b[extra + m:extra + m + 10] != b[c:c + 10]:
                notes.append("cell %d,%d differs from block 4's copy" % (x, y))
    # 9 buildings
    o = take(4, "9 building count")
    nb = u32(o)
    bl = take(nb * 0x114, "9 buildings")
    B = R["buildings"]["fields"]
    bnums = [u16(bl + 0x114 * i) for i in range(nb)]
    for i in range(nb):
        r = bl + 0x114 * i
        if not u8(r + 4) or not bnums[i]:
            notes.append("building %d: type %d number %d" % (i, u8(r + 4), bnums[i]))
        zero(r, _unused(B), "building %d" % i)
        for po in (0x10C, 0x110):
            v = u32(r + po)
            if v and v not in bnums:
                notes.append("building %d +0x%X = %d, no such number" % (i, po, v))
        if not 1 <= u16(r + 8) <= tcount:
            notes.append("building %d territory %d" % (i, u16(r + 8)))
    # 10 units
    o = take(4, "10 unit count")
    nu = u32(o)
    ul = take(nu * 0x5C, "10 units")
    U = R["units"]["fields"]
    unums = [u16(ul + 0x5C * i) for i in range(nu)]
    dest = 0
    for i in range(nu):
        r = ul + 0x5C * i
        if not u8(r + 6) or not unums[i]:
            notes.append("unit %d: type %d number %d" % (i, u8(r + 6), unums[i]))
        zero(r, _unused(U), "unit %d" % i)
        for po in (0x48, 0x4C, 0x50, 0x54, 0x58):
            v = u32(r + po)
            if v and v not in unums:
                notes.append("unit %d +0x%X = %d, no such number" % (i, po, v))
        for po in (0x38, 0x3C, 0x40):
            v = s32(r + po)
            if v and not 0 <= v <= tcount:
                notes.append("unit %d +0x%X territory %d" % (i, po, v))
        if not 1 <= s32(r + 0x3C) <= tcount:
            notes.append("unit %d territory %d" % (i, s32(r + 0x3C)))
        dest += 1 if u32(r + 0x44) else 0
    # 11 territories
    tl = take(tcount * 0x5D8, "11 territories")
    T = R["territories"]["fields"]
    sq = [f for f in T if f["offset"] == "0x140"][0]["square_fields"]
    for t in range(tcount):
        r = tl + 0x5D8 * t
        if s16(r + 0x1A) != t + 1:
            notes.append("territory %d number %d" % (t + 1, s16(r + 0x1A)))
        zero(r, [(o_, z) for o_, z in _unused(T)], "territory %d" % (t + 1))
        for po in (0x76, 0x7A):
            v = u32(r + po)
            if v and v not in unums:
                notes.append("territory %d +0x%X = %d, no such unit" % (t + 1, po, v))
        n = u8(r + 0x7E)
        for i in range(48):
            v = u32(r + 0x80 + 4 * i)
            if i < n and (v & 0xFFFF, v >> 16) not in cellmap:
                notes.append("territory %d cell %d = %#x, not a map cell" % (t + 1, i, v))
            if i >= n and v:
                notes.append("territory %d cell %d past the count = %#x" % (t + 1, i, v))
        for i in range(36):
            s = r + 0x140 + 32 * i
            zero(s, _unused(sq), "territory %d square %d" % (t + 1, i))
            v = u32(s + 0x14)
            if v and v not in bnums:
                notes.append("territory %d square %d building %d, no such number" % (t + 1, i, v))
    # 12 computer players
    cp = take(0x1DC0, "12 computer players")
    TF = R["computer_players"]["pieces"][0]["record_fields"]
    for k in range(56):
        r = cp + 0x84 * k
        zero(r, _unused(TF), "task force %d" % k)
        v = u32(r + 0x10)
        if u32(r) and v != 0xFFFFFFFF and not 0 <= v < 112:
            notes.append("task force %d destination index %d" % (k, v))
    tail = len(b) - pos
    if tail:
        notes.append("%d bytes after block 12 (an older, longer file's end: the save does not shorten the file)" % tail)
    info = {"size": len(b), "end": pos, "saved_flag": saved_flag, "turn": H["Turn number"], "players": players,
            "map": "%d x %d" % (width, height), "territories": tcount, "log": logn, "buildings": nb, "units": nu,
            "units_with_destination": dest, "serial": serial}
    return out, notes, info


def check_saves(data, paths):
    bad = 0
    for p in paths:
        try:
            out, notes, info = read_save(data, p)
        except ValueError as e:
            print("SAVE %s" % e)
            bad += 1
            continue
        print("SAVE %s: %s" % (os.path.basename(p), ", ".join("%s %s" % kv for kv in info.items())))
        for n in notes:
            print("  note: %s" % n)
    return bad


def check_prf(data, path):
    b = open(path, "rb").read()
    sf = data["settings_file"]
    print("PRF %s: %d bytes" % (os.path.basename(path), len(b)))
    notes = []
    if len(b) < sf["size"] or b[:4] != b"DEAD" or struct.unpack_from("<H", b, 4)[0] != 0x131:
        notes.append("not used by the game: size %d, magic %r, version %#x" % (len(b), b[:4], struct.unpack_from("<H", b, 4)[0]))
    for f in sf["fields"]:
        o, z = int(f["offset"], 16), f["size"]
        v = b[o:o + z]
        if f["name"] == "Unused" and any(v):
            notes.append("+%s Unused = %s" % (f["offset"], v.hex()))
        if f["name"] == "Player name":
            name = v.split(b"\0")[0]
            print("  player name %r (%d bytes); after its 0: %s" % (name.decode("cp1252"), len(name), v[len(name):].hex()))
    for n in notes:
        print("  note: %s" % n)
    vals = {f["name"]: int.from_bytes(b[int(f["offset"], 16):int(f["offset"], 16) + f["size"]], "little")
            for f in sf["fields"] if f["name"] not in ("Unused", "Player name", "Message switches (low byte of each dword)",
                                                      "Terrain percentages", "Magic 'DEAD'")}
    print("  " + ", ".join("%s %d" % kv for kv in vals.items()))
    return 1 if notes and "not used" in notes[0] else 0


# --- --dump: print a save file or DEADLOCK.PRF by the layout (session 107) ---
# Arrays inside a field: (record, offset) -> (element size, form). Element sizes from the spec Appendix rows
# (.507689, .508726, .510929, .511556, .511777, .518325-.518944, .522446, .513752-.513868, .514495, .524476, .524564).
# Forms: s signed, u unsigned, x hex, unit / bldg a saved number of another record.
DUMP_ARRAYS = {
    ("game_header", 0x20): (2, "u"), ("game_header", 0x5C): (2, "s"),
    ("world_seeds", 0x0D): (1, "u"),
    ("player", 0x42): (4, "x"),
    ("slot", 0x0E): (2, "s"), ("slot", 0x26): (2, "s"),
    ("technologies", 0x04): (2, "s"),
    ("buildings", 0x19): (1, "u"), ("buildings", 0x1E): (1, "u"), ("buildings", 0x23): (1, "u"),
    ("buildings", 0x28): (2, "s"), ("buildings", 0x30): (4, "s"), ("buildings", 0x5C): (4, "s"),
    ("units", 0x48): (4, "unit"),
    ("territories", 0x3A): (4, "s"), ("territories", 0x66): (1, "u"), ("territories", 0x6D): (1, "u"),
    ("territories", 0x5C0): (2, "x"),
    ("task_force", 0x24): (2, "s"), ("task_force", 0x44): (4, "x"),
    ("settings_file", 0x12): (1, "u"), ("settings_file", 0x61): (1, "u"),
}
# Scalars that are saved numbers of other records (pointer conversions) or raw addresses.
DUMP_LINKS = {
    ("buildings", 0x08): "terr", ("buildings", 0x10C): "bldg", ("buildings", 0x110): "bldg",
    ("units", 0x38): "terr", ("units", 0x3C): "terr", ("units", 0x40): "terr", ("units", 0x44): "raw",
    ("units", 0x54): "unit", ("units", 0x58): "unit",
    ("territories", 0x76): "unit", ("territories", 0x7A): "unit",
    ("square", 0x14): "bldg",
}
DUMP_TEXT = {("id_block", 0x00), ("units", 0x0B), ("territories", 0x00), ("settings_file", 0x26), ("settings_file", 0x00)}
DUMP_SIGNED_BYTES = {("territories", 0x27), ("territories", 0x26), ("units", 0x26)}
DUMP_HEX_WORDS = ("flag", "mask", "bits", "links", "marks", "version", "switch", "kind and marks", "seed")


def _dump_text(v):
    t = v.split(b"\0")[0]
    rest = v[len(t):]
    s = repr(t.decode("cp1252"))
    return s + ("" if not any(rest) else "  (after its 0: %s)" % rest.hex())


class _Dumper:
    def __init__(self, b, out):
        self.b, self.out = b, out
        self.bnum, self.unum, self.tname = {}, {}, {}

    def p(self, s):
        self.out.write(s + "\n")

    def link(self, kind, v):
        if not v:
            return "none"
        if kind == "bldg":
            return "building record %d" % self.bnum[v] if v in self.bnum else "NO SUCH BUILDING NUMBER"
        if kind == "unit":
            return "unit record %d" % self.unum[v] if v in self.unum else "NO SUCH UNIT NUMBER"
        if kind == "terr":
            return self.tname.get(v, "NO SUCH TERRITORY")
        return "raw address, set to 0 on load"

    def value(self, rec, o, z, name, base):
        b = self.b
        v = b[base + o:base + o + z]
        key = (rec, o)
        if name in ("Unused", "Zeros"):
            return ("0" if not any(v) else "NOT 0: %s" % v.hex()), True
        if key in DUMP_TEXT:
            return _dump_text(v), True
        if key in DUMP_ARRAYS:
            w, form = DUMP_ARRAYS[key]
            fmt = {1: "<%dB", 2: "<%dh" if form == "s" else "<%dH", 4: "<%di" if form == "s" else "<%dI"}[w] % (z // w)
            vals = struct.unpack_from(fmt, b, base + o)
            if form == "x":
                return "[" + " ".join("%#x" % x for x in vals) + "]", True
            if form == "unit":
                return "[" + ", ".join("%d (%s)" % (x, self.link("unit", x)) for x in vals) + "]", True
            return "[" + " ".join(str(x) for x in vals) + "]", True
        if z not in (1, 2, 4):
            return v.hex(), True
        if z == 1:
            x = struct.unpack_from("<b" if key in DUMP_SIGNED_BYTES else "<B", b, base + o)[0]
        else:
            x = struct.unpack_from("<h" if z == 2 else "<i", b, base + o)[0]
        if any(w in name.lower() for w in DUMP_HEX_WORDS):
            s = "%#x" % (x & (0xFF, 0xFFFF, 0, 0xFFFFFFFF)[z - 1])
        else:
            s = str(x)
        if key in DUMP_LINKS:
            k = DUMP_LINKS[key]
            s += " (%s)" % (self.link(k, x & 0xFFFFFFFF) if k == "raw" else self.link(k, x))
        return s, True

    def fields(self, rec, fields, base, ind="  ", skip=(), special=None):
        for f in fields:
            o, z, name = int(f["offset"], 16), f["size"], f["name"]
            if special and o in special:
                special[o]()
                continue
            if o in skip or name == "Not saved":
                continue
            s, _ = self.value(rec, o, z, name, base)
            self.p("%s+%s %s = %s" % (ind, hx(o), name, s))

    def line(self, rec, fields, base, skip=()):
        parts = []
        for f in fields:
            o, z, name = int(f["offset"], 16), f["size"], f["name"]
            if o in skip:
                continue
            s, _ = self.value(rec, o, z, name, base)
            if name == "Unused" and s == "0":
                continue
            parts.append("%s %s" % (name, s))
        return "; ".join(parts)


def dump_save(data, path, out=sys.stdout):
    """Print a .SAV block by block, record by record, field by field (read only)."""
    pos, notes, info = read_save(data, path)
    b = open(path, "rb").read()
    R = data["records"]
    D = _Dumper(b, out)
    u32 = lambda o: struct.unpack_from("<I", b, o)[0]
    u16 = lambda o: struct.unpack_from("<H", b, o)[0]
    # numbers of every building, unit and territory first, for the links
    bo, bn = pos["9 buildings"]
    for i in range(bn // 0x114):
        D.bnum.setdefault(u16(bo + 0x114 * i), i)
    uo, un = pos["10 units"]
    for i in range(un // 0x5C):
        D.unum.setdefault(u16(uo + 0x5C * i), i)
    to, tn = pos["11 territories"]
    for t in range(tn // 0x5D8):
        D.tname[t + 1] = "territory %d %r" % (t + 1, b[to + 0x5D8 * t:to + 0x5D8 * t + 26].split(b"\0")[0].decode("cp1252"))
    D.p("SAVE %s: %d bytes; the layout ends at %d (%#x)" % (path, len(b), info["end"], info["end"]))
    D.p("  " + ", ".join("%s %s" % kv for kv in info.items() if kv[0] not in ("size", "end")))

    def head(key, what):
        o, n = pos[key]
        D.p("")
        D.p("== block %s at %d (%#x), %d bytes" % (what, o, o, n))
        return o

    o = head("1 id", "1, id")
    D.fields("id_block", R["id_block"]["fields"], o)
    o = head("2 header", "2, game header")
    D.fields("game_header", R["game_header"]["fields"], o)
    o = head("3 seeds", "3, world seeds")
    D.fields("world_seeds", R["world_seeds"]["fields"], o)
    o = head("4 players", "4, players")
    P = R["player"]["fields"]
    slot_f = [f for f in P if f["offset"] == "0x5A"][0]["slot_fields"]
    dw = [f for f in P if f["offset"] == "0x42"][0]["dwords"]
    for p in range(7):
        r = o + 0x25E * p
        if not any(b[r:r + 0x25E]):
            D.p("player %d at %#x: all 0" % (p, r))
            continue
        D.p("player %d at %#x" % (p, r))
        D.fields("player", P, r, skip=(0x42, 0x5A))
        D.p("  +0x42 Personality = " + ", ".join("%s %#x" % (n, u32(r + 0x42 + 4 * i)) for i, n in enumerate(dw)))
        for i in range(6):
            s = r + 0x5A + 0x56 * i
            D.p("  +0x5A slot %d: %s" % (i, D.line("slot", slot_f, s)))
    extra = o + 0x1092
    n_extra = pos["4 players"][1] - 0x1092
    cover = [a["covers"] for a in R["player"]["after_records"] if int(a["extra_bytes"], 16) == n_extra]
    D.p("extra bytes at %#x: %d (%#x), the memory after the records: %s; the world cells in them %s block 8's" % (
        extra, n_extra, n_extra, "; ".join(cover[0]) if cover else "?",
        "differ from" if any("differs from block 4" in n for n in notes) else "equal"))
    o = head("5 race table", "5, race table (row r, race k at 14r + 2k)")
    for r in range(54):
        D.p("row %2d: %s" % (r, " ".join("%6d" % x for x in struct.unpack_from("<7h", b, o + 14 * r))))
    o = head("6 technologies", "6, technologies (18 bytes each in the file)")
    T = R["technologies"]
    mem = {int(f["offset"], 16): f["name"] for f in T["fields"]}
    tf = []
    for fo, z, what in T["saved_per_record"]:
        mo = int(re.search(r"\+(\w+)", what).group(1), 16)
        tf.append({"offset": fo, "size": z, "name": mem.get(mo, what) + (" (players 0-6)" if z == 14 else "")})
    for i in range(36):
        D.p("technology %2d: %s" % (i, D.line("technologies", tf, o + 18 * i)))
    o = head("7 log", "7, message log")
    for i in range(info["log"]):
        h0, _ = pos["7 log head %d" % i]
        t0, L = pos["7 log text %d" % i]
        D.p("entry %2d at %#x: message %d, length %d, value 1 %d, value 2 %d, text %r" % (
            i, h0, u16(h0), L, struct.unpack_from("<i", b, h0 + 4)[0], struct.unpack_from("<i", b, h0 + 8)[0],
            b[t0:t0 + L].decode("cp1252")))
    o = head("8 cells", "8, world cells (row by row)")
    C = R["world_cells"]["fields"]
    w = int(info["map"].split(" x ")[0])
    for i in range(pos["8 cells"][1] // 10):
        D.p("cell %d,%d: %s" % (i % w, i // w, D.line("world_cells", C, o + 10 * i, skip=(0, 1))))
    o = head("9 building count", "9, building count")
    D.p("count %d" % u32(o))
    o = head("9 buildings", "9, buildings (0x114 each)")
    for i in range(bn // 0x114):
        r = o + 0x114 * i
        D.p("building %d at %#x" % (i, r))
        D.fields("buildings", R["buildings"]["fields"], r)
    o = head("10 unit count", "10, unit count")
    D.p("count %d" % u32(o))
    o = head("10 units", "10, units (0x5c each)")
    for i in range(un // 0x5C):
        r = o + 0x5C * i
        D.p("unit %d at %#x" % (i, r))
        D.fields("units", R["units"]["fields"], r)
    o = head("11 territories", "11, territories 1 to the count (0x5d8 each)")
    TF = R["territories"]["fields"]
    sq_f = [f for f in TF if f["offset"] == "0x140"][0]["square_fields"]
    for t in range(tn // 0x5D8):
        r = o + 0x5D8 * t
        D.p("territory %d at %#x" % (t + 1, r))
        def cells(r=r):
            n = b[r + 0x7E]
            cl = [u32(r + 0x80 + 4 * i) for i in range(48)]
            D.p("  +0x80 Cells = " + " ".join("%d,%d" % (c & 0xFFFF, c >> 16) for c in cl[:n])
                + ("" if not any(cl[n:]) else "  (past the count, NOT 0: %s)" % cl[n:]))

        def squares(r=r):
            for i in range(36):
                D.p("  +0x140 square %2d: %s" % (i, D.line("square", sq_f, r + 0x140 + 32 * i)))
        D.fields("territories", TF, r, special={0x80: cells, 0x140: squares})
    o = head("12 computer players", "12, computer players")
    pieces = R["computer_players"]["pieces"]
    tff = pieces[0]["record_fields"]
    empty = []
    for k in range(56):
        r = o + 0x84 * k
        if not any(b[r:r + 0x84]):
            empty.append(k)
            continue
        D.p("task force %d (player %d, record %d) at %#x: %s" % (k, k // 8, k % 8, r, D.line("task_force", tff, r)))
    D.p("task forces all 0: %s" % (" ".join(map(str, empty)) or "none"))
    r = o + 0x1CE0
    D.p("enemy masks (%s): %s" % (pieces[1]["memory"], " ".join("%#x" % u32(r + 4 * p) for p in range(7))))
    r += 28
    D.p("attack odds (%s), player p, enemy q:" % pieces[2]["memory"])
    for p in range(7):
        D.p("  player %d: %s" % (p, " ".join("%6d" % x for x in struct.unpack_from("<7i", b, r + 28 * p))))
    D.p("")
    D.p("== after block 12: %d bytes%s" % (len(b) - info["end"], " (an older, longer file's end)" if len(b) > info["end"] else ""))
    for n in notes:
        D.p("note: %s" % n)
    return 0


def dump_prf(data, path, out=sys.stdout):
    b = open(path, "rb").read()
    sf = data["settings_file"]
    D = _Dumper(b, out)
    D.p("PRF %s: %d bytes (the layout has %d)" % (path, len(b), sf["size"]))
    if len(b) < sf["size"]:
        D.p("note: shorter than the layout: not used by the game")
        return 1
    D.fields("settings_file", sf["fields"], 0)
    if len(b) > sf["size"]:
        D.p("after the layout: %d bytes (a longer file is accepted, .248312)" % (len(b) - sf["size"]))
    return 0


def dumps(x, ind=0, limit=170):
    """JSON; a list or object that fits in limit characters goes on one line; a long list of scalars is packed."""
    one = json.dumps(x, ensure_ascii=False)
    if not isinstance(x, (list, dict)) or len(one) + ind <= limit or not x:
        return one
    pad = " " * (ind + 1)
    if isinstance(x, list):
        if all(not isinstance(v, (list, dict)) for v in x):
            lines, cur = [], ""
            for v in x:
                s = json.dumps(v, ensure_ascii=False)
                if cur and len(cur) + len(s) + 2 + ind > limit:
                    lines.append(cur)
                    cur = ""
                cur += (", " if cur else "") + s
            lines.append(cur)
            return "[\n" + ",\n".join(pad + l for l in lines) + "\n" + " " * ind + "]"
        return "[\n" + ",\n".join(pad + dumps(v, ind + 1, limit) for v in x) + "\n" + " " * ind + "]"
    return "{\n" + ",\n".join(pad + json.dumps(k, ensure_ascii=False) + ": " + dumps(v, ind + 1, limit)
                              for k, v in x.items()) + "\n" + " " * ind + "}"


# ---- --check: the JSON against the spec Appendix, UI .192186 and DEADLOCK.PRF (F29.2) ---------------------
# Addresses the Appendix names that are not in save_layout.json and lie in no routine the file names:
# address -> why (another data file holds it, or it is a rule's site outside the save code).
CHECK_ELSEWHERE = {
    0x4121F9: "minister slot routine value 'none' (computer_players.json)",
    0x415775: "a personality's routine, a value of record +0x42 (computer_players.json)",
    0x415A7A: "a personality's routine, a value of record +0x42 (computer_players.json)",
    0x470AC8: "personality table copied into record +0x42 (computer_players.json)",
    0x470B88: "minister routine table, values of the slot routine fields (computer_players.json)",
    0x476B30: "task-force template classes, read by the check 0x41c0b8 before block 12 (computer_players.json)",
    0x47F338: "square kind roll table (formula_tables.json)",
    0x47F98C: "starvation morale table that territory +0x29 indexes (formula_tables.json)",
    0x481ADC: "group 014 frame records of the Save Game Error box (sprite_groups.json)",
    0x45A5FC: "message box routine of the Save Game Error box (dialogs.json message_box)",
    0x4B8F78: "continent records (F33); only their count, header +0x38, is saved",
    0x57F80C: "World Creation's Terrain Color choice, stored in block 3 +0x0C (setup.json, dialogs.json)",
    0x440114: "happy colonists (Formulas 28), the value step 7 stores in territory +0x36",
    0x42864F: "upgrade labor of a building's type, the value +0x16 is compared with",
    0x4239D9: "rank from the experience +0x28 (below 100: 0, to 400: 1, else 2), its result is +0x2A",
    0x422FF1: "covert mission test (missions 1-6, C4) that decides the mark +0x02",
    # territory flags row .513146: calls of the flag clear 0x4350f5 (push 6 or push 2 before each; session 175)
    0x426512: "call of the territory flag clear 0x4350f5 with mask 6 (territory flags row .513146)",
    0x4271A4: "call of the territory flag clear 0x4350f5 with mask 6 (territory flags row .513146)",
    0x457E9C: "call of the territory flag clear 0x4350f5 with mask 6 (territory flags row .513146)",
    0x45EED4: "call of the territory flag clear 0x4350f5 with mask 6 (territory flags row .513146)",
    0x4336D6: "call of the territory flag clear 0x4350f5 with mask 2 (territory flags row .513146)",
    0x44265D: "closes the modeless box 0x4dd908 before the load (menus_keys.json)",
    0x4A17FC: "'Load Game Error' title text (strings.json)",
    0x4DD908: "modeless box handle (dialogs.json)",
    0x4DD918: "quit flag (menus_keys.json)",
    0x423096: "test of territory flag 0x10, ancient artifact (F10.1; territory flags row .513146)",
    0x431493: "test of territory flag 0x1, the selected territory of the world view (territory flags row .513146)",
    0x431B8E: "test of territory flag 0x40, the crop plague sign (territory flags row .513146)",
    0x41B6AA: "makes task forces for free Colonizers and writes their purpose +0x04 (computer_players.json; F33)",
    0x41B6F1: "store of the purpose +0x04 in 0x41b6aa",
    0x41B738: "store of the purpose +0x04 in 0x41b6aa",
    0x45A2CC: "the message box's result 1 (Yes), which the Save Game Error test compares with 6",
    0x45A2DB: "the message box's result 2 (No)",
    0x4AEC58: "mission name pointers, the names of the values of unit +0x25 (strings.json pointer_tables)",
}
# Field names that the JSON words differently from the spec tables: (table, offset) -> JSON name.
CHECK_NAMES = {}


def spec_blocks(path):
    """{block id: text} and {table id: [rows of cells]} from a spec_text.py plain text."""
    paras, tables, cur = {}, {}, None
    for ln in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"\{table (\.\d+)\}", ln)
        if m:
            cur = tables.setdefault(m.group(1), [])
            continue
        m = re.match(r"\[((?:[a-z0-9]+)?\.\d+)\] ?(.*)", ln)
        if not m:
            cur = None if not ln.startswith("|") else cur
            continue
        bid, text = m.group(1), m.group(2)
        bid = "." + bid.split(".")[1]
        if text.startswith("|") and cur is not None:
            cur.append([c.strip() for c in text.strip().strip("|").split("|")] + [bid])
        else:
            cur = None
        paras[bid] = text
    return paras, tables


def size_of(t):
    v = 1
    for p in t.replace(" ", "").split("×"):
        v *= int(p, 16) if p.lower().startswith("0x") else int(p)
    return v


def num(t):
    return int(t, 16) if isinstance(t, str) and t.lower().startswith("0x") else int(t)


class Diff:
    def __init__(self):
        self.n, self.stmts = 0, 0

    def eq(self, what, got, want):
        self.stmts += 1
        if got != want:
            self.n += 1
            print("DIFF %s: json %r, doc %r" % (what, got, want))

    def ok(self, what, cond, detail=""):
        self.stmts += 1
        if not cond:
            self.n += 1
            print("DIFF %s %s" % (what, detail))


def compare_table(D, label, rows, fields, memory=False):
    """rows: spec rows [offset, size, (memory,) field, notes..., block id]; fields: JSON fields."""
    js = {num(f["offset"]): f for f in fields}
    prev_end = 0
    for r in rows[1:]:
        o, sz = num(r[0]), size_of(r[1])
        name = r[3] if memory else r[2]
        D.ok("%s row %s %s: order" % (label, r[0], r[-1]), o >= prev_end and o == prev_end or label.endswith("pieces"),
             "(starts at 0x%X, the row before ends at 0x%X)" % (o, prev_end))
        prev_end = o + sz
        f = js.pop(o, None)
        if f is None:
            D.ok("%s row %s %s" % (label, r[0], name), False, "(no JSON field at this offset)")
            continue
        D.eq("%s +%s size" % (label, r[0]), f["size"] if isinstance(f["size"], int) else num(f["size"]), sz)
        want = CHECK_NAMES.get((label, o), name)
        D.eq("%s +%s name" % (label, r[0]), f.get("name", f.get("what")), want)
        if memory:
            D.eq("%s +%s memory" % (label, r[0]), f.get("memory"), r[2].lower())
    for o in js:
        D.ok("%s +0x%X" % (label, o), False, "(JSON field %r has no row)" % js[o].get("name"))


def json_addresses(x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            json_addresses(k, out)
            json_addresses(v, out)
    elif isinstance(x, list):
        for v in x:
            json_addresses(v, out)
    elif isinstance(x, str):
        for a in re.findall(r"0x[0-9a-fA-F]{6}\b", x):
            out.add(int(a, 16))
    return out


def check_addresses(D, code, label, text, have, srt):
    """Every 0x4xxxxx / 0x5xxxxx address of a text must be in the JSON, be a routine (or lie in one) that holds a
    JSON address, or be listed in CHECK_ELSEWHERE."""
    lo, hi = code.st[0], code.end
    for a in sorted(set(int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]{6}\b", text))):
        if not 0x400000 <= a < 0x600000 or a in have or a in CHECK_ELSEWHERE:
            continue
        placed = False
        if lo <= a < hi:
            R = code.routine(a)
            s, e = R.ins[0][0], R.ins[-1][0] + len(R.ins[-1][1])
            placed = s in have or bisect.bisect_left(srt, s) < bisect.bisect_left(srt, e)
        D.ok("%s address 0x%x" % (label, a), placed, "(not in save_layout.json nor in a routine it names)")


def offsets_in(text):
    return set(num(x) for x in re.findall(r"\+(0x[0-9A-Fa-f]+|\d+)\b", text))


def check(data, spec_path, ui_path, code):
    D = Diff()
    paras, tables = spec_blocks(spec_path)
    R = data["records"]
    # block table .498579 and the readers of .498032
    for r, b in zip(tables[".498579"][1:], data["blocks"]):
        D.eq("block table row %s number" % r[0], b["block"], int(r[0]))
        D.eq("block %s name" % r[0], b["name"], r[1])
        D.eq("block %s writer" % r[0], b["writer"], r[2])
    D.eq("block table rows", len(tables[".498579"]) - 1, len(data["blocks"]))
    p = paras[".498032"]
    readers = re.search(r"twelve readers are (.*?) \(", p).group(1)
    D.eq(".498032 readers", [b["reader"] for b in data["blocks"]], re.findall(r"0x[0-9a-f]+", readers))
    fl = data["file"]
    D.ok(".498032 save routine", fl["save"]["routine"] in p and fl["load"]["routine"] in p)
    for c in fl["save"]["callers"]:
        D.ok(".498032 save caller %s" % c["call"], c["call"] in p)
    D.eq(".498032 save caller count", len(fl["save"]["callers"]), 7)
    for c in fl["load"]["callers"]:
        D.ok(".498032 load caller %s" % c["call"], c["call"] in p)
    D.ok(".498032 OPEN_ALWAYS", fl["save"]["create_file"]["disposition"] == 4 and "disposition 4, %s" % fl["save"]["create_file"]["call"] in p)
    fd = fl["file_dialog"]
    D.ok(".498032 file dialog", fd["routine"] in p and "flags %s" % fd["ofn"]["Flags"] in p and fd["ofn"]["lpstrFile"] in p
         and fd["ofn"]["lpstrFileTitle"] in p and "default extension %s" % fd["default_extension"] in p)
    for name, pat in fd["filter"]:
        D.ok(".498032 filter %s" % name, "'%s' %s" % (name, pat) in p)
    # field tables
    pl = R["player"]["fields"]
    slots = [f for f in pl if f["offset"] == "0x5A"][0]["slot_fields"]
    terr = R["territories"]["fields"]
    sq = [f for f in terr if f["offset"] == "0x140"][0]["square_fields"]
    cp = R["computer_players"]["pieces"]
    pieces = [{"offset": "0x%04X" % sum(q["size"] for q in cp[:i]), "size": q["size"], "name": "", "memory": q["memory"]}
              for i, q in enumerate(cp)]
    for t, label, fields, mem in [(".507136", "game header", R["game_header"]["fields"], True),
                                  (".509713", "player", pl, False), (".511322", "minister slot", slots, False),
                                  (".513045", "territory", terr, False), (".516410", "building", R["buildings"]["fields"], False),
                                  (".520776", "unit", R["units"]["fields"], False),
                                  (".523942", "task force", cp[0]["record_fields"], False), (".528420", "square", sq, False)]:
        compare_table(D, label, tables[t], fields, mem)
    for r, q in zip(tables[".523534"][1:], pieces):
        D.eq("block 12 piece %s" % r[0], (num(q["offset"]), q["size"], q["memory"]), (num(r[0]), size_of(r[1]), r[2]))
    D.eq("block 12 pieces", len(tables[".523534"]) - 1, len(pieces))
    # record sizes and counts in the paragraphs
    for bid, rec, words in [(".508998", "player", ["0x1092", "0x25E", "0x4ed50c"]),
                            (".512370", "territories", ["0x6CE", "0xF6", "0x5D8", "0x2FA20"]),
                            (".515059", "buildings", ["1,000", "0x114", "0x521e3e"]),
                            (".519609", "units", ["560", "0x5C", "0x56545e"])]:
        for w in words:
            D.ok("%s %s" % (bid, w), w in paras[bid])
    D.eq("player record size", R["player"]["record_size"], 0x25E)
    D.eq("territory record", (R["territories"]["record_size"], R["territories"]["records"]), (0x6CE, 112))
    D.eq("building record", (R["buildings"]["record_size"], R["buildings"]["records"]), (0x114, 1000))
    D.eq("unit record", (R["units"]["record_size"], R["units"]["records"]), (0x5C, 560))
    # pointer conversions: every converted field is named in its block's paragraph or its table's row
    rowtext = {t: " ".join(" | ".join(r) for r in tables[t]) for t in tables}
    for c in data["pointer_conversions"]:
        bid = {9: ".515059", 10: ".519609", 11: ".512370", 12: ".522741"}[c["block"]]
        text = paras[bid] + (rowtext[".523942"] if c["block"] == 12 else "")
        for part in c["field"].split(", "):
            o = num(re.match(r"(0x[0-9A-F]+)", part).group(1))
            if c["record"] == "square":
                D.ok("pointer conversion square +0x%X in %s" % (o, bid), "+0x%X + 32 × i" % (0x140 + o) in text)
                continue
            D.ok("pointer conversion block %d field +0x%X in %s" % (c["block"], o, bid),
                 any(("%s0x%X" % (q, o)) in text or ("%s0x%02X" % (q, o)) in text for q in ("+", "| ", " ")),
                 "(%s: %s)" % (c["field"], c["saved_as"]))
    # the sites the field rows cite (doc_sites) are named in the Appendix
    app_text = open(spec_path, encoding="utf-8").read()
    for rec in ("buildings", "units", "territories"):
        for f in R[rec]["fields"]:
            for x in f.get("square_fields", []) + [f]:
                for site in x.get("doc_sites", []):
                    D.ok("%s +%s doc site %s named in the spec" % (rec, x["offset"], site[0]), site[0] in app_text)
    # small blocks: every field offset is named in the paragraph, and every offset named is a field
    for bid, rec, base_off in [(".525338", "id_block", 0), (".525990", "world_seeds", 0),
                               (".527719", "world_cells", 0), (".526746", "technologies", 0)]:
        offs = [num(f["offset"]) for f in R[rec]["fields"]]
        named = offsets_in(paras[bid])
        for o in offs:
            if rec == "technologies" and o in (4, 0x14):
                D.ok("%s not saved +0x%X" % (bid, o), ("+4 is the row of the technology in the Research dialog" if o == 4 else
                                                       "+0x14 on is fixed data") in paras[bid])
                continue
            D.ok("%s %s +0x%X named" % (bid, rec, o), o in named)
        D.ok("%s offsets named are fields" % bid, named <= set(offs),
             sorted(hex(x) for x in named - set(offs)))
    lg = R["message_log"]
    D.eq(".527072 file head", [num(e[0]) for e in lg["file_entry"]], [0, 2, 4, 8, 0xC])
    D.ok(".527072 log entry 16 bytes", "16 bytes each" in paras[".527072"] and lg["entry_size"] == 16)
    unused_log = [f["offset"] for f in lg["fields"] if f["name"] == "Unused"]
    for o in unused_log:
        D.ok(".527072 entry +%d unused" % num(o), "word +%d never read or written" % num(o) in paras[".527072"])
    for bid, rec in [(".527719", "world_cells")]:
        for f in R[rec]["fields"]:
            if f["name"] == "Unused":
                D.ok("%s +%d unused" % (bid, num(f["offset"])), "+%d unused" % num(f["offset"]) in paras[bid])
    # addresses of the whole Appendix
    have = json_addresses(data, set())
    srt = sorted(have)
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    i0 = next(i for i, l in enumerate(lines) if l.startswith("### [.498015]"))
    i1 = next(i for i in range(i0 + 1, len(lines)) if lines[i].startswith("### "))
    check_addresses(D, code, "Appendix", "\n".join(lines[i0:i1]), have, srt)
    # UI .192186
    ui = [l for l in open(ui_path, encoding="utf-8").read().splitlines() if ".192186]" in l][0]
    order = re.search(r"read in this order: (.*?)\. Then", ui).group(1)
    D.eq("UI .192186 reader order", [b["reader"] for b in data["blocks"][1:]], re.findall(r"0x[0-9a-f]{6}", order))
    D.ok("UI .192186 check", "0x7a bytes fail the check 0x43746c" in ui and data["blocks"][0]["reader"] == "0x43746c")
    check_addresses(D, code, "UI .192186", ui, have, srt)
    # DEADLOCK.PRF: F29.2 .248312 and .571044
    sf = data["settings_file"]
    p = paras[".248312"]
    D.ok(".248312 size and read", "134 bytes" in p and sf["size"] == 134 and "%s reads 0x86 bytes into %s" % (sf["read"], sf["buffer"]) in p)
    D.ok(".248312 apply", sf["apply"] in p and '"DEAD"' in p and "0x131 (0x47fb44)" in p)
    for c, r in sf["callers"].items():
        if r != "0x442dd1":
            D.ok(".248312 caller routine %s" % r, r in p)
    p = paras[".571044"]
    D.ok(".571044 routines", all(sf[k] in p for k in ("fill", "apply", "write")))
    items = {}
    for m in re.finditer(r"\+(0x[0-9A-F]{2})((?:–0x[0-9A-F]{2})?)(.*?)(?=; |, \+|\+0x|$)", p):
        items[num(m.group(1))] = m.group(3)
    for f in sf["fields"]:
        o = num(f["offset"])
        D.ok(".571044 +%s named" % f["offset"], o in items, "(%s)" % f["name"])
        if o in items and f.get("memory"):
            D.ok(".571044 +%s memory %s" % (f["offset"], f["memory"]), f["memory"] in items[o]
                 or f["memory"] in ("0x47fb6a", "0x47fb6b", "0x47fb6d", "0x47fb72") and "0x47fb6a–0x47fb72" in p,
                 "(%s)" % items[o].strip())
        if o in items and f["size"] == 2:
            D.ok(".571044 +%s word" % f["offset"], "word" in items[o] or f["name"] == "Version" and "word version" in p)
    unused = [num(f["offset"]) for f in sf["fields"] if f["name"] == "Unused"]
    D.ok(".571044 never written", "+0x6F, +0x73 and +0x76–0x85 are never written" in p and unused == [0x6F, 0x73, 0x76])
    check_addresses(D, code, ".248312/.571044", paras[".248312"] + paras[".571044"], have, srt)
    print("check: %d statements, %d differences" % (D.stmts, D.n))
    return D.n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--data", default=os.path.normpath(os.path.join(HERE, "..", "data")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--hashes", action="store_true")
    ap.add_argument("--check", action="store_true", help="compare the JSON in --data with --spec and --ui")
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--ui", default=os.path.join(TOOLS, "ui.txt"))
    ap.add_argument("--saves", nargs="*", default=[], help="with --check: saved games to read by the layout (read only)")
    ap.add_argument("--prf", default=None, help="with --check: a DEADLOCK.PRF to read by the layout (read only); with --dump: print it")
    ap.add_argument("--dump", nargs="*", default=None, help="print saved games by the layout, field by field (read only)")
    a = ap.parse_args()
    if a.dump is not None:
        with open(os.path.join(a.data, "save_layout.json"), encoding="utf-8") as f:
            data = json.load(f)
        bad = 0
        for p in a.dump:
            bad += dump_save(data, p)
        if a.prf:
            bad += dump_prf(data, a.prf)
        return 1 if bad else 0
    exe = Exe(a.exe)
    if a.check:
        with open(os.path.join(a.data, "save_layout.json"), encoding="utf-8") as f:
            data = json.load(f)
        bad = check(data, a.spec, a.ui, Code(exe))
        bad += check_saves(data, a.saves)
        if a.prf:
            bad += check_prf(data, a.prf)
        return 1 if bad else 0
    if a.hashes:
        for r in ROUTINES:
            got, end = routine_hash(exe, r)
            print("    %s: (\"%s\", ...),  # to %s" % (hx(r, 6), got, h(end)))
        return 0
    data = build(exe, Code(exe))
    out = a.out or os.path.join(a.data, "save_layout.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    R = data["records"]
    print("wrote %s: %d save calls, %d load calls; id block %d fields, header %d fields, world seeds %d fields" % (
        out, len(data["file"]["save"]["callers"]), len(data["file"]["load"]["callers"]), len(R["id_block"]["fields"]),
        len(R["game_header"]["fields"]), len(R["world_seeds"]["fields"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
