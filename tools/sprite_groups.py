"""sprite_groups.py - write rewrite/data/sprite_groups.json from DEADLOCK.exe v1.31 (GOG) and SPRITELG.DAT.

Rewrite plan data file 13, part 3. Every picture the game draws is a frame of SPRITELG.DAT, a file
of raw 8-bit pixels with no header. The exe names the frames: the group table 0x479470 has one
12-byte entry per group (+0 frame list, +4 animation script, +8 kind) and a frame list is a run of
16-byte frame records closed by a record of size 0 x 0. The script reads the table to its end,
follows every frame list, scans the whole run of frame records in the exe for lists that no group
entry names, lists every relocated dword that holds a frame record's address, and lays every frame
against SPRITELG.DAT (each byte of the file named by one frame or by a stretch the script lists).

Usage (any Python 3.8+, no packages):
  python -I sprite_groups.py [--exe PATH] [--sprites PATH] [--spec PATH] [--out PATH]
  python -I sprite_groups.py --check [--spec PATH] [--ui PATH]
Defaults: exe = the GOG install, sprites = SPRITELG.DAT beside the exe, spec.txt and ui.txt = the
Deadlock Tools folder, out = ../data/sprite_groups.json.
The group names are not in the exe: they are taken from the tables of the rules spec's chapter
'Sprite groups' (spec.txt), and the script stops when a group has no row there.
--check compares the statements of the rules spec (.93650, the group tables, .270416 and the
paragraph before it) and of the UI doc (U10.1 .87525, its table of lists, the paragraph after the
table and .112897) with what the script read; it prints every difference; exit code 1 if any. The
sentences are matched by their wording, so a rewording there can break a check: fix the script, not
the documents. Both files are opened read only; the exe's SHA-256 must start c60867df.
"""
import argparse, bisect, collections, hashlib, json, os, re, struct, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from buildings import Exe, DEF_EXE, TOOLS                      # noqa: E402
from computer_players import fixups, dword_hits, calls_of      # noqa: E402
from dialogs import ilen                # noqa: E402

SPRITES_SIZE = 10219930
SPRITES_SHA = "adc69c7fc618510516264552a076420c1cfeb725aab5b11114e4e00c1873b1ec"
GROUP_TABLE = 0x479470       # 12 bytes a group: +0 frame list, +4 animation script, +8 kind
GROUPS = 293
TABLE_END = 0x47A22C         # the two counters of the network status line 0x43029d start here
AFTER_TABLE = {0x47A22C: [0x4302D8, 0x4302E0, 0x4302E6], 0x47A230: [0x4302CB, 0x4302D2, 0x4302ED], 0x47A234: [0x430373]}
RECORDS = (0x48188C, 0x49776C)   # the run of frame records in the exe's data
FIELDS = {0: "the record", 4: "width", 6: "height", 8: "picture pointer"}
RACES = ["ChCh-t", "Cyth", "Human", "Maug", "Re'Lu", "Tarth", "Uva Mosk"]

# The frame lists that no group-table entry names: address -> (name, use, {code holder: (frame, field offset)}).
UNLISTED = {
    0x481A5C: ("Satellite Map race markers",
               "One 13 x 11 marker per race (race order), drawn by the Satellite Map's marker routine 0x44b63f in mode 0 at "
               "0x481a5c + 16 x owner's race (UI U4.5).", {0x44B727: (0, 0)}),
    0x483FCC: ("Small event pictures",
               "32 x 32 pictures. The Event Log row 0x458efa draws frame w[event record + 0xa] (UI U7.1); the Statistics list row "
               "0x4586fe draws frame 0 for a technology row and a research row and frame 5 (0x48401c) for a territory row whose "
               "owner has no portrait (UI U6.3).", {0x458873: (5, 0), 0x458B5E: (0, 0), 0x458C75: (0, 0), 0x458F2D: (0, 0)}),
    0x48423C: ("Advisor stills",
               "148 x 148 stills shown in a dialog's advisor box when no video plays: frames 0-6 the race advisors in race order, "
               "7 Skirineen, 8 Oolan (0x4546ad with its last argument 0, called at 0x454936 and 0x45ad60; UI U8.2).",
               {0x4546FE: (0, 0)}),
    0x48432C: ("Version text still", "Four strips of 160 x 344 laid side by side, 640 x 344: the still behind the version "
               "text of the intro (0x43ca91 called at 0x43cc0e; UI U11).", {0x43CC0A: (0, 0)}),
    0x48496C: ("Technology paintings 19-35", "148 x 148 paintings of technologies 19 to 35 in the Research dialog; group 020 "
               "holds 1 to 18 (rules spec, Technology paintings).", {}),
    0x484A8C: ("Planet paintings, Earth like", "Five 148 x 148 paintings: 0 Small, 1 Medium, 2 Large, 3 Huge, 4 Custom. The "
               "Planet Type dialog 9700 (0x43d678) and the start menu 8900 (0x45e01e) read this list directly; World Creation "
               "9750 picks a list by Terrain Color through table 0x4af448 (rules spec, Planet paintings).",
               {0x43D705: (0, 0), 0x43D71E: (0, 0), 0x45E12E: (0, 0)}),
    0x484AEC: ("Planet paintings, Martian", "Five 148 x 148 paintings, as 0x484a8c; table 0x4af448 entry 2.", {}),
    0x484B4C: ("Planet paintings, Tropical", "Five 148 x 148 paintings, as 0x484a8c; table 0x4af448 entry 1.", {}),
    0x484BAC: ("Planet paintings, Icy", "Five 148 x 148 paintings, as 0x484a8c; table 0x4af448 entry 3.", {}),
    0x484C0C: ("Planet paintings, Dry", "Five 148 x 148 paintings, as 0x484a8c; table 0x4af448 entry 4.", {}),
    0x484C6C: ("Race stills of Select Your Race",
               "One 200 x 248 still per race (race order), shown in the picture box of Select Your Race 9800 when the race's "
               "movie does not play: 0x4546ad with its last argument 1 takes 0x484c6c + 16 x race, called at 0x45b9ce with the "
               "race d[0x4af1b0] at 10, 10 in the dialog.", {0x4546F3: (0, 0)}),
    0x484CEC: ("Trademark text still", "Four strips of 160 x 344, 640 x 344: the still behind the trademark text of the "
               "intro (0x43ca91 called at 0x43cc4b; UI U11).", {0x43CC47: (0, 0)}),
    0x484F6C: ("Approaching Gallius IV picture",
               "Two strips of 122 x 204 laid side by side, 244 x 204: the picture of the progress box 9850. Its procedure "
               "0x457b5c adds the widths of the list's frames up to the closing record (0x457c10, 0x457c1f read the width) and "
               "makes a StillPic window (0x43c940 at 0x457c4a) with the list, centred across the box's client area at y 20.",
               {0x457C10: (0, 4), 0x457C1F: (0, 4), 0x457C41: (0, 0)}),
    0x484F9C: ("Game-end still", "Four strips of 160 x 344, 640 x 344: the still shown by the game end handler 0x436d06 for "
               "messages 90 to 93 (0x43ca91 called at 0x436d72 and 0x436ddb; UI U11).", {0x436D6E: (0, 0), 0x436DD7: (0, 0)}),
}
for _r in range(7):
    UNLISTED[0x484D3C + 0x50 * _r] = (
        "Race still of the game end, %s" % RACES[_r],
        "Four strips of 160 x 344, 640 x 344: the still of game-end message 94 for a local player of this race, through the "
        "pointer table 0x47a868 (0x436e6d; UI U11).", {})

# Stretches of SPRITELG.DAT that no frame record names: offset -> (width, height, the group whose frames are its middle rows).
UNNAMED = {0xC7A40: (208, 208, 7), 0xD7E00: (176, 176, 6)}


def h(v):
    return "0x%x" % v


def u32(exe, a):
    return struct.unpack("<I", exe.read(a, 4))[0]


def in_code(exe, a):
    va, _, _, size = exe.secs[0]
    return va <= a < va + size


def frame_start(exe, a):
    while exe.read(a, 3) != b"\x55\x8b\xec":
        a -= 1
    return a


def record(exe, a):
    return struct.unpack("<hhHHII", exe.read(a, 16))


def read_table(exe):
    """The group table: 293 entries whose first dword the relocation table marks, then cells of other code."""
    fx = fixups(exe)
    out = []
    for g in range(GROUPS):
        a = GROUP_TABLE + 12 * g
        lst, script, kind = struct.unpack("<III", exe.read(a, 12))
        if a not in fx or (script != 0) != (a + 4 in fx) or a + 8 in fx:
            raise SystemExit("group table entry %d at %s: not list pointer, script pointer or 0, number" % (g, h(a)))
        out.append((a, lst, script, kind))
    if exe.read(0x4217A1, 6) != bytes.fromhex("81fe25010000") or GROUP_TABLE + 12 * GROUPS != TABLE_END:
        raise SystemExit("group table end")
    for cell, want in AFTER_TABLE.items():
        got = sorted(x for x in dword_hits(exe, cell, cell + 1) if x in fx)
        if got != want or any(frame_start(exe, x) != 0x43029D for x in got):
            raise SystemExit("cell %s after the group table: held at %s" % (h(cell), [h(x) for x in got]))
    return out


def scan_lists(exe):
    """Every frame list in the run of frame records: [(start, [(address, record)], closing record address, its +0xc)]."""
    lo, hi = RECORDS
    if any(exe.read(lo - 16, 16)) or record(exe, hi - 16)[2:4] != (0, 0):
        raise SystemExit("frame record run: not bounded as expected")
    out, cur, a = [], [], lo
    while a < hi:
        r = record(exe, a)
        if r[2] == 0 and r[3] == 0:
            if not cur or r[0] or r[1] or r[4]:
                raise SystemExit("closing record %s: empty list or a filled field" % h(a))
            out.append((cur[0][0], cur, a, r[5]))
            cur = []
        else:
            if r[4]:
                raise SystemExit("frame record %s: picture pointer not 0 in the file" % h(a))
            cur.append((a, r))
        a += 16
    if cur:
        raise SystemExit("frame record run: last list not closed")
    if any(x for x in fixups(exe) if lo <= x < hi):
        raise SystemExit("frame record run: holds a relocated dword")
    return out


def record_holders(exe, lists):
    """Every relocated dword whose value is inside the run of frame records: list start -> [(holder, frame, field)]."""
    fx = fixups(exe)
    starts = [l[0] for l in lists]
    out = collections.defaultdict(list)
    for x in dword_hits(exe, *RECORDS):
        if x not in fx:
            continue
        v = u32(exe, x)
        s = starts[bisect.bisect_right(starts, v) - 1]
        frame, field = divmod(v - s, 16)
        if field not in FIELDS:
            raise SystemExit("holder %s: address %s is inside a field" % (h(x), h(v)))
        out[s].append((x, frame, field))
    return out


def holder_json(exe, hs, table):
    out = []
    for x, frame, field in sorted(hs):
        if GROUP_TABLE <= x < TABLE_END:
            continue
        d = {"at": h(x), "frame": frame}
        if field:
            d["field"] = "+%d %s" % (field, FIELDS[field])
        d["in"] = "routine " + h(frame_start(exe, x)) if in_code(exe, x) else "data"
        out.append(d)
    return out


def spec_names(spec_path):
    """Group -> (name, frames as the spec gives them) from the tables of the spec's chapter 'Sprite groups'."""
    text = open(spec_path, encoding="utf-8").read()
    a = text.index("] Sprite groups\n")
    b = text.index("] Buildings: which images each building uses")
    out = {}
    for m in re.finditer(r"^\[\.\d+\] \| (\d{3})(?:–(\d{3}))? \| ([^|]+) \| ([^|]+) \|", text[a:b], re.M):
        lo = int(m.group(1))
        hi = int(m.group(2) or lo)
        per = m.group(4).strip().split("/")
        for g in range(lo, hi + 1):
            if g in out:
                raise SystemExit("spec: group %d in two table rows" % g)
            name = m.group(3).strip()
            if hi > lo and "one group per race" in name:
                name = "%s: %s" % (re.sub(r" \(one group per race.*\)$", "", name), RACES[g - lo])
            out[g] = (name, int(per[g - lo] if len(per) > 1 else per[0]))
    return out


def sizes(frames):
    c = collections.Counter((r[2], r[3]) for _, r in frames)
    return ["%d x %d" % k + (" (%d)" % n if len(c) > 1 else "") for k, n in sorted(c.items())] if len(c) <= 6 else "%d sizes" % len(c)


def list_json(frames, close, close_off):
    first = frames[0][1][5]
    end = frames[-1][1][5] + frames[-1][1][2] * frames[-1][1][3]
    pos = first
    for a, r in frames:
        if r[5] != pos:
            raise SystemExit("frame %s: not right after the frame before it in the file" % h(a))
        pos += r[2] * r[3]
    if close_off != end or pos != end:
        raise SystemExit("closing record %s: +0xc is not the offset after the last frame" % h(close))
    return {"frames": len(frames), "sizes": sizes(frames), "file_offset": h(first), "file_end": h(end),
            "closing_record": h(close),
            "frame_records": [[r[0], r[1], r[2], r[3], h(r[5])] for _, r in frames]}


# --- animation scripts (session 95) -----------------------------------------------------------------------------
SCRIPTS = (0x4ADC20, 0x4AEBFC)   # the script data: from the end of the tint table 0x4adc18 to the text 0x4aebfc
SCRIPTS_BEFORE = (0x4ADC18, bytes([206, 204, 202, 200, 198, 196, 194, 192]), [0x454A7F])
SCRIPTS_AFTER = (0x4AEBFC, b"Couldn't get system timer", [0x45531B])
# opcode (the low byte of a word with bit 15 set) -> (name, word operands: v a variable number, w a number, targets)
SCRIPT_OPS = {1: ("jump", "", 1), 2: ("switch", "v", "table"), 3: ("loop", "v", 1), 4: ("down", "vww", 1), 5: ("up", "vww", 1),
              6: ("set", "vw", 0), 7: ("random", "vww", 0), 8: ("end", "", 0), 9: ("wait", "w", 0), 10: ("wait_var", "v", 0),
              11: ("sound", "", 0)}
SCRIPT_OP_TEXT = {
    "frame": "A word with bit 15 clear is a frame number n: the frame setter 0x421a1d(sprite, n) runs and the step is over.",
    "jump": "0x8001, dword target: the script goes on at the target. A target of 0 would switch the script off (no script has one).",
    "switch": "0x8002, word variable, then a table of dword targets: the script goes on at table[value of the variable] "
              "(0x4216e5). Nothing checks the value against the table's length, which only the data shows (the relocated dwords).",
    "loop": "0x8003, word variable, dword target: if the variable is not 0 it is lowered by 1 and the script goes on at the target.",
    "down": "0x8004, word variable, word lo, word hi, dword target: cur = the number of the frame shown ((sprite +0x16 - sprite "
            "+0x1a) / 16). If cur equals the variable's value the script goes on with the next word. Otherwise frame hi is set "
            "when cur equals lo, else frame cur - 1, the script goes on at the target and the step is over.",
    "up": "0x8005, word variable, word lo, word hi, dword target: as 0x8004, but frame lo is set when cur equals hi, else frame cur + 1.",
    "set": "0x8006, word variable, word value: the variable takes the value.",
    "random": "0x8007, word variable, word lo, word hi: the variable = lo + (0x440696() mod (hi - lo + 1)), an unsigned division of "
              "the generator's whole result (the raw generator with the seed 0x4dd924, rules spec Formulas 30).",
    "end": "0x8008: the sprite's last rectangle is added to the changed area (0x4218de), the sprite is freed (0x421841, which "
           "also frees every sprite attached to it), the step is over and the interpreter leaves the sprite.",
    "wait": "0x8009, word n: the wait counter (sprite +0x1e) takes n and the step is over.",
    "wait_var": "0x800a, word variable: if the variable's number is above 0 the wait counter takes the variable's value and the "
                "step is over; with variable number 0 or below the word does nothing. Every script names variable 1 here. "
                "A value of 0 or below makes the next tick run the script again.",
    "sound": "0x800b: 0x44eda3(0x12) plays sound 18 centred, then 0x44f6c5(0x35) and 0x44f6c5(0x36) stop sounds 53 and 54. "
             "The step goes on.",
    "other": "A word with bit 15 set whose low byte is 0 or above 11 does nothing and has no operand (no script has one). "
             "Bits 8 to 14 of an opcode word are not looked at; they are 0 in every script.",
}
# Routines read by hand: start -> (end, first 16 hex digits of the SHA-256 of the bytes, arguments, what it does).
ANIM_ROUTINES = {
    0x421288: (0x42133C, "5b3f0be132855799", "(depth), ret 4",
               "Takes a sprite record from the free chain 0x4bf410 and puts it into the active chain 0x4bce88 (last record "
               "0x4bf40c) before the first record whose depth word +4 is not below the argument, or after the last record "
               "when every depth is below it. It returns 0 when the free "
               "chain's first record has no next record, so the last free record is never given out. Only +0x38 and +0x3c "
               "are written."),
    0x42133C: (0x421363, "90b4dbda5fb0eb96", "(sprite), ret 4", "1 when the record is in the active chain 0x4bce88, else 0."),
    0x421363: (0x4213EF, "37b359c35e721c6c", "(sprite), ret 4",
               "Takes a record of the active chain out of it, fills its 64 bytes with 0 and puts it at the head of the free "
               "chain. A record that is 0 or not in the chain writes 'Freeing an invalid ANIM.' through 0x430287."),
    0x4216E5: (0x4216FB, "ccc8cfc20fafe360", "(address of the script pointer, value), ret 8",
               "Script pointer = the dword at script pointer + 4 x value: the table read of opcode 2."),
    0x421790: (0x421841, "ca507a3c4862a3e5", "(group, x, y, script), ret 0x10",
               "The sprite maker. Group below 0 or from 0x125 up: returns 0. Record = 0x421288(1), 0 when none is free. "
               "Flags +0 = the group entry's flag word | 4; +2 = group; +4 = 1; +6 = x << 8; +0xa = y << 8; +0x16 and +0x1a = "
               "the group's frame list; +0x1e = 1; +0x2a = 0; +0x20 = the entry's frame delay; +0x34 = the script argument, "
               "or the entry's script when the argument is 0; +0x32 = the record's number, (record - 0x4bce8c) / 64. "
               "Nothing else is written: the other fields are 0 from the last free (0x421363) or the reset 0x4216fb."),
    0x421841: (0x4218AD, "915785aa334bf5de", "(sprite), ret 4",
               "Frees a sprite that is in the active chain: its rectangle (+0xe, +0x10, +0x12, +0x14) goes to the changed "
               "area, 0x421363 frees the record, then every sprite of the chain with flag bit 4 (0x10) whose +0x32 equals "
               "the freed record's number is freed the same way. The number is worked out from the record's address, not "
               "read from its +0x32."),
    0x4218AD: (0x4218DD, "bad4e4ae942d94c0", "(sprite, value, restart), ret 0xc",
               "Variable 0 (+0x2c) = value. If restart is not 0: script pointer +0x34 = the script of the sprite's group "
               "(table entry +4, read at 0x479474 + 12 x group) and the wait counter +0x1e = 1."),
    0x4218DE: (0x42192D, "f9e90a881d5d1045", "(x, y, width, height), ret 0x10",
               "Widens the changed area 0x4bce78 (left, top, right, bottom dwords): left = x when x is below left or when "
               "left equals right; right = x + width when that is above right; top and bottom the same way with y and height."),
    0x421A1D: (0x421AC3, "c33a1da3022363f3", "(sprite, frame), ret 8",
               "The frame setter. The sprite's rectangle goes to the changed area; wait counter +0x1e = frame delay +0x20; "
               "current record +0x16 = frame list + 16 x frame when that record's picture pointer is not 0 and its width or "
               "height is not 0, else the list's first record; then the rectangle of the new frame goes to the changed "
               "area: x = (+6 >> 8) + hot spot x, y = (+0xa >> 8) + hot spot y, the record's width and height."),
    0x421AC3: (0x421E66, "17737bd9280654fe", "(steps), ret 4",
               "The animation interpreter, called once per animation tick with steps = 1 (5 calls). It walks the active "
               "chain 0x4bce88, taking each record's next pointer +0x38 before working on it. A record without flag bit 2 "
               "(4) is passed over. For each other sprite, up to steps times, or until an end word freed it: (1) if the "
               "script pointer +0x34 is not 0 the wait counter +0x1e is lowered by 1, and when it is then 0 or below "
               "script words run until one ends the step or the script pointer is 0; the pointer is then stored back to "
               "+0x34. (2) If the move delay +0x2a is above 0 it is lowered by 1; otherwise, if the speed words +0x22 or "
               "+0x24 are not both 0, the old rectangle goes to the changed area, x +6 += +0x22 and y +0xa += +0x24 (signed "
               "words added to the 24.8 positions) and the rectangle of the current frame at the new place goes to the "
               "changed area. After an end word the pointer store and part (2) still run on the freed record, whose bytes "
               "are 0 by then: only its +0x34 changes (it keeps the address after the end word until the record is used "
               "again, when 0x421790 writes it). When an end word freed attached sprites and the saved next record was "
               "one of them, the walk goes on through the free chain, where no record has flag bit 2."),
}
INTERPRETER_CALLS = [0x44AB1E, 0x44AE95, 0x44B417, 0x452FD3, 0x453047]      # each: push 1; call 0x421ac3
INTERPRETER_CASES = (0x421B5A, [0x421DB5, 0x421B8A, 0x421B97, 0x421BB8, 0x421BEA, 0x421C5D, 0x421CD0, 0x421CF1, 0x421D3A,
                                0x421D67, 0x421D7D, 0x421DA0])
# Scripts that only code names: script -> the relocated dwords that hold its address.
CODE_SCRIPTS = {0x4AEA00: [0x45225A, 0x452CE5]}
# Script data nothing reaches: (start, end, what it is).
UNREACHED = [
    (0x4ADC20, 0x4ADC8E, "A script for a figure with 8 directions: a switch on variable 2 sets frame 0 to 7, then waits 100 "
                         "ticks at a time for ever. The unit script 0x4ae79a has the same switch on variable 2, with "
                         "the frames in the order 1 to 7, then 0, and goes back to its start after the frame instead of waiting."),
    (0x4ADC8E, 0x4ADD22, "A script for a figure with 8 directions of 4 frames each: a switch on variable 2 runs frames 4 x "
                         "direction to 4 x direction + 3 and starts again. The unit script 0x4ae890 has the same "
                         "part at 0x4ae8a0, with the table in the order frames 4 to 31, then 0 to 3."),
    (0x4AE574, 0x4AE58E, "A loop: frames 1 to 8, wait 10, again."),
    (0x4AE58E, 0x4AE5A8, "A loop: frame 1, wait 10, frames 2 to 8, again."),
    (0x4AE5A8, 0x4AE5E2, "A loop: frame 1, wait 10, frames 2 to 12, wait 10, frames 11 down to 2, again."),
    (0x4AE5E2, 0x4AE602, "A loop: frames 1 to 8, then 7, 5, 4, 3, 2, again."),
    (0x4AE602, 0x4AE62A, "A loop: frame 1, wait 10, frames 2 to 8, wait 10, frames 7, 5, 4, 3, 2, again."),
]


def anim_hash(exe, start, end):
    return hashlib.sha256(exe.read(start, end - start)).hexdigest()[:16]


def script_decode(exe):
    """Every word of the script data, read in one pass from its first byte: {address: (name, numbers, targets, end)}."""
    fx = fixups(exe)
    lo, hi = SCRIPTS
    ins, a, used_fx = {}, lo, set()
    while a < hi:
        at = a
        w = struct.unpack("<H", exe.read(a, 2))[0]
        a += 2
        if at in fx or at - 1 in fx or at - 2 in fx or at - 3 in fx:
            raise SystemExit("script data %s: a script word lies on a relocated dword" % h(at))
        if not w & 0x8000:
            ins[at] = ("frame", [w], [], a)
            continue
        if w >> 8 != 0x80 or (w & 0xFF) not in SCRIPT_OPS:
            raise SystemExit("script data %s: word 0x%04x is no frame and no opcode 0x8001 to 0x800b" % (h(at), w))
        name, args, ptr = SCRIPT_OPS[w & 0xFF]
        vals = list(struct.unpack("<%dh" % len(args), exe.read(a, 2 * len(args))))
        a += 2 * len(args)
        if any(c == "v" and not 0 <= v <= 3 for c, v in zip(args, vals)):
            raise SystemExit("script data %s: variable number outside 0 to 3" % h(at))
        tg = []
        while (ptr == "table" and a in fx) or (ptr == 1 and not tg):
            if a not in fx:
                raise SystemExit("script data %s: the target of '%s' is not a relocated dword" % (h(at), name))
            tg.append(u32(exe, a))
            used_fx.add(a)
            a += 4
        if ptr == "table" and not tg:
            raise SystemExit("script data %s: a switch without a table" % h(at))
        ins[at] = (name, vals, tg, a)
    if a != hi or used_fx != {x for x in fx if lo <= x < hi}:
        raise SystemExit("script data: the pass does not end at %s or a relocated dword is no target" % h(hi))
    for at, (name, vals, tg, end) in ins.items():
        if (name == "wait_var" and vals[0] != 1) or (name == "random" and vals[2] < vals[1]):
            raise SystemExit("script data %s: a wait on another variable than 1, or a random range that is empty" % h(at))
        if any(t not in ins for t in tg):
            raise SystemExit("script data %s: a target is not the start of a script word" % h(at))
    return ins


def script_reach(ins, root):
    """The script words a script can reach from its first word, falling through and by every target."""
    seen, todo = set(), [root]
    while todo:
        a = todo.pop()
        while a in ins and a not in seen:
            seen.add(a)
            name, vals, tg, end = ins[a]
            todo.extend(tg)
            if name in ("jump", "end", "switch"):
                break
            a = end
        if a not in ins and a not in seen:
            raise SystemExit("script %s runs out of the script data at %s" % (h(root), h(a)))
    return seen


def animation(exe, table, groups):
    fx = fixups(exe)
    routines = []
    for start, (end, want, args, text) in sorted(ANIM_ROUTINES.items()):
        got = anim_hash(exe, start, end)
        if got != want or exe.read(start, 3) != b"\x55\x8b\xec" or exe.read(end - 3, 1)[0] != 0xC2:
            raise SystemExit("routine %s to %s: hash %s, not the bytes that were read by hand" % (h(start), h(end), got))
        routines.append({"routine": h(start), "end": h(end), "sha256_first_16": got, "arguments": args, "does": text})
    calls = sorted(calls_of(exe, 0x421AC3))
    if calls != INTERPRETER_CALLS or any(exe.read(c - 2, 2) != b"\x6a\x01" for c in calls):
        raise SystemExit("calls of the interpreter: %s" % [h(c) for c in calls])
    jt, cases = INTERPRETER_CASES
    if list(struct.unpack("<12I", exe.read(jt, 48))) != cases or exe.read(0x421B4A, 3) != bytes.fromhex("83f80b"):
        raise SystemExit("the interpreter's jump table")
    for addr, want, held in (SCRIPTS_BEFORE, SCRIPTS_AFTER):
        if exe.read(addr, len(want)) != want or sorted(x for x in dword_hits(exe, addr, addr + 1) if x in fx) != held:
            raise SystemExit("the neighbours of the script data: %s" % h(addr))

    ins = script_decode(exe)
    lo, hi = SCRIPTS
    by_script = collections.OrderedDict()
    for d in groups:
        if d["script"]:
            by_script.setdefault(int(d["script"], 16), []).append(d["group"])
    # every relocated dword outside the script data that holds an address inside it
    outside = {}
    for x in dword_hits(exe, lo, hi):
        if x in fx and not lo <= x < hi:
            outside.setdefault(u32(exe, x), []).append(x)
    table_cells = {GROUP_TABLE + 12 * g + 4 for g in range(GROUPS)}
    for s, cells in sorted(outside.items()):
        rest = sorted(c for c in cells if c not in table_cells)
        if rest != CODE_SCRIPTS.get(s, []) or (s not in by_script and s not in CODE_SCRIPTS):
            raise SystemExit("script data address %s is held at %s" % (h(s), [h(c) for c in rest]))
    if set(outside) != set(by_script) | set(CODE_SCRIPTS):
        raise SystemExit("script roots")
    roots = sorted(set(by_script) | set(CODE_SCRIPTS))
    if any(r not in ins for r in roots):
        raise SystemExit("a script does not start at a script word")
    reach = {r: script_reach(ins, r) for r in roots}
    reached = set().union(*reach.values())
    gaps, a = [], lo
    for at in sorted(ins):
        if at not in reached:
            if gaps and gaps[-1][1] == at:
                gaps[-1][1] = ins[at][3]
            else:
                gaps.append([at, ins[at][3]])
    merged = []
    for s, e, text in UNREACHED:
        if merged and merged[-1][1] == s:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    if gaps != merged:
        raise SystemExit("script words that no script reaches: %s" % [(h(s), h(e)) for s, e in gaps])
    unreached = []
    for s, e, text in UNREACHED:
        r = script_reach(ins, s)
        if min(r) != s or max(ins[x][3] for x in r) != e or len(r) != sum(1 for x in ins if s <= x < e):
            raise SystemExit("unreached script %s does not fill %s to %s" % (h(s), h(s), h(e)))
        unreached.append({"script": h(s), "end": h(e), "words": len(r), "what": text})

    # blocks: a new one starts at every script, every target and after every jump, end and switch
    starts = set(roots) | {s for s, e, t in UNREACHED} | {t for v in ins.values() for t in v[2]}
    blocks, cur = [], None
    for at in sorted(ins):
        name, vals, tg, end = ins[at]
        if cur is None or at in starts:
            cur = {"at": h(at), "code": []}
            blocks.append(cur)
        if name == "frame":
            cur["code"].append(vals[0])
        elif name == "switch":
            cur["code"].append([name, vals[0], [h(t) for t in tg]])
        else:
            cur["code"].append([name] + vals + [h(t) for t in tg])
        if name in ("jump", "end", "switch"):
            cur = None
    frames_of = {int(d["group"]): d["frames"] for d in groups}

    def facts(r):
        words = [ins[x] for x in sorted(reach[r] if r in reach else script_reach(ins, r))]
        fr = sorted({v[1][0] for v in words if v[0] == "frame"} | {n for v in words if v[0] in ("up", "down") for n in range(v[1][1], v[1][2] + 1)})
        out = {"words": len(words), "blocks": sorted(h(x) for x in (reach[r] & starts)),
               "frames_named": [fr[0], fr[-1]] if fr == list(range(fr[0], fr[-1] + 1)) else fr,
               "variables_read": sorted({v[1][0] for v in words if v[0] in ("switch", "loop", "up", "down", "wait_var")}),
               "variables_written": sorted({v[1][0] for v in words if v[0] in ("set", "random", "loop")}),
               "random_draws": any(v[0] == "random" for v in words), "ends": any(v[0] == "end" for v in words),
               "sound": any(v[0] == "sound" for v in words)}
        return out, fr

    scripts, short = [], []
    for r in roots:
        d = {"script": h(r)}
        if r in by_script:
            d["groups"] = by_script[r]
        if r in CODE_SCRIPTS:
            d["held_by_code"] = [{"address": h(c), "routine": h(frame_start(exe, c))} for c in CODE_SCRIPTS[r]]
        f, fr = facts(r)
        d.update(f)
        for g in by_script.get(r, []):
            if fr[-1] >= frames_of[g]:
                short.append({"group": g, "frames": frames_of[g], "script": h(r), "frames_named_past_the_list": [x for x in fr if x >= frames_of[g]]})
        scripts.append(d)
    return {
        "script_data": {
            "address": h(lo), "end": h(hi), "bytes": hi - lo, "words": len(ins),
            "before": "The 8 bytes at 0x4adc18 (206, 204, 202, 200, 198, 196, 194, 192; held only at 0x454a7f) lie right before it.",
            "after": "The text 0x4aebfc (\"Couldn't get system timer ...\", held only at 0x45531b) follows it.",
            "read_how": "One pass from the first byte: a word with bit 15 clear is a frame number, any other word must be an "
                        "opcode 0x8001 to 0x800b with its operands; a jump, loop, up or down target must be a relocated dword "
                        "and a switch table is the run of relocated dwords after its variable word. Every relocated dword "
                        "of the data is such a target, every target is the start of a script word, and the pass ends "
                        "exactly at the end of the data.",
            "named_by": "%d scripts are named by group-table entries (%d groups) and %d only by code. No other relocated dword of "
                        "the exe holds an address inside the data." % (len(by_script), sum(len(v) for v in by_script.values()), len(CODE_SCRIPTS)),
        },
        "words": {**{k: SCRIPT_OP_TEXT[k] for k in ["frame"] + [SCRIPT_OPS[i][0] for i in range(1, 12)] + ["other"]}},
        "variables": "A variable is a word of the sprite record at +0x2c + 2 x number. The scripts use numbers 0 to 3: 0 = +0x2c, "
                     "1 = +0x2e, 2 = +0x30 and 3 = +0x32, the word that holds the record's own number.",
        "listing_format": "A block is a run of script words in address order; it starts at a script's first word, at every "
                          "target and after every jump, end and switch, and runs on into the next block unless it ends with "
                          "one of those. A number is a frame; [\"jump\", target], [\"switch\", variable, [targets]], [\"loop\", "
                          "variable, target], [\"down\" or \"up\", variable, lo, hi, target], [\"set\", variable, value], "
                          "[\"random\", variable, lo, hi], [\"end\"], [\"wait\", n], [\"wait_var\", variable], [\"sound\"].",
        "sprite_record": {
            "bytes": 64, "first_record": "0x4bce8c", "active_chain": "0x4bce88 (first record), 0x4bf40c (last record)",
            "free_chain": "0x4bf410",
            "fields": {
                "+0": "flag word: the group entry's flag word | 4. Bit 2 (4): the interpreter works on the sprite. Bit 4 (0x10): "
                      "attached to the sprite whose number is in +0x32, and freed with it",
                "+2": "group, word", "+4": "depth, word: the active chain is kept in rising depth; 1 from the sprite maker",
                "+6": "x, dword, 24.8 fixed point", "+0xa": "y, dword, 24.8 fixed point",
                "+0xe": "the sprite's rectangle as last drawn: x, y, width, height, four signed words (+0xe, +0x10, +0x12, +0x14); "
                        "the routines here only read it, to add it to the changed area",
                "+0x16": "current frame record, address", "+0x1a": "frame list, address",
                "+0x1e": "wait counter, word: ticks until the script runs again", "+0x20": "frame delay, word, from the group entry",
                "+0x22": "x speed, signed word, added to +6 each tick", "+0x24": "y speed, signed word, added to +0xa each tick",
                "+0x2a": "move delay, word: while above 0 it is lowered each tick and the sprite does not move",
                "+0x2c": "variable 0, word", "+0x2e": "variable 1, word", "+0x30": "variable 2, word",
                "+0x32": "the record's number (record - 0x4bce8c) / 64, word; for an attached sprite the number of the sprite it is "
                         "attached to; variable 3 of the scripts",
                "+0x34": "script pointer, address, 0 = no script", "+0x38": "next record of the chain", "+0x3c": "previous record",
            },
            "not_touched_here": "+0x26 and +0x28 are read or written by none of the routines of this object.",
        },
        "routines": routines,
        "interpreter_calls": {"calls": [{"call": h(c), "routine": h(frame_start(exe, c)), "steps": 1} for c in calls],
                              "jump_table": h(jt), "cases": {str(i): h(c) for i, c in enumerate(cases)}},
        "scripts": scripts,
        "groups_whose_script_names_a_frame_past_their_list": short,
        "unreached_scripts": {
            "found_by": "Following every script from its first word through every target: these script words are reached by "
                        "none, and no relocated dword outside the script data holds an address in them.",
            "scripts": unreached,
        },
        "blocks": blocks,
    }


# --- who makes sprites and sets their script variables (session 95) ---------------------------------------------
# Routines read by hand: start -> (end, first 16 hex digits of the SHA-256, name, what it does to sprites).
USER_ROUTINES = {
    0x421569: (0x4216E5, "edee9b0e1b4b8f50", "draw a sprite (sprite), ret 4",
               "An attached sprite (flag 0x10) whose +0x32 is not -1 is placed by the sprite it is attached to: +0xe = that "
               "sprite's +0xe less its frame's hot spot x plus the own frame's, +0x10 the same with y. If its variable 2 "
               "(+0x30) differs from that sprite's it takes that value and its script starts again: 0x4218ad(sprite, its own "
               "variable 0, 1). An attached sprite whose parent has no frame only writes a line to DEBUG.TXT. Any other "
               "sprite gets +0xe = (x >> 8) + hot spot x and +0x10 = (y >> 8) + hot spot y. Then +0x12 and +0x14 = the "
               "frame's width and height and the frame is drawn (0x43a60f, mode 0)."),
    0x4219D9: (0x421A15, "26bdbaa5c63cb594", "draw sprites up to a depth (sprite, depth), ret 8",
               "From the given sprite on, every sprite of the chain whose depth +4 is not above the argument is drawn "
               "(0x421569) and added to the list 0x4bf414 (count 0x477890); returns the first sprite not drawn. The flag "
               "word is not tested. Called 5 times by the settlement drawing order 0x44a66f."),
    0x44AB43: (0x44AC60, "44277b87646c4298", "colonist figures of a building (building, depth, x, y, unhappy), ret 0x14",
               "Group 86 + the race of the territory's owner (87 when the territory has no owner). One sprite per worker "
               "(building +0x18), then one per unhappy colonist up to the free room; each gets its depth, then "
               "0x4218ad(sprite, 0, 1) for a worker or 0x4218ad(sprite, 1, 1) for an unhappy colonist."),
    0x451F0A: (0x451F44, "38ff47661b2aa0a0", "a road walker (square), ret 4",
               "While fewer than 32 exist (count 0x57e4b0): a sprite of group 103 at (0, 0), handed to 0x451eb0, which fills "
               "the walker record 0x57e4b4 + 28 x number and places it."),
    0x451F44: (0x451FCB, "1f9bc358bb11c737", "place a walker's sprite (a, b, step mask, ticks, sprite), ret 0x14",
               "Facing = 0x451cfc(mask), 0 with ticks 0 when the mask gives none. Variable 2 (+0x30) = facing; position by "
               "0x451c64; speed +0x22 = table 0x4a74a4[facing] / (ticks x d[0x4a7320]) and +0x24 = 0x4a74c4[facing] / the same "
               "(d[0x4a7320] is 1), both 0 when ticks is 0; then 0x4218ad(sprite, facing, 1)."),
    0x4521DC: (0x4522FA, "9ab929c5a6911ee0", "place a battle unit's sprite (warrior, ticks), ret 8",
               "Facing from the warrior's step mask +0x1d (0 and ticks 0 when none). Unless the unit's class is 9 (warhead): "
               "variable 2 (+0x30) = facing and 0x4218ad(sprite, 0, 1); for class 10 (defense) the script pointer +0x34 "
               "then becomes 0x4aea00. Position by 0x451c64; speed +0x22, +0x24 = the facing's table step / (ticks x "
               "d[0x4a74e4], which is 2), or 0 with ticks 0; depth by 0x45208e."),
    0x4522FA: (0x45232F, "03076cb7b9b70d18", "pause a sprite (n, sprite), ret 8",
               "Wait counter +0x1e and move delay +0x2a = n x d[0x4a74e4]. Nothing calls or holds this routine."),
    0x45232F: (0x45254C, "b59cb2ef052c1375", "a unit fires (warrior), ret 4",
               "Only for a warrior with a sprite and +0x17 set. Unit types 5 to 14 and 24 get a shot sprite: group 282 + "
               "(type - 5) for types 5 to 14 and 292 for type 24, made at (0, 0), variable 1 = shots - 1 (shots: types 5 to "
               "8: 1, 2, 3, 4; 9 to 11: 1, 2, 3; 12, 13, 14 and 24: 1), variable 2 = the unit sprite's variable 2, +0x32 = "
               "the unit sprite's number, flag 0x10 set, depth = the unit sprite's + 1. Every other type fires with its own "
               "sprite unless its variable 0 is 2: variable 0 = 1, variable 1 = shots - 1 (type 2: 2 shots, 3: 3, 4: 4, "
               "others 1), and with a target (+0x28) variable 2 = the facing toward the target (0x451cfc of the direction "
               "mask) when the two are not on the same point."),
    0x45254C: (0x4525DF, "e02f03e5dda26b53", "an explosion at a point (a, b, kind), ret 0xc",
               "Group 134 + kind; variable 0 = 0x440696() mod 3; variable 1 = table 0x4a74f2[0x440696() mod 15] (15 words: "
               "0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 5, 6, 8, 10); position by 0x451c64; depth 0x7532; sound 0x1f."),
    0x4525DF: (0x452709, "2846d3c7c7df2998", "a hit on a unit (warrior, attacker, group), ret 0xc",
               "A sprite of the given group at the warrior's point. With +0x17 set and a sprite it is attached to the "
               "unit's sprite (+0x32 = its number, flag 0x10) at depth + 2, else it gets depth 0x7531. No variable is "
               "written. Called with group 140 (0x42ed41) and by the two routines 0x4527e7 (group 279, called at 0x42ec4a) "
               "and 0x4527fe (group 281, called at 0x42ecfd)."),
    0x452709: (0x452778, "85906398aba14859", "Mind Blast cast (warrior), ret 4",
               "Sound 0x20 and a sprite of group 278 attached to the unit's sprite (+0x32, flag 0x10), depth + 1."),
    0x452778: (0x4527E7, "d01856d91cbf6a70", "Mind Control cast (warrior), ret 4",
               "Sound 0x21 and a sprite of group 280 attached to the unit's sprite (+0x32, flag 0x10), depth + 1."),
    0x4527E7: (0x4527FE, "8062839348f79f95", "(warrior, attacker), ret 8", "0x4525df(warrior, attacker, 279), the Mind Blast hit. Called at 0x42ec4a (0x42eaec)."),
    0x4527FE: (0x452815, "165ab772cb686edf", "(warrior, attacker), ret 8", "0x4525df(warrior, attacker, 281), the Mind Control hit. Called at 0x42ecfd (0x42eaec)."),
    0x452A38: (0x452AB9, "575356ca6750ff7a", "(warrior), ret 4",
               "A sprite of group 140 at the warrior's point, depth = the unit sprite's + 1 (0x7531 without one). No variable is written."),
    0x452AB9: (0x452B50, "af35e1621a52fc52", "a hit on a building (building, unit type), ret 8",
               "A sprite of group 140 at the building's point (+6, +7), depth 0x7531. No variable is written."),
    0x452B50: (0x452D33, "d71b86fbbac9a11a", "a unit is destroyed (warrior, quiet), ret 8",
               "By the unit's class: 2: explosion group 135, smoke 139, sound 0x1c; 3 and 5: 137, no smoke, 0x1c; 9: 138, no "
               "smoke, 0x32; 10: 136, no smoke, 0x1f; others: 134, smoke 139, 0x19. Unless quiet is set the explosion sprite "
               "is made with variable 0 = 0x440696() mod 3, the unit sprite's position and depth + 2, and the sound plays. "
               "The smoke sprite gets variable 1 = 5, the same position and depth + 1. Then the unit's own sprite: "
               "0x4218ad(sprite, 2, 1); class 10: script pointer = 0x4aea00; other classes: depth = depth / 100 x 100 + 51; "
               "speed +0x22 and +0x24 = 0."),
    0x452D33: (0x452DE5, "3c5b0ed8e847d2d0", "sprites for the units of a battle, no argument",
               "For every warrior of the battle 0x57e834 (list +0x58, next +0x30): group = the unit table's word +4, plus "
               "the owner's race unless the class is 9 or 10; unit type + 273 when 0x424132 says Juggernaut, else unit type "
               "+ 269 when 0x4240f3 says Berserk. The sprite is made at (0, 0), stored in warrior +0x24 and placed by "
               "0x4521dc(warrior, 0)."),
}
MAKER = 0x421790
# every call of the sprite maker: call -> (group pushed, or None when it is worked out; what the group is)
MAKER_CALLS = {
    0x44AC11: (None, "86 + race, the colonist figures (0x44ab43)"),
    0x44ADFA: (None, "a building's group: the building table's word +4 plus the square's byte +6, or the construction-site "
                     "group 0x449ed5 returns while the building's +0x14 is not 0; made only while 0x480b10 is 0 and the "
                     "square's flag byte +2 has bit 2. No variable is written; depth = the square's depth + 76"),
    0x451F1F: (0x67, "103, a road walker"),
    0x452503: (None, "282 to 292, the shots of unit types 5 to 14 and 24"),
    0x45257D: (None, "134 + kind, an explosion"),
    0x452611: (None, "the group argument of 0x4525df: 140 (0x42ed41), 279 (0x4527e7) or 281 (0x4527fe)"),
    0x452740: (0x116, "278, Mind Blast cast"),
    0x4527AF: (0x118, "280, Mind Control cast"),
    0x452A5B: (0x8C, "140"),
    0x452AE4: (0x8C, "140"),
    0x452C16: (None, "134 to 138, the explosion of a destroyed unit"),
    0x452C84: (None, "139, the smoke of a destroyed unit"),
    0x452DBF: (None, "a unit's group"),
}
# every call of 0x4218ad(sprite, value, restart): call -> (value pushed or None, what)
STATE_CALLS = {
    0x4215E3: (None, "an attached sprite whose variable 2 changed with its parent's: its own variable 0 again"),
    0x42D988: (1, "a warhead (0x42d7ae) in a watched battle (0x478f44 not 0) whose point (+0x19, +0x1a, thirds of a square) is within "
                  "a squared distance of 16 of its target point, while its variable 0 is 0"),
    0x44AC34: (1, "an unhappy colonist figure"),
    0x44AC40: (0, "a worker's colonist figure"),
    0x451FBD: (None, "a road walker: its facing"),
    0x45223F: (0, "a battle unit that is placed (not a warhead)"),
    0x452CC7: (2, "a destroyed unit"),
}
# every other instruction that writes a sprite field, with its bytes: address -> (bytes, field, value)
FIELD_WRITES = {
    0x4215D7: ("66894330", "+0x30", "the parent sprite's +0x30"),
    0x451F66: ("66897330", "+0x30", "a walker's facing"),
    0x451F9D: ("66894322", "+0x22", "a walker's x speed"), 0x451FA7: ("66894324", "+0x24", "a walker's y speed"),
    0x451FAD: ("66c743220000", "+0x22", "0"), 0x451FB3: ("66c743240000", "+0x24", "0"),
    0x452236: ("66897b30", "+0x30", "a battle unit's facing"),
    0x452257: ("c7433400ea4a00", "+0x34", "script 0x4aea00, a defense that is placed"),
    0x4522BC: ("66894322", "+0x22", "a battle unit's x speed"), 0x4522C5: ("66894324", "+0x24", "a battle unit's y speed"),
    0x4522D8: ("66c743220000", "+0x22", "0"), 0x4522DE: ("66c743240000", "+0x24", "0"),
    0x452310: ("6689481e", "+0x1e", "n x 2 (the routine nothing calls)"), 0x45231B: ("6689502a", "+0x2a", "n x 2 (the routine nothing calls)"),
    0x452491: ("66c7402c0100", "+0x2c", "1, a unit that fires with its own sprite"),
    0x45249B: ("6689702e", "+0x2e", "shots - 1"), 0x4524F6: ("66894230", "+0x30", "the facing toward the target"),
    0x45250D: ("6689702e", "+0x2e", "shots - 1, a shot sprite"), 0x452518: ("66895030", "+0x30", "the unit sprite's +0x30, a shot sprite"),
    0x45252F: ("66895032", "+0x32", "the unit sprite's number, a shot sprite"), 0x452533: ("66830810", "+0", "flag 0x10 set, a shot sprite"),
    0x452596: ("6689532c", "+0x2c", "random 0 to 2, an explosion"), 0x4525AD: ("6689432e", "+0x2e", "a delay from table 0x4a74f2, an explosion"),
    0x45264F: ("66894632", "+0x32", "the unit sprite's number, a hit"), 0x452653: ("66830e10", "+0", "flag 0x10 set, a hit"),
    0x45275C: ("66895032", "+0x32", "the unit sprite's number, group 278"), 0x452760: ("66830810", "+0", "flag 0x10 set, group 278"),
    0x4527CB: ("66895032", "+0x32", "the unit sprite's number, group 280"), 0x4527CF: ("66830810", "+0", "flag 0x10 set, group 280"),
    0x452C35: ("6689572c", "+0x2c", "random 0 to 2, the explosion of a destroyed unit"),
    0x452C3F: ("894706", "+6", "the unit sprite's x"), 0x452C48: ("89470a", "+0xa", "the unit sprite's y"),
    0x452C93: ("66c7402e0500", "+0x2e", "5, the smoke of a destroyed unit"),
    0x452C9F: ("895006", "+6", "the unit sprite's x"), 0x452CA8: ("89500a", "+0xa", "the unit sprite's y"),
    0x452CE2: ("c7403400ea4a00", "+0x34", "script 0x4aea00, a destroyed defense"),
    0x452D0C: ("66c740220000", "+0x22", "0, a destroyed unit"), 0x452D15: ("66c740240000", "+0x24", "0, a destroyed unit"),
}
NOT_CALLED = [0x4522FA, 0x42194A, 0x4219A0, 0x421562]
HIT_CALLS = {0x4525DF: [0x42ED41, 0x4527F5, 0x45280C], 0x4527E7: [0x42EC4A], 0x4527FE: [0x42ECFD]}
# what each script's variables hold for the sprites that run it
SCRIPT_USE = {
    0x4ADD22: "Building sprites (0x44ac60). No code writes a variable. Variable 0: the script's own random pick of where it "
              "enters its loop of frames 2 to 9.",
    0x4ADD54: "Building and construction-site sprites. No code writes a variable. Variable 0: the script's random pick of "
              "where it enters its loop, frames 2 up to 9 and back down to 3.",
    0x4ADD92: "Building sprites. No code writes a variable. Variable 0: the random entry point; variable 1: a random wait of "
              "5 to 30 at frame 2 and at frame 9 of the loop 2 up to 9 and back.",
    0x4ADDE8: "Construction-site sprites. No code writes a variable. As 0x4add92 with frames 2 to 13.",
    0x4ADE4E: "Building sprite (group 38). No code writes a variable. Loop of frames 2 to 9 with a random wait of 5 to 30 "
              "(variable 1) after frame 9; variable 0 is the random entry point.",
    0x4ADE8C: "Building sprites (groups 33 and 39). No code writes a variable. Loop of frames 2 to 9 with a random wait of 5 to "
              "30 (variable 1) after frame 2; variable 0 is the random entry point.",
    0x4ADECA: "The three defense buildings in the settlement view (groups 34 to 36). No code writes a variable. It starts on "
              "frame 7, 11, 15 or 3 at random. Then, again and again: variable 2 = a random frame 2 to 17, variable 1 = a "
              "random wait 0 to 7, and a random pick of 4 (variable 0): a pause of 5 to 30; a turn down to frame variable 2, "
              "one frame per step with the wait between (frames 2 to 17 wrap); the same turn up; or a second pick of 8: "
              "3 a pause, 2 a turn down, 2 a turn up and 1 the firing: a turn up to frame 8, then 1 to 5 shots (the sound "
              "word, frame 22, frame 8), a wait of 10.",
    0x4AE62A: "Road walkers (group 103). Variable 0 is the facing 0 to 7 set by 0x451f44: the script shows frame facing + 1 "
              "(frame 0 for facing 7), waits 50 and reads the variable again.",
    0x4AE6AE: "Group 281, the Mind Control hit (0x4527fe), attached to the hit unit's sprite: frames 0 to 7 again and again. The "
              "script never ends; the sprite goes when the unit's sprite is freed. No variable.",
    0x4AE6C4: "Groups 133, 278, 279 and 280: frames 0 to 7 once, then the sprite ends. No variable. 278 and 280 are made "
              "attached to the casting unit's sprite (0x452709, 0x452778) and 279 on the hit unit (0x4527e7); no call of "
              "the sprite maker can make group 133.",
    0x4AE6D6: "Group 140, the small hit effect: frames 0 to 3 once, then the sprite ends. No variable.",
    0x4AE6E0: "Groups 138 and 139: a wait of variable 1, frames 0 to 19, then the sprite ends. Variable 1 is 5 for the smoke "
              "139 and 0 for 138 (0x452b50).",
    0x4AE70E: "The explosions 134 to 137: a wait of variable 1 (from table 0x4a74f2 in 0x45254c, 0 in 0x452b50), then frames "
              "0 to 9, 10 to 19 or 20 to 29 by variable 0 (random 0 to 2, set by code), then the sprite ends.",
    0x4AE764: "The warheads 141 to 143 in a battle. Variable 0 is the state: 0 frames 0 to 3 again and again; 1 (set at "
              "0x42d988 near the target) frames 4 to 11, then 8 to 11 for ever; 2 (set when it is destroyed, 0x452b50) "
              "the sprite ends.",
    0x4AE79A: "Battle units with 9 frames. Variable 0 is the state set by code (0 placed, 1 firing, 2 destroyed), variable 2 "
              "the facing 0 to 7. States 0 and 1 show frame facing + 1 (frame 0 for facing 7) and read the variables again "
              "after the frame delay; state 2 shows frame 8 and waits 100 at a time for ever. Variable 1 is not read.",
    0x4AE81A: "Battle units with 8 frames. As 0x4ae79a, but state 2 ends the sprite.",
    0x4AE890: "Battle units with 41 frames. Variable 0 state, variable 2 facing, variable 1 the shots left after the first "
              "(set with state 1 at 0x45249b). State 0: the four walking frames of the facing (4 x (facing + 1) on, 0 to 3 "
              "for facing 7), then the variables are read again. State 1: the firing frame 34 + facing (33 for facing 7) "
              "and the first walking frame, repeated variable 1 more times, then the script sets variable 0 to 0. "
              "State 2: frame 32, waiting 100 at a time for ever.",
    0x4AEA00: "The defenses 34 to 36 in a battle; code puts it in place of their group's script (0x452257, 0x452ce2). "
              "Variable 0 state, 2 facing, 1 shots left. State 0: frame 2 x facing + 4 (2 for facing 7). State 1: frame 20 "
              "+ facing (19 for facing 7) and the state 0 frame, repeated variable 1 more times, then variable 0 = 0. "
              "State 2: frame 18, waiting 100 at a time for ever.",
    0x4AEB40: "The shot sprites 282 to 292, attached to the firing unit's sprite. Variable 2 is the unit's facing and "
              "variable 1 the shots less 1, both set at 0x45250d to 0x452518: frames facing + 1 and facing + 9 (0 and 8 "
              "for facing 7), repeated variable 1 more times; then the script sets variable 3 (+0x32) to -1 and ends. The "
              "-1 has no effect: the end word frees the record in the same step.",
}
# the seven colonist figure scripts: script -> (group, animations of a worker, animations of an unhappy colonist)
COLONIST_SCRIPTS = {0x4ADFD2: (86, 4, 2), 0x4AE0C0: (87, 4, 2), 0x4AE19C: (88, 3, 2), 0x4AE262: (89, 3, 2), 0x4AE326: (90, 3, 2),
                    0x4AE3E6: (91, 3, 2), 0x4AE4AA: (92, 4, 2)}
for _s, (_g, _w, _u) in COLONIST_SCRIPTS.items():
    SCRIPT_USE[_s] = ("Colonist figures of group %d (0x44ab43). Variable 0 is set by code: 0 for a worker, 1 for an unhappy "
                      "colonist; the script reads it before every animation. Variable 2 is the script's random pick of the "
                      "animation (%d for a worker, %d for an unhappy colonist); variable 1 its random wait of 0 to 20, "
                      "drawn before every animation and used after those that end with a wait." % (_g, _w, _u))
FLAG_8 = ("Flag bit 3 (8) comes from the group entries 86 to 92 and so sits on every colonist figure. Only 0x42194a(x, y) reads "
          "it: it returns the first sprite of the chain with bits 2 and 3 set whose rectangle holds the point. Nothing "
          "calls that routine and no relocated dword holds its address, so the flag does nothing. A colonist figure's "
          "address is kept nowhere (0x44ab43 only passes it to 0x4213ef and 0x4218ad), so only the routines that walk "
          "the chain 0x4bce88 reach it, and of those only 0x42194a tests bit 3.")


def pushes_back(exe, call, n):
    """The addresses of the last n pushes before a call, last push first. The call's routine is decoded from its
    start (a jump table is passed over by its relocated dwords); other instructions may lie between the pushes,
    but no call, jump or return; the script stops when the code does not read that way."""
    d, fx = exe.data, fixups(exe)
    a, ins = frame_start(exe, call), []
    while a < call:
        o = exe.off(a)
        ins.append(a)
        if d[o] == 0xFF and d[o + 1] == 0x24:                     # jmp d[reg*4 + table]
            a = struct.unpack_from("<I", d, o + 3)[0]
            while a in fx:
                a += 4
            continue
        a += ilen(d, o)
    if a != call:
        raise SystemExit("call %s: its routine does not decode up to it" % h(call))
    out = []
    for x in reversed(ins):
        o = exe.off(x)
        if 0x50 <= d[o] <= 0x57 or d[o] in (0x6A, 0x68) or (d[o] == 0xFF and (d[o + 1] >> 3) & 7 == 6):
            out.append(x)
            if len(out) == n:
                return out
        elif d[o] in (0xE8, 0xE9, 0xEB, 0xC2, 0xC3) or 0x70 <= d[o] <= 0x7F or (d[o] == 0x0F and 0x80 <= d[o + 1] <= 0x8F)                 or (d[o] == 0xFF and (d[o + 1] >> 3) & 7 in (2, 4)):
            break
    raise SystemExit("call %s: not %d pushes before it" % (h(call), n))


def script_users(exe, anim):
    fx = fixups(exe)
    routines = []
    for start, (end, want, name, text) in sorted(USER_ROUTINES.items()):
        got = anim_hash(exe, start, end)
        if got != want or exe.read(start, 3) != b"\x55\x8b\xec":
            raise SystemExit("routine %s to %s: hash %s, not the bytes that were read by hand" % (h(start), h(end), got))
        routines.append({"routine": h(start), "end": h(end), "sha256_first_16": got, "name": name, "sprites": text})
    va, _, raw, size = exe.secs[0]
    for t in NOT_CALLED:
        jumps = [o for o in range(raw, raw + size - 5) if exe.data[o] in (0xE8, 0xE9)
                 and va + o - raw + 5 + struct.unpack_from("<i", exe.data, o + 1)[0] == t]
        if jumps or [x for x in dword_hits(exe, t, t + 1) if x in fx]:
            raise SystemExit("routine %s is called, jumped to or held" % h(t))
    for t, want in HIT_CALLS.items():
        if sorted(calls_of(exe, t)) != want:
            raise SystemExit("calls of %s: %s" % (h(t), [h(c) for c in calls_of(exe, t)]))
    calls = sorted(calls_of(exe, MAKER))
    if calls != sorted(MAKER_CALLS):
        raise SystemExit("calls of the sprite maker: %s" % [h(c) for c in calls])
    makers = []
    for c in calls:
        group, what = MAKER_CALLS[c]
        p = pushes_back(exe, c, 4)                       # group, x, y, script: the script is pushed first
        if exe.read(p[3], 2) != b"\x6a\x00":
            raise SystemExit("sprite maker call %s: the script argument is not push 0" % h(c))
        b = exe.read(p[0], 5)
        got = b[1] if b[0] == 0x6A else struct.unpack_from("<I", b, 1)[0] if b[0] == 0x68 else None
        if got != group:
            raise SystemExit("sprite maker call %s: group push %s" % (h(c), got))
        makers.append({"call": h(c), "routine": h(frame_start(exe, c)), "group": what, "script_argument": 0})
    calls = sorted(calls_of(exe, 0x4218AD))
    if calls != sorted(STATE_CALLS):
        raise SystemExit("calls of 0x4218ad: %s" % [h(c) for c in calls])
    states = []
    for c in calls:
        value, what = STATE_CALLS[c]
        p = pushes_back(exe, c, 3)                       # sprite, value, restart
        b = exe.read(p[1], 2)
        if exe.read(p[2], 2) != b"\x6a\x01" or (b[1] if b[0] == 0x6A else None) != value:
            raise SystemExit("call %s of 0x4218ad: restart is not push 1 or the value differs" % h(c))
        states.append({"call": h(c), "routine": h(frame_start(exe, c)), "value": "worked out" if value is None else value,
                       "restart": 1, "for": what})
    writes = []
    for a, (want, field, value) in sorted(FIELD_WRITES.items()):
        if exe.read(a, len(want) // 2).hex() != want:
            raise SystemExit("field write %s: bytes %s" % (h(a), exe.read(a, len(want) // 2).hex()))
        writes.append({"at": h(a), "routine": h(frame_start(exe, a)), "field": field, "value": value})
    if struct.unpack("<15h", exe.read(0x4A74F2, 30)) != (0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 5, 6, 8, 10) or \
            u32(exe, 0x4A74E4) != 2 or u32(exe, 0x4A7320) != 1:
        raise SystemExit("the delay table 0x4a74f2 or the divisors 0x4a74e4, 0x4a7320")
    if sorted(SCRIPT_USE) != sorted(int(s["script"], 16) for s in anim["scripts"]):
        raise SystemExit("SCRIPT_USE does not name every script")
    blocks = {b["at"]: b["code"] for b in anim["blocks"]}
    for s, (g, w, u) in COLONIST_SCRIPTS.items():
        first = blocks[h(s)]
        t = [blocks[x][-1] for x in first[-1][2]]
        if first[0] != ["random", 1, 0, 20] or first[-1][:2] != ["switch", 0] or [x[1] for x in t] != [2, 2]                 or [len(x[2]) for x in t] != [w, u]:
            raise SystemExit("colonist script %s does not read as described" % h(s))
    for s in anim["scripts"]:
        s["use"] = SCRIPT_USE[int(s["script"], 16)]
    return {
        "found_by": "Every call of the sprite maker 0x421790 and of the state setter 0x4218ad (an E8 scan of the code), the "
                    "routines that hold them read whole, and the two routines that reach a sprite another way: the draw "
                    "routine 0x421569 and the unit code that reads the sprite pointer of a warrior record (+0x24).",
        "script_argument": "All %d calls of the sprite maker push 0 as the script, so a sprite always starts with its group's "
                           "script; only the two writes of 0x4aea00 put another script in place." % len(makers),
        "restart_argument": "All %d calls of 0x4218ad push 1 as restart: setting variable 0 always starts the group's script "
                            "again from its first word on the next tick." % len(states),
        "sprite_maker_calls": makers,
        "state_calls": states,
        "field_writes": writes,
        "fields_never_written": "+0x26 and +0x28 are written and read by nothing. The move delay +0x2a is written only by "
                                "0x4522fa, which nothing calls, so it is always 0 and a sprite with a speed moves every tick.",
        "flag_8": FLAG_8,
        "routines_nothing_calls": [h(t) for t in NOT_CALLED],
        "routines": routines,
    }


# --- every instruction that holds an address of the group table (session 95) -----------------------------------
# instruction -> (its bytes, which entry, which frame record; the routine is found by the script)
RACE = "the race (player byte +2) of "
TABLE_READERS = {
    0x4217B5: ("81c770944700", "the group argument (edi = 12 x group, then + 0x479470)", "the whole entry: flags, frame list, delay, script"),
    0x4218C9: ("8b149574944700", "the sprite's group (+2)", "none: it reads the entry's script, +4"),
    0x4245DD: ("8b1c8570944700", "86 + " + RACE + "the current player 0x47fa78", "frame 0 (happy) and frame 13 (list + 0xd0, unhappy)"),
    0x430B68: ("8b149570944700", "the unit table's word +8 + " + RACE + "the owner, the race left out for a unit of class 9 (unit table byte +0xb, "
                 "0x430b35); the forts 19-21 (class 10) would get it too, but no fort reaches 0x430b24: its callers 0x430bea, "
                 "0x434e59, 0x456c91 and 0x458caa take a world unit or a list row, world units are made only by 0x422656 (types "
                 "from a queue, the mercenary table 0x478268 and the Colonizer), the building unit lists hold types 1-18, 23 and "
                 "24 only, and forts exist only as battle records (0x42c024)", "frame = the unit table's byte +0xa; returns the record"),
    0x430C35: ("03053c954700", "entry 17, held directly (0x47953c)", "frame rank - 1 for rank 1 or 2 (0x4239d9 of the unit's word +0x28)"),
    0x430C8B: ("030548954700", "entry 18, held directly (0x479548)", "frame = the routine's third argument"),
    0x4315AC: ("a10c954700", "entry 13, held directly (0x47950c)", "worked out from the fourth argument v: 32 bytes x (v & 3) and 32 bytes x (v >> 2), with the bit (x x y x v) & 1 (rules spec W4)"),
    0x43171E: ("8b1495a4994700", "111 + " + RACE + "the territory's owner (base 0x4799a4 = entry 111)", "frame 12, 8, 4 or 0 for a colonist count above 2000, above 1000, above 300 or not (the territory's word +0x30 when the local player sees it at level 4, else +0x38)"),
    0x43176A: ("8b048550994700", "104 + " + RACE + "the territory's owner (base 0x479950 = entry 104)", "frame 16 (list + 0x100)"),
    0x4317B3: ("8b048550994700", "104 + " + RACE + "the territory's owner", "frame 20 (list + 0x140)"),
    0x4317FB: ("8b048578984700", "86 + " + RACE + "the territory's owner (base 0x479878 = entry 86)", "frame 0"),
    0x431870: ("a154954700", "entry 19, held directly (0x479554)", "frame 4 (list + 0x40)"),
    0x431975: ("a154954700", "entry 19, held directly", "frame 0"),
    0x4319AF: ("a154954700", "entry 19, held directly", "frame 1 (list + 0x10)"),
    0x4319EF: ("a154954700", "entry 19, held directly", "frame 2 (list + 0x20)"),
    0x431A32: ("a154954700", "entry 19, held directly", "frame 3 (list + 0x30)"),
    0x431B94: ("a154954700", "entry 19, held directly", "frame 4 (list + 0x40)"),
    0x432444: ("a10c954700", "entry 13, held directly", "as at 0x4315ac, from the fifth argument"),
    0x4327B9: ("a10c954700", "entry 13, held directly", "as at 0x4315ac, from the sixth argument"),
    0x432C3B: ("8b149550994700", "104 + " + RACE + "the territory's owner", "frame 12, 8, 4 or 0 for a colonist count above 2000, above 1000, above 300 or not (the territory's word +0x30 when the local player sees it at level 4, else +0x38)"),
    0x432C84: ("8b048550994700", "104 + " + RACE + "the territory's owner", "frame 16 (list + 0x100)"),
    0x432CC7: ("8b048550994700", "104 + " + RACE + "the territory's owner", "frame 20 (list + 0x140)"),
    0x432D0F: ("8b048578984700", "86 + " + RACE + "the territory's owner", "frame 0"),
    0x432D80: ("a154954700", "entry 19, held directly", "frame 4 (list + 0x40)"),
    0x433AF5: ("a130954700", "entry 16, held directly (0x479530)", "frame 0, the picture on the pointer for Demolish Building"),
    0x433F5A: ("8b048578984700", "86 + " + RACE + "the shown territory's owner", "frame 0, the picture on the pointer"),
    0x434CC1: ("8b048578984700", "86 + " + RACE + "the pressed territory's owner", "frame 0, the picture on the pointer"),
    0x43607A: ("8b048570944700", "the building table's word +4 of building n, plus " + RACE + "the current player for buildings 1, 2, 3, 22 and 33", "frame 0, the picture on the pointer"),
    0x449FB3: ("8b048570944700", "the construction-site group 0x449ed5 returns", "frame 0, or frame 1 when the square's flag byte +2 has bits 2 and 1; the routine falls back when that frame is not loaded"),
    0x449FFA: ("8b048570944700", "the building table's word +4 + the square's byte +6", "frame 0, or frame 1 when the square's flag byte +2 has bit 2; the routine falls back when that frame is not loaded"),
    0x44A2EC: ("8b048570944700", "the group in edx: 101 or 102 (ground features, trees), not read when it is -1", "frame = the routine's local frame number"),
    0x44A304: ("8b048570944700", "the same group", "frame 0, taken when the frame above is not loaded"),
    0x44A50C: ("8b149570944700", "the replay state 0x42f731 returns, shifted right by 1, when that is not 0 or -1 and the state's bit 0 is set", "frame 0"),
    0x44A527: ("8b149570944700", "99 when the building table's byte +9 is 1, else 100: the same state with bit 0 clear", "frame 0, the rubble"),
    0x44A575: ("8b0c8d70944700", "the building table's word +4 + the replay square's byte +0x19", "for a state of 0 or -1. A defense (family byte +7 = 14): frame 1 for state 0 with bit 0 set, 0 for -1 with bit 0 set, 18 with bit 0 clear; any other building: frame 0 with bit 0 set, 10 with it clear"),
    0x44A59A: ("8b149570944700", "the same group", "frame 0, taken when the frame above is not loaded or is 0 x 0"),
    0x44B6D5: ("8b3c8550994700", "104 + " + RACE + "each player 0 to 6 that 0x42f6c7 passes, for marker kind 2", "frame 20 (list + 0x140)"),
    0x44B705: ("8b3c8550994700", "104 + " + RACE + "the territory's owner, for marker kind 3", "frame 20 (list + 0x140)"),
    0x44C913: ("8b048570944700", "the group argument", "every record of the list: the unload routine clears the picture pointers"),
    0x44C961: ("ff348570944700", "the group argument", "the whole list, handed to 0x44c92f (the bytes of a list)"),
    0x44CB50: ("ff348570944700", "each group of the phase list (d[esi + 4 x i])", "the whole list, handed to the reader 0x44c971"),
    0x44CC2C: ("8b048570944700", "each group of the phase list", "the list from its second record (list + 0x10), handed to 0x44c92f"),
    0x44CCEC: ("ff348570944700", "each group of the phase list", "the whole list, handed to 0x44c971"),
    0x44CD09: ("ff348570944700", "each group of the phase list", "the whole list, handed to 0x44c9e3"),
    0x44CEE5: ("ff348570944700", "each group of the list in the first argument", "the whole list, handed to 0x44c971"),
    0x44D1A0: ("8b348570944700", "the second argument; a negative one is its absolute value + " + RACE + "the current player", "frame = the third argument, a negative one its absolute value + that race"),
    0x458694: ("8b1c8578984700", "86 + " + RACE + "the player in eax", "frame 0, then frame 13 (list + 0xd0)"),
}
LEA_X3 = {0x40: "eax", 0x49: "ecx", 0x52: "edx", 0x5B: "ebx", 0x76: "esi", 0x7F: "edi"}      # lea r,[r+r*2]: 8d xx <byte>


def table_readers(exe):
    """Every relocated dword whose value lies in the group table must be the last dword of a listed instruction."""
    fx = fixups(exe)
    cells = sorted(x for x in dword_hits(exe, GROUP_TABLE, TABLE_END) if x in fx)
    want = {a + len(v[0]) // 2 - 4: a for a, v in TABLE_READERS.items()}
    if cells != sorted(want):
        raise SystemExit("holders of group table addresses: %s not listed, %s not found" % (
            [h(x) for x in cells if x not in want], [h(x) for x in want if x not in cells]))
    out, direct = [], {}
    for a, (code, entry, frame) in sorted(TABLE_READERS.items()):
        b = bytes.fromhex(code)
        if exe.read(a, len(b)) != b:
            raise SystemExit("group table reader %s: bytes %s" % (h(a), exe.read(a, len(b)).hex()))
        base = u32(exe, a + len(b) - 4)
        g, off = divmod(base - GROUP_TABLE, 12)
        scaled = b[1] & 7 == 4 and b[0] in (0x8B, 0xFF) and b[2] >> 6 == 2 and b[2] & 7 == 5      # [reg*4 + disp32]
        if scaled:
            # the index register holds 3 x n: the lea reg,[reg+reg*2] right before the instruction
            idx = (b[2] >> 3) & 7
            back = exe.read(a - 3, 3)
            if not (back[0] == 0x8D and back[2] in LEA_X3 and (back[1] >> 3) & 7 == idx):
                raise SystemExit("group table reader %s: no lea reg,[reg+reg*2] before it" % h(a))
            form = "d[12 x n + %s]" % h(base)
        elif b[0] == 0x81:
            form = "12 x n + %s" % h(base)
        else:
            form = "d[%s]" % h(base)
            direct.setdefault(g, []).append(h(a))
        out.append({"instruction": h(a), "routine": h(frame_start(exe, a)), "form": form, "base_entry": g, "field": "+%d" % off,
                    "entry": entry, "frame": frame})
    return {
        "found_by": "The relocation table: every relocated dword whose value lies in the group table 0x479470 to 0x47a22c. All %d "
                    "are in code; no data holds an address of the table. The script stops on a holder that is not listed "
                    "here or whose instruction bytes differ." % len(cells),
        "forms": "d[12 x n + base]: a register holds 3 x n (lea reg,[reg+reg*2] right before) and is scaled by 4; base is the "
                 "table itself or the entry of a first group (86, 104, 111), so n is a group or a race. d[base]: one entry's "
                 "frame list read directly. Nothing checks n against the table's size except the sprite maker 0x421790.",
        "entries_read_directly": {str(g): v for g, v in sorted(direct.items())},
        "routines": len({x["routine"] for x in out}),
        "readers": out,
    }


# --- the data tables that hold a frame record's address, and the toolbar picture tables (session 96) -----------
HELP = (0x47D9A0, 216, 28)           # the help tree of dialog 10300 (strings.json, tables/help_tree): picture pointer at +8
HELP_CODE = (0x43B318, 0x43BA69)     # InitHelp, the picture routines, the display, the procedure and the opener of Help
HELP_ENTRY_CELL = 0x4DCEC4           # the entry on display
HELP_TECH_TOPIC = 0x47F028           # topic 3 (entry 206), whose children InitHelp strips of their pictures
SMALL_LIST = (0x47FB8C, 52)          # the lists Force Small Sprites cuts down to their first frame
PLANET_TABLE = (0x4AF448, 5)
RACE_STILLS = (0x47A868, 7)
TERRAIN_COLORS = ["Earth like", "Tropical", "Martian", "Icy", "Dry"]
TOOLBAR_LISTS = {0x480C84: "world view", 0x4810A4: "settlement view", 0x4814F4: "battle view"}

# instruction -> (its bytes, what it does); every instruction of the Help code with an operand [register + 8]
HELP_PICTURE = {
    0x43B38B: ("89749308", "InitHelp 0x43b318 stores 0 in the picture pointer of child n of topic 3 (0x47f028, Technologies), n from 0 "
                           "below the topic's child count, when Small Spr. (0x47fa80) is set"),
    0x43B460: ("8b4308", "0x43b40e, entry with children: the entry's own picture"),
    0x43B46D: ("8b5c9108", "0x43b40e, entry with children: the picture of child n (the list's selection)"),
    0x43B476: ("8b4008", "0x43b40e, entry without children: the picture of its parent (+0x12)"),
    0x43B480: ("8b5c9308", "0x43b40e, entry without children: the picture of the entry 28 x n bytes after it"),
}
# instruction -> (bytes, table, sentence)
DATA_TABLE_READERS = {
    0x442D67: ("8b04958cfb4700", 0x47FB8C, "list n, n from 0 to 51 (cmp edx,0x34 at 0x442d8a)"),
    0x45ECD7: ("8b048548f44a00", 0x4AF448, "the list of Terrain Color d[0x57f80c], then + 0x20: record 2 (Large), when Small Spr. "
                                            "(0x47fa80) is 0"),
    0x45ECE8: ("8b048548f44a00", 0x4AF448, "the list of Terrain Color d[0x57f80c], record 0 (Small), when Small Spr. is set"),
    0x436E66: ("ff348568a84700", 0x47A868, "the list of the local player's race (byte +2 of the player record d[0x47fa78]), pushed "
                                            "for the still routine 0x43ca91"),
}
# (start, end): (hash, what the bytes do)
RECORD_HASHES = {
    (0x43B318, 0x43B39B): ("5ffca99c2b54f5fc", "InitHelp, called once at 0x443081 (it has no frame of its own): stores each topic's "
                           "and each topic child's place (+0x18); then, when Small Spr. (0x47fa80) is set, the picture pointers of "
                           "topic 3's children become 0."),
    (0x43B39B, 0x43B40E): ("f77c9e9ca4b5de2c", "0x43b39b(record): reads width x height bytes at the record's file offset (+0xc) from "
                           "SPRITELG.DAT (0x4406c7, name 0x47d988) into the buffer 0x4e11a8 and draws them with 0x43a60f in mode 0 "
                           "(pixel 0 is left out) at ((148 - width) / 2, (148 - height) / 2) of the current surface, the halves "
                           "rounded toward 0. It does not use the record's picture pointer or its hot spot."),
    (0x43B40E, 0x43B4D7): ("388cfe80ed2cb297", "0x43b40e(entry, n): the Help painting. Nothing is drawn when the painting window "
                           "0x4dcec0 or its surface (window long 0xc) is missing. The surface is filled with 0 (0x43a565); then the "
                           "first picture, when it is not 0; then, when the second picture is not 0, group 101 frame 0 (0x488efc) "
                           "and the second picture, all three with 0x43b39b; then 0x43a1b8 and InvalidateRect."),
    (0x44C180, 0x44C1EF): ("f2b9cffff7b5ca4f", "0x44c180(toolbar list): for every record of the list (48 bytes; the list ends at a "
                           "record whose kind, word +8, is 0) whose icon frame (word +0xa) is not -1: picture (+0x18) = the picture "
                           "pointer (+8) of that frame's record in group 4 when the bar is 32 high (d[0x577f8c] == 0x20), else in "
                           "group 5; when that pointer is 0, the picture pointer of frame 0. Then it stores the list in 0x4816d4 "
                           "and lays the bar out (0x44bf9e; in the tutorial 0x44c7a0(999))."),
    (0x43BE42, 0x43BE88): ("a428268ad73e3f4b", "0x43be42(view): 1 the world list 0x480c84 and 0x43bb8c, 2 the settlement list "
                           "0x4810a4 and 0x43ba6c, 3 the battle list 0x4814f4 and 0x43bc64; another value does nothing. The only "
                           "three calls of 0x44c180."),
    (0x442D5C, 0x442DA3): ("eb458cdbcfe46a54", "End of the start-up routine 0x442c84: when Force Small Sprites (0x47fac8) is set, "
                           "for each of the 52 lists the records from the second on get width 0 and height 0, up to the list's "
                           "closing record; frame 0 is not touched. Then Small Spr. (0x47fa80) = 1 when the width of group 31 "
                           "frame 1 (0x489d10) is 0."),
    (0x45ECC9, 0x45ED01): ("24644b83b257bfdc", "World Creation 9750, WM_DRAWITEM of procedure 0x45ec40: draws the planet painting "
                           "with 0x43acea."),
    (0x436E4D, 0x436E72): ("025a0abad3d739bf", "Game-end handler 0x436d06, message 94: the still of the local player's race with "
                           "the colour table d[0x47a884 + 4 x race] and 45000 (0x43ca91)."),
}


def _mem8(d, o):
    """The 8-bit displacement of the instruction at file offset o when its operand is [register (+ index) + disp8], else None."""
    from dialogs import _PFX, _MRM, _MRM_I8, _MRM_IZ, _0F_MRM
    while d[o] in _PFX:
        o += 1
    op = d[o]
    o += 1
    if op == 0x0F:
        if d[o] not in _0F_MRM and d[o] not in (0xA4, 0xAC, 0xBA):
            return None
        o += 1
    elif op not in _MRM and op not in _MRM_I8 and op not in _MRM_IZ and op not in (0xF6, 0xF7):
        return None
    mod, rm = d[o] >> 6, d[o] & 7
    if mod != 1:
        return None
    if rm == 4:
        return d[o + 2]
    return None if rm == 5 else d[o + 1]         # [ebp + n] is an argument or a local


def record_tables(exe, lists, holders, group_of):
    fx = fixups(exe)
    starts = [l[0] for l in lists]
    count = {l[0]: len(l[1]) for l in lists}

    def where(x):
        v = u32(exe, x)
        if x not in fx or not RECORDS[0] <= v < RECORDS[1]:
            raise SystemExit("cell %s: %s is not a relocated frame record address" % (h(x), h(v)))
        s = starts[bisect.bisect_right(starts, v) - 1]
        f, fld = divmod(v - s, 16)
        if fld or f >= count[s]:
            raise SystemExit("cell %s: %s is not the start of a frame record" % (h(x), h(v)))
        return s, f

    def label(s):
        return "group %d" % group_of[s] if s in group_of else "list " + h(s)

    for (a, b), (want, _) in RECORD_HASHES.items():
        if anim_hash(exe, a, b) != want:
            raise SystemExit("bytes %s to %s: hash %s" % (h(a), h(b), anim_hash(exe, a, b)))
    for a, (code, _) in list(HELP_PICTURE.items()) + [(k, v[:2]) for k, v in DATA_TABLE_READERS.items()]:
        if exe.read(a, len(code) // 2).hex() != code:
            raise SystemExit("instruction %s: bytes %s" % (h(a), exe.read(a, len(code) // 2).hex()))
    in_data = sorted(x for hs in holders.values() for x, _, _ in hs if not in_code(exe, x) and not GROUP_TABLE <= x < TABLE_END)
    claimed = []

    # 1. the help tree
    base, n, size = HELP
    rows, zero, used = [], 0, collections.Counter()
    for i in range(n):
        a = base + size * i
        if u32(exe, a + 8) == 0:
            if a + 8 in fx:
                raise SystemExit("help entry %d: relocated 0" % i)
            zero += 1
            continue
        s, f = where(a + 8)
        claimed.append(a + 8)
        used[label(s)] += 1
        rows.append([i, struct.unpack("<h", exe.read(a, 2))[0], label(s), f])
    # every instruction of the Help code with an operand [register + 8] is one of HELP_PICTURE
    d, a, found = exe.data, HELP_CODE[0], []
    while a < HELP_CODE[1]:
        o = exe.off(a)
        if _mem8(d, o) == 8:
            found.append(a)
        a += ilen(d, o)
    if a != HELP_CODE[1] or found != sorted(HELP_PICTURE):
        raise SystemExit("Help code: [register + 8] at %s" % [h(x) for x in found])
    cell = sorted(x for x in dword_hits(exe, HELP_ENTRY_CELL, HELP_ENTRY_CELL + 1) if x in fx)
    if not cell or not all(HELP_CODE[0] <= x < HELP_CODE[1] for x in cell):
        raise SystemExit("help entry cell: held outside the Help code")
    code = sorted(x for x in dword_hits(exe, base, base + n * size) if x in fx and in_code(exe, x))
    if not all(HELP_CODE[0] <= x < HELP_CODE[1] for x in code):
        raise SystemExit("help tree: held outside the Help code at %s" % [h(x) for x in code])
    tech_kids, tech_n = u32(exe, HELP_TECH_TOPIC + 0xE), struct.unpack("<h", exe.read(HELP_TECH_TOPIC + 0x16, 2))[0]
    first = (tech_kids - base) // size
    stripped = [r for r in rows if first <= r[0] < first + tech_n]
    kept = [r for r in rows if r[0] >= first + tech_n and u32(exe, base + size * r[0] + 0x12) == HELP_TECH_TOPIC]
    help_table = {
        "name": "Help tree pictures",
        "address": h(base), "shape": "%d records of %d bytes; the picture pointer is the dword at +8" % (n, size),
        "see": "strings.json, tables/help_tree, for the other fields; index is the entry's number there",
        "pictures": len(rows), "entries_without_picture": zero,
        "lists_named": dict(sorted(used.items(), key=lambda kv: (kv[0][0] != "g", int(kv[0].split()[1], 0)))),
        "found_by": "Every instruction of the Help code %s to %s whose operand is [register + 8] with a register other than ebp "
                    "(the code decoded from end to end); the cell of the entry on display, %s, and every address of the tree "
                    "are held only inside that code, and the routines that use the pointer are checked by a hash."
                    % (h(HELP_CODE[0]), h(HELP_CODE[1]), h(HELP_ENTRY_CELL)),
        "instructions": [{"instruction": h(a), "what": w} for a, (_, w) in sorted(HELP_PICTURE.items())],
        "small_sprites": {
            "topic": "entry %d (%s), children %d to %d" % ((HELP_TECH_TOPIC - base) // size, h(HELP_TECH_TOPIC), first, first + tech_n - 1),
            "pictures_set_to_0": len(stripped),
            "note": "With Small Spr. set, InitHelp leaves the %d technology entries of the Help without a painting; the "
                    "topic's own picture and every other entry keep theirs. %s"
                    % (len(stripped), "Entry %d names the topic as its parent but lies past the topic's child count, so its "
                       "pointer stays." % kept[0][0] if len(kept) == 1 else ""),
        },
        "columns": ["entry", "name (string number, word +0)", "list", "frame"],
        "entries": rows,
    }

    # 2. the lists Force Small Sprites cuts down
    base, n = SMALL_LIST
    cut, frames_cut = [], 0
    for i in range(n):
        s, f = where(base + 4 * i)
        if f:
            raise SystemExit("small-sprite list %d: not a list's first record" % i)
        claimed.append(base + 4 * i)
        cut.append([i, label(s), count[s] - 1])
        frames_cut += count[s] - 1
    if base + 4 * n in fx and RECORDS[0] <= u32(exe, base + 4 * n) < RECORDS[1]:
        raise SystemExit("small-sprite list: a 53rd pointer")
    cut_groups = sorted(int(c[1].split()[1]) for c in cut if c[1].startswith("group"))
    cut_lists = [c[1].split()[1] for c in cut if c[1].startswith("list")]
    small = {
        "name": "Lists cut down by Force Small Sprites",
        "address": h(base), "shape": "%d pointers, each to the first record of a frame list" % n,
        "group_lists": len(cut_groups), "groups": cut_groups, "other_lists": cut_lists,
        "frames_emptied": frames_cut,
        "note": "The routine walks each list from its second record and stores width 0 and height 0 until it meets a record "
                "whose width is 0, so frame 0 of every list stays and the list's second record now reads as a closing record. "
                "Of the planet painting lists 0x484b4c (Tropical) is not in the table; its reader takes record 0 when Small "
                "Spr. is set, so nothing shows the difference.",
        "columns": ["index", "list", "frames emptied (the list's frames less one)"],
        "entries": cut,
    }

    # 3. planet paintings by Terrain Color, 4. race stills of the game end
    def pointer_table(spec, name, index, note):
        base, n = spec
        out = []
        for i in range(n):
            s, f = where(base + 4 * i)
            if f:
                raise SystemExit("%s %d: not a list's first record" % (name, i))
            claimed.append(base + 4 * i)
            out.append([i, index[i], h(s)])
        return {"name": name, "address": h(base), "shape": "%d pointers, each to the first record of a frame list" % n,
                "note": note, "columns": ["index", "meaning", "list"], "entries": out}

    planet = pointer_table(PLANET_TABLE, "Planet painting lists by Terrain Color", TERRAIN_COLORS,
                           "Index = Terrain Color d[0x57f80c] of World Creation 9750. The dialog shows record 2 (Large) of the "
                           "list, or record 0 (Small) when Small Spr. is set.")
    race = pointer_table(RACE_STILLS, "Race stills of the game end", RACES,
                         "Index = race. Seven pointers to colour tables follow at 0x47a884 (palette.csv).")

    tables = [help_table, small, planet, race]
    for t in tables:
        t["readers"] = []
    for a, (code, tb, what) in sorted(DATA_TABLE_READERS.items()):
        t = [t for t in tables if t["address"] == h(tb)][0]
        t["readers"].append({"instruction": h(a), "routine": h(frame_start(exe, a)), "what": what})
    for t in tables[1:]:
        lo = int(t["address"], 16)
        hi = lo + 4 * len(t["entries"])
        got = sorted(x for x in dword_hits(exe, lo, hi) if x in fx)
        want = sorted(a + len(v[0]) // 2 - 4 for a, v in DATA_TABLE_READERS.items() if v[1] == lo)
        if got != want:
            raise SystemExit("table %s: held at %s" % (h(lo), [h(x) for x in got]))
    del help_table["readers"]
    if sorted(claimed) != in_data:
        raise SystemExit("data cells that hold a frame record address outside the four tables: %s"
                         % [h(x) for x in in_data if x not in claimed])

    # the toolbar picture tables: the frame lists of groups 4 and 5
    g4, g5 = [s for s, g in group_of.items() if g == 4][0], [s for s, g in group_of.items() if g == 5][0]
    if exe.read(0x44C190, 5) != b"\xb9" + struct.pack("<I", g4) or exe.read(0x44C197, 5) != b"\xb9" + struct.pack("<I", g5):
        raise SystemExit("toolbar picture tables")
    calls = sorted(c for c in calls_of(exe, 0x44C180))
    if calls != [0x43BE58, 0x43BE69, 0x43BE7A]:
        raise SystemExit("calls of 0x44c180: %s" % [h(c) for c in calls])
    bars, seen = [], set()
    for lst, view in sorted(TOOLBAR_LISTS.items()):
        if exe.read(calls[len(bars)] - 5, 5) != b"\x68" + struct.pack("<I", lst):
            raise SystemExit("toolbar list %s: not pushed before its call" % h(lst))
        a, recs = lst, []
        while struct.unpack("<h", exe.read(a + 8, 2))[0]:
            ident, kind, frame = struct.unpack("<hhh", exe.read(a + 6, 6))
            if u32(exe, a + 0x18) or a + 0x18 in fx:
                raise SystemExit("toolbar record %s: picture pointer filled in the file" % h(a))
            if frame != -1:
                if not 0 <= frame < min(count[g4], count[g5]) or kind != 3:
                    raise SystemExit("toolbar record %s: frame %d" % (h(a), frame))
                recs.append([(a - lst) // 0x30, ident, frame])
                seen.add(frame)
            a += 0x30
        bars.append({"list": h(lst), "view": view, "records_before_the_end_record": (a - lst) // 0x30, "columns": ["record", "id (word +6)", "icon frame"],
                     "buttons": recs})
    small_sz = [list(struct.unpack("<HH", exe.read(g4 + 16 * f + 4, 4))) for f in range(count[g4])]
    large_sz = [list(struct.unpack("<HH", exe.read(g5 + 16 * f + 4, 4))) for f in range(count[g5])]
    unused = [f for f in range(count[g4]) if f not in seen]
    toolbar = {
        "tables": {"bar 32 high (d[0x577f8c] == 0x20)": "group 4, %s" % h(g4), "any other bar height": "group 5, %s" % h(g5)},
        "reader": "0x44c180",
        "calls": [h(c) for c in calls],
        "how": "The table is the group's frame list itself: the routine takes the picture pointer (+8) of record 16 x frame, "
               "which the loader has filled, so a button's picture is the frame's pixels and its hot spot is not used here. "
               "The lists' help entry, name, id and kind are in strings.json (tables.name_tables.toolbar_names), and the routine (+0x2c) of most buttons is in menus_keys.json (routine_addresses_stored_at, replay_routines); every whole record, with the flags (+0xc) and the widths in units (+0xe), is in menus_keys.json (toolbars).",
        "frames_no_button_names": unused,
        "sizes_of_those_frames": {"group 4": [small_sz[f] for f in unused], "group 5": [large_sz[f] for f in unused]},
        "lists": bars,
    }
    return {
        "found_by": "The relocation table: of the dwords that hold an address inside the run of frame records, %d are in data "
                    "outside the group table. All of them lie in the four tables below; the script stops on one that does "
                    "not, on a table address held by an instruction not listed, and on a change in the bytes of a reader."
                    % len(in_data),
        "routines": [{"bytes": "%s to %s" % (h(a), h(b)), "sha256_16": v[0], "what": v[1]} for (a, b), v in sorted(RECORD_HASHES.items())],
        "tables": tables,
        "toolbar_pictures": toolbar,
    }


# --- the loaders, the phase lists and every read of SPRITELG.DAT (session 97)
# start: (end, hash, the E8 calls of the routine, what it does). Hand-read in sessions 94 and 96; the script stops when a hash,
# a list of calls or a holder differs (no relocated dword holds any of these routines).
LOAD_ROUTINES = {
    0x44C8F0: (0x44C92F, "1b3ae2a76760a7e5", [0x44CBC6, 0x44CD85, 0x44CE05],
               "0x44c8f0(group): clears the group's loaded bit and sets the picture pointer (+8) of each of its records to 0, "
               "up to the first record of width 0."),
    0x44C92F: (0x44C958, "da24998399f690af", [0x44C968, 0x44CC37], "0x44c92f(list): the sum of width x height of its records up to "
               "the first of width 0."),
    0x44C958: (0x44C971, "38dbef4fbc85c1e6", [0x44CE86, 0x44CF81], "0x44c958(group): 0x44c92f for the group's list."),
    0x44C971: (0x44C9E3, "8ae7ebd47b86c0f2", [0x44CB5A, 0x44CCF4, 0x44CEED],
               "0x44c971(file, list, memory): for each record up to the first of width 0: SetFilePointer to the record's +0xc, "
               "ReadFile width x height bytes into memory, picture pointer (+8) = memory, memory += the size; returns the bytes "
               "read, 0 when a seek or a read falls short."),
    0x44C9E3: (0x44CA5E, "096d7b78df5b8e4a", [0x44CD11],
               "0x44c9e3(file, list, memory): 0 when the first record's width is 0; else SetFilePointer and ReadFile with the "
               "SECOND record's +0xc and width x height (ebx = list + 0x10 at 0x44c9fa), the FIRST record's picture pointer = "
               "memory (0x44ca40) and the picture pointers of the records from the second on = 0; returns the second record's size."),
    0x44CA5E: (0x44CAD7, "327e7be618d40915", [0x44CBA2, 0x44CD62],
               "0x44ca5e(memory, group array, count): puts a block into the ring 0x5780c8 (0x800 entries of 12 bytes; 0x497774 the "
               "next to write, 0x497770 the oldest); 0, with the write index stepped back, when the ring is full, else 1."),
    0x44CAD7: (0x44CBDB, "aa0852935713b1ab", [0x44CFC1],
               "0x44cad7(memory, out array, groups, n): CreateFileA(0x497778 SPRITELG.DAT, GENERIC_READ, 0, 0, OPEN_EXISTING, "
               "0x80, -1); for each group whose loaded bit is clear: 0x44c971, memory += the bytes, 0 bytes -> fail; the group "
               "into the out array; its bit set. CloseHandle and 0x44ca5e(memory, out array, count). Fail: CloseHandle, "
               "0x44c8f0 for the groups done, 0."),
    0x44CBDB: (0x44CDA3, "2d68380aab17d2ee", [0x44CFED],
               "0x44cbdb(groups, n, bytes), when the whole phase does not fit: k from n - 1 down to 1: when group k's bit is clear, "
               "bytes -= its size without frame 0 (0x44c92f from its second record) and an allocation of bytes + 4 n is tried "
               "('P Sprite' 0x497785); the first that succeeds ends the loop, none -> 0. Then for every group i with a clear bit: "
               "i < k -> 0x44c971, else 0x44c9e3; a failure frees everything read and returns 0; else 0x44ca5e and 1. The room "
               "kept for a cut group is its frame 0's size, but 0x44c9e3 reads frame 1's bytes (frame 1's size) and gives them "
               "to record 0."),
    0x44CDA3: (0x44CDB9, "15f4dd535246563d", [0x43BE8B], "0x44cda3: 0x44ce34, then both ring indexes 0."),
    0x44CDB9: (0x44CE22, "459a78f1526442b3", [0x44CE27, 0x44CFD9],
               "0x44cdb9(x): 0 when the ring is empty; else frees the oldest block (0x44c8f0 for each group of its array, "
               "0x41f260 the memory) and returns 1."),
    0x44CE22: (0x44CE34, "f6f2da3e3dd17790", [0x435899, 0x4358F9, 0x44CE39, 0x44CFFE], "0x44ce22: 0x44cdb9(1) until it returns 0 "
               "(the Combat Report 0x4357dc calls it before and after its replay)."),
    0x44CE34: (0x44CE6C, "2daaad253ab24061", [0x440FE9, 0x44CDA6, 0x44CE72],
               "0x44ce34: 0x44ce22, frees the start-up block d[0x49776c] and sets it 0, then calls the fill routine 0x45f34c "
               "(dst, byte, count) as (0x577fa0, 0x4a, 0) at 0x44ce62: it fills 0 bytes, so the loaded bits are never cleared "
               "there (the phase builders call the same routine as (flags, 0, 0x494))."),
    0x44CE6C: (0x44CF46, "1bb8eb1d0e773a6e", [0x43BEAB],
               "0x44ce6c(groups, n): 0x44ce34; one allocation of the sum of 0x44c958 ('G Sprite' 0x49778e) into d[0x49776c]; "
               "for each group, without a bit test: CreateFileA, 0x44c971, CloseHandle, bit set. Fail: free, d[0x49776c] = 0, 0."),
    0x44CF46: (0x44CFF9, "58b2b4d5a39c94ce", [0x43BB74, 0x43BC4C, 0x43BE29, 0x44D009],
               "0x44cf46(groups, n), the phase loader: bytes = the sum of 0x44c958 over the groups whose bit is clear; 0 -> 1. "
               "memory = 'Phase Sprite' 0x497797 of 4 n + bytes; 0x44cad7 -> 1. Else free it and 0x44cdb9(1): a block freed -> "
               "again from the start; none left -> 0x44cbdb(groups, n, bytes)."),
    0x44CFF9: (0x44D018, "c6c73ffa2181c8f0", [], "0x44cff9(groups, n): 0x44ce22 then 0x44cf46; nothing calls it."),
    0x44D167: (0x44D2CF, "ff31c89b55cf50e1", [0x4366B6, 0x436A54, 0x44D3A1],
               "0x44d167(window, group, frame): a negative group or frame is its absolute value + the local player's race; uses "
               "the record's picture pointer when it is loaded, else reads width x height bytes at its +0xc with 0x4406c7 "
               "(0x499e44) into 0x4e11a8."),
    0x43BA6C: (0x43BB8C, "8e6c17bec34a747c", [0x4358D8, 0x435922, 0x43BE6E, 0x443153], "Settlement phase list (failure text 0x47f1e0)."),
    0x43BB8C: (0x43BC64, "ccf77899e4cf76a7", [0x4358D3, 0x43591D, 0x43BE5D], "World phase list (failure text 0x47f209)."),
    0x43BC64: (0x43BE42, "1c8fc542dd1ca829", [0x43BE7F], "Battle phase list (failure text 0x47f22f); nothing when d[0x57e834] is 0."),
    0x43BE88: (0x43BF04, "32ac58594602a466", [0x438725, 0x442FF9, 0x443092],
               "Start-up sprites: 0x44cda3; d[0x47f140] = 4 when the bar height d[0x577f8c] is 0x20, else 5 (0x43bea0, 0x43bea7); "
               "0x44ce6c(0x47f140, 21); failure 0x430287('Could not load global sprites.' 0x47f254)."),
    0x4406C7: (0x440730, "76f1c4893a7e0b29", [0x424291, 0x43AAA1, 0x43AD26, 0x43B3BF, 0x43CA12, 0x44B614, 0x44D1DD, 0x4547FC],
               "0x4406c7(name, buffer, offset, size): _lopen, _llseek to offset, _lread size bytes, _lclose."),
    0x4240F3: (0x424132, "1cefa64a8fd0cc08", [0x423C01, 0x423C5D, 0x423D9C, 0x42BBA8, 0x43BD63, 0x452828, 0x452DA6],
               "Berserk (Formulas 8): w[0x4b877a + 2 x race] of the owner when the unit's order (+9) is 1 and its class is 1, else 0."),
    0x424132: (0x424174, "65621aeeeade80bf", [0x423C22, 0x423C67, 0x423DA6, 0x423EE4, 0x423F79, 0x423FE4, 0x42D5FA, 0x42DAC5,
                                             0x42E469, 0x42E73A, 0x42EC72, 0x43BD4E, 0x452D1C, 0x452D91],
               "Juggernaut (F11.1): w[0x4b8788 + 2 x race] of the owner when the unit's order is 2 and its class is 1, else 0."),
}
# the routines that draw a frame record read from the file (0x4406c7 callers), and the message box 0x45a5fc, whose draw routine
# 0x45a4c8 calls 0x43acea
FILE_DRAWERS = (0x45A5FC, 0x43ACEA, 0x43A978, 0x43B39B, 0x44D167, 0x4546AD, 0x43C940)
LOAD_ROUTINES_MB = (0x45A4C8, 0x45A4ED)   # the message box's WM_DRAWITEM routine (procedure 0x45a575)
LOAD_BYTES = {0x44C9FA: "83c310", 0x44CA40: "894708", 0x44CE55: "6c7749006a006a4a68a07f5700e8"}
# the fixed lists: address -> (count, holders, use)
FIXED_LISTS = {
    0x47F140: (21, [0x43BEA0, 0x43BEA7], "start-up list (0x43be88); its first entry is set to 4 or 5 before the load"),
    0x47F194: (13, [0x43BAA2, 0x43BCAB], "loaded with every settlement and every battle"),
    0x47F1C8: (6, [0x43BCC1], "loaded with every battle"),
}
RACE_BUILDINGS = (1, 2, 3, 33, 22)     # the settlement list adds each player's race to these types' group (and battle: the building's +6)
BERSERK_TYPES = (1, 2, 3, 4)           # class 1 without the Militia (22), which joins a battle with order 0 (0x42c62a), so never 1 or 2
MIND_GROUPS = {0x4B875E: (278, 279), 0x4B876C: (280, 281)}   # race rows 25 and 26 of the working table: loaded for a Command Corps (15)
PHASE_RULES = {
    "settlement": "0x43ba6c: the 13 groups of 0x47f194; the group (building table word +4) of building types 0 to 34, and for types "
                  "1, 2, 3, 33 and 22 that group + the race of every player; 118 + race and 125 + race of every player.",
    "world": "0x43bb8c: 104, 111, 118 and 125 + the race of every player, and group 18.",
    "battle": "0x43bc64: the 13 groups of 0x47f194 and the 6 of 0x47f1c8; for each building of the battle (list +0x60, next +0x10) "
              "the building table's word +4 of its type + its byte +0xc (the building's race byte +6, set only for types 1, 2, 3, "
              "22 and 33); for each unit (list +0x58, next +0x30) its battle group (unit table word +4) + the owner's race unless "
              "its class is 9 or 10, replaced by type + 0x111 under Juggernaut (0x424132) or type + 0x10d under Berserk "
              "(0x4240f3); its shot group (word +6) when not 0; for a Command Corps (type 15) 278 and 279 when the owner's race "
              "row 25 (0x4b875e) is not 0, 280 and 281 when row 26 (0x4b876c) is not 0.",
}
# groups no list can load: group -> how it is drawn (the script computes the set and the readers and stops on a difference)
NO_LIST = {
    1: "Building icons and race portraits: drawn only from the file: its records are held in 0x427324 and 0x45aa34, which "
       "draw them with 0x43b39b, and in 0x4586fe, which draws them with 0x43a978.",
    10: "Compass: no list loads it, no instruction or data cell holds its records and no reader is given its number, so it is "
        "never drawn.",
    14: "Event pictures: drawn only from the file: every routine that holds one of its records calls the message box 0x45a5fc (whose "
        "draw routine 0x45a4c8 draws its picture with 0x43acea) or another of the routines that read a record from the file; also by "
        "0x44d167 (event messages, push 14 at 0x4366b3 and 0x436a51; tutorial steps).",
    15: "Advice topic paintings: drawn only from the file by 0x43b39b: its records are held in 0x45aa34 and in the help "
        "tree's picture field (0x47d9a0, +8); its list is one of the 52 lists of Force Small Sprites.",
    20: "Technology paintings 1-18: drawn only from the file by 0x43b39b: its records are held in 0x427324, 0x45aa34 and in "
        "the help tree's picture field (its list is also one of the 52 lists of Force Small Sprites, 0x47fb8c).",
    133: "Muzzle flashes: no list loads it, no instruction or data cell holds its records, no call of the sprite maker 0x421790 "
         "names it and no reader is given its number, so it is never drawn (its script 0x4ae6c4 still runs for groups 278-280, which share it).",
}
FILE_IMPORTS = {   # import -> its calls (E8 to the import's stub; the IAT slot is held only by its stub)
    "ReadFile": [0x437481, 0x4375BE, 0x4376BC, 0x43770A, 0x437759, 0x4377E3, 0x43791D, 0x437939, 0x437A26, 0x437B69, 0x437B82,
                 0x437D33, 0x437D49, 0x437EDE, 0x43819A, 0x4381B8, 0x4381D9, 0x4388CC, 0x4388E5, 0x43891B, 0x43D005, 0x44C9B1,
                 0x44CA29, 0x462E20],
    "CreateFileA": [0x4305E9, 0x4384AB, 0x4385AE, 0x43885C, 0x43CFE8, 0x43D06F, 0x44CAFA, 0x44CCCE, 0x44CECF, 0x463143],
    "SetFilePointer": [0x43886F, 0x4388FE, 0x44C99C, 0x44CA12, 0x462FC4],
    "_lopen": [0x4406E7, 0x44088A], "_lread": [0x44070B], "_llseek": [0x4406FA],
}
SPRITE_NAMES = {0x478147: [0x42428D], 0x47D973: [0x43AA9D, 0x43AD22], 0x47D988: [0x43B3BB], 0x47F436: [0x43CA0E],
                0x480C68: [0x44B610], 0x497778: [0x44CAF6, 0x44CCCA, 0x44CECB], 0x499E44: [0x44D1D9], 0x4A7716: [0x4547F8]}
# the eight calls of 0x4406c7: call -> (routine, the 24 bytes before the call, record register, what is read)
READER_CALLS = {
    0x424291: (0x42426D, "0fbf58040fbf70068b400c8bd30fafd65250576847814700", "eax",
               "the record in the routine's argument d[ebp+0x18], into the buffer d[ebp+0x1c]"),
    0x43AAA1: (0x43A978, "0fbf43040fbf5306f7ea50ff730c68a8114e006873d94700", "ebx", "into 0x4e11a8"),
    0x43AD26: (0x43ACEA, "0fbf43040fbf5306f7ea50ff730c68a8114e006873d94700", "ebx",
               "the dialog picture routine (29 calls), into 0x4e11a8"),
    0x43B3BF: (0x43B39B, "0fbf43040fbf5306f7ea50ff730c68a8114e006888d94700", "ebx", "the Help painting, into 0x4e11a8"),
    0x43CA12: (0x43C940, "45f8eb3f0fbf43040fbf5306f7ea50ff730c576836f44700", "ebx", "StillPic, into the buffer in edi"),
    0x44B614: (0x44B5D8, "bf53040fbf4b060fafd152508d8500fcffff5068680c4800", "ebx",
               "offset eax = d[ebx+0xc] (8b430c at 0x44b5e7), into ebp-0x400"),
    0x44D1DD: (0x44D167, "e85338feff8bc3f76df850ff760c68a8114e0068449e4900", "esi", "into 0x4e11a8 when the record is not loaded"),
    0x4547FC: (0x4546AD, "0fbf46040fbf5606f7ea50ff760c68a8114e006816774a00", "esi", "the advisor or race still, into 0x4e11a8"),
}


def loading(exe, table, groups):
    from strings import imports
    fx = fixups(exe)
    w = lambda a: struct.unpack("<h", exe.read(a, 2))[0]
    sb = lambda a: struct.unpack("<b", exe.read(a, 1))[0]
    routines = []
    for a, (e, want, calls, does) in LOAD_ROUTINES.items():
        got = anim_hash(exe, a, e)
        cs = sorted(calls_of(exe, a))
        hs = [x for x in dword_hits(exe, a, a + 1) if x in fx]
        if got != want or cs != sorted(calls) or hs:
            raise SystemExit("loader %s: hash %s, calls %s, held at %s" % (h(a), got, [h(c) for c in cs], [h(x) for x in hs]))
        routines.append({"routine": h(a), "end": h(e), "sha256_16": want, "calls": [h(c) for c in calls], "does": does})
    for a, want in LOAD_BYTES.items():
        if exe.read(a, len(want) // 2).hex() != want:
            raise SystemExit("bytes at %s differ" % h(a))
    fixed = {}
    for a, (n, want, use) in FIXED_LISTS.items():
        v = list(struct.unpack("<%dI" % n, exe.read(a, 4 * n)))
        hs = sorted(x for x in dword_hits(exe, a, a + 4 * n) if x in fx)
        if hs != want or any(not 0 <= g < GROUPS for g in v):
            raise SystemExit("list %s: holders %s" % (h(a), [h(x) for x in hs]))
        fixed[a] = v
    start = set(fixed[0x47F140]) | {4, 5}
    races = range(7)
    bg = {t: w(0x4979A8 + 40 * t) for t in range(35)}
    units = {t: (w(0x498544 + 24 * t), w(0x498546 + 24 * t), sb(0x49854B + 24 * t)) for t in range(1, 25)}
    if sorted(t for t, u in units.items() if u[2] == 1) != sorted(BERSERK_TYPES + (22,)):
        raise SystemExit("class 1 unit types differ")
    sett = set(fixed[0x47F194]) | set(bg.values()) | {bg[t] + r for t in RACE_BUILDINGS for r in races} | \
        {118 + r for r in races} | {125 + r for r in races}
    world = {104 + r for r in races} | {111 + r for r in races} | {118 + r for r in races} | {125 + r for r in races} | {18}
    battle = set(fixed[0x47F194]) | set(fixed[0x47F1C8]) | {bg[t] for t in range(1, 35)} | \
        {bg[t] + r for t in RACE_BUILDINGS for r in races}
    for t, (g, s, c) in units.items():
        battle |= {g} if c in (9, 10) else {g + r for r in races}
        if s:
            battle.add(s)
    battle |= {t + 0x111 for t in BERSERK_TYPES} | {t + 0x10D for t in BERSERK_TYPES}
    for a, gs in MIND_GROUPS.items():
        battle |= set(gs)
    every = start | sett | world | battle
    if max(every) >= GROUPS:
        raise SystemExit("a phase list names a group past the table")
    none = sorted(set(range(GROUPS)) - every)
    if none != sorted(NO_LIST):
        raise SystemExit("groups no list loads: %s" % none)
    # how each of them is reached: code or data that holds a record of it, or a number given to 0x44d167
    tut = [struct.unpack("<hhhhh", exe.read(0x499C3C + 10 * i, 10)) for i in range(52)]
    tut_groups = sorted(set(t[1] for t in tut if t[1] != -1))
    if exe.read(0x4366B3, 2).hex() != "6a0e" or exe.read(0x436A51, 2).hex() != "6a0e":
        raise SystemExit("0x44d167 event calls: group push differs")
    mb = LOAD_ROUTINES_MB
    if not any(mb[0] <= c < mb[1] for c in calls_of(exe, 0x43ACEA)):
        raise SystemExit("the message box draw routine 0x45a4c8 does not call 0x43acea")
    no_list = []
    for g in none:
        held = groups[g].get("record_addresses_held", [])
        by = sorted(set(x["in"] for x in held if x["in"] != "data"))
        ondemand = (["0x4366b6 and 0x436a54 (push 14)"] if g == 14 else []) + \
            (["the tutorial step table 0x499c3c"] if g in tut_groups else [])
        if (g in (10, 133)) != (not by and not ondemand):
            raise SystemExit("group %d: readers %s %s" % (g, by, ondemand))
        if g in (1, 14, 15, 20):
            for x in held:
                if x["in"] == "data":
                    at = int(x["at"], 16)
                    if not (HELP[0] <= at < HELP[0] + HELP[1] * HELP[2] or SMALL_LIST[0] <= at < SMALL_LIST[0] + 4 * SMALL_LIST[1]):
                        raise SystemExit("group %d: data holder %s outside the help tree and the small-sprite lists" % (g, x["at"]))
                    continue
                r = int(x["in"].split()[1], 16)
                e = r + 1
                while exe.read(e, 3) != bytes.fromhex("558bec"):
                    e += 1
                if not any(r <= c < e for f in FILE_DRAWERS for c in calls_of(exe, f)):
                    raise SystemExit("group %d: holder routine %s calls no file reader" % (g, h(r)))
        no_list.append({"group": g, "name": groups[g]["name"], "records_held_in": len(held), "holder_routines": len(by),
                        "on_demand_reader_0x44d167": ondemand, "drawn": NO_LIST[g]})
    # every read of the file
    slots, stubs = imports(exe)
    reads = {}
    FILE_PREFIXES = ("readfile", "_lread", "_hread", "_lopen", "openfile", "createfile", "_llseek", "setfilepointer",
                     "mapviewoffile", "lzread", "lzopen", "mmioopen", "mmioread")
    for slot, nm in slots.items():
        if nm.split("!")[1].lower().startswith(FILE_PREFIXES) and nm not in stubs.values():
            raise SystemExit("file import without a stub: %s" % nm)
    for st, nm in stubs.items():
        short = nm.split("!")[1]
        if short not in FILE_IMPORTS and short not in ("_lclose", "CloseHandle"):
            if short.lower().startswith(FILE_PREFIXES):
                raise SystemExit("file import not listed: %s" % nm)
            continue
        slot = [s for s, n in slots.items() if n == nm][0]
        if sorted(x for x in dword_hits(exe, slot, slot + 1) if x in fx) != [st + 2]:
            raise SystemExit("%s: its slot is held outside its stub" % nm)
        if short in FILE_IMPORTS:
            cs = sorted(calls_of(exe, st))
            if cs != sorted(FILE_IMPORTS[short]):
                raise SystemExit("%s: calls %s" % (nm, [h(c) for c in cs]))
            reads[short] = [{"call": h(c), "routine": h(frame_start(exe, c))} for c in cs]
    low = exe.data.lower()
    names, i = [], low.find(b"spritelg.dat")
    while i >= 0:
        va = [s + i - r for s, _, r, sz in exe.secs if r <= i < r + sz][0]
        names.append(va)
        i = low.find(b"spritelg.dat", i + 1)
    if names != sorted(SPRITE_NAMES):
        raise SystemExit("SPRITELG.DAT names: %s" % [h(x) for x in names])
    for a, want in SPRITE_NAMES.items():
        if sorted(x for x in dword_hits(exe, a, a + 1) if x in fx) != want:
            raise SystemExit("name %s: holders differ" % h(a))
    sites = []
    for c, (r, before, reg, what) in READER_CALLS.items():
        if exe.read(c - 24, 24).hex() != before or frame_start(exe, c) != r:
            raise SystemExit("0x4406c7 call %s: bytes differ" % h(c))
        sites.append({"call": h(c), "routine": h(r), "record_in": reg, "reads": what})
    if exe.read(0x44B5E7, 3).hex() != "8b430c":
        raise SystemExit("0x44b5e7 differs")
    return {
        "found_by": "Every routine that loads, frees or reads sprite frames, hand-read and checked by a hash of its bytes and by its "
                    "calls (an E8 scan); the three fixed lists and their holders from the relocation table; the groups each phase "
                    "list can hold computed from the building table, the unit table and the seven races; every import that opens, "
                    "seeks or reads a file with every call, and every SPRITELG.DAT name in the exe with its holders.",
        "loaded_bits": "0x577fa0: one bit a group (dword group >> 2, bit group & 3, 74 dwords up to 0x5780c8). A group whose bit is "
                       "set is not read again. Set by 0x44cad7, 0x44cbdb and 0x44ce6c, cleared only by 0x44c8f0 (a freed block's "
                       "groups); 0x44ce34 means to clear them all but fills 0 bytes.",
        "routines": routines,
        "fixed_lists": [{"address": h(a), "groups": v, "holders": [h(x) for x in FIXED_LISTS[a][1]], "use": FIXED_LISTS[a][2]}
                        for a, v in fixed.items()],
        "phase_rules": PHASE_RULES,
        "phase_groups": {"start_up": sorted(start), "settlement": sorted(sett), "world": sorted(world), "battle": sorted(battle)},
        "berserk_and_juggernaut": "Unit types 1-4 (class 1): Berserk 270-273, Juggernaut 274-277. The Militia (type 22, also "
                                  "class 1) joins a battle with order 0 (0x42c62a), so 0x4240f3 and 0x424132 return 0 for it "
                                  "(its type + 0x111 would be 295, past the table).",
        "groups_no_list_loads": no_list,
        "file_reads": {
            "imports": reads,
            "names": [{"address": h(a), "holders": [h(x) for x in hs]} for a, hs in SPRITE_NAMES.items()],
            "reader_0x4406c7_calls": sites,
            "result": "SPRITELG.DAT is opened only with one of these eight names: by CreateFileA in the three loaders "
                      "(0x497778) and by _lopen in 0x4406c7 (the seven others). The loaders read with 0x44c971 and 0x44c9e3, "
                      "which seek to a frame record's +0xc and read its width x height; each call of 0x4406c7 passes a record's "
                      "+0xc and the width x height of the same record. So every byte read from the file belongs to a frame "
                      "record, and the two font sheets (0xc7a40-0xd2340 and 0xd7e00-0xdf700), which no record names, are never read.",
        },
    }


def build(exe, sprites, spec_path):
    table = read_table(exe)
    lists = scan_lists(exe)
    by_start = {l[0]: l for l in lists}
    holders = record_holders(exe, lists)
    names = spec_names(spec_path)
    group_of = {}
    for g, (a, lst, script, kind) in enumerate(table):
        if lst not in by_start or lst in group_of:
            raise SystemExit("group %d: list %s is not the start of a list of its own" % (g, h(lst)))
        group_of[lst] = g
    extra = sorted(s for s in by_start if s not in group_of)
    if extra != sorted(UNLISTED):
        raise SystemExit("lists without a group entry: %s, expected %s" % ([h(x) for x in extra], [h(x) for x in sorted(UNLISTED)]))
    order = [l[0] for l in lists]

    groups = []
    for g, (a, lst, script, kind) in enumerate(table):
        if g not in names:
            raise SystemExit("group %d: no row in the spec's group tables" % g)
        _, frames, close, close_off = by_start[lst]
        d = {"group": g, "name": names[g][0], "entry": h(a), "frame_list": h(lst),
             "script": h(script) if script else None, "frame_delay": kind & 0xFFFF, "flags": kind >> 16}
        d.update(list_json(frames, close, close_off))
        hs = holder_json(exe, holders.get(lst, []), table)
        if hs:
            d["record_addresses_held"] = hs
        groups.append(d)

    unlisted = []
    for s in extra:
        name, use, code = UNLISTED[s]
        _, frames, close, close_off = by_start[s]
        got = {x: (fr, fld) for x, fr, fld in holders.get(s, []) if in_code(exe, x)}
        if got != code:
            raise SystemExit("list %s: code holders %s, expected %s" % (h(s), {h(k): v for k, v in got.items()}, {h(k): v for k, v in code.items()}))
        if not holders.get(s):
            raise SystemExit("list %s: nothing holds it" % h(s))
        before = by_start[order[order.index(s) - 1]][0]
        d = {"frame_list": h(s), "name": name,
             "follows": "group %d" % group_of[before] if before in group_of else "list " + h(before), "use": use}
        d.update(list_json(frames, close, close_off))
        d["record_addresses_held"] = holder_json(exe, holders[s], table)
        unlisted.append(d)

    # group 014: which frames the code and the data name by a record's address
    l14 = table[14][1]
    per = collections.defaultdict(list)
    for x, fr, fld in sorted(holders[l14]):
        per[fr].append(x)
    g14 = [{"frame": fr, "record": h(l14 + 16 * fr), "file_offset": h(by_start[l14][1][fr][1][5]),
            "held_by": len(per.get(fr, [])),
            "holders": [h(x) + ("" if in_code(exe, x) else " (the group table)" if x == table[14][0] else " (data)")
                        for x in per.get(fr, [])]}
           for fr in range(len(by_start[l14][1]))]

    # the file
    fr = sorted((r[5], r[2] * r[3], a) for l in lists for a, r in l[1])
    pos, gaps = 0, []
    for off, n, a in fr:
        if off < pos:
            raise SystemExit("frame %s overlaps the frame before it in the file" % h(a))
        if off > pos:
            gaps.append((pos, off, a))
        pos = off + n
    if pos != len(sprites) or [g[0] for g in gaps] != sorted(UNNAMED):
        raise SystemExit("SPRITELG.DAT: frames end at %s, gaps %s" % (h(pos), [(h(a), h(b)) for a, b, _ in gaps]))
    unnamed = []
    for a, b, nxt in gaps:
        w, hh, g = UNNAMED[a]
        f0, f1 = by_start[table[g][1]][1][0][1], by_start[table[g][1]][1][1][1]
        cell = w // 16
        if b - a != w * hh or nxt != table[g - 1 if g == 7 else 3][1] or (f0[2], f0[3]) != (w, 6 * cell):
            raise SystemExit("unnamed stretch %s: size or neighbour" % h(a))
        sheet = sprites[a:b]
        row = lambda r0, r1: sheet[r0 * cell * w:r1 * cell * w]                                  # noqa: E731
        pic = lambda f: sprites[f[5]:f[5] + f[2] * f[3]]                                         # noqa: E731
        if [x for x in dword_hits(exe, a, a + 1) if not RECORDS[0] <= x < RECORDS[1]]:
            raise SystemExit("unnamed stretch %s: a dword of the exe holds its offset" % h(a))
        unnamed.append({
            "file_offset": h(a), "file_end": h(b), "bytes": b - a, "width": w, "height": hh,
            "between": "group %d's frames and group %d's frames" % (g, group_of[nxt]),
            "what": "A font sheet of 16 rows of 16 cells of %d x %d: rows 0-1 the characters 224-255, rows 2-7 the "
                    "characters 32-127, rows 8-13 the characters 128-223, rows 14-15 the characters 224-255 again." % (cell, cell),
            "rows_2_to_7_equal_group_%d_frame_0" % g: row(2, 8) == pic(f0),
            "rows_8_to_13_equal_group_%d_frame_1" % g: row(8, 14) == pic(f1),
            "rows_0_to_1_equal_rows_14_to_15": row(0, 2) == row(14, 16),
            "pixel_values": sorted(set(sheet)),
            "named_by": "No frame record. Its start is the value of one dword of the exe, the closing record of "
                       "group %d's list, which holds it as the end of that list." % g})

    n_frames = sum(len(l[1]) for l in lists)
    delays = collections.Counter(d["frame_delay"] for d in groups)
    anim = animation(exe, table, groups)
    users = script_users(exe, anim)
    return {
        "file": "sprite_groups.json",
        "made_by": "rewrite/tools/sprite_groups.py from DEADLOCK.exe v1.31 (GOG, SHA-256 c60867df...) and SPRITELG.DAT",
        "notes": [
            "Addresses are exe addresses (image base 0x400000); file offsets are offsets into SPRITELG.DAT.",
            "A frame record row is [hot spot x, hot spot y, width, height, file offset]; the frame's pixels are width x height "
            "bytes at the file offset, row by row from the top, one palette index a pixel.",
            "Group names are those of the rules spec's chapter Sprite groups; they are not in the exe.",
            "record_addresses_held lists every dword of the exe that the relocation table marks as an address and whose value is "
            "an address inside the list (the group table's own pointer is left out): frame is the record it names, field the "
            "place inside the record when it is not the record's start.",
        ],
        "sprite_file": {
            "name": "SPRITELG.DAT", "bytes": len(sprites), "sha256": SPRITES_SHA,
            "layout": "Raw pixels only: no header, no directory and no sizes. Where a frame is and how large it is is known "
                      "only from the frame records in the exe.",
            "frame_records": n_frames, "frame_lists": len(lists),
            "bytes_named_by_frame_records": sum(n for _, n, _ in fr),
            "frames_overlapping": 0, "frames_sharing_bytes": 0,
            "unnamed_stretches": unnamed,
            "order": "Every list's frames lie one after the other in the file in record order. The lists themselves are "
                     "stored in the exe in another order than their frames in the file.",
        },
        "frame_record": {
            "bytes": 16,
            "fields": {"+0": "hot spot x, signed word", "+2": "hot spot y, signed word", "+4": "width, word", "+6": "height, word",
                       "+8": "picture pointer, dword: 0 in the file, set when the frame is loaded",
                       "+0xc": "offset of the pixels in SPRITELG.DAT, dword"},
            "closing_record": "A list ends with a record of width 0 and height 0. Its hot spot and picture pointer are 0 and "
                              "its +0xc holds the file offset right after the list's last frame (in all %d lists)." % len(lists),
            "run": "All frame records lie in one run of the exe's data, %s to %s: %d lists, %d frame records and %d closing "
                   "records with nothing between them; 16 zero bytes lie before it." % (h(RECORDS[0]), h(RECORDS[1]), len(lists), n_frames, len(lists)),
        },
        "group_table": {
            "address": h(GROUP_TABLE), "entry_bytes": 12, "entries": GROUPS, "end": h(TABLE_END),
            "fields": {"+0": "frame list, address", "+4": "animation script, address or 0",
                       "+8": "frame delay, word: the sprite maker 0x421790 copies it to the sprite's +0x20, and the animation "
                             "interpreter 0x421ac3 puts it into the sprite's wait counter each time a script sets a frame",
                       "+0xa": "flags, word: 0x421790 ORs it with 4 into the sprite's flag word"},
            "end_found_by": "Entries 0 to %d each hold a relocated frame list address. The 12 bytes at %s are cells of other "
                            "code: 0x47a22c and 0x47a230 are the two largest-value counters of the unused network status "
                            "line 0x43029d (its only holders) and 0x47a234 the 16 bytes that routine copies from 0x47a234 on."
                            % (GROUPS - 1, h(TABLE_END)),
            "groups_with_script": sum(1 for d in groups if d["script"]),
            "distinct_scripts": len(set(d["script"] for d in groups if d["script"])),
            "frame_delays": {str(k): n for k, n in sorted(delays.items())},
            "groups_with_flags": {str(d["group"]): d["flags"] for d in groups if d["flags"]},
            "group_limit": "The sprite maker 0x421790 returns 0 for a group below 0 or from 0x125 (293) up (cmp esi,0x125 at 0x4217a1).",
            "frames": sum(d["frames"] for d in groups),
        },
        "groups": groups,
        "animation": anim,
        "script_users": users,
        "table_readers": table_readers(exe),
        "record_tables": record_tables(exe, lists, holders, group_of),
        "loading": loading(exe, table, groups),
        "lists_without_group_entry": {
            "count": len(unlisted), "frames": sum(d["frames"] for d in unlisted),
            "found_by": "Scanning the run of frame records: every list that is not the frame list of a group-table entry.",
            "lists": unlisted,
        },
        "group_014_frames": {
            "frame_list": h(l14),
            "note": "64 x 64 pictures of dialogs and message boxes; code names a frame by its record's address "
                    "(for example 0x481b0c = frame 3, 0x481bac = frame 13).",
            "holders_in_all": sum(x["held_by"] for x in g14),
            "frames_held_by_nothing": [x["frame"] for x in g14 if not x["held_by"]],
            "frames": g14,
        },
    }


def dumps(x, ind=0, limit=170):
    """JSON; a list or object that fits in limit characters goes on one line."""
    one = json.dumps(x, ensure_ascii=False)
    if not isinstance(x, (list, dict)) or len(one) + ind <= limit or not x:
        return one
    pad = " " * (ind + 1)
    if isinstance(x, list):
        return "[\n" + ",\n".join(pad + dumps(v, ind + 1, limit) for v in x) + "\n" + " " * ind + "]"
    return "{\n" + ",\n".join(pad + json.dumps(k, ensure_ascii=False) + ": " + dumps(v, ind + 1, limit)
                              for k, v in x.items()) + "\n" + " " * ind + "}"


def para(text, pid):
    m = re.search(r"^\[[a-z0-9]*\.%s\] (.*)$" % pid, text, re.M)
    return m.group(1) if m else None


# --- --check of the step 4 statements: animation, script users, record tables, loading, table readers (session 99)
# Each statement is built from the JSON (and, for code holders, from the exe's bytes) and looked for in the wording of
# UI .87525, .177977, .265465, .267578, .269696, .271192, .273579, .140365, .158626, .274626 and spec .270416,
# .120038, .266780. A rewording there can break a pattern: fix the script, not the documents.

def span(nums):
    """Numbers as the documents write them: runs of three or more as a-b (en dash), the rest one by one."""
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append("%d–%d" % (nums[i], nums[j]) if j - i >= 2 else None)
        if out[-1] is None:
            out[-1:] = [str(v) for v in nums[i:j + 1]]
        i = j + 1
    return out


def expand(text):
    """'93–100, 16, 12' -> [93, ..., 100, 16, 12]."""
    nums = []
    for part in re.split(r",\s*(?:and\s+)?|\s+and\s+", text.strip()):
        m = re.fullmatch(r"(\d+)(?:–(\d+))?", part.strip())
        if not m:
            return None
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        nums.extend(range(a, b + 1))
    return nums


def words_and(items):
    items = [str(v) for v in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


NUMBER_WORDS = {7: "Seven", 4: "four", 5: "five"}


def code_holder(exe, held_at, value):
    """The instruction that holds a dword: mov dword [reg+disp8], imm32 (C7 4x disp8) three bytes before it."""
    a = int(held_at, 16)
    if struct.unpack("<I", exe.read(a, 4))[0] != value or exe.read(a - 3, 1)[0] != 0xC7:
        return None
    return h(a - 3)


def check_part7(data, spec, ui, exe, need, diffs, n):
    A, SU, R, L = data["animation"], data["script_users"], data["record_tables"], data["loading"]
    TR, T = data["table_readers"], data["group_table"]
    scripts = {s["script"]: s for s in A["scripts"]}
    by_group = {g: s for s in A["scripts"] for g in s.get("groups", [])}
    num = lambda v: "{:,}".format(v)                                                             # noqa: E731
    # UI .87525 and spec .120038: the group entry's fields
    delays = sorted(int(k) for k in T["frame_delays"])
    flags = sorted(int(g) for g in T["groups_with_flags"])
    p = para(ui, "87525")
    need("UI .87525", p, r"12-byte entry in the group table %s \(\+0 frame list, \+4 animation script, \+8 frame delay word "
         r"\(%s or %d\), \+0xa flag word \(%d for the colonist figure groups %s, else 0\); %d groups\)" % (
             T["address"], ", ".join(map(str, delays[:-1])), delays[-1], set(T["groups_with_flags"].values()).pop(),
             span(flags)[0], T["entries"]), "group entry fields")
    p = para(spec, "120038")
    need("spec .120038", p if list(T["fields"]) == ["+0", "+4", "+8", "+0xa"] and T["entry_bytes"] == 12 else "",
         r"\| %s \| Sprite group table, 12-byte entries; \+0 the group's frame list .*\+4 animation script, \+8 frame delay word, "
         r"\+0xa flag word \|" % T["address"], "group entry fields")
    need("spec .120038", p, r"16-byte frame records: \+0 hot spot x, y, \+4 width, height, \+8 loaded picture, \+0xc offset in "
         r"SPRITELG\.DAT; ends at width 0", "frame record fields")
    # UI .177977: the sprite record and what does nothing
    p = para(ui, "177977")
    unused = SU["routines_nothing_calls"]
    need("UI .177977", p, r"Unused: %s \(draw every drawn sprite.*%s\(x, y\) \(first sprite with flags 4 and 8.*and the empty %s\. "
         r"So the flag 8 of groups %s does nothing" % (unused[2], unused[1], unused[3], span(flags)[0]), "unused routines, flag 8")
    need("UI .177977", p if SU["fields_never_written"].startswith("+0x26 and +0x28 are written and read by nothing") else "",
         r"sprite \+0x26 and \+0x28 are neither read nor written", "fields +0x26 and +0x28")
    need("UI .177977", p, r"the move delay \+0x2a is set only by %s, which nothing calls or holds, so it stays 0" % unused[0], "+0x2a")
    # UI .158626: PauseWarrior
    p = para(ui, "158626")
    need("UI .158626", p, r"PauseWarrior %s .*but nothing calls or holds it" % unused[0], "PauseWarrior unused")
    # UI .265465: scripts and the interpreter
    sd, calls = A["script_data"], A["interpreter_calls"]
    p = para(ui, "265465")
    need("UI .265465", p, r"script data %s–%s \(%s bytes, %s words in %d blocks, %d scripts\)" % (
        sd["address"], sd["end"], num(sd["bytes"]), num(sd["words"]), len(A["blocks"]), len(A["scripts"])), "script data")
    n[0] += 1
    if {c["steps"] for c in calls["calls"]} != {1}:
        diffs.append("UI .265465: an interpreter call passes another step count than 1")
    need("UI .265465", p, r"\(%d calls, each with 1 step: %s\)" % (len(calls["calls"]), ", ".join(c["call"] for c in calls["calls"])),
         "interpreter calls")
    need("UI .265465", p, r"The words 0x8001–0x%x \(bits 8–14 are not looked at; 0x8000 and 0x%x up do nothing\)" % (
        0x8000 + len(calls["cases"]) - 1, 0x8000 + len(calls["cases"])), "opcodes")
    need("UI .265465", p, r"11 a sound \(0x44eda3\(0x12\), then 0x44f6c5\(0x35\) and 0x44f6c5\(0x36\)\)"
         if "0x44eda3(0x12)" in A["words"]["sound"] else "no such opcode", "sound word")
    need("UI .265465", p if not A["groups_whose_script_names_a_frame_past_their_list"] else "",
         r"No script names a frame at or past its group's frame count", "frames inside the lists")
    un = [s["script"] for s in A["unreached_scripts"]["scripts"]]
    need("UI .265465", p, r"%s scripts are reached by nothing \(%s\)" % (NUMBER_WORDS.get(len(un), len(un)), ", ".join(un)),
         "unreached scripts")
    code_only = [s for s in A["scripts"] if "held_by_code" in s]
    for s in code_only:
        ins = [code_holder(exe, x["address"], int(s["script"], 16)) for x in s["held_by_code"]]
        need("UI .265465", p if None not in ins else "", r"%s is named only by code \(%s\), for the defenses in a battle" % (
            s["script"], ", ".join(ins)), "script held only by code")
    # UI .267578: who makes sprites
    p = para(ui, "267578")
    mk = SU["sprite_maker_calls"]
    need("UI .267578", p if {c["script_argument"] for c in mk} == {0} else "", r"All %d calls of the sprite maker 0x421790 pass script 0"
         % len(mk), "sprite maker calls")
    for c in mk:
        need("UI .267578", p, r"\b%s\b" % c["call"], "sprite maker call " + c["call"])
        for g, a in re.findall(r"(\d+) \((0x[0-9a-f]+)\)", c["group"]):
            need("UI .267578", p, r"%s from %s" % (g, a), "group %s made by %s" % (g, a))
    st = SU["state_calls"]
    need("UI .267578", p if {c["restart"] for c in st} == {1} else "", r"The restart 0x4218ad\(sprite, state, 1\) sets variable 0 "
         r"and starts the script again; its %d calls" % len(st), "restart calls")
    for c in st:
        need("UI .267578", p, r"%s(?:, state| unhappy| worker)? %d" % (c["call"], c["value"]) if isinstance(c["value"], int)
             else r"\b%s\b" % c["call"], "restart call " + c["call"])
    for s in code_only:
        ins = [code_holder(exe, x["address"], int(s["script"], 16)) for x in s["held_by_code"]]
        need("UI .267578", p if None not in ins else "", r"script %s in place of the defenses' own script in a battle \(%s when "
             r"placed, %s when destroyed\)" % (s["script"], ins[0], ins[1]), "battle defense script")
    s281 = by_group[281]
    need("UI .267578", p if not s281["ends"] else "", r"Group 281's script never ends", "group 281")
    # UI .274626 and spec .266780: the settlement scripts and the defenses
    d = by_group[34]
    p = para(ui, "274626")
    need("UI .274626", p if d["groups"] == [34, 35, 36] and d["sound"] and {3, 7, 11, 15, 8, 22} <= set(d["frames_named"]) else "",
         r"The defenses 34–36 \(script %s\) start on frame 3, 7, 11 or 15 at random" % d["script"], "defense script")
    need("UI .274626", p if len({by_group[g]["script"] for g in range(86, 93)}) == 7 else "", r"Colonist figures \(groups 86–92\)",
         "a script per colonist figure group")
    need("UI .274626", p if by_group[103]["groups"] == [103] else "", r"Road walkers \(group 103\)", "walker script")
    p = para(spec, "266780")
    need("spec .266780", p if calls["cases"]["11"] == "0x421da0" else "", r"animation script %s, opcode 11 at 0x421da0" % d["script"],
         "defense script and the sound word")
    # UI .269696, spec .270416 and UI .140365: record tables
    tb = {t["address"]: t for t in R["tables"]}
    help_, fss, planets, races = tb["0x47d9a0"], tb["0x47fb8c"], tb["0x4af448"], tb["0x47a868"]
    cells = help_["pictures"] + len(fss["entries"]) + len(planets["entries"]) + len(races["entries"])
    p = para(ui, "269696")
    need("UI .269696", p, r"%d relocated data cells hold a frame record's address, all in four tables" % cells, "record cells")
    need("UI .269696", p, r"the help tree 0x47d9a0 \(%d entries of 28 bytes, picture \+8: %d filled, %d zero\)" % (
        help_["pictures"] + help_["entries_without_picture"], help_["pictures"], help_["entries_without_picture"]), "help tree")
    need("UI .269696", p, r"the %d list pointers of Force Small Sprites 0x47fb8c \(to %s\)" % (
        len(fss["entries"]), h(0x47fb8c + 4 * len(fss["entries"]))), "Force Small Sprites table")
    need("UI .269696", p, r"the planet lists by Terrain Color 0x4af448 \(%d\) and the race stills 0x47a868 \(%d\)" % (
        len(planets["entries"]), len(races["entries"])), "planet and race tables")
    other = fss["other_lists"]
    planet_lists = [e[2] for e in planets["entries"]]
    left_out = [e for e in planets["entries"] if e[2] not in other]
    groups = ", ".join(span(fss["groups"]))
    need("UI .269696", p, r"%d frames in all; the lists are %d groups \(%s\), the technology paintings 19–35 \(%s\) and %s of the five "
         r"planet lists \(%s; not %s %s\)" % (fss["frames_emptied"], fss["group_lists"], groups, other[0],
                                             NUMBER_WORDS[len(other) - 1], ", ".join(other[1:]), left_out[0][1], left_out[0][2]),
         "Force Small Sprites lists")
    n[0] += 1
    if sorted(other[1:] + [left_out[0][2]]) != sorted(planet_lists) or len(left_out) != 1:
        diffs.append("record tables: the Force Small Sprites lists are not four of the five planet lists")
    tp = R["toolbar_pictures"]
    lists = {l["view"].split()[0]: l for l in tp["lists"]}
    need("UI .269696", p, r"with the world \(%s\), settlement \(%s\) or battle \(%s\) toolbar list" % (
        lists["world"]["list"], lists["settlement"]["list"], lists["battle"]["list"]), "toolbar lists")
    need("UI .269696", p, r"Icon frames: world %s; settlement %s; battle %s; frames %s \(1 × 1 in both groups\) are named by no record" % (
        ", ".join(str(b[2]) for b in lists["world"]["buttons"]), ", ".join(str(b[2]) for b in lists["settlement"]["buttons"]),
        ", ".join(str(b[2]) for b in lists["battle"]["buttons"]), words_and(tp["frames_no_button_names"])), "icon frames")
    n[0] += 1
    if any(s != [[1, 1]] * len(tp["frames_no_button_names"]) for s in tp["sizes_of_those_frames"].values()):
        diffs.append("record tables: a toolbar frame named by no record is not 1 x 1")
    p = para(spec, "270416")
    need("spec .270416", p, r"every frame but frame 0 of the %d lists at 0x47fb8c, %d frames: %d groups \(%s: " % (
        len(fss["entries"]), fss["frames_emptied"], fss["group_lists"], groups), "Force Small Sprites")
    need("spec .270416", p, r"the technology paintings 19–35 \(%s\) and %s of the five planet lists below \(all but %s %s\)" % (
        other[0], NUMBER_WORDS[len(other) - 1], left_out[0][1], left_out[0][2]), "Force Small Sprites planet lists")
    p = para(ui, "140365")
    need("UI .140365", p, r"InitHelp 0x43b318 clears the picture of the Technology topic's %d entries" %
         help_["small_sprites"]["pictures_set_to_0"], "Small Spr. help pictures")
    # UI .271192: loading
    fixed = {f["address"]: f["groups"] for f in L["fixed_lists"]}
    rt = {r["routine"]: r for r in L["routines"]}
    p = para(ui, "271192")
    m = need("UI .271192", p, r"the start-up list 0x47f140 \((\d+) groups: (\d+), or (\d+) when d\[0x577f8c\] is 0x20, then ([0-9, –]+)\)",
             "start-up list")
    n[0] += 1
    if m and (int(m.group(1)) != len(fixed["0x47f140"]) or int(m.group(2)) != fixed["0x47f140"][0]
              or expand(m.group(4)) != fixed["0x47f140"][1:]):
        diffs.append("UI .271192: the start-up list is %s" % fixed["0x47f140"])
    for a in ("0x47f194", "0x47f1c8"):
        m = need("UI .271192", p, r"%s \(([0-9, –]+)\)" % a, "fixed list " + a)
        n[0] += 1
        if m and expand(m.group(1)) != fixed[a]:
            diffs.append("UI .271192: the list %s is %s" % (a, fixed[a]))
    pg = L["phase_groups"]
    need("UI .271192", p, r"Computed from the tables: start-up %d groups, settlement %d, world %d, battle %d" % (
        len(pg["start_up"]), len(pg["settlement"]), len(pg["world"]), len(pg["battle"])), "groups per phase")
    need("UI .271192", p if L["loaded_bits"].startswith("0x577fa0: one bit a group (dword group >> 2, bit group & 3") else "",
         r"A loaded group has its bit set in 0x577fa0 \(bit group & 3 of dword group >> 2\)", "loaded bits")
    need("UI .271192", p if "the ring 0x5780c8 (0x800 entries" in rt["0x44ca5e"]["does"] else "",
         r"the ring 0x5780c8 \(0x800 entries: memory, group array, count\)", "block ring")
    for r in ("0x44ce6c", "0x44cf46", "0x44cdb9", "0x44c8f0", "0x44cbdb", "0x44c9e3", "0x44ce34", "0x44d167", "0x43ba6c", "0x43bb8c",
              "0x43bc64"):
        need("UI .271192", p if r in rt else "", r"\b%s\b" % r, "loader routine " + r)
    need("UI .271192", p if "fills 0 bytes" in L["loaded_bits"] else "", r"0x44ce34 means to clear all loaded bits but passes the "
         r"fill routine a count of 0", "the release clears nothing")
    rd = [c["call"] for c in L["file_reads"]["reader_0x4406c7_calls"]]
    need("UI .271192", p if rt["0x4406c7"]["calls"] == rd else "", r"through 0x4406c7 \(%d calls: %s\)" % (len(rd), ", ".join(rd)),
         "file reader calls")
    # UI .273579: groups never drawn, table readers
    p = para(ui, "273579")
    nl = L["groups_no_list_loads"]
    never = [g["group"] for g in nl if "never drawn" in g["drawn"]]
    file_only = [g["group"] for g in nl if g["drawn"].split(": ")[1].startswith("drawn only from the file")]
    names = {g["group"]: g["name"] for g in nl}
    need("UI .273579", p, r"No loader loads groups %s: they are drawn only from the file" % words_and(file_only), "drawn from the file")
    need("UI .273579", p, r"Groups %s are never drawn" % words_and("%d \\(%s\\)" % (g, names[g]) for g in never), "never drawn")
    for g in never:
        s = by_group.get(g)
        if s is None:
            continue
        others = [x for x in s["groups"] if x != g]
        made = [x for x in others if any(re.search(r"\b%d\b" % x, c["group"]) for c in mk)]
        need("UI .273579", p if others and made == others else "", r"no call of the sprite maker can make %d \(its script %s still runs "
             r"for groups %s, which share it" % (g, s["script"], span(others)[0] if len(span(others)) == 1 else ", ".join(span(others))),
             "script of group %d" % g)
    rd = TR["readers"]
    need("UI .273579", p, r"%d relocated dwords, all in code \(%d routines\), hold a group-table address" % (len(rd), TR["routines"]),
         "table readers")
    bases = sorted({r["base_entry"] for r in rd} - {0})
    first = [b for b in bases if any(r["base_entry"] == b and "12 x n" in r["form"] for r in rd)]
    need("UI .273579", p, r"code indexes the table from %s" % words_and("%s \\(%d \\+ race\\)" % (h(0x479470 + 12 * b), b)
                                                                          for b in first), "indexed bases")
    need("UI .273579", p, r"holds entries %s directly" % words_and(bases), "entries held directly")
    n[0] += 1
    if sorted(set(map(int, TR["entries_read_directly"])) | set(first)) != bases:
        diffs.append("table readers: the entries held directly are not those read directly and the indexed bases")
    # UI .273579 and table_readers: the unit icon 0x430b24 and the forts (session 99)
    cls = [exe.read(0x49854B + 24 * t, 1)[0] for t in range(25)]
    icon = [r for r in rd if r["routine"] == "0x430b24"]
    n[0] += 1
    if exe.read(0x430B35, 3) != bytes.fromhex("83fa09") or [t for t in range(25) if cls[t] == 10] != [19, 20, 21]:
        diffs.append("unit icon 0x430b24: the class test or the forts' class differs")
    need("table_readers 0x430b68", icon[0]["entry"] if icon else None, r"race left out for a unit of class 9 .*the forts 19-21 "
         r"\(class 10\) would get it too, but no fort reaches 0x430b24", "fort note")
    need("UI .273579", p, r"The unit icon 0x430b24 adds the owner's race to every unit type but class 9; the forts 19–21 \(class 10\) "
         r"would get it too, but no fort is ever a world unit or a list row \(forts exist only in battles, made from buildings by "
         r"0x42c024", "unit icon and the forts")


def check(data, spec_path, ui_path, exe):
    spec = open(spec_path, encoding="utf-8").read()
    ui = open(ui_path, encoding="utf-8").read()
    diffs, n = [], [0]

    def need(where, text, pattern, why):
        n[0] += 1
        if text is None:
            diffs.append("%s: paragraph not found" % where)
            return None
        m = re.search(pattern, text)
        if not m:
            diffs.append("%s: no statement '%s' (%s)" % (where, pattern, why))
        return m

    G, T, S = data["groups"], data["group_table"], data["sprite_file"]
    U = {d["frame_list"]: d for d in data["lists_without_group_entry"]["lists"]}
    num = lambda v: "{:,}".format(v)                                                             # noqa: E731
    # --- record tables (session 96)
    R = {t["address"]: t for t in data["record_tables"]["tables"]}
    p = para(spec, "394762")
    need("spec .394762", p, r"a sprite frame record, 0 in %d entries" % R["0x47d9a0"]["entries_without_picture"], "help entries without a picture")
    p = para(spec, "270416")
    need("spec .270416", p, "Table 0x4af448 gives one list to each Terrain Color: " + ", ".join(
        "%s %s" % (e[1], e[2]) for e in R["0x4af448"]["entries"]) + r"\.", "planet painting lists by Terrain Color")
    need("spec .270416", p, r"shows painting 2 of the chosen color['’]s list .*painting 0 with Small Spr\. on; 0x45ecd7", "the record World Creation shows")
    need("spec .270416", p, r"frame 1 of group 031 is empty \(0x442d8f\)", "what sets Small Spr.")
    # --- rules spec
    p = para(spec, "93650")
    need("spec .93650", p, r"as %d numbered groups \(%s frames" % (T["entries"], num(T["frames"])), "groups and frames")
    W = data["lists_without_group_entry"]
    need("spec .93650", p, r"name %d more frames in %d lists that have no group number" % (W["frames"], W["count"]), "lists without a group")
    need("spec .93650", p, r"whole font sheets of %s bytes together" % num(sum(s["bytes"] for s in S["unnamed_stretches"])), "unnamed stretches")
    names = spec_names(spec_path)
    n[0] += 1
    if sorted(names) != list(range(T["entries"])):
        diffs.append("spec group tables: groups %s have no row" % [g for g in range(T["entries"]) if g not in names])
    for d in G:
        n[0] += 1
        if names.get(d["group"], (None, None))[1] != d["frames"]:
            diffs.append("spec group tables: group %03d has %d frames, the spec says %s" % (d["group"], d["frames"], names.get(d["group"])))
    tech = U["0x48496c"]
    last = lambda d: h(int(d["file_end"], 16) - 148 * 148)                                       # noqa: E731
    m = re.search(r"^\[\.\d+\] (.*SPRITELG\.DAT offsets %s–%s\).*)$" % (tech["file_offset"], last(tech)), spec, re.M)
    need("spec, Technology paintings", m.group(1) if m else "", r"148×148", "offsets of the list 0x48496c")
    p = para(spec, "270416")
    e = U["0x484a8c"]
    need("spec .270416", p, r"five 148×148 paintings at 0x484a8c \(SPRITELG\.DAT offsets %s–%s\)" % (e["file_offset"], last(e)), "planet list")
    for a in ("0x484aec", "0x484b4c", "0x484bac", "0x484c0c"):
        need("spec .270416", p, r"%s \((?:SPRITELG\.DAT offsets )?%s–%s\)" % (a, U[a]["file_offset"], last(U[a])), "planet list " + a)
    # --- UI doc
    p = para(ui, "87525")
    need("UI .87525", p, r"16-byte frame records", "record size")
    need("UI .87525", p, r"0x481b0c = group 014 frame 3", "group 014 frame 3")
    need("UI .87525", p if data["group_014_frames"]["frames"][3]["record"] == "0x481b0c" else "", r"0x479554 = entry 19", "entry 19")
    need("UI .87525", p, r"%s lists have no group-table entry" % {21: "Twenty-one"}.get(len(U), str(len(U))), "count of lists without entry")
    rows = re.findall(r"^\[[a-z0-9]*\.\d+\] \| (0x[0-9a-f]+)((?:, 0x[0-9a-f]+)*)(?: \+ (\d+) × race)? \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", ui, re.M)
    seen = set()
    for a, more, step, after, frames, size, use in rows:
        addrs = [a] + [x for x in more.split(", ") if x]
        if step:
            addrs = [h(int(a, 16) + int(step) * r) for r in range(7)]
        if not all(x in U for x in addrs):
            continue
        for i, x in enumerate(addrs):
            n[0] += 1
            seen.add(x)
            d = U[x]
            sz = d["sizes"][0].replace("x", "×")
            fr = frames.strip().split()[0]
            if int(fr) != d["frames"] or (size.strip() not in (sz, "—")):
                diffs.append("UI U10.1 table, list %s: %s frames of %s, the doc says %s of %s" % (x, d["frames"], sz, frames.strip(), size.strip()))
            if i == 0:
                want = d["follows"].replace("group ", "group 0" if len(d["follows"]) == 8 else "group ")
                want = re.sub(r"group (\d+)$", lambda mm: "group %03d" % int(mm.group(1)), d["follows"])
                if after.strip() not in (want, "the list above") or (after.strip() == "the list above" and not d["follows"].startswith("list")):
                    diffs.append("UI U10.1 table, list %s: follows %s, the doc says %s" % (x, want, after.strip()))
    n[0] += 1
    if seen != set(U):
        diffs.append("UI U10.1 table: no row for %s" % sorted(set(U) - seen))
    p = para(ui, FILE_PARA)
    need("UI .%s" % FILE_PARA, p, r"%s bytes" % num(S["bytes"]), "file size")
    need("UI .%s" % FILE_PARA, p, r"%s frame records in %d lists" % (num(S["frame_records"]), S["frame_lists"]), "records and lists")
    need("UI .%s" % FILE_PARA, p, r"%s frames\) and %d lists" % (num(T["frames"]), len(U)), "group frames")
    for s in S["unnamed_stretches"]:
        need("UI .%s" % FILE_PARA, p, r"%s–%s \(%d × %d" % (s["file_offset"], s["file_end"], s["width"], s["height"]), "unnamed stretch")
        n[0] += 1
        if not all(v for k, v in s.items() if k.startswith("rows_")):
            diffs.append("unnamed stretch %s: a row comparison is false" % s["file_offset"])
    need("UI .%s" % FILE_PARA, p, r"closing record's \+0xc holds the file offset right after the list's last frame", "closing record")
    p = para(ui, FILE_PARA)
    need("UI .%s" % FILE_PARA, p, r"takes only groups 0 to %d \(it tests the number against 0x125\)" % (T["entries"] - 1), "group limit")
    need("UI .%s" % FILE_PARA, p, r"\(%s or %s;" % (", ".join(list(T["frame_delays"])[:-1]), list(T["frame_delays"])[-1]), "frame delays")
    need("UI .%s" % FILE_PARA, p if T["groups_with_flags"] == {str(g): 8 for g in range(86, 93)} else "",
         r"8 for the seven colonist figure groups 86–92 and 0 for all others", "flag word")
    p = para(ui, "112897")
    need("UI .112897", p, r"13 × 11 marker from frame list 0x481a5c \(%d records" % U["0x481a5c"]["frames"], "race markers")
    g14 = data["group_014_frames"]
    need("group 014", "frames %s" % g14["frames_held_by_nothing"], r"frames \[16, 18\]", "frames 16 and 18 held by nothing")
    check_part7(data, spec, ui, exe, need, diffs, n)
    print("sprite_groups.py --check: %d statements, %d differences" % (n[0], len(diffs)))
    for d in diffs:
        print("  " + d)
    return 1 if diffs else 0


FILE_PARA = "262063"      # the UI doc paragraph on the file's layout (session 94)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--sprites", default=None)
    ap.add_argument("--out", default=os.path.normpath(os.path.join(HERE, "..", "data", "sprite_groups.json")))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--ui", default=os.path.join(TOOLS, "ui.txt"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    exe = Exe(a.exe)
    path = a.sprites or os.path.join(os.path.dirname(os.path.abspath(a.exe)), "SPRITELG.DAT")
    with open(path, "rb") as f:
        sprites = f.read()
    if len(sprites) != SPRITES_SIZE or hashlib.sha256(sprites).hexdigest() != SPRITES_SHA:
        raise SystemExit("SPRITELG.DAT: %d bytes, SHA-256 %s: not the file this script was written for" % (
            len(sprites), hashlib.sha256(sprites).hexdigest()))
    data = build(exe, sprites, a.spec)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    print("wrote %s: %d groups with %d frames, %d lists without a group entry with %d frames, %d bytes of %d named" % (
        a.out, len(data["groups"]), data["group_table"]["frames"], data["lists_without_group_entry"]["count"],
        data["lists_without_group_entry"]["frames"], data["sprite_file"]["bytes_named_by_frame_records"], len(sprites)))
    if a.check:
        return check(data, a.spec, a.ui, exe)
    return 0


if __name__ == "__main__":
    sys.exit(main())
