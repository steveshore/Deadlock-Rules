"""fonts.py - write rewrite/data/fonts.json from DEADLOCK.exe v1.31 (GOG) and SPRITELG.DAT.

Rewrite plan data file 13, part 2. The game draws its own text with two bitmap fonts that the
start-up routine 0x43be88 cuts from two sprite frames (group 6 frame 0 in 11 x 11 cells, group 7
frame 0 in 13 x 13 cells) with the builder 0x44f977. The script reads the two frame records from
the exe, checks the builder, the selector, the text routines and the start-up routine by a SHA-256
of their bytes, cuts the glyphs from SPRITELG.DAT the way the builder does, checks every
instruction that holds a font cell against the exe's relocation table, lists every call of a text
routine (the script stops on a call not listed) with its font, colour and text, checks that every
font selection is undone before its routine goes on, and lists the calls of the Windows text
functions the exe imports and the dialog fonts of dialogs.json.

Usage (any Python 3.8+, no packages):
  python -I fonts.py [--exe PATH] [--sprites PATH] [--data DIR] [--out PATH]
  python -I fonts.py --check [--spec PATH] [--ui PATH]
  python -I fonts.py --hashes
Defaults: exe = the GOG install, sprites = SPRITELG.DAT beside the exe, spec.txt and ui.txt = the
Deadlock Tools folder, data = ../data (dialogs.json is read there), out = ../data/fonts.json.
--check compares the font statements of the UI doc (U10.1 .104819 and the four paragraphs after
it: .255188, .256301, .257878, .259681) with what the script read, and looks in the strings.json
beside --data for a text with a byte from 128 up; it prints every difference; exit code 1 if any. The sentences are
matched by their wording, so a rewording there can break a check: fix the script, not the
documents. Both files are opened read only; the exe's SHA-256 must start c60867df.
"""
import argparse, bisect, hashlib, json, os, re, struct, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from buildings import Exe, DEF_EXE, TOOLS                      # noqa: E402
from computer_players import fixups, calls_of, dword_hits      # noqa: E402
from strings import imports                                    # noqa: E402
from dialogs import ilen                                       # noqa: E402

SPRITES_SIZE = 10219930
SPRITES_SHA = "adc69c7fc618510516264552a076420c1cfeb725aab5b11114e4e00c1873b1ec"
GROUP_TABLE = 0x479470       # 12 bytes a group: +0 frame list, +4 animation script, +8 kind
GLOBAL_LIST = 0x47F140       # the 21 groups of the global sprite set, in loading order
SLOTS = 0x57E174             # two slot records of 0x190 bytes
SLOT_SIZE = 0x190
SCREEN_FONT = 0x4DD8FC
SCREEN_WIDTH = 0x4DD8EC
STARTUP = 0x43BE88
# slot, group, cell width, cell height, the builder call
FONTS = [(0, 6, 11, 11, 0x43BECA), (1, 7, 13, 13, 0x43BEDB)]

# The text module: address -> (name, arguments, bytes popped, what it does).
ROUTINES = {
    0x44F70C: ("newlines to spaces", "text", 4, "Every byte 10 of the text is replaced by a space, in place."),
    0x44F726: ("wrap", "text, width", 8,
               "Calls 0x44f70c, then breaks the text in place. For each line it adds the widths of the bytes, "
               "d[widths + 4 x byte - 0x80] with the byte unsigned and not range-checked, and remembers the last space, "
               "until the sum reaches the width or the text ends. When the sum has reached the width: the last space "
               "of the line becomes a newline and the next line starts after it; with no space in the line, the byte "
               "the scan stopped at becomes a newline if it is a space, else nothing is changed and the next line "
               "starts at that byte (a word wider than the width is not broken)."),
    0x44F783: ("draw glyph", "x, y, glyph, colour", 0x10,
               "Nothing is drawn while a surface cell (0x4d2d6c pixels, 0x4d2d74 width, 0x4d2d78 height) is 0. "
               "Source: bitmap + (glyph mod 16, signed) x cell width + (glyph >> 4, arithmetic) x cell height x 16 x "
               "cell width; destination: pixels + d[row offsets 0x4d2d70 + 4 x y] + x. For each of cell-height rows "
               "(source stride 16 x cell width, destination stride 0x4d2d7c) the row is drawn only when y >= drawing clip box top "
               "0x4dcea0 (the glyph's own y, not the row's) and y + row < drawing clip box bottom 0x4dcea8; in a drawn row the "
               "first widths[glyph] pixels are copied only when x >= drawing clip box left 0x4dce9c and x < drawing clip box right 0x4dcea4 - 1 "
               "(the glyph's own x: a glyph is never cut at the left or right edge, it is drawn whole or not at all). "
               "Pixel 0 is skipped, pixel 0xff is written as the colour argument's low byte, any other value as stored."),
    0x44F898: ("width of the widest line", "text", 4,
               "Per line: a byte 9 adds 16 - (sum and 15); a byte 32 to 127 adds its width; every other byte adds "
               "nothing; a byte 10 ends the line. Returns the largest sum."),
    0x44F902: ("height", "text", 4,
               "0 for an empty text, else (1 + the number of bytes 10) x (line height + 1)."),
    0x44F931: ("right-aligned x", "right, text", 8, "right - width of the widest line."),
    0x44F947: ("centred x", "box width, text", 8, "(box width - width of the widest line) >> 1, arithmetic."),
    0x44F95F: ("centred y", "box height, text", 8, "(box height - height) >> 1, arithmetic."),
    0x44F977: ("build a font slot", "bitmap, cell width, cell height, slot", 0x10,
               "slot = slot and 1. Nothing is done when bitmap equals the current bitmap cell 0x57e170. Else the "
               "slot record gets cell width, cell height and bitmap, and the current slot cell 0x4a1030 is set to -1. "
               "For each of the 96 cells (6 rows of 16, row by row; cell at bitmap + row x cell height x 16 x cell "
               "width + column x cell width) the width is 1 + the 1-based column of the rightmost pixel that is not 0 "
               "(1 for an empty cell); the largest 0-based row with a pixel that is not 0, over all cells, is kept. "
               "Then width 0 (the space) = 2 x cell width / 3 and line height = 4 x that largest row / 5 (integer "
               "divisions)."),
    0x44FA8B: ("select a font slot", "slot", 4,
               "slot = slot and 1. Nothing is done when it equals the current slot cell 0x4a1030; else the current "
               "cells are loaded from the slot record: cell width 0x4a1034, cell height 0x4a1038, widths pointer "
               "0x57e168, line height 0x57e16c, bitmap 0x57e170, and 0x4a1030 = slot."),
    0x44FAF7: ("draw text", "x, y, text, colour", 0x10,
               "A null text reports 'Null text in TextOut' (0x4a103c, through 0x430287) and draws nothing. When the "
               "current slot cell is -1, slot 0 is selected first. Per byte, to the closing 0: 10 sets x back to the "
               "start x and adds line height + 1 to y; 9 sets x = (x + 16) and 0x7ff0; any other byte draws glyph "
               "byte - 32 (0x44f783) and adds d[widths + 4 x (byte - 32)] to x, with no range check."),
    0x44FB7E: ("draw text centred in a box", "x, y, box width, box height, text, colour", 0x18,
               "x += 0x44f947(box width, text) unless box width is 0; y += 0x44f95f(box height, text) unless box "
               "height is 0; then 0x44faf7."),
    0x44FBC1: ("draw text right-aligned", "x, y, right, text, colour", 0x14,
               "x += 0x44f931(right, text), so the widest line ends at x + right; then 0x44faf7."),
}
MODULE_END = 0x44FBEA
HASHES = {
    0x44F70C: "60c579eba91d7b80", 0x44F726: "27c05b98844d7703", 0x44F783: "47f1a4612be97227",
    0x44F898: "a3908ec8ad858922", 0x44F902: "69e1fc58a862e3f0", 0x44F931: "bc87023859092106",
    0x44F947: "54a8ebd99aa12f17", 0x44F95F: "f26434ff1f724497", 0x44F977: "0922033c84892ab6",
    0x44FA8B: "f73cd13b986ba4a4", 0x44FAF7: "dba1dfab587c9163", 0x44FB7E: "a0916ff73aa9156d",
    0x44FBC1: "e1ee563582c732fe", 0x43BE88: "9853b0a9b2a2f042",
}
STARTUP_END = 0x43BF01

# Every relocated dword with an address of a font cell: holder -> address held.
CELL_HOLDERS = {
    "current slot, cell width, cell height (0x4a1030, 0x4a1034, 0x4a1038)": (0x4A1030, 0x4A103C, {
        0x43CA54: 0x4A1038, 0x43CA63: 0x4A1038, 0x44F7CF: 0x4A1034, 0x44F7DC: 0x4A1034, 0x44F7E9: 0x4A1038,
        0x44F889: 0x4A1038, 0x44F9C3: 0x4A1030, 0x44FA96: 0x4A1030, 0x44FAA8: 0x4A1034, 0x44FAB8: 0x4A1038,
        0x44FAEF: 0x4A1030, 0x44FB12: 0x4A1030}),
    "current widths pointer, line height, bitmap (0x57e168, 0x57e16c, 0x57e170)": (0x57E168, 0x57E174, {
        0x44F746: 0x57E168, 0x44F7E2: 0x57E170, 0x44F80F: 0x57E168, 0x44F8E0: 0x57E168, 0x44F926: 0x57E16C,
        0x44F990: 0x57E170, 0x44FACA: 0x57E168, 0x44FADA: 0x57E16C, 0x44FAEA: 0x57E170, 0x44FB31: 0x57E16C,
        0x44FB62: 0x57E168}),
    "slot records (0x57e174, 2 x 0x190 bytes)": (0x57E174, 0x57E494, {
        0x44F9A1: 0x57E174, 0x44F9AF: 0x57E178, 0x44F9BD: 0x57E300, 0x44FA33: 0x57E17C, 0x44FA66: 0x57E17C,
        0x44FA7F: 0x57E2FC, 0x44FAA2: 0x57E174, 0x44FAB2: 0x57E178, 0x44FAC4: 0x57E17C, 0x44FAD4: 0x57E2FC,
        0x44FAE4: 0x57E300}),
    "screen font (0x4dd8fc)": (0x4DD8FC, 0x4DD900, {
        0x424A9A: 0x4DD8FC, 0x430367: 0x4DD8FC, 0x431E4A: 0x4DD8FC, 0x433164: 0x4DD8FC, 0x43BEF0: 0x4DD8FC,
        0x43BEF6: 0x4DD8FC, 0x43CC52: 0x4DD8FC, 0x44A1C1: 0x4DD8FC, 0x45373D: 0x4DD8FC, 0x453E48: 0x4DD8FC}),
    "group 6 frame records (0x4842dc, 0x4842ec)": (0x4842DC, 0x4842FC, {0x43BEC6: 0x4842E4, 0x4794B8: 0x4842DC}),
    "group 7 frame records (0x48420c, 0x48421c)": (0x48420C, 0x48422C, {0x43BED7: 0x484214, 0x4794C4: 0x48420C}),
}

# Font selections: (routine, select call, restore call, what the routine is).
# Each selects slot 0 (push 0) and later puts the screen font back (push d[0x4dd8fc]).
BRACKETS = [
    (0x4247B3, 0x424912, 0x424A9E, "status panel, Production part (UI U2.4)"),
    (0x43029D, 0x43034D, 0x43036B, "network status line RECV/SEND; nothing calls this routine (UI U6.6)"),
    (0x431C82, 0x431CC2, 0x431E4E, "top-down world view, the per-territory overlays (UI U4.2)"),
    (0x432DFC, 0x4330F5, 0x433168, "isometric world view, the per-territory overlays (UI U4.3)"),
    (0x43CB4E, 0x43CB9D, 0x43CC56, "intro: the version and trademark still screens (UI U1.1)"),
    (0x44A0A7, 0x44A10D, 0x44A1C5, "settlement view, a flat building's label (UI U5.3)"),
    (0x4536DB, 0x4536F0, 0x453741, "movie caption, drawn over each frame (UI U11)"),
    (0x453D2E, 0x453E2C, 0x453E4C, "movie open, the caption's wrap (UI U11)"),
]
STARTUP_SELECT = 0x43BEFA
# Routines that draw or measure text and are reached from inside a selection (so they use slot 0 there).
IN_BRACKET = {0x431C08, 0x431A70, 0x43161D, 0x432B3A, 0x430CC3, 0x43C940, 0x4536DB, 0x453D2E}
# Of these, the routines that every call chain reaches only from inside the world views' selections.
WORLD_ONLY = {0x431C08, 0x431A70, 0x43161D, 0x432B3A, 0x430CC3}
# The intro's selection holds the two intro movies, whose routines have selections of their own
# (0x453d2e, 0x4536db). Both are skipped there, because the intro passes no caption: bytes checked.
INTRO_BYTES = [
    (0x43CBB4, "6a006a008d45f050e8", "INTRO1: 0x454402(name, 0, 0)"),
    (0x43CC13, "6a006a008d45e050e8", "INTRO2: 0x454402(name, 0, 0)"),
    (0x454426, "ff75106a01ff750c6aff", "0x454402 hands its third argument to 0x454013 as the fifth"),
    (0x4540E5, "ff7518ff750857ff35fc754a00e8", "0x454013 hands its fifth argument to 0x453d2e as the caption"),
    (0x453DFB, "837d14007450", "0x453d2e: no caption, no wrap and no selection"),
    (0x4536E6, "85db745c85f67458", "0x4536db: a null text or surface, nothing drawn and no selection"),
    (0x45385F, "85c07409", "0x4537db: the caption routine is called only when the video window's long 4 is not 0"),
]

FF = "0xff"
# Every call of a text routine from outside the module, but the selections:
# call -> (routine, what, font, colour, colour instruction, x / y / box as the code computes them, text).
# font: 0 = slot 0 inside a selection of the same routine; "world" = slot 0, called inside the world
# views' selections; "still" = slot 0 from the intro, the screen font from the game-end handler and
# from the dialog 0x457b5c; "screen" = the screen font (no selection is in force).
CALLS = {
    0x4243A3: (0x4242C8, "status panel, Research part (UI U2.4)", "screen", None, None,
               "box height 12, text 0x478154", "gives the y of the call 0x4243ac"),
    0x4243AC: (0x4242C8, "status panel, Research part (UI U2.4)", "screen", 0xFF, 0x424384,
               "x = the part's x + 0x20; y = the part's y + 0x44f95f(12, text 0x478154)",
               "name of the technology being researched: d[0x498bf8 + 40 x colony byte +0x3a] (technology record +0x14)"),
    0x424696: (0x4245B5, "status panel, Morale part (UI U2.4)", "screen", None, None,
               "box height = the icon's height, text 'x %d'", "gives the y of the calls 0x4246c8 and 0x42478e"),
    0x4246C8: (0x4245B5, "status panel, Morale part (UI U2.4)", "screen", 0xFF, 0x4246B4,
               "x = icon x + icon width (frame record +4) + 8", "'x %d' (0x478156) of the happy count"),
    0x42478E: (0x4245B5, "status panel, Morale part (UI U2.4)", "screen", 0xDA, 0x42477A,
               "x = icon x + icon width (frame record +4) + 8", "'x %d' (0x478156) of the unhappy count"),
    0x424A13: (0x4247B3, "status panel, Production part (UI U2.4)", 0, 0xFF, 0x4249FE,
               "x = px + 2, y = py - 2, box 2 x 10", "'%s' (0x47815b) of the stock as a number text (0x441405)"),
    0x424A89: (0x4247B3, "status panel, Production part (UI U2.4)", 0, "0xda below 0, else 0xea", 0x424A73,
               "x = px + 2, y = py + 6, box 2 x 10",
               "the change: '%s' (0x47815b) below 0, else '+%s' (0x47815e), of the number text (0x441405)"),
    0x430360: (0x43029D, "network status line; nothing calls this routine (UI U6.6)", 0, 0xFF, 0x430352,
               "x, y = the line's rectangle", "the line's buffer (ebp-0x204)"),
    0x430CF4: (0x430CC3, "selected-unit frame of the world view (UI U4.4)", "world", 0x0D, 0x430CE2,
               "x = arg 1, y = arg 2 + 0x16, right 0x20", "format 0x47a5e8 of the unit record's byte +0xa"),
    0x431865: (0x43161D, "top-down world view, settlement marker (F23.6)", "world", 0xFF, 0x43184C,
               "x = cell x + 0x20, y = cell y + 2, right 0x1c", "format 0x47a707"),
    0x431BF0: (0x431A70, "world view, stockpile slots of a territory (UI U4.4)", "world", 0xFF, 0x431BDA,
               "x, y = the slot's place, box 0x20 x 0x20", "number text (0x441405) of d[record + 4 x slot + 0x3a]"),
    0x431C76: (0x431C08, "world view, territory name, units mode (UI U4.4)", "world", 0xFF, 0x431C63,
               "x, y = the label cell (0x4323ef), box 0x80 x 0x20", "the territory's name"),
    0x432D75: (0x432B3A, "isometric world view, settlement marker (F23.6)", "world", 0xFF, 0x432D60,
               "x = cell x, y = cell y - 6, right 0x38", "format 0x47a714"),
    0x436DC0: (0x436D06, "game-end handler, the text of the still screen (UI U10.1)", "screen", None, None,
               "width 0x267 (615)", "string 0x982 (2434) loaded into ebp-0x200; shown by 0x43ca91"),
    0x436E3C: (0x436D06, "game-end handler, the text of the still screen (UI U10.1)", "screen", None, None,
               "width 0x267 (615)", "the loaded string of the message, in ebp-0x200; shown by 0x43ca91"),
    0x43CA6A: (0x43C940, "still picture window StillPic (UI U10.1)", "still", 0xFF, 0x43CA4A,
               "x = 0, y = window height - 24 - current cell height (0x4a1038), box = the window's width arg x "
               "current cell height", "the text argument (+0x28), when it is not null"),
    0x44A1A0: (0x44A0A7, "settlement view, a flat building's label (UI U5.3)", 0, None, None,
               "width = the frame record's width (+4)", "a copy of the label in ebp-0x80"),
    0x44A1BA: (0x44A0A7, "settlement view, a flat building's label (UI U5.3)", 0, 0xFF, 0x44A1A5,
               "x, y = the picture's place, box = the frame record's width x height (+4, +6)", "the wrapped label"),
    0x44A3E0: (0x44A387, "settlement caption (F23.6)", "screen", 0xFF, 0x44A3CB,
               "x, y = the caption's place, right = the view's width - 0x20", "'%s\\n' (0x480c35) of the name"),
    0x44A461: (0x44A387, "settlement caption (F23.6)", "screen", 0xFF, 0x44A449,
               "x, y + 14, right = the view's width - 0x20", "format d[0x4a1778] of the two population numbers"),
    0x44BAB9: (0x44B794, "overview map (UI U4.5)", "screen", 0xFF, 0x44BAAE,
               "x = arg x + cell column x cell size, y = arg y + (cell row - 1) x cell size", "format 0x480c75"),
    0x44C119: (0x44BF9E, "toolbar draw (UI U2.3)", "screen", 0xFF, 0x44C105,
               "x = the bar's x, y = 8, box = the label's width x (bar height - 10)", "the toolbar record's text +0x1c"),
    0x453702: (0x4536DB, "movie caption (UI U11)", 0, None, None, "", "gives the y of the call 0x45372f"),
    0x453729: (0x4536DB, "movie caption (UI U11)", 0, None, None, "box width = surface width 0x4d2d74 / scale 0x4a7604",
               "gives the x of the call 0x45372f"),
    0x45372F: (0x4536DB, "movie caption (UI U11)", 0, 0xFF, 0x4536FB,
               "x = 0x44f947(surface width / scale, text), y = (surface height 0x4d2d78 - 12) / scale - height",
               "the caption (ebx)"),
    0x453E41: (0x453D2E, "movie open, the caption's wrap (UI U11)", 0, None, None,
               "width = (edi - 0x19) / scale 0x4a7604", "the caption buffer 0x57e890"),
}
TEXT_ADDRESSES = [0x478154, 0x478156, 0x47815B, 0x47815E, 0x47A5E8, 0x47A707, 0x47A714, 0x480C35, 0x480C75, 0x4A103C]
GDI = ["GDI32.DLL!GetStockObject", "GDI32.DLL!SelectObject", "GDI32.DLL!SetTextColor", "GDI32.DLL!SetBkMode",
       "USER32.DLL!DrawTextA"]
GDI_ABSENT = ["CreateFont", "TextOut", "GetTextExtent", "GetTextMetrics", "TabbedTextOut", "GrayString", "EnumFont",
              "AddFontResource", "GetCharWidth"]
STOCK = {0: "WHITE_BRUSH", 1: "LTGRAY_BRUSH", 2: "GRAY_BRUSH", 3: "DKGRAY_BRUSH", 4: "BLACK_BRUSH", 5: "NULL_BRUSH",
         6: "WHITE_PEN", 7: "BLACK_PEN", 8: "NULL_PEN", 10: "OEM_FIXED_FONT", 11: "ANSI_FIXED_FONT",
         12: "ANSI_VAR_FONT", 13: "SYSTEM_FONT", 14: "DEVICE_DEFAULT_FONT", 15: "DEFAULT_PALETTE",
         16: "SYSTEM_FIXED_FONT", 17: "DEFAULT_GUI_FONT"}


def h(v):
    return "0x%x" % v


def u32(exe, a):
    return struct.unpack("<I", exe.read(a, 4))[0]


def frame_start(exe, a):
    while exe.read(a, 3) != b"\x55\x8b\xec":
        a -= 1
    return a


def spans():
    keys = sorted(ROUTINES)
    out = [(a, b) for a, b in zip(keys, keys[1:] + [MODULE_END])]
    return out + [(STARTUP, STARTUP_END)]


def check_routines(exe, show=False):
    for a, b in spans():
        got = hashlib.sha256(exe.read(a, b - a)).hexdigest()[:16]
        if show:
            print('    0x%X: "%s",' % (a, got))
        elif HASHES.get(a) != got:
            raise SystemExit("routine %s: bytes %s, expected %s" % (h(a), got, HASHES.get(a)))


def check_holders(exe):
    fx = fixups(exe)
    out = {}
    for name, (lo, hi, want) in CELL_HOLDERS.items():
        got = {x: u32(exe, x) for x in dword_hits(exe, lo, hi) if x in fx}
        if got != want:
            raise SystemExit("holders of %s: %s, expected %s" % (
                name, {h(k): h(v) for k, v in got.items()}, {h(k): h(v) for k, v in want.items()}))
        out[name] = [{"at": h(x), "holds": h(v),
                      "routine": h(frame_start(exe, x)) if exe.secs[0][0] <= x < exe.secs[0][0] + exe.secs[0][3] else "data"}
                     for x, v in sorted(got.items())]
    return out


def frame_record(exe, a):
    hx, hy, w, hh, ptr, off = struct.unpack("<hhHHII", exe.read(a, 16))
    return {"hot_x": hx, "hot_y": hy, "width": w, "height": hh, "file_offset": off}


def frames_of(exe, group):
    """The frame records of a group, to the closing record with width 0."""
    a = u32(exe, GROUP_TABLE + 12 * group)
    out = []
    while struct.unpack("<H", exe.read(a + 4, 2))[0]:
        out.append((a, frame_record(exe, a)))
        a += 16
    return out


def cut(bmp, w, hh):
    """Widths and line height as the builder 0x44f977 computes them."""
    stride, widths, low = 16 * w, [], 0
    for r in range(6):
        for c in range(16):
            right = 0
            for y in range(hh):
                o = (r * hh + y) * stride + c * w
                for x in range(1, w + 1):
                    if bmp[o + x - 1]:
                        right = max(right, x)
                        low = max(low, y)
            widths.append(right + 1)
    empty0 = widths[0] == 1
    widths[0] = 2 * w // 3
    return widths, low, low * 4 // 5, empty0


def glyph_rows(bmp, w, hh, k, legend):
    r, c = divmod(k, 16)
    return ["".join(legend[v] for v in bmp[(r * hh + y) * 16 * w + c * w:(r * hh + y) * 16 * w + c * w + w])
            for y in range(hh)]


def read_fonts(exe, sprites):
    order = [u32(exe, GLOBAL_LIST + 4 * i) for i in range(21)]
    if order[1:4] != [6, 7, 2]:
        raise SystemExit("global list 0x47f140 does not go on 6, 7, 2: %s" % order)
    out = []
    for slot, group, w, hh, call in FONTS:
        fr = frames_of(exe, group)
        if len(fr) != 2:
            raise SystemExit("group %d has %d frames, expected 2" % (group, len(fr)))
        (a0, r0), (a1, r1) = fr
        # the builder call: push slot; push h; push w; push d[record + 8]; call 0x44f977
        want = bytes([0x6A, slot, 0x6A, hh, 0x6A, w, 0xFF, 0x35]) + struct.pack("<I", a0 + 8) + b"\xe8"
        if exe.read(call - len(want) + 1, len(want)) != want:
            raise SystemExit("builder call %s: other bytes" % h(call))
        for r in (r0, r1):
            if (r["width"], r["height"]) != (16 * w, 6 * hh):
                raise SystemExit("group %d: frame is %d x %d, expected %d x %d" % (group, r["width"], r["height"], 16 * w, 6 * hh))
        if r1["file_offset"] != r0["file_offset"] + 96 * w * hh:
            raise SystemExit("group %d: frame 1 does not follow frame 0 in the file" % group)
        size = 96 * w * hh
        bmp0 = sprites[r0["file_offset"]:r0["file_offset"] + size]
        bmp1 = sprites[r1["file_offset"]:r1["file_offset"] + size]
        values = sorted(set(bmp0) | set(bmp1))
        if values != [0, 207, 255]:
            raise SystemExit("group %d: pixel values %s" % (group, values))
        legend = {0: ".", 207: "+", 255: "#"}
        widths, low, line, empty0 = cut(bmp0, w, hh)
        if not empty0:
            raise SystemExit("group %d: the space cell is not empty" % group)
        # the lowest filled row without the last cell, and the last cell's filled pixels
        blank = bytearray(bmp0)
        marks = []
        for y in range(hh):
            o = (5 * hh + y) * 16 * w + 15 * w
            marks += [(x, y, bmp0[o + x]) for x in range(w) if bmp0[o + x]]
            blank[o:o + w] = bytes(w)
        low_rest = cut(bytes(blank), w, hh)[1]
        w1 = cut(bmp1, w, hh)[0]
        w1[0] = 1 + max((i + 1 for row in glyph_rows(bmp1, w, hh, 0, legend) for i, v in enumerate(row) if v != "."), default=0)
        out.append({
            "slot": slot, "group": group, "frame": 0, "frame_record": h(a0), "picture_pointer_cell": h(a0 + 8),
            "builder_call": h(call), "cell_width": w, "cell_height": hh,
            "picture_width": r0["width"], "picture_height": r0["height"], "hot_x": r0["hot_x"], "hot_y": r0["hot_y"],
            "file_offset": h(r0["file_offset"]), "bytes": size, "sha256": hashlib.sha256(bmp0).hexdigest(),
            "first_character": 32, "glyph_count": 96, "space_width": widths[0], "lowest_filled_row": low,
            "line_height": line, "line_advance": line + 1,
            "lowest_filled_row_without_cell_95": low_rest,
            "cell_95_pixels": [{"x": x, "y": y, "value": v} for x, y, v in marks],
            "narrowest": min(widths[1:]), "widest": max(widths[1:]),
            "slot_record": {"address": h(SLOTS + SLOT_SIZE * slot), "cell_width": h(SLOTS + SLOT_SIZE * slot),
                            "cell_height": h(SLOTS + SLOT_SIZE * slot + 4), "widths": h(SLOTS + SLOT_SIZE * slot + 8),
                            "line_height": h(SLOTS + SLOT_SIZE * slot + 0x188), "bitmap": h(SLOTS + SLOT_SIZE * slot + 0x18C)},
            "widths": widths,
            "glyphs": [{"index": k, "code": k + 32, "character": chr(k + 32) if k < 95 else "", "width": widths[k],
                        "rows": glyph_rows(bmp0, w, hh, k, legend)} for k in range(96)],
            "second_frame": {
                "frame": 1, "frame_record": h(a1), "file_offset": h(r1["file_offset"]), "bytes": size,
                "sha256": hashlib.sha256(bmp1).hexdigest(), "hot_x": r1["hot_x"], "hot_y": r1["hot_y"],
                "note": "96 more cells of the same size; the builder never reads them, so they have no widths in the "
                        "slot record. 0x44c971 loads a group's frames one after the other, so in memory they follow "
                        "frame 0 and are what glyph indices 96 to 191 (bytes 128 to 223) are drawn from; "
                        "filled_width is what the builder's rule would give.",
                "glyphs": [{"index": 96 + k, "code": 128 + k, "filled_width": w1[k],
                            "rows": glyph_rows(bmp1, w, hh, k, legend)} for k in range(96)]},
        })
    return out, order


def jump_target(d, o, a):
    b = d[o]
    if b == 0xEB or 0x70 <= b <= 0x7F or b in (0xE0, 0xE1, 0xE2, 0xE3):
        return a + 2 + struct.unpack_from("<b", d, o + 1)[0]
    if b == 0xE9:
        return a + 5 + struct.unpack_from("<i", d, o + 1)[0]
    if b == 0x0F and 0x80 <= d[o + 1] <= 0x8F:
        return a + 6 + struct.unpack_from("<i", d, o + 2)[0]
    return None


def check_brackets(exe):
    """Each selection: push 0; call select ... push d[screen font]; call select, with no way out between
    the two calls and no jump from elsewhere in the routine into the stretch."""
    d, (va, _, raw, size) = exe.data, exe.secs[0]
    out, inner = [], []
    for routine, sel, res, what in BRACKETS:
        if frame_start(exe, sel) != routine or frame_start(exe, res) != routine:
            raise SystemExit("selection %s: not in routine %s" % (h(sel), h(routine)))
        if exe.read(sel - 2, 3) != b"\x6a\x00\xe8" or exe.read(res - 6, 7) != b"\xff\x35" + struct.pack("<I", SCREEN_FONT) + b"\xe8":
            raise SystemExit("selection %s: other bytes" % h(sel))
        # the routine's end: the next push ebp; mov ebp,esp after the restore
        end = res + 5
        while exe.read(end, 3) != b"\x55\x8b\xec":
            end += 1
        o, stop = exe.off(routine), exe.off(end)
        calls = []
        while o < stop:
            a = va + o - raw
            try:
                n = ilen(d, o)
            except ValueError:
                raise SystemExit("selection %s: cannot decode %s" % (h(sel), h(a)))
            t = jump_target(d, o, a)
            inside = sel <= a < res
            if inside and d[o] in (0xC2, 0xC3):
                raise SystemExit("selection %s: return at %s" % (h(sel), h(a)))
            # a jump may not leave the stretch, and one from outside may only land on the push before the select
            if t is not None and ((inside and not sel <= t <= res) or (not inside and sel <= t <= res)):
                raise SystemExit("selection %s: jump %s -> %s crosses it" % (h(sel), h(a), h(t)))
            if inside and d[o] == 0xE8 and a != sel:
                calls.append(a + 5 + struct.unpack_from("<i", d, o + 1)[0])
            o += n
        if o != stop:
            raise SystemExit("selection %s: decoding of %s does not end at %s" % (h(sel), h(routine), h(end)))
        inner.append(calls)
        out.append({"routine": h(routine), "what": what, "select_slot_0_at": h(sel), "screen_font_back_at": h(res),
                    "calls_between": [h(c) for c in calls]})
    return out, inner


def reach(exe, roots):
    """Every routine reached by E8 calls from the roots (a routine's bytes go to the next call target
    or routine start, so this can only list too much)."""
    d, (va, _, raw, size) = exe.data, exe.secs[0]
    targets = set()
    for o in range(raw, raw + size - 5):
        if d[o] == 0xE8:
            t = va + o - raw + 5 + struct.unpack_from("<i", d, o + 1)[0]
            if va <= t < va + size:
                targets.add(t)
    order = sorted(targets)
    seen, todo = set(), list(roots)
    while todo:
        r = todo.pop()
        if r in seen or not (va <= r < va + size):
            continue
        seen.add(r)
        i = bisect.bisect_right(order, r)
        end = order[i] if i < len(order) else va + size
        o, stop = exe.off(r), exe.off(end)
        while o < stop:
            try:
                n = ilen(d, o)
            except ValueError:
                break
            if d[o] == 0xE8:
                todo.append(va + o - raw + 5 + struct.unpack_from("<i", d, o + 1)[0])
            o += n
    return seen


def check_calls(exe, inner):
    """Every outside call of a text routine is in CALLS or is a selection; colours by their bytes."""
    sel_calls = {s for _, s, _, _ in BRACKETS} | {r for _, _, r, _ in BRACKETS} | {STARTUP_SELECT}
    found = {}
    for r in ROUTINES:
        for c in calls_of(exe, r):
            if ROUTINES and min(ROUTINES) <= c < MODULE_END:
                continue
            found[c] = r
    got_sel = {c for c, r in found.items() if r == 0x44FA8B}
    if got_sel != sel_calls:
        raise SystemExit("calls of the selector 0x44fa8b: %s" % sorted(h(c) for c in got_sel ^ sel_calls))
    builders = {c for c, r in found.items() if r == 0x44F977}
    if builders != {f[4] for f in FONTS}:
        raise SystemExit("calls of the builder: %s" % sorted(h(c) for c in builders))
    rest = {c: r for c, r in found.items() if r not in (0x44FA8B, 0x44F977)}
    if set(rest) != set(CALLS):
        raise SystemExit("text calls not as listed: %s" % sorted(h(c) for c in set(rest) ^ set(CALLS)))
    # what the selections reach
    roots = {c for calls in inner for c in calls}
    seen = reach(exe, roots)
    users = {frame_start(exe, c) for c in rest}
    reached = users & seen
    if reached != IN_BRACKET:
        raise SystemExit("text routines reached inside a selection: %s" % sorted(h(c) for c in reached))
    for a, hx, what in INTRO_BYTES:
        if exe.read(a, len(hx) // 2).hex() != hx:
            raise SystemExit("intro movies, %s: other bytes at %s" % (what, h(a)))
    spans_b = [(s, r) for _, s, r, _ in BRACKETS[2:4]]

    def only_world(r, depth=0):
        cs = calls_of(exe, r)
        return bool(cs) and depth < 6 and all(
            any(s < c < e for s, e in spans_b) or only_world(frame_start(exe, c), depth + 1) for c in cs)
    for r in sorted(IN_BRACKET):
        if only_world(r) != (r in WORLD_ONLY):
            raise SystemExit("routine %s: reached only from the world views' selections: %s" % (h(r), only_world(r)))
    brs = {b[0]: (b[1], b[2]) for b in BRACKETS}
    out = []
    for c in sorted(rest):
        routine, what, font, colour, at, place, text = CALLS[c]
        if frame_start(exe, c) != routine:
            raise SystemExit("call %s is in %s, not %s" % (h(c), h(frame_start(exe, c)), h(routine)))
        in_b = routine in brs and brs[routine][0] < c < brs[routine][1]
        if in_b != (font == 0):
            raise SystemExit("call %s: inside a selection of its routine: %s" % (h(c), in_b))
        if font != 0 and {"world": routine in WORLD_ONLY, "still": routine == 0x43C940,
                          "screen": routine not in reached}[font] is not True:
            raise SystemExit("call %s: font '%s' against the reach check" % (h(c), font))
        if at is not None:
            vals = [0xDA, 0xEA] if isinstance(colour, str) else [colour]
            b = exe.read(at, 5)
            ok = any(b == b"\x68" + struct.pack("<I", v) or b == b"\xb8" + struct.pack("<I", v) or
                     (v < 0x80 and b[:2] == bytes([0x6A, v])) for v in vals)
            if not ok:
                raise SystemExit("call %s: colour instruction %s holds %s" % (h(c), h(at), b.hex()))
        if c == 0x424A89 and exe.read(0x424A57, 5) != b"\xb8\xda\x00\x00\x00":
            raise SystemExit("call 0x424a89: no mov eax,0xda at 0x424a57")
        e = {"call": h(c), "calls": h(rest[c]), "does": ROUTINES[rest[c]][0], "routine": h(routine), "what": what,
             "font": {0: "slot 0 (selected in this routine)",
                      "world": "slot 0 (called inside the selections of the world views 0x431c82 and 0x432dfc)",
                      "still": "the current font: slot 0 from the intro (selection in 0x43cb4e), else the screen font",
                      "screen": "the screen font (no selection is in force)"}[font]}
        if colour is not None:
            e["colour"] = colour if isinstance(colour, str) else h(colour)
            e["colour_instruction"] = h(at)
        if place:
            e["place"] = place
        e["text"] = text
        out.append(e)
    return out


def gdi_calls(exe, data_dir):
    slots, stubs = imports(exe)
    names = set(slots.values())
    for word in GDI_ABSENT:
        hit = [n for n in names if word.lower() in n.lower()]
        if hit:
            raise SystemExit("the exe imports %s: not handled" % hit)
    texty = sorted(n for n in names if re.search(r"Text|Font|StockObject|BkMode", n, re.I))
    known = set(GDI) | {n for n in texty if re.search(r"WindowText|DlgItemText|GetWindowTextLength", n)}
    if set(texty) - known:
        raise SystemExit("text imports not listed: %s" % sorted(set(texty) - known))
    d, (va, _, raw, size) = exe.data, exe.secs[0]
    out = {}
    for name in GDI:
        st = sorted(a for a, n in stubs.items() if n == name)
        sl = [a for a, n in slots.items() if n == name]
        if not sl:
            raise SystemExit("import %s not found" % name)
        calls = sorted(c for s in st for c in calls_of(exe, s))
        direct = [va + o - raw for o in range(raw, raw + size - 6)
                  if d[o] == 0xFF and d[o + 1] in (0x15, 0x25) and struct.unpack_from("<I", d, o + 2)[0] in sl
                  and va + o - raw not in st]
        if direct:
            raise SystemExit("import %s: direct call at %s" % (name, [h(x) for x in direct]))
        rows = []
        for c in calls:
            e = {"call": h(c), "routine": h(frame_start(exe, c))}
            if name.endswith("GetStockObject"):
                if exe.read(c - 2, 1) != b"\x6a":
                    raise SystemExit("GetStockObject call %s: no push imm8 before it" % h(c))
                v = exe.read(c - 1, 1)[0]
                e["object"] = v
                e["object_name"] = STOCK[v]
            rows.append(e)
        if name.endswith("GetStockObject"):
            fonts = sorted(int(e["call"], 16) for e in rows if e["object"] in (10, 11, 12, 13, 14, 16, 17))
            if fonts != [0x426146, 0x4262C1] or any(e["object"] != 12 for e in rows if int(e["call"], 16) in fonts):
                raise SystemExit("stock fonts: %s" % [h(x) for x in fonts])
        if name.endswith("DrawTextA"):
            for e in rows:
                e["font"] = ("stock font 12 (ANSI_VAR_FONT), selected in this routine"
                             if e["routine"] in ("0x4260ee", "0x426256") else "the font the device context already has")
        out[name.split("!")[1]] = {"import": name, "stub": [h(s) for s in st], "calls": rows}
    return out, sorted(known - set(GDI))


READOUT_SETTER = 0x44C1EF   # (list, id, text): copies text into the toolbar record's +0x1c
READOUT_WRITER = 0x44C27B   # the only caller: the credits (player +0xc and ' Cr.') and the turn number, into both bar lists


def typed_texts(exe, data_dir):
    """Session 100: no text a player types reaches the bitmap text. The 26 calls (CALLS) draw texts the exe makes;
    the one text field among them that code fills at run time, the toolbar readout +0x1c, is filled only by
    READOUT_WRITER (checked by an E8 scan and the relocation table); a player types text only through
    GetDlgItemTextA, whose calls dialogs.json lists with their dialogs."""
    rc = calls_of(exe, READOUT_SETTER)
    if not rc or any(frame_start(exe, c) != READOUT_WRITER for c in rc):
        raise SystemExit("readout setter 0x%x has a caller outside 0x%x" % (READOUT_SETTER, READOUT_WRITER))
    if any(u32(exe, a) == READOUT_SETTER for a in fixups(exe)):
        raise SystemExit("a relocated dword holds the readout setter 0x%x" % READOUT_SETTER)
    cc = json.load(open(os.path.join(data_dir, "dialogs.json"), encoding="utf-8"))["control_calls"]
    cc = cc["calls"] if isinstance(cc, dict) else cc
    typed = sorted({d for c in cc if c.get("api") == "GetDlgItemTextA" for d in c["dialogs"]})
    return rc, typed


def dialog_fonts(data_dir):
    p = os.path.join(data_dir, "dialogs.json")
    dl = json.load(open(p, encoding="utf-8"))["dialogs"]
    kinds = {}
    for k, v in dl.items():
        f = v["font"]
        kinds.setdefault((f["point_size"], f["face"]), []).append(int(v["id"]))
    return [{"point_size": ps, "face": face, "templates": len(ids), "ids": sorted(ids)} for (ps, face), ids in sorted(kinds.items())]


def build(exe, sprites, data_dir):
    check_routines(exe)
    holders = check_holders(exe)
    fonts, order = read_fonts(exe, sprites)
    brackets, inner = check_brackets(exe)
    calls = check_calls(exe, inner)
    gdi, other_text = gdi_calls(exe, data_dir)
    readout_calls, typed = typed_texts(exe, data_dir)
    # the start-up routine's screen font choice: xor eax,eax; cmp d[screen width],1000; jl +1; inc eax; mov [screen font],eax
    want = b"\x33\xc0\x81\x3d" + struct.pack("<II", SCREEN_WIDTH, 1000) + b"\x7c\x01\x40\xa3" + struct.pack("<I", SCREEN_FONT)
    if exe.read(0x43BEE0, len(want)) != want:
        raise SystemExit("screen font choice 0x43bee0: other bytes")
    texts = {h(a): exe.cstr(a) for a in TEXT_ADDRESSES}
    texts = {k: (v.decode("cp1252") if isinstance(v, bytes) else v) for k, v in texts.items()}
    f0, f1 = fonts
    data = {
        "file": "fonts.json",
        "source": {"exe": "DEADLOCK.exe v1.31 (GOG), SHA-256 c60867df...", "sprites": "SPRITELG.DAT",
                   "sprites_bytes": len(sprites), "sprites_sha256": hashlib.sha256(sprites).hexdigest()},
        "made_by": "rewrite/tools/fonts.py",
        "notes": [
            "Two kinds of text: the game's own bitmap text (bitmap_fonts), drawn into the game's 8-bit surfaces, and "
            "the text Windows draws (windows_text, dialog_fonts).",
            "Glyph rows: one string per pixel row of the cell, '.' = 0 (transparent), '#' = 0xff (drawn in the "
            "call's colour), '+' = 207 (drawn as palette entry 207, the shadow). Only the first 'width' columns of "
            "a cell are drawn, and the pen moves on by 'width'.",
            "Colours are indices of the live palette (palette.csv); 0xff is entry 255, one of the system colours "
            "the exe does not hold.",
        ],
        "bitmap_fonts": {
            "start_up": {
                "routine": h(STARTUP),
                "what": "Global sprite set (UI U10.1): after the 21 groups of list 0x47f140 are loaded, slot 0 is "
                        "built from group 6 frame 0 (0x43beca) and slot 1 from group 7 frame 0 (0x43bedb); then the "
                        "screen font cell 0x4dd8fc is set to 1 when the screen width 0x4dd8ec is at least 1000, "
                        "else 0 (0x43bee0), and that slot is selected (0x43befa).",
                "global_list": h(GLOBAL_LIST), "loading_order": order,
                "screen_font_cell": h(SCREEN_FONT), "screen_width_cell": h(SCREEN_WIDTH), "screen_font_1_from_width": 1000,
            },
            "fonts": fonts,
            "routines": [{"address": h(a), "name": n, "arguments": args, "bytes_popped": pop, "does": does,
                          "sha256_16": HASHES[a]} for a, (n, args, pop, does) in sorted(ROUTINES.items())],
            "cells": holders,
            "selections": {
                "note": "The selector has 17 calls outside the module: the start-up one and eight pairs. Each pair "
                        "selects slot 0 and puts the screen font back; between the two calls there is no return and "
                        "no jump out, and no jump of the routine enters the stretch. So outside these stretches the "
                        "current font is always the screen font. One selection holds others: the intro's "
                        "(0x43cb4e) plays the two intro movies, and the movie routines 0x453d2e and 0x4536db have "
                        "selections of their own, which would put the screen font back early; both are skipped "
                        "there, because the intro passes no caption (intro_movies).",
                "intro_movies": [{"at": h(a), "bytes": hx, "what": what} for a, hx, what in INTRO_BYTES],
                "start_up_call": h(STARTUP_SELECT), "pairs": brackets,
            },
            "calls": calls,
            "texts": texts,
            "bytes_outside_32_to_127": [
                "0x44faf7 handles the bytes 9 and 10 and takes every other byte as glyph byte - 32 with no range "
                "check: bytes 1 to 31 give the indices -31 to -1, bytes 128 to 255 the indices 96 to 223. The width "
                "routine 0x44f898 counts such bytes as 0 wide; the wrap 0x44f726 reads d[widths + 4 x byte - 0x80].",
                "Pixels (0x44f783): indices 96 to 191 are read from the 96 cells after the font's frame in memory, "
                "which is frame 1 of the same group (0x44c971 loads a group's frames one after the other; its cells "
                "hold the Windows-1252 characters 128 to 223). Indices "
                "192 to 223 are read past that frame: for slot 0 from group 7's frame 0, for slot 1 from the first "
                "frame of group 2 (loading order of 0x47f140), in the font's own row stride.",
                "Pen step and drawn columns: d[widths + 4 x index] runs past the 96 widths of the slot record. "
                "For slot 0: index 96 is slot 0's line height (%d), 97 its bitmap pointer, 98 and 99 slot 1's cell "
                "width and height (13, 13), 100 to 195 slot 1's widths 0 to 95, 196 slot 1's line height (%d), 197 "
                "its bitmap pointer, 198 and up the cells from 0x57e494. For slot 1: 96 is its line height, 97 its "
                "bitmap pointer, 98 and up the cells from 0x57e494. Negative indices read before the widths: for "
                "slot 0 index -1 is its cell height, -2 its cell width, -3 to -5 the current bitmap, line height "
                "and widths pointer; for slot 1 index -1 is slot 0's bitmap pointer, -2 slot 0's line height and "
                "-3 - k slot 0's width 95 - k." % (f0["line_height"], f1["line_height"]),
                "No text in the exe holds a byte from 128 up (strings.json), and no text a player types reaches the "
                "bitmap text (session 100): the %d calls above draw only the exe's own strings and string resources, "
                "number texts, territory names from the exe's name table 0x499e66 and building names; the toolbar "
                "readouts (record +0x1c) are written only by %s (%d calls of %s: the credits and the turn number); "
                "a player types text only into the dialogs %s (every GetDlgItemTextA call, dialogs.json control_calls)."
                % (len(calls), h(READOUT_WRITER), len(readout_calls), h(READOUT_SETTER), ", ".join(map(str, typed))),
            ],
            "typed_text_dialogs": typed,
            "readout_writer": {"routine": h(READOUT_WRITER), "setter": h(READOUT_SETTER), "calls": [h(c) for c in readout_calls]},
        },
        "windows_text": {
            "note": "The exe imports no function that makes a font and none that draws or measures text but "
                    "DrawTextA; text in dialogs and menus is drawn by Windows and BWCC32.dll. Listed: every call of "
                    "the five text-related GDI and USER imports.",
            "imports_absent": GDI_ABSENT,
            "other_text_imports": other_text,
            "calls": gdi,
        },
        "dialog_fonts": {"source": "dialogs.json", "fonts": dialog_fonts(data_dir)},
    }
    return data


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


def check(exe, data, spec_path, ui_path, data_dir):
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

    CHECKS(need, para, ui, data, data_dir)
    print("fonts.py --check: %d statements, %d differences" % (n[0], len(diffs)))
    for d in diffs:
        print("  " + d)
    return 1 if diffs else 0


def CHECKS(need, para, ui, data, data_dir):
    B = data["bitmap_fonts"]
    f0, f1 = B["fonts"]
    p = para(ui, "104819")
    need("UI .104819", p, r"at startup \(%s, the calls %s and %s\)" % (B["start_up"]["routine"], f0["builder_call"], f1["builder_call"]), "builder calls")
    for f, lead in ((f0, "its picture pointer"), (f1, "pointer")):
        need("UI .104819", p, r"font %d from group %d frame 0 \((?:frame record )?%s, %s %s\) in %d × %d cells" % (
            f["slot"], f["group"], f["frame_record"], lead, f["picture_pointer_cell"], f["cell_width"], f["cell_height"]), "font %d" % f["slot"])
    need("UI .104819", p, r"96 glyphs \(characters 32–127\) in 6 rows of 16 \(0x44f977\)", "glyph grid")
    need("UI .104819", p, r"font 1 when the screen is at least %d px wide \(%s" % (B["start_up"]["screen_font_1_from_width"], B["start_up"]["screen_width_cell"]), "screen font")
    # --- the numbers
    p = para(ui, "255188")
    for f in (f0, f1):
        need("UI .255188", p, r"[Ff]ont %d is group %d frame 0, %d × %d pixels at (?:file offset )?%s" % (
            f["slot"], f["group"], f["picture_width"], f["picture_height"], f["file_offset"]), "picture %d" % f["slot"])
    need("UI .255188", p, r"three pixel values: 0, 255 \(the text color\) and 207", "pixel values")
    need("UI .255188", p, r"space is %d pixels wide in font 0 and %d in font 1; the other widths run from %d to %d and from %d to %d" % (
        f0["space_width"], f1["space_width"], f0["narrowest"], f0["widest"], f1["narrowest"], f1["widest"]), "widths")
    need("UI .255188", p, r"lowest filled row is %d in font 0 and %d in font 1, so the line height is %d and %d and lines are %d and %d pixels apart" % (
        f0["lowest_filled_row"], f1["lowest_filled_row"], f0["line_height"], f1["line_height"], f0["line_advance"], f1["line_advance"]), "line heights")
    one = all(len(f["cell_95_pixels"]) == 1 and f["cell_95_pixels"][0] == {"x": f["cell_width"] - 1, "y": f["cell_height"] - 1, "value": 207}
              and f["widths"][95] == f["widest"] and f["widths"].count(f["widest"]) == 1 for f in (f0, f1))
    need("UI .255188", p if one else "", r"Cell 95 \(character 127\) holds one pixel, value 207, in its bottom right corner, which makes it the widest glyph", "cell 95")
    r0 = f0["slot_record"]
    ok = (int(r0["widths"], 16) - int(r0["address"], 16), int(r0["line_height"], 16) - int(r0["address"], 16),
          int(r0["bitmap"], 16) - int(r0["address"], 16), int(f1["slot_record"]["address"], 16) - int(r0["address"], 16)) == (8, 0x188, 0x18C, 0x190)
    need("UI .255188", p if ok else "", r"slot record is 0x190 bytes at %s \+ 0x190 × slot: cell width, cell height, 96 widths \(\+8\), line height \(\+0x188\), bitmap \(\+0x18c\)" % r0["address"], "slot record")
    need("UI .255188", p, r"second frame of the same size \(records %s and %s\)" % (f0["second_frame"]["frame_record"], f1["second_frame"]["frame_record"]), "second frames")
    # --- drawing details
    p = para(ui, "256301")
    for pat, why in ((r"drawing clip box top \(0x4dcea0\)", "top"), (r"drawing clip box bottom \(0x4dcea8\)", "bottom"), (r"drawing clip box left \(0x4dce9c\)", "left"),
                     (r"drawing clip box right \(0x4dcea4\) minus 1", "right"), (r"0x44faf7 moves x to \(x \+ 16\) and 0x7ff0", "tab drawn"),
                     (r"0x44f898 adds 16 − \(sum and 15\)", "tab measured"), (r"wrap 0x44f726", "wrap"),
                     (r"\(1 \+ its newlines\) × \(line height \+ 1\)", "height"),
                     (r"byte 132 \+ k moves the pen by font 1's width k", "pen step")):
        need("UI .256301", p, pat, why)
    for pat in ("0x4dcea0", "0x4dcea8", "0x4dce9c", "0x4dcea4", "0x7ff0"):
        if pat not in next(r["does"] for r in B["routines"] if r["address"] in ("0x44f783", "0x44faf7") and pat in r["does"]):
            raise SystemExit("routine text lacks " + pat)
    st = json.load(open(os.path.join(data_dir, "strings.json"), encoding="utf-8"))
    high = [0]

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, str) and any(ord(c) >= 128 for c in x):
            high[0] += 1
    walk({k: v for k, v in st.items() if k not in ("notes", "elsewhere")})
    need("UI .256301", p if not high[0] else "", r"No text in the exe holds a byte from 128 up \(strings\.json\)", "%d strings with such bytes" % high[0])
    need("UI .256301", p, r"no text a player types reaches the bitmap text \(session 100\): the %d outside calls of the text routines" % len(B["calls"]), "typed texts")
    need("UI .256301", p, r"the toolbar readouts are the credits and the turn number, written only by %s" % B["readout_writer"]["routine"], "readouts")
    tail = (p or "").split("the texts a player types")[-1]
    for d in B["typed_text_dialogs"]:
        need("UI .256301", tail, r"\b%d\b" % d, "typed text dialog %d" % d)
    # --- which font
    p = para(ui, "257878")
    sel = B["selections"]
    need("UI .257878", p, r"selector 0x44fa8b is called %d times outside the text routines: once at start-up \(%s, the screen font\) and in eight pairs" % (
        1 + 2 * len(sel["pairs"]), sel["start_up_call"]), "selector calls")
    for q in sel["pairs"]:
        need("UI .257878", p, r"%s–%s" % (q["select_slot_0_at"], q["screen_font_back_at"]), "pair " + q["routine"])
    halves = (p or "").split("Everything else is drawn in the screen font")
    need("UI .257878", p if len(halves) == 2 else "", r"So font 0 draws", "two halves")
    for c in B["calls"]:
        if c["call"] == "0x430360":
            continue
        if "colour" not in c and c["call"] not in ("0x436dc0", "0x436e3c"):
            continue
        slot0 = c["font"].startswith("slot 0")
        half = halves[0 if slot0 else -1] if len(halves) == 2 else ""
        need("UI .257878", half, re.escape(c["call"]), "%s in the %s half" % (c["call"], "font 0" if slot0 else "screen font"))
        col = c.get("colour")
        if col == "0xda below 0, else 0xea":
            need("UI .257878", half, r"0x424a89 in color 0xea for a change of 0 or more, 0xda below 0", "colour")
        elif col == "0xd":
            need("UI .257878", half, r"0x430cf4 in color 0x0d", "colour")
        elif col == "0xda":
            need("UI .257878", half, r"in color 0xda, 0x42478e", "colour")
        elif col not in (None, "0xff"):
            raise SystemExit("colour %s of %s has no check" % (col, c["call"]))
    need("UI .257878", p, r"wraps that text to 615 pixels in the screen font", "game-end wrap")
    need("UI .257878", p, r"The color is 0xff where none is given", "default colour")
    need("UI .257878", p, r"skipped there because the intro passes no caption", "intro movies")
    # --- Windows text
    p = para(ui, "259681")
    W = data["windows_text"]["calls"]
    dt = [c["call"] for c in W["DrawTextA"]["calls"]]
    need("UI .259681", p if len(dt) == 5 else "", r"only DrawTextA\. Its five calls", "DrawTextA calls")
    for c in dt:
        need("UI .259681", p, re.escape(c), "DrawTextA call")
    sf = [c["call"] for c in W["GetStockObject"]["calls"] if c["object"] == 12]
    need("UI .259681", p, r"stock font 12 \(ANSI VAR FONT; GetStockObject at %s and %s\)" % tuple(sf), "stock font")
    df = data["dialog_fonts"]["fonts"]
    need("UI .259681", p if len(df) == 1 else "", r"All %d dialog templates name %s %d pt" % (df[0]["templates"], df[0]["face"], df[0]["point_size"]), "dialog fonts")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--sprites", default=None)
    ap.add_argument("--data", default=os.path.normpath(os.path.join(HERE, "..", "data")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--ui", default=os.path.join(TOOLS, "ui.txt"))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--hashes", action="store_true", help="print the routine hashes and stop")
    a = ap.parse_args()
    exe = Exe(a.exe)
    if a.hashes:
        check_routines(exe, show=True)
        return 0
    path = a.sprites or os.path.join(os.path.dirname(os.path.abspath(a.exe)), "SPRITELG.DAT")
    with open(path, "rb") as f:
        sprites = f.read()
    if len(sprites) != SPRITES_SIZE or hashlib.sha256(sprites).hexdigest() != SPRITES_SHA:
        raise SystemExit("SPRITELG.DAT: %d bytes, SHA-256 %s: not the file this script was written for" % (
            len(sprites), hashlib.sha256(sprites).hexdigest()))
    data = build(exe, sprites, a.data)
    out = a.out or os.path.join(a.data, "fonts.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    print("wrote %s: 2 fonts, %d glyphs, %d routines, %d text calls, %d selections" % (
        out, sum(len(x["glyphs"]) for x in data["bitmap_fonts"]["fonts"]), len(ROUTINES),
        len(data["bitmap_fonts"]["calls"]), len(data["bitmap_fonts"]["selections"]["pairs"])))
    if a.check:
        return check(exe, data, a.spec, a.ui, a.data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
