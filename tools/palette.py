"""palette.py - write rewrite/data/palette.csv from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 13, part 1. The exe holds the live 256-colour table 0x4afbf0 (4 bytes an
entry: blue, green, red, 0) and 21 other colour tables that the code copies into parts of it:
the menu colours, the world-building colours, five planet colour sets, the two pieces of the game
colours, the advisor still colours and eleven still-picture tables (one of them held by nothing).
The script reads them all, checks every instruction that holds an address inside one of them
against the exe's relocation table, checks every copy by its bytes and the hand-read palette
routines by a SHA-256 of their bytes, and writes one CSV row per colour.

Usage (any Python 3.8+, no packages):
  python -I palette.py [--exe PATH] [--names PATH] [--out PATH]
  python -I palette.py --check [--spec PATH] [--ui PATH]
Defaults: exe = the GOG install, names.tsv, spec.txt and ui.txt = the Deadlock Tools folder
(two levels up from this script), out = ../data/palette.csv.
--check compares the palette statements of the rules spec (Appendix .121060, .122059) and of the
UI doc (U10.1 .115710 and .143006, the new paragraph on the colour tables, U11 .101182) with what
the script read; it prints every difference; exit code 1 if any. The sentences are matched by
their wording, so a rewording there can break a check: fix the script, not the documents.
The exe is opened read only; its SHA-256 must start c60867df.
"""
import argparse, hashlib, os, re, struct, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from buildings import Exe, load_names, DEF_EXE, TOOLS          # noqa: E402
from computer_players import fixups                            # noqa: E402

LIVE = 0x4AFBF0
MEMCPY = 0x45F2DC            # copy(destination, source, bytes)
REFRESH = 0x439BC0           # rebuild the palette and repaint the main window
STILL = 0x43CA91             # still screen(frame list, colour table, ms, text)
STILL_WINDOW = 0x43C940      # StillPic window(parent, x, y, w, frames, colours, first, count, text)
MOVIE_RANGE = 0x45424F       # movie palette range(first, count)
RACE_STILLS = 0x47A868       # 7 frame-list pointers, then 7 colour-table pointers (0x47a884), by race

# name, address, entries, first live index (None: nothing copies it), what it is
TABLES = [
    ("live", LIVE, 256, 0, "the live table every drawing surface and the logical palette are made from; these are its contents in the exe file"),
    ("world_building", 0x4AF4F0, 128, 16, "copied when the Approaching Gallius IV box 9850 opens (0x457ba2)"),
    ("after_world_building", 0x4AF6F0, 10, None, "10 entries after the table that nothing holds or copies"),
    ("menu", 0x4AF718, 236, 10, "the start-up and setup colours, copied by seven routines"),
    ("after_menu", 0x4AFAC8, 10, None, "10 entries after the table that nothing holds or copies"),
    ("advisor_still", 0x4AFAF0, 64, 80, "copied when a still picture is shown in a dialog's advisor box (0x4546ad)"),
    ("planet_0", 0x4AFFF0, 64, 16, "planet colour 0 Earth like"),
    ("planet_1", 0x4B00F0, 64, 16, "planet colour 1 Tropical"),
    ("planet_2", 0x4B01F0, 64, 16, "planet colour 2 Martian"),
    ("planet_3", 0x4B02F0, 64, 16, "planet colour 3 Icy"),
    ("planet_4", 0x4B03F0, 64, 16, "planet colour 4 Dry"),
    ("game_low", 0x4B04F0, 6, 10, "copied with the planet colours when a world is ready (0x43965c)"),
    ("game_high", 0x4B0508, 112, 144, "copied with the planet colours when a world is ready (0x43965c)"),
    ("version_still", 0x4B06C8, 236, 10, "still screen of the version text (frame list 0x48432c, 3000 ms)"),
    ("trademark_still", 0x4B0A78, 236, 10, "still screen of the trademark text (frame list 0x484cec, 7000 ms)"),
    ("unused", 0x4B0E28, 236, None, "held by nothing: game_low, world_building and game_high entries 144-245 in one table"),
    ("game_end_still", 0x4B11D8, 236, 10, "still screen of game-end messages 90 to 93 (frame list 0x484f9c, 45000 ms)"),
] + [("race_still_%d" % r, 0x4B1588 + 0x3B0 * r, 236, 10, "still screen of game-end message 94, race %d" % r) for r in range(7)]

PLANET_NAMES = ["Earth like", "Tropical", "Martian", "Icy", "Dry"]

# Every relocated dword whose value lies inside a table: where it is -> (value, form, routine, what the instruction does)
HOLDERS = {
    0x410B14: (0x4AFC18, "push", 0x410AFF, "copy: destination, menu"),
    0x410B0F: (0x4AF718, "push", 0x410AFF, "copy: source"),
    0x439695: (0x4AFC30, "push", 0x43965C, "copy: destination, planet 0"),
    0x439690: (0x4AFFF0, "push", 0x43965C, "copy: source"),
    0x4396AE: (0x4AFC30, "push", 0x43965C, "copy: destination, planet 1"),
    0x4396A9: (0x4B00F0, "push", 0x43965C, "copy: source"),
    0x4396C7: (0x4AFC30, "push", 0x43965C, "copy: destination, planet 2"),
    0x4396C2: (0x4B01F0, "push", 0x43965C, "copy: source"),
    0x4396E0: (0x4AFC30, "push", 0x43965C, "copy: destination, planet 3"),
    0x4396DB: (0x4B02F0, "push", 0x43965C, "copy: source"),
    0x4396F9: (0x4AFC30, "push", 0x43965C, "copy: destination, planet 4"),
    0x4396F4: (0x4B03F0, "push", 0x43965C, "copy: source"),
    0x43970D: (0x4AFC18, "push", 0x43965C, "copy: destination, game_low"),
    0x439708: (0x4B04F0, "push", 0x43965C, "copy: source"),
    0x439724: (0x4AFE30, "push", 0x43965C, "copy: destination, game_high"),
    0x43971F: (0x4B0508, "push", 0x43965C, "copy: source"),
    0x4399AB: (LIVE, "push", 0x439990, "the whole table is given to each drawing surface as its colour table (pointer 0x47fc94, first 0, count 256)"),
    0x439A1C: (LIVE, "mov ecx", 0x439A14, "the logical palette 0x47d520 is made from the table, and the table's entries 0-9, 246-255, 0 and 255 are written"),
    0x439EBB: (LIVE, "push", 0x439DF7, "a new drawing surface gets the whole table as its colour table (pointer 0x47fc94)"),
    0x43B2C9: (LIVE, "push", 0x43B267, "the whole table is copied behind a bitmap resource's header for CreateDIBitmap"),
    0x43C961: (LIVE, "add eax", 0x43C940, "copy: destination = table + 4 x first (StillPic window)"),
    0x43D28F: (0x4AFC18, "push", 0x43D264, "copy: destination, menu"),
    0x43D28A: (0x4AF718, "push", 0x43D264, "copy: source"),
    0x43D80A: (0x4AFC18, "push", 0x43D7FC, "copy: destination, menu"),
    0x43D805: (0x4AF718, "push", 0x43D7FC, "copy: source"),
    0x43DE95: (0x4AFC18, "push", 0x43DE1C, "copy: destination, menu"),
    0x43DE90: (0x4AF718, "push", 0x43DE1C, "copy: source"),
    0x440E3C: (0x4AFC18, "push", 0x440CE2, "copy: destination, menu"),
    0x440E37: (0x4AF718, "push", 0x440CE2, "copy: source"),
    0x440EDE: (0x4AFC18, "push", 0x440E56, "copy: destination, menu"),
    0x440ED9: (0x4AF718, "push", 0x440E56, "copy: source"),
    0x442D04: (0x4AFC18, "push", 0x442C84, "copy: destination, menu"),
    0x442CFF: (0x4AF718, "push", 0x442C84, "copy: source"),
    0x453755: (LIVE, "mov ecx", 0x45374C, "a movie's colours are written into the table (entries first to first + count - 1)"),
    0x45470D: (0x4AFD30, "push", 0x4546AD, "copy: destination, advisor_still"),
    0x454708: (0x4AFAF0, "push", 0x4546AD, "copy: source"),
    0x457BAD: (0x4AFC30, "push", 0x457B5C, "copy: destination, world_building"),
    0x457BA8: (0x4AF4F0, "push", 0x457B5C, "copy: source"),
    0x457C3C: (0x4AFC70, "push", 0x457B5C, "StillPic window: the colour source is the live table's own entry 32"),
    0x436D69: (0x4B11D8, "push", 0x436D06, "still screen: colour table"),
    0x436DD2: (0x4B11D8, "push", 0x436D06, "still screen: colour table"),
    0x43CC05: (0x4B06C8, "push", 0x43CB4E, "still screen: colour table"),
    0x43CC42: (0x4B0A78, "push", 0x43CB4E, "still screen: colour table"),
}
HOLDERS.update({RACE_STILLS + 28 + 4 * r: (0x4B1588 + 0x3B0 * r, "data", 0, "race still colour table pointer, race %d" % r) for r in range(7)})
FORM_BYTES = {"push": b"\x68", "mov ecx": b"\xb9", "add eax": b"\x81\xc0", "data": b""}
NO_FRAME = {0x439A14}        # routines that do not start with push ebp; mov ebp,esp

# Copies: address of the destination push -> (destination, source, bytes, routine, refresh follows, when)
COPIES = {
    0x410B13: (0x4AFC18, 0x4AF718, 0x3B0, 0x410AFF, True, "Mplayer launch (setup state 19)"),
    0x43D28E: (0x4AFC18, 0x4AF718, 0x3B0, 0x43D264, True, "setup state 2, the start menu 8900"),
    0x43D809: (0x4AFC18, 0x4AF718, 0x3B0, 0x43D7FC, True, "the Planet Type step of setup (state 9, dialog 9700 or its preset)"),
    0x43DE94: (0x4AFC18, 0x4AF718, 0x3B0, 0x43DE1C, True, "start of the setup state machine (main routine call 22)"),
    0x440E3B: (0x4AFC18, 0x4AF718, 0x3B0, 0x440CE2, True, "program start, after the main window is made"),
    0x440EDD: (0x4AFC18, 0x4AF718, 0x3B0, 0x440E56, True, "init of the Sales Pitch dialog 18400"),
    0x442D03: (0x4AFC18, 0x4AF718, 0x3B0, 0x442C84, True, "main routine call 17, the memory test, before its low-memory message box (0x47fac8 is 0, less than 12 MB and w[0x489d10] above 1)"),
    0x439694: (0x4AFC30, 0x4AFFF0, 0x100, 0x43965C, False, "world ready or game loaded, planet colour 0"),
    0x4396AD: (0x4AFC30, 0x4B00F0, 0x100, 0x43965C, False, "planet colour 1"),
    0x4396C6: (0x4AFC30, 0x4B01F0, 0x100, 0x43965C, False, "planet colour 2"),
    0x4396DF: (0x4AFC30, 0x4B02F0, 0x100, 0x43965C, False, "planet colour 3"),
    0x4396F8: (0x4AFC30, 0x4B03F0, 0x100, 0x43965C, False, "planet colour 4"),
    0x43970C: (0x4AFC18, 0x4B04F0, 0x18, 0x43965C, False, "after the planet colours, every planet colour"),
    0x439723: (0x4AFE30, 0x4B0508, 0x1C0, 0x43965C, True, "after the planet colours, every planet colour"),
    0x45470C: (0x4AFD30, 0x4AFAF0, 0x100, 0x4546AD, True, "a still picture is shown in a dialog's advisor box (callers 0x454936 in 0x454851, 0x45ad60 in the Research init 0x45ac91, 0x45b9ce in Select Your Race 0x45b95f)"),
    0x457BAC: (0x4AFC30, 0x4AF4F0, 0x200, 0x457B5C, False, "init of the Approaching Gallius IV box 9850"),
}

# Hand-read routines: start -> (end, SHA-256 of the bytes [start, end), what it is)
ROUTINES = {
    0x43965C: (0x439737, "", "planet colours: switch on the byte 0x47fb6c (0 to 4, jump table 0x439676; a larger value copies no planet set), then game_low and game_high, then the refresh"),
    0x439957: (0x439990, "", "start-up: GetSystemPaletteEntries of the screen, entries 0-9 into 0x4d2d1c and 246-255 into 0x4d2d44"),
    0x439990: (0x4399D1, "", "the live table to the DC (+0x18) of each of the 10 surface records 0x4dcd84 (28 bytes) that has one"),
    0x4399D1: (0x439A14, "", "select the palette 0x47d924 into a DC, realize it, select the old one back"),
    0x439A14: (0x439B2C, "", "logical palette 0x47d520: entry i = red, green, blue of the live table, flag 5; then entries i = 0-9 and 255 - i from the 20 saved system colours 0x4d2d1c[i] and [19 - i], flag 0, written into the live table too; then, unless 0x4dd8f4 is 1 and 0x4dd8f8 is 8, live entry 0 black and 255 white (the logical palette's entry 10 gets black, then white)"),
    0x439B2C: (0x439BAC, "", "rebuild: the old palette freed, 0x439a14, CreatePalette, select and realize on the main DC 0x4dd8d8, 0x439990"),
    0x439BAC: (0x439BC0, "", "rebuild, then select and realize in the DC given"),
    0x439BC0: (0x439BE5, "", "refresh: rebuild for the main DC, then InvalidateRect of the main window"),
    0x43C940: (0x43C973, "", "StillPic window, its first part: copy(live table + 4 x first, colour source, 4 x count), then the refresh"),
    0x43CA91: (0x43CB4E, "", "still screen: calls the StillPic window with first 10 and count 236"),
    0x45374C: (0x4537DB, "", "movie palette: for i = first to first + count - 1 (0x4a7608, 0x4a760c) the live entry i gets red, green, blue = 4 x the movie's bytes at handle + 0x6c + 3 i (low 8 bits); then the palette is rebuilt for the active window's DC"),
    0x45424F: (0x454266, "", "movie palette range: first -> 0x4a7608, count -> 0x4a760c"),
    0x436D06: (0x436E83, "", "game-end handler: message 90 or 91 the still 0x484f9c with table 0x4b11d8, 92 or 93 the same with the defeat speech, 94 the local player's race still (frames 0x47a868[race], colours 0x47a884[race]); each only when the movie does not play"),
}

# Still screens: address of the call -> (frame list, colour table, ms, what)
STILLS = {
    0x43CC0E: (0x48432C, 0x4B06C8, 3000, "version text, when the first intro movie does not play"),
    0x43CC4B: (0x484CEC, 0x4B0A78, 7000, "trademark text"),
    0x436D72: (0x484F9C, 0x4B11D8, 45000, "game-end messages 90 and 91, when the movie does not play"),
    0x436DDB: (0x484F9C, 0x4B11D8, 45000, "game-end messages 92 and 93, when the movie does not play"),
}
RACE_STILL_CALL = 0x436E6D
# Movie range calls: address of the call -> (first, count, when)
MOVIE_CALLS = {
    0x43CB60: (10, 236, "start of the intro routine 0x43cb4e"),
    0x43CC66: (80, 64, "end of the intro routine"),
    0x454550: (10, 236, "before the victory or defeat movie (0x454473)"),
    0x45456D: (80, 64, "after the victory or defeat movie"),
}

COLUMNS = ["table", "table_address", "entry", "palette_index", "address", "blue", "green", "red", "fourth_byte", "rgb"]


def h(v):
    return "0x%x" % v


def u32(exe, a):
    return struct.unpack("<I", exe.read(a, 4))[0]


def frame_start(exe, a):
    """Start of the routine an instruction is in: the nearest push ebp; mov ebp,esp at or before it."""
    while exe.read(a, 3) != b"\x55\x8b\xec":
        a -= 1
    return a


def call_target(exe, a):
    if exe.read(a, 1) != b"\xe8":
        raise ValueError("no call at 0x%x" % a)
    return (a + 5 + struct.unpack("<i", exe.read(a + 1, 4))[0]) & 0xFFFFFFFF


def calls_to(exe, target):
    va, size = exe.secs[0][0], exe.secs[0][1]
    code = exe.read(va, exe.secs[0][3])
    out, i = [], code.find(b"\xe8")
    while i >= 0 and i + 5 <= len(code):
        if (va + i + 5 + struct.unpack_from("<i", code, i + 1)[0]) & 0xFFFFFFFF == target:
            out.append(va + i)
        i = code.find(b"\xe8", i + 1)
    return out


def spans():
    return [(a, a + 4 * n, name) for name, a, n, _, _ in TABLES]


def table_of(a):
    for lo, hi, name in spans():
        if lo <= a < hi:
            return name
    return None


def read_tables(exe):
    out = {}
    for name, a, n, first, _ in TABLES:
        d = exe.read(a, 4 * n)
        out[name] = [tuple(d[4 * i:4 * i + 4]) for i in range(n)]
    # the tables lie in three runs with nothing between them
    sp = sorted(spans())
    runs = []
    for lo, hi, _ in sp:
        if runs and runs[-1][1] == lo:
            runs[-1][1] = hi
        else:
            runs.append([lo, hi])
    if [(h(a), h(b)) for a, b in runs] != [("0x4af4f0", "0x4b2f58")]:
        raise ValueError("table runs %s" % [(h(a), h(b)) for a, b in runs])
    return out


def check_holders(exe):
    """Every relocated dword with a value inside a table must be listed in HOLDERS, in the form given."""
    fx = fixups(exe)
    lo, hi = min(s[0] for s in spans()), max(s[1] for s in spans())
    found = {}
    for x in sorted(fx):
        try:
            v = u32(exe, x)
        except Exception:
            continue
        if lo <= v < hi and table_of(v):
            found[x] = v
    if sorted(found) != sorted(HOLDERS):
        raise ValueError("holders: found %s, listed %s" % ([h(x) for x in sorted(set(found) - set(HOLDERS))],
                                                            [h(x) for x in sorted(set(HOLDERS) - set(found))]))
    code_lo, code_hi = exe.secs[0][0], exe.secs[0][0] + exe.secs[0][1]
    out = []
    for x in sorted(HOLDERS):
        v, form, routine, what = HOLDERS[x]
        if found[x] != v:
            raise ValueError("holder 0x%x holds 0x%x" % (x, found[x]))
        fb = FORM_BYTES[form]
        if form == "data":
            if code_lo <= x < code_hi:
                raise ValueError("holder 0x%x is in the code" % x)
            out.append((x, v, form, 0, what))
            continue
        if exe.read(x - len(fb), len(fb)) != fb:
            raise ValueError("holder 0x%x: not %s" % (x, form))
        ins = x - len(fb)
        if routine not in NO_FRAME and frame_start(exe, ins) != routine:
            raise ValueError("holder 0x%x: routine 0x%x" % (x, frame_start(exe, ins)))
        if routine in NO_FRAME and not routine <= ins < ROUTINES[routine][0]:
            raise ValueError("holder 0x%x outside 0x%x" % (x, routine))
        out.append((ins, v, form, routine, what))
    # a table address that is no relocated dword would be a byte pattern only: report how many there are
    return out


def check_copies(exe):
    """Each copy is  push bytes; push source; push destination; call 0x45f2dc; add esp,0xc."""
    for p, (dst, src, n, routine, refresh, when) in sorted(COPIES.items()):
        want = b"\x68" + struct.pack("<I", src) + b"\x68" + struct.pack("<I", dst)
        if exe.read(p - 5, 10) != want or call_target(exe, p + 5) != MEMCPY or exe.read(p + 10, 3) != b"\x83\xc4\x0c":
            raise ValueError("copy at 0x%x" % p)
        big, small = b"\x68" + struct.pack("<I", n), b"\x6a" + bytes([n & 0xFF])
        if not (exe.read(p - 10, 5) == big or (n < 0x80 and exe.read(p - 7, 2) == small)):
            raise ValueError("copy at 0x%x: size" % p)
        if frame_start(exe, p) != routine:
            raise ValueError("copy at 0x%x: routine" % p)
        follows = exe.read(p + 13, 1) == b"\xe8" and call_target(exe, p + 13) == REFRESH
        if follows != refresh:
            raise ValueError("copy at 0x%x: refresh" % p)
        if (dst - LIVE) % 4 or n % 4 or src not in [t[1] for t in TABLES]:
            raise ValueError("copy at 0x%x: not whole entries" % p)
    # every call of the copy routine that names a table is one of these (the holders check lists the pushes);
    # every source and destination push in HOLDERS marked 'copy:' belongs to one copy
    pushes = {x - 1 for x, (v, form, r, what) in HOLDERS.items() if what.startswith("copy:") and form == "push"}
    if pushes != set(COPIES) | {p - 5 for p in COPIES}:
        raise ValueError("copy pushes and COPIES differ")
    # the planet switch
    if exe.read(0x43965F, 23) != bytes.fromhex("0fbe056cfb470083f8040f8796000000ff248576964300"):
        raise ValueError("planet switch")
    cases = list(struct.unpack("<5I", exe.read(0x439676, 20)))
    if cases != [0x43968A, 0x4396A3, 0x4396BC, 0x4396D5, 0x4396EE]:
        raise ValueError("planet switch cases %s" % [h(c) for c in cases])
    for c, case in enumerate(cases):
        if case + 10 != sorted(p for p in COPIES if COPIES[p][1] == 0x4AFFF0 + 0x100 * c)[0]:
            raise ValueError("planet case %d" % c)
    if set(calls_to(exe, 0x43965C)) != {0x438778, 0x4398D7}:
        raise ValueError("callers of 0x43965c")
    if set(calls_to(exe, 0x4546AD)) != {0x454936, 0x45AD60, 0x45B9CE}:
        raise ValueError("callers of 0x4546ad")
    if [frame_start(exe, c) for c in (0x454936, 0x45AD60, 0x45B9CE, 0x454550)] != [0x454851, 0x45AC91, 0x45B95F, 0x454473]:
        raise ValueError("routines of the advisor still callers")
    # the memory test: cmp d[0x47fac8],0; jne; then the copy
    if exe.read(0x442CD9, 32) != bytes.fromhex("83fb0c0f8dad00000066833d109d4800010f8e9f000000833dc8fa4700007563"):
        raise ValueError("memory test")


def check_routines(exe, show=False):
    for a, (end, sha, what) in sorted(ROUTINES.items()):
        got = hashlib.sha256(exe.read(a, end - a)).hexdigest()[:16]
        if show:
            print("    0x%X: \"%s\"," % (a, got))
        elif got != HASHES[a]:
            raise ValueError("routine 0x%x changed (%s)" % (a, got))


HASHES = {
    0x436D06: "bec3827725b8e552",
    0x43965C: "2b5326d746619093",
    0x439957: "9ce0d9611fa54c4d",
    0x439990: "758e7a70b97142c7",
    0x4399D1: "368cae82ac5351e7",
    0x439A14: "a7e10f56ace0678d",
    0x439B2C: "2eff50606a1fc040",
    0x439BAC: "cc6a4723b97284fb",
    0x439BC0: "e875246274aa2e3d",
    0x43C940: "ab51bfd3e850ceae",
    0x43CA91: "807329eb486e7603",
    0x45374C: "f36b1a590e65bf98",
    0x45424F: "d9f4ccc03b4ec148",
}


def check_stills(exe):
    if set(calls_to(exe, STILL)) != set(STILLS) | {RACE_STILL_CALL}:
        raise ValueError("callers of the still screen: %s" % [h(c) for c in calls_to(exe, STILL)])
    for c, (frames, table, ms, what) in STILLS.items():
        want = b"\x68" + struct.pack("<I", ms) + b"\x68" + struct.pack("<I", table) + b"\x68" + struct.pack("<I", frames)
        if exe.read(c - 15, 15) != want:
            raise ValueError("still call at 0x%x" % c)
    # the race still: push d[race*4 + 0x47a884]; mov eax,[0x47fa78]; movsx eax,b[eax+2]; push d[eax*4 + 0x47a868]
    if exe.read(RACE_STILL_CALL - 23, 23) != bytes.fromhex("ff348584a84700a178fa47000fbe4002ff348568a84700") or \
       exe.read(RACE_STILL_CALL - 37, 5) != b"\x68" + struct.pack("<I", 45000):
        raise ValueError("race still call")
    ptrs = struct.unpack("<14I", exe.read(RACE_STILLS, 56))
    if list(ptrs[7:]) != [0x4B1588 + 0x3B0 * r for r in range(7)]:
        raise ValueError("race still colour tables")
    fx = fixups(exe)
    if any(RACE_STILLS + 4 * i not in fx for i in range(14)):
        raise ValueError("race still pointers are not relocated")
    # the StillPic window: its two callers and their first, count
    if set(calls_to(exe, STILL_WINDOW)) != {0x43CAF5, 0x457C4A}:
        raise ValueError("callers of the StillPic window")
    if exe.read(0x43CADE, 23) != bytes.fromhex("ff751468ec0000006a0aff750c5256575 0ff35c4d84d00".replace(" ", "")):
        raise ValueError("still screen: first and count")
    if exe.read(0x457C32, 24) != bytes.fromhex("6817f04a006a0a6a206870fc4a00686c4f4800526a145053"):
        raise ValueError("world-building box: StillPic call")
    # copy inside the StillPic window: count << 2, source [ebp+0x1c], first << 2 + table
    if exe.read(0x43C94F, 23) != bytes.fromhex("8b4524c1e00250ff751c8b4520c1e00281c0f0fb4a0050"):
        raise ValueError("StillPic window copy")
    if call_target(exe, 0x43C966) != MEMCPY or call_target(exe, 0x43C96E) != REFRESH:
        raise ValueError("StillPic window calls")
    return list(ptrs[:7])


def check_movie(exe):
    if set(calls_to(exe, MOVIE_RANGE)) != set(MOVIE_CALLS):
        raise ValueError("callers of the movie range")
    for c, (first, count, when) in MOVIE_CALLS.items():
        a = (b"\x68" + struct.pack("<I", count)) if count >= 0x80 else b"\x6a" + bytes([count])
        want = a + b"\x6a" + bytes([first])
        if exe.read(c - len(want), len(want)) != want:
            raise ValueError("movie range call at 0x%x" % c)
    start = struct.unpack("<2I", exe.read(0x4A7608, 8))
    if start != (80, 64):
        raise ValueError("movie range in the file %s" % (start,))
    if set(calls_to(exe, 0x45374C)) != {0x4539C7, 0x453FF9}:
        raise ValueError("callers of the movie palette copy")
    return start


def relations(T):
    """Statements on equal tables, each checked."""
    def same(a, ia, b, ib, n):
        return T[a][ia:ia + n] == T[b][ib:ib + n]
    out = []
    facts = [
        ("advisor_still equals world_building entries 64-127 (live 80-143)", same("advisor_still", 0, "world_building", 64, 64)),
        ("menu entries 0-5 (live 10-15) equal game_low", same("menu", 0, "game_low", 0, 6)),
        ("menu entries 134-235 (live 144-245) equal game_high entries 0-101", same("menu", 134, "game_high", 0, 102)),
        ("unused = game_low, then world_building, then game_high entries 0-101",
         T["unused"] == T["game_low"] + T["world_building"] + T["game_high"][:102]),
        ("the live table's file contents at 16-79 equal planet_0", same("live", 16, "planet_0", 0, 64)),
        ("the live table's file contents at 192-245 and 255 equal game_high entries 48-101 and 111",
         same("live", 192, "game_high", 48, 54) and same("live", 255, "game_high", 111, 1)),
        ("the live table's file contents at 0-9, 80-191 and 246-254 are black", all(q[:3] == (0, 0, 0) for q in T["live"][0:10] + T["live"][80:192] + T["live"][246:255])),
        ("the live table's file contents at 10-15 differ from game_low but for entry 14",
         [i for i in range(6) if T["live"][10 + i] == T["game_low"][i]] == [4]),
        ("game_high entries 102-110 (live 246-254) are blue 255, green 0, red 255 and entry 111 (live 255) is white",
         T["game_high"][102:] == [(255, 0, 255, 0)] * 9 + [(255, 255, 255, 0)]),
        ("the fourth byte of every entry of every table is 0", all(q[3] == 0 for t in T.values() for q in t)),
        ("after_world_building is ten times blue 255, green 0, red 255", T["after_world_building"] == [(255, 0, 255, 0)] * 10),
        ("after_menu is eight times blue 255, green 0, red 255, then 0, 255, 255 and 255, 255, 255",
         T["after_menu"] == [(255, 0, 255, 0)] * 8 + [(0, 255, 255, 0), (255, 255, 255, 0)]),
    ]
    for text, ok in facts:
        if not ok:
            raise ValueError("no longer true: " + text)
        out.append(text)
    live = T["live"]
    nb = [i for i in range(256) if live[i][:3] != (0, 0, 0)]
    runs, s = [], None
    for i in range(257):
        on = i < 256 and live[i][:3] != (0, 0, 0)
        if on and s is None:
            s = i
        if not on and s is not None:
            runs.append("%d-%d" % (s, i - 1) if i - 1 > s else "%d" % s)
            s = None
    out.append("the live table's file contents: %d entries are not black (%s)" % (len(nb), ", ".join(runs)))
    return out, len(nb)


# --- the index rule: ramps and shades, the box fill's modes, the unused tint table (session 97)
# A palette index is a ramp (bits 3-7, entries 8 r to 8 r + 7) and a shade (bits 0-2, 0 the darkest, 7 the lightest).
# The code keeps a pixel's ramp with an and of 0xf8 and changes or reads only its shade; no table holds the ramps.
BOX_FILL = (0x43A565, 0x43A60F, "069ec79017b3882e")   # 0x43a565(x, y, w, h, value, mode)
SHADE_SHIFT = (0x4549EE, 0x454A4A, "45e7d8fb70103e46")  # mode 0 (enter frame; called only at 0x43a5e1)
TINT = (0x454A4A, 0x454A95, "bb9dad601dcea57f")       # mode 2 (enter frame; called only at 0x43a5fa)
TINT_TABLE = (0x4ADC18, bytes([206, 204, 202, 200, 198, 196, 194, 192]), 0x454A7F)
BOX_SWITCH = (0x43A5CB, "8b5d1c83eb01720774134b741e")   # mov ebx,d[ebp+0x1c]; sub ebx,1; jb mode 0; je mode 1; dec ebx; je mode 2
OVERVIEW = (0x44B58F, 0x44B5D8, "ee201fcf7bbb745e")   # 0x44b58f(terr, x, y, scale, value, mode): its box fill call 0x44b5c3 passes both on
# call -> (address of the value push, its bytes, address of the mode push, its bytes, mode, value, what)
BOX_CALLS = {
    0x4210E5: (0x4210DB, "6a00", 0x4210D9, "6a01", 1, "0", "fill with colour 0"),
    0x4241FD: (0x4241F5, "50", 0x4241F3, "6a01", 1, "eax", "fill with the colour in eax"),
    0x4243C7: (0x4243BF, "6a00", 0x4243BD, "6a01", 1, "0", "fill with colour 0"),
    0x4244CD: (0x4244C2, "50", 0x4244B1, "6a01", 1, "eax", "fill with d[0x478064 + 4 n] + 0xe5"),
    0x424519: (0x42450E, "50", 0x4244FD, "6a01", 1, "eax", "fill with d[0x478064 + 4 n] + 0xea"),
    0x424847: (0x42483B, "6a00", 0x424839, "6a01", 1, "0", "fill with colour 0"),
    0x427361: (0x42734F, "6a00", 0x42734D, "6a01", 1, "0", "fill the surface with colour 0"),
    0x430346: (0x43033E, "6a0b", 0x43033C, "6a01", 1, "11", "fill with colour 11"),
    0x431D6F: (0x431D60, "6a02", 0x431D5E, "6a00", 0, "2", "top-down world view 0x431c82: the inner 30 x 30 of a cell whose "
               "territory is selected or marked (+0x1c bits 0, 1) two shades lighter"),
    0x432E27: (0x432E13, "6a00", 0x432E11, "6a01", 1, "0", "fill the view with colour 0"),
    0x43B455: (0x43B443, "6a00", 0x43B441, "6a01", 1, "0", "fill the surface with colour 0"),
    0x44B5C3: (0x44B5BC, "ff7518", 0x44B5B9, "ff751c", None, "its argument", "overview 0x44b58f passes on its own value and mode"),
    0x44D29B: (0x44D291, "6a0b", 0x44D28F, "6a01", 1, "11", "fill with colour 11"),
    0x45AA79: (0x45AA67, "6a00", 0x45AA65, "6a01", 1, "0", "fill the surface with colour 0"),
}
OVERVIEW_CALLS = {
    0x44B820: (0x44B814, "6afe", 0x44B812, "6a00", 0, "-2", "two shades darker"),
    0x44B9DB: (0x44B9CF, "6a03", 0x44B9CD, "6a00", 0, "3", "three shades lighter"),
    0x44BA0D: (0x44BA01, "6afd", 0x44B9FF, "6a00", 0, "-3", "three shades darker"),
    0x44BA5B: (0x44BA50, "50", 0x44BA45, "6a01", 1, "eax", "fill with the low byte of the territory's word +0x24 when it is not 0"),
}
# every instruction that keeps a pixel's ramp (and with 0xf8): address -> (bytes, routine, what the routine does)
RAMP_MASKS = {
    0x432647: ("25f8000000", 0x432622, "highlighted isometric cell: shade + argument, at most 7"),
    0x4326AF: ("25f8000000", 0x432622, None), 0x4326EF: ("25f8000000", 0x432622, None), 0x432748: ("25f8000000", 0x432622, None),
    0x43282B: ("81e2f8000000", 0x4327AD, "highlighted isometric cell with roads"),
    0x4328A2: ("25f8000000", 0x4327AD, None), 0x4328F0: ("25f8000000", 0x4327AD, None), 0x432957: ("25f8000000", 0x4327AD, None),
    0x43C2CB: ("81e3f8000000", 0x43C29E, "counts sea pixels (ramp 0x40) in a 5 x 5 block of the world picture"),
    0x43C367: ("81e3f8000000", 0x43C2F7, "grid to land: the world-picture pixels under a square"),
    0x43E6CE: ("81e3f8000000", 0x43E5B1, "world picture rivers"),
    0x43E800: ("25f8000000", 0x43E5B1, None),
    0x43EA96: ("25f8000000", 0x43EA14, "world picture shading pass"),
    0x43EB41: ("25f8000000", 0x43EA14, None),
    0x4497A6: ("24f8", 0x4496E9, "battle ground shade smoothing (detail 3 and up)"),
    0x4497F6: ("81e3f8000000", 0x4497D7, "battle ground ramp edge clean-up (detail 4)"),
    0x449802: ("25f8000000", 0x4497D7, None), 0x449817: ("25f8000000", 0x4497D7, None), 0x449824: ("25f8000000", 0x4497D7, None),
    0x44986F: ("25f8000000", 0x4497D7, None), 0x44987C: ("25f8000000", 0x4497D7, None), 0x4498AF: ("25f8000000", 0x4497D7, None),
    0x4498C3: ("25f8000000", 0x4497D7, None), 0x4498D6: ("25f8000000", 0x4497D7, None),
    0x454A35: ("8027f8", 0x4549EE, "the box fill's shade shift (mode 0)"),
    0x454C7A: ("8027f8", 0x454C4D, "horizontal line of colour -1: two shades darker"),
    0x454CB6: ("8027f8", 0x454C89, "vertical line of colour -1: two shades darker"),
    0x4551B2: ("8027f8", 0x4550DB, "line darkening by four shades, clipped per pixel"),
}


def index_rule(exe):
    from computer_players import calls_of, dword_hits
    from sprite_groups import pushes_back
    fx = fixups(exe)
    for a, e, want in (BOX_FILL, SHADE_SHIFT, TINT, OVERVIEW):
        got = hashlib.sha256(exe.read(a, e - a)).hexdigest()[:16]
        if got != want:
            raise SystemExit("index rule: routine %s hash %s" % (h(a), got))
        if [x for x in dword_hits(exe, a, a + 1) if x in fx]:
            raise SystemExit("index rule: routine %s is held by a dword" % h(a))
    if sorted(calls_of(exe, SHADE_SHIFT[0])) != [0x43A5E1] or sorted(calls_of(exe, TINT[0])) != [0x43A5FA]:
        raise SystemExit("index rule: the shade shift or the tint has another caller")
    if exe.read(BOX_SWITCH[0], len(BOX_SWITCH[1]) // 2).hex() != BOX_SWITCH[1]:
        raise SystemExit("index rule: the box fill's mode switch differs")
    a, want, holder = TINT_TABLE
    if exe.read(a, 8) != want or exe.read(holder - 2, 6).hex() != "0a8018dc4a00":     # or al,b[eax+0x4adc18]
        raise SystemExit("index rule: tint table")
    if sorted(x for x in dword_hits(exe, a, a + 8) if x in fx) != [holder]:
        raise SystemExit("index rule: the tint table has another holder")
    modes = []
    for target, calls in ((BOX_FILL[0], BOX_CALLS), (OVERVIEW[0], OVERVIEW_CALLS)):
        if sorted(calls_of(exe, target)) != sorted(calls):
            raise SystemExit("index rule: calls of %s differ" % h(target))
        for c, (va, vb, ma, mb, mode, value, what) in calls.items():
            p = pushes_back(exe, c, 6)
            if p[4] != va or p[5] != ma or exe.read(va, len(vb) // 2).hex() != vb or exe.read(ma, len(mb) // 2).hex() != mb:
                raise SystemExit("index rule: call %s: value or mode push differs" % h(c))
            modes.append((c, target, mode, value, what))
    if any(m == 2 for _, _, m, _, _ in modes):
        raise SystemExit("index rule: a call passes mode 2")
    for a, (b, r, what) in RAMP_MASKS.items():
        if exe.read(a, len(b) // 2).hex() != b:
            raise SystemExit("index rule: mask %s differs" % h(a))
    tint = [(s, (s & 7) | want[s & 7]) for s in range(8)]
    return {"modes": modes, "tint": tint}


def index_lines(rule):
    L = ["Index rule (session 97): a palette index is a ramp, bits 3-7 (entries 8 r to 8 r + 7), and a shade, bits 0-2 (0 the darkest, "
         "7 the lightest). No table holds the ramps: the code keeps a pixel's ramp with an and of 0xf8 and changes only its shade.",
         "Box fill 0x43a565(x, y, w, h, value, mode), sha256 %s: mode 0 calls the shade shift 0x4549ee (each pixel: shade + value; "
         "below 0 -> 0, bit 3 set -> 7; so a value of 9 or more would reach the ramp bits; the calls use -3 to 3), mode 1 fills with "
         "colour value (0x454944), mode 2 calls the tint 0x454a4a. Calls (call, mode, value, what):" % BOX_FILL[2]]
    for c, target, mode, value, what in rule["modes"]:
        L.append("  %s%s, %s, %s, %s" % (h(c), "" if target == BOX_FILL[0] else " (through 0x44b58f)",
                                        "its argument" if mode is None else mode, value, what))
    L.append("No call passes mode 2, so the tint 0x454a4a and its table 0x4adc18 (the bytes %s, held only at 0x454a7f) are never "
             "used. The tint would set each pixel to (shade) | table[shade]: shades 0-7 -> %s (not a ramp in order: 2 and 3, 6 "
             "and 7 come out the wrong way round)." % (" ".join(str(x) for x in TINT_TABLE[1]),
                                                        ", ".join(str(v) for _, v in rule["tint"])))
    L.append("Instructions that keep a pixel's ramp, and with 0xf8 (address, routine, what the routine does):")
    for a, (b, r, what) in RAMP_MASKS.items():
        L.append("  %s, %s%s" % (h(a), h(r), ", " + what if what else ""))
    return L


def build(exe, names):
    T = read_tables(exe)
    holders = check_holders(exe)
    check_copies(exe)
    check_routines(exe)
    race_frames = check_stills(exe)
    movie_start = check_movie(exe)
    rel, nonblack = relations(T)
    rows = []
    for name, a, n, first, what in TABLES:
        for i, (b, g, r, x) in enumerate(T[name]):
            rows.append([name, h(a), i, "" if first is None else first + i, h(a + 4 * i), b, g, r, x, "#%02x%02x%02x" % (r, g, b)])
    return {"tables": T, "rows": rows, "holders": holders, "relations": rel, "nonblack": nonblack,
            "race_frames": race_frames, "movie_start": movie_start,
            "races": [names.get(("race", r), str(r)) for r in range(7)], "index_rule": index_rule(exe)}


def header(exe, data):
    L = []
    w = L.append
    w("palette.csv - DEADLOCK.exe v1.31 (GOG, SHA-256 c60867df...), made by rewrite/tools/palette.py")
    w("One row per colour of the %d colour tables of the exe. An entry is 4 bytes: blue, green, red and a fourth byte that is 0 in every table." % len(TABLES))
    w("Columns: table; table_address; entry = number in its table; palette_index = the live entry it is copied to (empty: nothing copies it); address; blue; green; red; fourth_byte; rgb = #rrggbb.")
    w("")
    w("The live table 0x4afbf0 (file offset 0x%x, 256 entries) is the colour table of every drawing surface and the source of the logical palette. Sprite pixels are indexes into it." % exe.off(LIVE))
    w("Tables (name, address, entries, live entries it fills, what it is):")
    for name, a, n, first, what in TABLES:
        to = "-" if first is None else "%d-%d" % (first, first + n - 1)
        if name.startswith("race_still_"):
            r = int(name[11:])
            what = "still screen of game-end message 94 for race %d %s (frame list %s)" % (r, data["races"][r], h(data["race_frames"][r]))
        w("  %s, %s, %d, %s, %s" % (name, h(a), n, to, what))
    w("")
    w("Copies into the live table, each  copy(destination, source, bytes)  by routine 0x45f2dc (address of the destination push, routine, source table, live entries, refresh 0x439bc0 right after, when):")
    for p, (dst, src, n, routine, refresh, when) in sorted(COPIES.items()):
        first = (dst - LIVE) // 4
        w("  %s, %s, %s, %d-%d, %s, %s" % (h(p), h(routine), table_of(src), first, first + n // 4 - 1, "refresh" if refresh else "no refresh", when))
    w("  0x43c961 in 0x43c940 (StillPic window): copy(live + 4 x first, colour source, 4 x count), then the refresh. Callers: 0x43caf5 (still screen 0x43ca91: first 10, count 236, the still's table) and 0x457c4a (box 9850 without its movie: first 32, count 10, source 0x4afc70 = the live table's own entry 32, so nothing changes).")
    w("Still screens 0x43ca91(frame list, colour table, ms, text) (call, frame list, colour table, ms, what):")
    for c, (frames, table, ms, what) in sorted(STILLS.items()):
        w("  %s, %s, %s, %d, %s" % (h(c), h(frames), table_of(table), ms, what))
    w("  %s, d[0x47a868 + 4 x race], d[0x47a884 + 4 x race], 45000, game-end message 94, when the movie does not play; race = byte +2 of the local player's record 0x47fa78" % h(RACE_STILL_CALL))
    w("Movies: 0x45374c writes live entries first to first + count - 1 from the movie's palette (each 6-bit component x 4) and rebuilds the palette. first, count = 0x4a7608, 0x4a760c: %d, %d in the file; set by 0x45424f (call, first, count, when):" % data["movie_start"])
    for c, (first, count, when) in sorted(MOVIE_CALLS.items()):
        w("  %s, %d, %d, %s" % (h(c), first, count, when))
    w("Planet colour: the byte 0x47fb6c (0 %s) picks the planet table in 0x43965c, which runs when a new world is ready (0x4398d7) and when a saved game is loaded (0x438778)." % ", ".join("%d %s" % (i, n) if i else n for i, n in enumerate(PLANET_NAMES)))
    w("Rebuild (0x439b2c, reached through 0x439bac and the refresh 0x439bc0): 0x439a14 makes the logical palette 0x47d520 from the live table (flag 5), then puts the 20 system colours read at start-up (0x439957) into entries 0-9 and 246-255 of both, then, unless the display has 1 plane and 8 bits a pixel (0x4dd8f4, 0x4dd8f8), sets live entry 0 black and 255 white; the palette is created and realized and every drawing surface gets the live table (0x439990). The system colours are not in the exe.")
    w("In play the live table therefore holds: 0-9 system colours, 10-15 game_low, 16-79 the planet table, 80-143 world_building entries 64-127 (equal to advisor_still) until a movie changes them, 144-245 game_high, 246-255 system colours.")
    w("Checked relations:")
    for t in data["relations"]:
        w("  " + t)
    w("")
    w("Every instruction and data dword that holds an address inside a table (from the relocation table; instruction, address held, routine, what it does):")
    for ins, v, form, routine, what in data["holders"]:
        w("  %s, %s (%s%s), %s, %s" % (h(ins), h(v), table_of(v), "" if table_of(v) != "live" else " entry %d" % ((v - LIVE) // 4),
                                     h(routine) if routine else "data", what))
    for l in index_lines(data["index_rule"]):
        w(l)
    w("Routines read by hand (the script checks a SHA-256 of their bytes):")
    for a, (end, sha, what) in sorted(ROUTINES.items()):
        w("  %s-%s: %s" % (h(a), h(end), what))
    return "".join("# " + l + "\n" if l else "#\n" for l in L)


def write_csv(exe, data, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(header(exe, data))
        f.write(",".join(COLUMNS) + "\n")
        for r in data["rows"]:
            f.write(",".join(str(x) for x in r) + "\n")


# ---------------------------------------------------------------- --check

def para(text, pid):
    m = re.search(r"^\[[a-z0-9]*\.%s\] (.*)$" % pid, text, re.M)
    return m.group(1) if m else None


def check(exe, data, spec_path, ui_path):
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

    T = data["tables"]
    by = {name: (a, cnt, first) for name, a, cnt, first, _ in TABLES}
    # --- spec Appendix
    row = para(spec, "121060")
    for name in ("live", "planet_0", "game_low", "game_high", "menu", "world_building", "advisor_still"):
        need("spec .121060", row, re.escape(h(by[name][0])), name)
    p = para(spec, "122059")
    need("spec .122059", p, r"Entries 16–79 come from the planet color table at 0x4afff0 \+ planet color × 256 bytes \(5 tables", "planet tables")
    need("spec .122059", p, r"entries 10–15 from 0x4b04f0 and 144–255 from 0x4b0508", "game pieces")
    need("spec .122059", p, r"entries 80–143 .{0,60}0x4af4f0", "world-building colours stay")
    need("spec .122059", p, r"Entries 0–9 and 246–255", "system colours")
    need("spec .122059", p, r"0x4af718, entries 10–245", "menu table")
    # --- UI U10.1 palette paragraph
    p = para(ui, "115710")
    need("UI .115710", p, r"DATA 0x4afbf0, file offset 0x%X, 1,024 bytes" % exe.off(LIVE), "address")
    need("UI .115710", p, r"\(%d entries are not black in the file\)" % data["nonblack"], "non-black count")
    need("UI .115710", p, r"0x43c940: entries 10–245 from the picture's own table", "still range")
    need("UI .115710", p, r"entries 32–41 from the table itself at 0x457c4a", "9850 call")
    need("UI .115710", p, r"entries 0–9 and 246–255 are replaced", "system colours")
    need("UI .115710", p, r"0x4dd8f4 = 1, 0x4dd8f8 = 8", "display test")
    # --- UI U10.1 colour tables paragraph (new in session 92): found by its first words
    m = re.search(r"^\[[a-z0-9.]+\] (Color tables in the exe \(session 92.*)$", ui, re.M)
    p = m.group(1) if m else None
    n[0] += 1
    if p is None:
        diffs.append("UI: the paragraph 'Color tables in the exe (session 92' is missing")
    else:
        for name, a, cnt, first, _ in TABLES:
            if name.startswith(("planet_", "race_still_", "after_")) and name != "planet_0":
                continue
            mm = need("UI colour tables", p, re.escape(h(a)) + r" \((\d+) entries(?:[^)]*?, live (\d+)–(\d+))?", name)
            if mm:
                if int(mm.group(1)) != cnt:
                    diffs.append("UI colour tables: %s has %d entries, the doc says %s" % (name, cnt, mm.group(1)))
                if first is not None and mm.group(2) and (int(mm.group(2)), int(mm.group(3))) != (first, first + cnt - 1):
                    diffs.append("UI colour tables: %s fills %d-%d, the doc says %s-%s" % (name, first, first + cnt - 1, mm.group(2), mm.group(3)))
        for r in sorted({c[3] for c in COPIES.values()}):
            need("UI colour tables", p, re.escape(h(r)), "copy routine")
        need("UI colour tables", p, r"0x47fb6c", "planet colour byte")
        need("UI colour tables", p, r"0x4b1588 \+ 944 × race \(236 entries each, pointers at 0x47a884\)", "race tables")
        need("UI colour tables", p, r"palette\.csv", "data file")
    # --- UI still screens
    p = para(ui, "143006")
    for c, (frames, table, ms, what) in STILLS.items():
        need("UI .143006", p, re.escape(h(frames)) + r"[^;.]*?%s ms" % format(ms, ","), what)
    need("UI .143006", p, r"message 94[^.]*0x47a868[^.]*0x47a884[^.]*45,000 ms", "race still")
    need("UI .143006", p, r"messages 90 to 93 show list 0x484f9c", "game-end still")
    # --- UI U11 movie palette
    p = para(ui, "101182")
    need("UI .101182", p, r"10–245 before a clip pop-up \(0x454550\) and on the start screen \(0x43cb59\); 80–143 after the pop-up \(0x454569\) and at 0x43cc62", "movie ranges")
    need("UI .101182", p, r"80–143 is also the range in the file", "movie range at start")
    # --- UI U4 .60322 and U10.1 .120624: the index rule's box fill calls (session 99); tied to the wording of the two paragraphs
    rule = data["index_rule"]
    modes = rule["modes"]
    direct = [m for m in modes if m[1] == BOX_FILL[0]]
    p = para(ui, "120624")
    need("UI .120624", p if all(m[2] != 2 for m in modes) else "", r"none of the %d calls \(%d direct, %d through 0x44b58f\) passes mode 2"
         % (len(modes), len(direct), len(modes) - len(direct)), "no call passes mode 2")
    need("UI .120624", p, r"through table 0x4adc18, shades 0–7 giving %s\)" % ", ".join(str(v) for _, v in rule["tint"]), "tint values")
    need("UI .120624", p, r"mode 0 shifts each pixel's shade \(index bits 0–2\) by value inside its 8-color ramp, held to 0–7 \(0x4549ee[:)]",
         "mode 0")
    for colour, sites in re.findall(r"colour (\d+) at ((?:0x[0-9a-f]+(?:, )?)+)", p or ""):
        for a in sites.split(", "):
            n[0] += 1
            hit = [m for m in direct if h(m[0]) == a]
            if not hit or hit[0][2] != 1 or str(hit[0][3]) != colour:
                diffs.append("UI .120624: %s is not a box fill call with mode 1 and colour %s" % (a, colour))
    top = [m for m in modes if "top-down world view" in m[4]]
    p = para(ui, "60322")
    need("UI .60322", p if len(top) == 1 else "", r"made two shades lighter when its territory is selected or marked in a picker \(\+0x1c bits 0, 1; "
         r"box fill 0x43a565 mode %s with value %s at %s: each pixel's shade \+ 2 inside its ramp, held to 7; not a tint" % (
             top[0][2], top[0][3], h(top[0][0])) if top else "", "top-down selected cells")
    print("palette.py --check: %d statements, %d rows, %d differences" % (n[0], len(data["rows"]), len(diffs)))
    for d in diffs:
        print("  " + d)
    return 1 if diffs else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--out", default=os.path.normpath(os.path.join(HERE, "..", "data", "palette.csv")))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--ui", default=os.path.join(TOOLS, "ui.txt"))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--hashes", action="store_true", help="print the routine hashes and stop")
    a = ap.parse_args()
    exe = Exe(a.exe)
    if a.hashes:
        check_routines(exe, show=True)
        return 0
    names = load_names(a.names)
    data = build(exe, names)
    write_csv(exe, data, a.out)
    print("wrote %s: %d tables, %d rows" % (a.out, len(TABLES), len(data["rows"])))
    if a.check:
        return check(exe, data, a.spec, a.ui)
    return 0


if __name__ == "__main__":
    sys.exit(main())
