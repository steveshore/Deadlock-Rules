"""strings.py - write rewrite/data/strings.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 9: the game's text. Step 1 (session 75): the string-table
resources (RT_STRING, resource type 6), read from the exe's .rsrc section, and every
place the code loads one (LoadStringA, import 0x58016c, reached through the jump
0x465917; 18 calls, each checked here by its instruction bytes). Each string keeps the
tables that name it: the help tree (0x47d9a0, 216 entries of 28 bytes, words +0, +2, +4),
the video clip table (0x4a7724, 1,464 entries of 8 bytes, word +6), the tutorial steps
(0x499c3c, 52 records of 10 bytes, word +8), the computer diplomatic notices (0x470da4,
7 races x 9 kinds x 3 words) and one constant (push 0x982 at 0x436da4).
Step 4 (session 76): the string pointer block 0x4a1054-0x4a1a97 (string_pointers): single message
pointers, 21 pointer arrays, 4 text buffers and the slots nothing reads; readers found by scanning
the code section for every address of the block (each instruction form checked) plus two register
bases (edi = 0x4a1888 at 0x455e44, edi = 0x4a1a50 at 0x43d9c3, each [edi+disp] read checked).
Step 5 (session 76): territory_names (the five terrain lists of 0x49bbee, 1,260 entries, with the
reset 0x44e038 and the pick 0x44e07e checked by their bytes) and pointer_tables (nine small tables:
0x476fa0, 0x476fe0, 0x477270, 0x477960, 0x47af84, 0x4aec58, 0x4aeca8, 0x4aef90, 0x480908).
Step 6 (session 77): code_literals, every string whose address the code holds as an immediate (push imm32,
mov reg,imm32, mov [reg+d8],imm32), found by a byte scan of the code section, with each site's routine, the
first call after it (routine start, import stub or slot from the import directory, or a DLNET pointer named
from the loader 0x447548) and, for calls checked to take the string, what it is used for.
Step 7 (session 77): runtime_strings, library text flagged as such: the Borland copyright 0x470000, the runtime
error messages 0x4b35ec (count at 0x4b36b0), matherr names 0x4b3e00, day and month names 0x4b4020, the DLNET
function names 0x480134 and the MPS sound DLL names (esi = 0x4705e8), the last two with the variable each
loader group fills (each group checked by its bytes; every code reference to a table must be a listed one).
Step 8 (session 77): elsewhere, every run of 4 or more printable bytes ended by a 0 in the data section with its
owner: a strings.json table, another data file (CSV column or JSON key, read from the files beside --out) or a
file-name table of audio_video.json (its name addresses, read like any other data file; session 103); the rest is
listed as unassigned.
Step 9 (session 78): the 142 unassigned runs. name_tables (names in record tables: computer leaders 0x470b10,
stats bar parts 0x477ed4, toolbar buttons 0x480c84 / 0x4810a4 / 0x4814f4, mercenary offers 0x478268),
dll_function_names (CTL3D/BWCC/WinG 0x4409db, WAIL32 0x44e1db, Smacker 0x45458f: names reached as [esi + offset]),
register_base_texts (four blocks read as lea eax,[register + offset]; the unread platform name 0x47a38e),
path_buffers (the CD check's DEADLOCK.TXT buffer 0x47fc6c); elsewhere gets the unit-name tails of
battle_tables.json (EW_TAILS) and a not_text list (the character class table), and ends with 0 unassigned.
Uses the exe reader of buildings.py.
Session 177 (Steve's decision of 2026-12-16): the routine of every [instruction, routine, ...] row is the routine
of rewrite/pseudocode/routines.tsv one of whose Range pieces holds the instruction (routine_of; it was the nearest
push ebp; mov ebp,esp before the instruction, which credited a routine with no frame to the one before it);
an instruction in no Range stops the script with a message.

Usage (any Python 3.8+, no packages):
  python -I strings.py [--exe PATH] [--out PATH] [--routines PATH]
  python -I strings.py --check [--spec PATH]   also compares with the rules spec
Defaults as in buildings.py; out = ../data/strings.json; routines = ../pseudocode/routines.tsv.
--check compares every value the spec gives and prints each difference; exit code 1 if any.
"""
import argparse, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from computer_players import fixups  # noqa: E402  (the exe's base relocation table)
from buildings import Exe, TOOLS, DEF_EXE, norm, load_names  # noqa: E402

RT_STRING = 6
LOADSTRING_JMP, LOADSTRING_IAT = 0x465917, 0x58016C
HELP_FIRST, HELP_SIZE, HELP_COUNT, HELP_ROOT = 0x47D9A0, 28, 216, 0x47F124
CLIP_TABLE, CLIP_SIZE, CLIP_COUNT = 0x4A7724, 8, 1464
TUT_TABLE, TUT_SIZE, TUT_COUNT, TUT_BOX = 0x499C3C, 10, 52, 0x44D44D
DIPLO_TABLE, DIPLO_RACES, DIPLO_KINDS, DIPLO_VARIANTS = 0x470DA4, 7, 9, 3
GAME_END_STRING_AT = 0x436DA4

HELP_FIELDS = {0: "name", 2: "side_panel", 4: "body"}
DIPLO_KINDS_NAMES = ["war declaration", "peace request", "we were attacked, help us",
                     "the named player is about to win, join us against them", "offer to buy a resource",
                     "refusal to give up a territory", "wanting a territory back",
                     "announcing an invasion of a territory", "complaint about a new building in a territory"]
# kinds as F33.15 .343381 words them

# The 18 LoadStringA calls: (call, routine, what the routine is, buffer size pushed (cchBufferMax),
#   address of that push, where the string number comes from, (address, bytes) proving it).
READERS = [
    (0x42AE13, 0x42AD8B, "show a diplomacy message clip", 0xFF, 0x42AE00,
     "clip table word +6, clip = arg 4", (0x42ADC7, "0fbf34c52a774a00")),
    (0x42B04A, 0x42AFF0, "computer diplomatic notice (F33.15)", 0x1FF, 0x42B020,
     "word 0x470da4 + race x 54 + kind x 6 + 2 x (draw 0x440696 mod 3)", (0x42B035, "8d0c4da40d4700")),
    (0x42B4CA, 0x42B445, "black market visit clip", 0x100, 0x42B4B3,
     "clip entry (from 0x42a970) word +6", (0x42B4BF, "0fbf4306")),
    (0x42B575, 0x42B532, "turn-1 greeting clip", 0x100, 0x42B55E,
     "clip entry (from 0x42a970) word +6", (0x42B56A, "0fbf4306")),
    (0x42B66D, 0x42B5D8, "Show Video dialog: fill the list", 0x100, 0x42B652,
     "clip table word +6, clip = list row", (0x42B65E, "0fbf04dd2a774a00")),
    (0x42B72E, 0x42B5D8, "Show Video dialog: selected clip", 0x100, 0x42B713,
     "clip table word +6, clip = selection", (0x42B71F, "0fbf04dd2a774a00")),
    (0x4356B4, 0x43561D, "research dialog clip", 0x100, 0x43569D,
     "clip entry (from 0x42a970) word +6", (0x4356A9, "0fbf4306")),
    (0x435A1B, 0x4359AC, "black market clip", 0x100, 0x435A04,
     "clip entry (from 0x42a970) word +6", (0x435A10, "0fbf4306")),
    (0x435AEC, 0x435A8B, "Oolan's advice clip", 0x100, 0x435AD5,
     "clip entry (from 0x42a970) word +6", (0x435AE1, "0fbf4306")),
    (0x436A1D, 0x43694D, "advisor question dialog clip", 0x1FF, 0x436A06,
     "clip entry word +6", (0x436A12, "0fbf4706")),
    (0x436DAF, 0x436D06, "game end, messages 92-93, defeat movie did not play", 0x200, 0x436D98,
     "constant 2434", (0x436DA4, "6882090000")),
    (0x436E2B, 0x436D06, "game end, message 94, victory movie did not play", 0x200, 0x436E14,
     "clip entry (from 0x42a970, situation 33) word +6", (0x436E20, "0fbf4006")),
    (0x43B551, 0x43B4D7, "help display: names of the children", 0x3FF, 0x43B53B,
     "help entry word +0, entry = children (+0xe) + 28 x i", (0x43B535, "6bc61c")),
    (0x43B5E1, 0x43B4D7, "help display: side-panel text (when the word is not 0)", 0x3FF, 0x43B5CA,
     "help entry word +2", (0x43B5D6, "0fbf4302")),
    (0x43B616, 0x43B4D7, "help display: body text", 0x3FF, 0x43B5FF,
     "help entry word +4", (0x43B60B, "0fbf4304")),
    (0x44D364, 0x44D2CF, "tutorial: Oolan's Advice text", 0x1FF, 0x44D341,
     "tutorial record word +8, record = dword 0x57e0c8", (0x44D34D, "a1c8e057008d04800fbf0445449c4900")),
    (0x454544, 0x454473, "victory or defeat movie caption", 0x100, 0x45452D,
     "clip entry (from 0x42a970) word +6", (0x454539, "0fbf4306")),
    (0x4548D6, 0x454851, "advisor box transcript", 0x1FF, 0x4548BC,
     "clip entry word +6", (0x4548CB, "0fbf4006")),
]


def check_bytes(exe, addr, expect, what):
    got = exe.read(addr, len(expect))
    if got != expect:
        raise ValueError("%s at 0x%x: bytes %s, expected %s" % (what, addr, got.hex(), expect.hex()))


def w16(exe, a):
    return struct.unpack("<h", exe.read(a, 2))[0]


def d32(exe, a):
    return struct.unpack("<I", exe.read(a, 4))[0]


# ---------------------------------------------------------------- resources
def rt_strings(exe):
    """{number: (text, language id)} of every RT_STRING, and the number of blocks."""
    d = exe.data
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    nsec = struct.unpack_from("<H", d, pe + 6)[0]
    opt = struct.unpack_from("<H", d, pe + 20)[0]
    rsrc_rva = struct.unpack_from("<I", d, pe + 24 + 96 + 8 * 2)[0]   # data directory 2 = resources
    for i in range(nsec):
        vsize, va, rsize, raw = struct.unpack_from("<IIII", d, pe + 24 + opt + 40 * i + 8)
        if va <= rsrc_rva < va + max(vsize, rsize):
            root = raw + rsrc_rva - va
            rva2off = lambda r, va=va, raw=raw: raw + r - va
    def entries(o):
        nn, ni = struct.unpack_from("<HH", d, o + 12)
        return [struct.unpack_from("<II", d, o + 16 + 8 * k) for k in range(nn + ni)]
    out, blocks = {}, 0
    for tid, tp in entries(root):
        if tid != RT_STRING:
            continue
        for bid, bp in entries(root + (tp & 0x7FFFFFFF)):
            blocks += 1
            for lang, lp in entries(root + (bp & 0x7FFFFFFF)):
                rva, size = struct.unpack_from("<II", d, root + lp)
                o, end = rva2off(rva), rva2off(rva) + size
                for k in range(16):
                    n = struct.unpack_from("<H", d, o)[0]
                    o += 2
                    if n:
                        out[(bid - 1) * 16 + k] = (d[o:o + 2 * n].decode("utf-16-le"), lang)
                    o += 2 * n
                assert o <= end
    return out, blocks


# ---------------------------------------------------------------- tables that name strings
def users(exe):
    """{string number: [use, ...]} from the five places the code takes numbers from."""
    use = {}
    add = lambda n, u: use.setdefault(n, []).append(u) if n > 0 else None
    for i in range(HELP_COUNT):
        e = HELP_FIRST + HELP_SIZE * i
        for o, f in HELP_FIELDS.items():
            add(w16(exe, e + o), "help_tree[%d].%s" % (i, f))
    for k in range(CLIP_COUNT):
        add(w16(exe, CLIP_TABLE + CLIP_SIZE * k + 6), "clip_transcripts[%d]" % k)
    for k in range(TUT_COUNT):
        add(w16(exe, TUT_TABLE + TUT_SIZE * k + 8), "tutorial_texts[%d]" % k)
    for r in range(DIPLO_RACES):
        for kind in range(DIPLO_KINDS):
            for v in range(DIPLO_VARIANTS):
                a = DIPLO_TABLE + 54 * r + 6 * kind + 2 * v
                add(w16(exe, a), "diplomacy_texts[race %d][kind %d][%d]" % (r, kind, v))
    add(struct.unpack("<i", exe.read(GAME_END_STRING_AT + 1, 4))[0], "constant 0x436da4 (game end, defeat)")
    return use


def help_tree_entries(exe):
    """Addresses reached from the root through children (+0xe) x count (+0x16)."""
    seen, stack = set(), [HELP_ROOT]
    while stack:
        e = stack.pop()
        if e in seen:
            continue
        seen.add(e)
        ch, n = d32(exe, e + 0xE), w16(exe, e + 0x16)
        stack.extend(ch + HELP_SIZE * j for j in range(n))
    return seen


HELP_TOPICS, HELP_TECH_TOPIC, HELP_TIME_DILATION = 0x47EFD4, 0x47F028, 0x47EC00
HELP_RANDOM_CLIP = 0x549          # clip number that means "random narrator clip of situation 2"
BUTTONS = [(0x10, "Previous"), (0x8, "Next"), (0x4, "Overview"), (0x2, "Detail")]
# (address, bytes) of the instructions that fix the help tree's layout and bases
HELP_READERS = [
    (0x43B9F2, "6824f14700", "0x43b9d9 open help", "topic -1: the root 0x47f124"),
    (0x43BA17, "81c0d4ef4700", "0x43b9d9 open help", "entry -1: topic t = 0x47efd4 + 28t"),
    (0x43BA3D, "8b0485e2ef4700", "0x43b9d9 open help", "entry e of topic t = children (+0xe) of topic t + 28e"),
    (0x43B538, "03430e", "0x43b4d7 display", "child i = children (+0xe) + 28i (imul 0x1c at 0x43b535), names listed"),
    (0x43B582, "0fbf4316", "0x43b4d7 display", "number of children (+0x16)"),
    (0x43B630, "f6430c10", "0x43b4d7 display", "+0xc bit 0x10 enables Previous (clear: grayed, EnableWindow)"),
    (0x43B64C, "f6430c08", "0x43b4d7 display", "+0xc bit 0x8 enables Next (clear: grayed)"),
    (0x43B668, "f6430c02", "0x43b4d7 display", "+0xc bit 0x2 enables Detail (clear: grayed)"),
    (0x43B684, "f6430c04", "0x43b4d7 display", "+0xc bit 0x4 enables Overview (clear: grayed)"),
    (0x43B6A2, "66817b064905", "0x43b4d7 display", "clip +6: 0 none, 0x549 random narrator clip (0x42a970(8, 2, -1)), "
                                                   "else clip table 0x4a7724 + 8 x clip (0x454851)"),
    (0x43B460, "8b4308", "0x43b40e picture", "picture +8 (frame record), shown with separator 0x488efc and the "
                                             "child's or sibling's picture"),
    (0x43B843, "8b4012", "0x43b7cf commands", "parent (+0x12), for Previous, Next and Overview"),
    (0x43B86E, "0fbf4018", "0x43b7cf commands", "place among the parent's children (+0x18): Previous place - 1, "
                                               "Next place + 1, wrapping"),
    (0x443081, "e89282ffff", "main routine, call 18", "calls InitHelp 0x43b318 before every start menu"),
    (0x43B31A, "b924f14700", "0x43b318 InitHelp", "walks the root's children"),
    (0x43B32D, "6689548318", "0x43b318 InitHelp", "topic +0x18 = its place under the root"),
    (0x43B34B, "668944b318", "0x43b318 InitHelp", "each topic's child +0x18 = its place under the topic"),
    (0x43B36D, "833d80fa470000", "0x43b318 InitHelp", "small sprites flag 0x47fa80 set: ..."),
    (0x43B376, "b928f04700", "0x43b318 InitHelp", "... Technology topic 0x47f028: ..."),
    (0x43B38B, "89749308", "0x43b318 InitHelp", "... each child's picture +8 = 0"),
]


def frame_index(exe):
    """{frame record address: (sprite group, frame)} - group g's frame list starts at dword 0x479470 + 12g;
    a record belongs to the group whose list starts nearest at or before it."""
    starts = sorted((d32(exe, 0x479470 + 12 * g), g) for g in range(293))
    return starts


def frame_of(starts, ptr):
    best = None
    for s, g in starts:
        if s <= ptr and (ptr - s) % 16 == 0 and (best is None or s > best[0]):
            best = (s, g)
    return None if best is None else [best[1], (ptr - best[0]) // 16]


def help_tree(exe, strings):
    for at, hexb, _, _ in HELP_READERS:
        check_bytes(exe, at, bytes.fromhex(hexb), "help tree reader")
    starts = frame_index(exe)
    idx = lambda a: None if a == 0 else (a - HELP_FIRST) // HELP_SIZE
    # places as InitHelp 0x43b318 sets them at start
    place = {}
    root_ch, root_n = d32(exe, HELP_ROOT + 0xE), w16(exe, HELP_ROOT + 0x16)
    for t in range(root_n):
        topic = root_ch + HELP_SIZE * t
        place[topic] = t
        ch, n = d32(exe, topic + 0xE), w16(exe, topic + 0x16)
        for j in range(n):
            place[ch + HELP_SIZE * j] = j
    tech_ch, tech_n = d32(exe, HELP_TECH_TOPIC + 0xE), w16(exe, HELP_TECH_TOPIC + 0x16)
    small = {tech_ch + HELP_SIZE * j for j in range(tech_n)}
    topic_of = {}
    for t in range(root_n):
        topic = root_ch + HELP_SIZE * t
        topic_of[topic] = t
        ch, n = d32(exe, topic + 0xE), w16(exe, topic + 0x16)
        for j in range(n):
            topic_of[ch + HELP_SIZE * j] = t
    topic_of[HELP_TIME_DILATION] = (HELP_TECH_TOPIC - HELP_TOPICS) // HELP_SIZE
    recs = []
    for i in range(HELP_COUNT):
        a = HELP_FIRST + HELP_SIZE * i
        b = exe.read(a, HELP_SIZE)
        name, side, body, clip, pic, flags, ch, par, n, pl, last = struct.unpack("<hhhhIhIIhhh", b)
        txt = lambda k: strings[k][0] if k in strings else None
        level = "root" if a == HELP_ROOT else "topic" if par == HELP_ROOT else "entry"
        recs.append(dict(
            index=i, address="0x%x" % a, level=level,
            topic=None if a == HELP_ROOT else topic_of.get(a),
            name=name, name_text=txt(name), side_panel=side, body=body,
            clip=clip, clip_means="none" if clip == 0 else "random narrator clip, situation 2" if clip == HELP_RANDOM_CLIP
            else "clip %d" % clip,
            picture="0x%x" % pic if pic else None, picture_group_frame=frame_of(starts, pic) if pic else None,
            picture_cleared_by_small_sprites=a in small,
            flags=flags, buttons=[nm for bit, nm in BUTTONS if flags & bit],
            children="0x%x" % ch if ch else None, first_child=idx(ch), child_count=n,
            parent="0x%x" % par if par else None, parent_index=idx(par),
            place_stored=pl, place_at_start=place.get(a, pl), word_1a=last))
    readers = [["0x%x" % at, who, what] for at, _, who, what in HELP_READERS]
    return dict(
        title="Help tree (dialog 10300 Deadlock Help): 216 entries of 28 bytes",
        address="0x47d9a0-0x47f13f (root 0x47f124 = entry 215, topics 0x47efd4-0x47f123 = entries 203-214, "
                "Time Dilation 0x47ec00 = entry %d)" % idx(HELP_TIME_DILATION),
        element="28-byte record",
        fields=[["0-1", "name", "int16 string number"], ["2-3", "side_panel", "int16 string number (0 = none)"],
                ["4-5", "body", "int16 string number"],
                ["6-7", "clip", "int16: 0 none, 0x549 (1353) a random narrator clip of situation 2, else clip number"],
                ["8-11", "picture", "pointer to a frame record (16 bytes) of the sprite groups (sprite_groups.json); "
                                    "0 none"],
                ["12-13", "flags", "buttons enabled (all four are always shown, the others grayed): 0x10 Previous, 0x8 Next, 0x4 Overview, 0x2 Detail; bit 0x1 is "
                                   "set in every entry and never tested"],
                ["14-17", "children", "pointer to the first child entry (children are consecutive), 0 none"],
                ["18-21", "parent", "pointer to the parent entry, 0 for the root"],
                ["22-23", "child_count", "int16"],
                ["24-25", "place", "int16, place among the parent's children; 0 in the exe, set at start by "
                                   "InitHelp 0x43b318 for the 12 topics and their children (place_at_start)"],
                ["26-27", "word_1a", "int16, 0 in every entry, never read"]],
        readers=readers,
        spec="F37.3 .394762, F37.5 .398272 (Advice for a technology)",
        note=["Strings: name, side_panel and body are numbers in string_resources.",
              "picture_group_frame: [sprite group, frame], taking the group whose frame list (dword 0x479470 + 12 x "
              "group) starts nearest at or before the record.",
              "Time Dilation (entry %d) lies right after the Technology topic's 34 children, outside its count: "
              "InitHelp never sets its place, so it stays 0, and only the Research dialog's Advice button opens it "
              "(0x43b9d9(dialog, 3, 34)). Its Previous goes to the topic's last child, Next to its second (the "
              "commands 0x43b7cf use place 0)." % idx(HELP_TIME_DILATION),
              "With the small sprites flag 0x47fa80 set (low memory), InitHelp clears the picture of the Technology "
              "topic's 34 children (picture_cleared_by_small_sprites); Time Dilation keeps its picture."],
        records=recs)


def link_tables(exe, strings, names):
    T = {}
    txt = lambda k: strings[k][0] if k in strings else None
    shown = {}   # record -> calls of the message box 0x44d44d that push it as a constant
    code_va, _, code_raw, code_rsize = exe.secs[0]
    d = exe.data
    repeat = []
    for o in range(code_raw + 2, code_raw + code_rsize - 5):
        if d[o] == 0xE8 and code_va + o - code_raw + 5 + struct.unpack_from("<i", d, o + 1)[0] == TUT_BOX:
            at = code_va + o - code_raw
            if d[o - 2] == 0x6A:
                shown.setdefault(d[o - 1], []).append("0x%x" % at)
            elif d[o - 6:o] == bytes.fromhex("ff352c9c4900"):
                repeat.append("0x%x" % at)
            else:
                raise ValueError("call of 0x44d44d at 0x%x without a constant record" % at)
    rows = []
    for k in range(TUT_COUNT):
        shown_n, grp, frm, clip, text = struct.unpack("<hhhhh", exe.read(TUT_TABLE + TUT_SIZE * k, TUT_SIZE))
        rows.append([k, shown_n, grp, frm, clip, text, txt(text), shown.get(k, [])])
    T["tutorial_texts"] = dict(
        title="Tutorial message records: text string, clip and picture of each message",
        address="0x499c3c", element="10-byte record x 52 (shown by number, 0x44d44d(record); the machine's already-shown test reads record = current step 0x499c34, 0x44d50a)",
        columns=["record", "times_shown", "picture_group", "picture_frame", "clip", "string", "text", "shown_by"],
        fields=[["0-1", "times_shown", "int16, 0 in the exe, raised each time the step's message shows"],
                ["2-3", "picture_group", "int16 sprite group (negative = + race; 0x44d167)"],
                ["4-5", "picture_frame", "int16 frame"], ["6-7", "clip", "int16 clip number (0x4a7724)"],
                ["8-9", "string", "int16 string number, loaded at 0x44d364 (word 0x499c44 + 10 x dword 0x57e0c8)"]],
        readers=[["0x44d355", "0x44d2cf Oolan's Advice proc", "movsx [record x 10 + 0x499c44]"]],
        spec="F37.12 .414072 and its step table",
        note=["record: the message box 0x44d44d(record) shows record k's picture, clip and text; the step machine "
              "0x44d4c6 pushes each record as a constant (shown_by = those calls), so a step can show several records "
              "and a record's number is not always the step's (step 25 shows records 24 and 25).",
              "Never shown: records %s (all hold 5045). Two calls show the last record again (dword 0x499c2c): "
              "%s (a refused action, 0x44d4b6; 300 ticks without a new message, 0x44d4c6)." % (
                  ", ".join(str(k) for k in range(TUT_COUNT) if k not in shown), " and ".join(repeat)),
              "5045 is a single space: a record that holds it plays its clip with no text."],
        values=rows)
    race = lambda r: names.get(("race", r))
    rows = []
    for r in range(DIPLO_RACES):
        for kind in range(DIPLO_KINDS):
            for v in range(DIPLO_VARIANTS):
                n = w16(exe, DIPLO_TABLE + 54 * r + 6 * kind + 2 * v)
                rows.append([r, race(r), kind, DIPLO_KINDS_NAMES[kind], v, n, txt(n)])
    T["diplomacy_texts"] = dict(
        title="Computer diplomatic notices: string number by race, kind and variant",
        address="0x470da4", element="int16 string number, [7 races][9 kinds][3 variants] (54 bytes per race, 6 per kind)",
        columns=["race", "race_name", "kind", "kind_meaning", "variant", "string", "text"],
        readers=[["0x42b03f", "0x42aff0 notice", "word 0x470da4 + race x 54 + kind x 6 + 2 x variant; variant = "
                  "draw 0x440696 mod 3 (first generator, raw draw)"]],
        spec="F33.15 .343381",
        note=["race = the sender's race (player record +0x2); %s are filled by the jump table 0x42b05f by kind "
              "(F33.15)." % "'%s' and '%d'"],
        values=rows)
    clips = [[k, w16(exe, CLIP_TABLE + CLIP_SIZE * k + 6)] for k in range(CLIP_COUNT)]
    T["clip_transcripts"] = dict(
        title="Video clips: transcript string number of each clip",
        address="0x4a7724", element="word +6 of the 8-byte clip entry x 1,464 (the entry's play count +0 and file "
                                    "name +2 are in audio_video.json)",
        columns=["clip", "string"],
        readers=[["0x42adc7", "0x42ad8b diplomacy clip", "[clip x 8 + 0x4a772a]"],
                 ["0x42b65e", "0x42b5d8 Show Video", "[row x 8 + 0x4a772a]; a clip whose string is missing shows "
                  "'Video #%d' (0x478eff)"],
                 ["0x4548cb", "0x454851 advisor box", "[entry + 6]"]],
        spec="Appendix .120248, .122535",
        note=["string 0: no transcript (%d clips)." % sum(1 for _, n in clips if n == 0)],
        values=clips)
    T["constants"] = dict(
        title="String numbers the code holds as instruction constants",
        values={"defeat_speech": dict(address="0x436da4", bytes="68 82 09 00 00 (push 0x982)", value=2434,
                                      routine="0x436d06 game end", meaning="messages 92 and 93 when the defeat movie "
                                      "cannot play: the text shown on the still screen", spec=".112891")})
    return T


def span(nums):
    out, s, p = [], None, None
    for x in sorted(nums):
        if s is None:
            s = p = x
        elif x == p + 1:
            p = x
        else:
            out.append("%d-%d" % (s, p) if s != p else str(s))
            s = p = x
    if s is not None:
        out.append("%d-%d" % (s, p) if s != p else str(s))
    return ", ".join(out)


def build(exe, names):
    T = {}
    check_bytes(exe, LOADSTRING_JMP, bytes.fromhex("ff25") + struct.pack("<I", LOADSTRING_IAT), "LoadStringA jump")
    readers = []
    for call, routine, what, buf, push, src, (at, hexb) in READERS:
        check_bytes(exe, call, b"\xe8" + struct.pack("<i", LOADSTRING_JMP - call - 5), "call LoadStringA")
        check_bytes(exe, push, b"\x68" + struct.pack("<I", buf), "buffer size push")
        check_bytes(exe, at, bytes.fromhex(hexb), "string number source")
        readers.append(["0x%x" % call, "0x%x" % routine, what, buf, src])
    # every E8 call to the jump in the code section must be one of READERS
    code_va, _, code_raw, code_rsize = exe.secs[0]
    found = []
    d = exe.data
    for o in range(code_raw, code_raw + code_rsize - 5):
        if d[o] == 0xE8:
            a = code_va + o - code_raw
            if a + 5 + struct.unpack_from("<i", d, o + 1)[0] == LOADSTRING_JMP:
                found.append(a)
    if sorted(found) != sorted(r[0] for r in READERS):
        raise ValueError("LoadStringA calls in the code: %s" % ", ".join("0x%x" % a for a in found))
    # tutorial and help bases as their readers use them
    check_bytes(exe, 0x44D355, bytes.fromhex("0fbf0445") + struct.pack("<I", TUT_TABLE + 8), "tutorial text word")
    reached = help_tree_entries(exe)
    block = {HELP_FIRST + HELP_SIZE * i for i in range(HELP_COUNT)}
    extra = block - reached
    if reached - block or len(extra) != 1:
        raise ValueError("help tree is not the 216-record block 0x47d9a0")
    strings, blocks = rt_strings(exe)
    block_lang = {(n >> 4): l for n, (_, l) in strings.items()}
    langs = sorted(set(block_lang.values()))
    use = users(exe)
    missing = sorted(n for n in use if n not in strings)
    if missing:
        raise ValueError("string numbers named but absent: %s" % missing)
    recs = []
    for n in sorted(strings):
        text, _ = strings[n]
        recs.append(dict(number=n, length=len(text.encode("cp1252")), text=text, used_by=use.get(n, [])))
    unused = [n for n in strings if n not in use]
    T["string_resources"] = dict(
        title="String-table resources (RT_STRING): number, text, which table names it",
        address="resource section, type 6 (RT_STRING), %d blocks of 16 numbers, %s" % (
            blocks, "; ".join("%d in language 0x%04x" % (sum(1 for x in block_lang.values() if x == l), l)
                              for l in langs)),
        element="string, loaded with LoadStringA(0x4dd8bc instance, number, buffer, size) through 0x465917 "
                "(import 0x58016c); number n is block n / 16 + 1, place n mod 16",
        count=len(recs),
        number_ranges=span(strings),
        readers_fields=["call", "routine", "what", "buffer size (characters, terminating 0 included)",
                        "where the number comes from"],
        readers=readers,
        spec="F37.3 .394762 (help), F37.12 .414072 (tutorial), F33.15 .343381 (diplomacy), "
             "Appendix .120248 and .122535 (clips)",
        note=["text: the resource's UTF-16 text; LoadStringA hands it to the game in the ANSI code page "
              "(all of it is in Windows-1252). length = bytes in Windows-1252, without the terminating 0.",
              "No string is longer than the smallest buffer of its readers, so LoadStringA never cuts one "
              "(longest in bytes, then the smallest buffer its readers pass, terminating 0 included: help %d, 1,023; "
              "clip transcripts %d, 255; tutorial %d, 511; diplomacy %d, 511; string 2434 %d, 512)." % tuple(
                  max(r["length"] for r in recs if any(u.startswith(k) for u in r["used_by"]))
                  for k in ("help_tree", "clip_transcripts", "tutorial_texts", "diplomacy_texts", "constant")),
              "used_by: help_tree[i] = help entry i of the block 0x47d9a0 (28 bytes each; .name word +0, "
              ".side_panel +2, .body +4); clip_transcripts[k] = clip k of 0x4a7724; tutorial_texts[k] = "
              "step record k of 0x499c3c; diplomacy_texts[race r][kind k][v] = word 0x470da4 + 54r + 6k + 2v; "
              "constant = the number pushed at 0x436da4.",
              "Never loaded (%d): %s. They are help texts without a help entry (547-567 Hurricanes, Sea Beast, "
              "Transportation Strike, Torrential Seas, Bumper Harvest, Baby Boom, Fanatical Troops; 667-681 "
              "Juggernaut, Sabotage, Steal Resources, Disbanding Units, Torrential Skies), seven "
              "'YOU SHOULD NEVER SEE THIS MESSAGE.' clip texts, 14 Skirineen commando bidding lines "
              "that no clip names (clips 1263-1267 use the other five of 2227-2248), and tutorial texts 5037 and 5042." % (len(unused), span(unused))],
        records=recs)
    T["help_tree"] = help_tree(exe, strings)
    T.update(link_tables(exe, strings, names))
    T["string_pointers"] = string_pointers(exe, names)
    T["territory_names"] = territory_names(exe)
    T["pointer_tables"] = pointer_tables(exe)
    T["code_literals"] = code_literals(exe)
    T["runtime_strings"] = runtime_strings(exe)
    T["name_tables"] = name_tables(exe)
    T["dll_function_names"] = dll_function_names(exe)
    T["register_base_texts"] = register_base_texts(exe)
    T["path_buffers"] = path_buffers(exe)
    T["one_character_texts"] = one_character_texts(exe)
    T["elsewhere"] = elsewhere(exe, T, DATA_DIR)
    return T


# ---------------------------------------------------------------- step 4: the string pointer block
SP_LO, SP_HI = 0x4A1054, 0x4A1A98        # slots; the strings they point to start at SP_HI
# Every instruction in the code section that holds an address of the block, by the bytes before the
# address: (kind, form). read = reads one slot; index = reads slot base + 4 x register; address = takes
# the address itself (a register base, a buffer or an inner offset).
SP_FORMS = {
    "ff35": ("read", "push [a]"), "a1": ("read", "mov eax,[a]"), "8b15": ("read", "mov edx,[a]"),
    "8b1d": ("read", "mov ebx,[a]"),
    "ff3485": ("index", "push [eax*4+a]"), "ff3495": ("index", "push [edx*4+a]"),
    "ff349d": ("index", "push [ebx*4+a]"), "ff34b5": ("index", "push [esi*4+a]"),
    "ff34bd": ("index", "push [edi*4+a]"), "8b0485": ("index", "mov eax,[eax*4+a]"),
    "8b14b5": ("index", "mov edx,[esi*4+a]"),
    "68": ("address", "push a"), "bf": ("address", "mov edi,a"), "be": ("address", "mov esi,a"),
    "c745c0": ("address", "mov [ebp-0x40],a"), "81c0": ("address", "add eax,a"),
}
# Arrays: base, count, name, what the index is, names.tsv kind (or None), how the count is known.
SP_ARRAYS = [
    (0x4A1068, 7, "race_names", "race 0-6 (player +0x2)", "race", "race codes 0-6"),
    (0x4A1084, 5, "terrain_names", "terrain 0-4 (territory +0x21)", None, "terrain codes 0-4"),
    (0x4A1098, 11, "resource_names", "resource code 0-10", "res", "resource codes 0-10"),
    (0x4A10C4, 11, "resource_words", "resource code 0-10 (lower case)", "res", "resource codes 0-10"),
    (0x4A10F0, 11, "resource_words_metal", "resource code 0-10 (lower case, iron = 'metal')", "res",
     "resource codes 0-10; the one reader 0x443721 loops 0-11, but its mask has only bit 0 (and 0x1000) set"),
    (0x4A111C, 11, "resource_amounts", "resource code 0-10 (with units: 'tons of food')", "res", "resource codes 0-10"),
    (0x4A1148, 6, "skill_levels", "computer skill level 0x47fb58 (0-5)", None, "skill levels 0-5"),
    (0x4A1160, 7, "square_kinds", "square type 0-6", None, "square types 0-6; next slot 0x4a117c is read"),
    (0x4A117C, 8, "square_richness", "square byte +4 (0-7)", None, "next slot 0x4a119c is read"),
    (0x4A119C, 2, "off_on", "flags 0x47fb50, 0x47fb54 (0 OFF, 1 ON)", None, "0 or 1"),
    (0x4A11A4, 18, "worker_jobs", "bar code 0-17 (0x57eb40 record +0x1e + bar)", "bar", "bar codes 0-17"),
    (0x4A1240, 17, "bar_products", "bar code 0-16 (building table byte 0x4979bc + 8 x ...)", "bar",
     "next slot 0x4a1284 is read"),
    (0x4A1300, 5, "deposit_kinds", "bonus kind 0-4 (0x4808a0)", None, "5 kinds (F15.7)"),
    (0x4A1314, 7, "damage_words", "earthquake damage step 0-6", None, "0-6 (F15.4)"),
    (0x4A1394, 7, "race_descriptions", "race 0-6 (0x4af1b0)", "race", "race codes 0-6"),
    (0x4A13B8, 11, "mercenary_names", "Skirineen unit for sale 0-10 (0x428028)", None, "next slot 0x4a13e4 is read"),
    (0x4A1410, 10, "racial_abilities", "racial abilities choice 0x47fb88 (0-9)", None, "fill loop 0x4594de runs 0-9"),
    (0x4A14EC, 25, "unit_names", "unit type 0-24", "unit", "unit types 0-24"),
    (0x4A1834, 3, "experience_levels", "unit word +0x2a (0-2)", None, "next slot 0x4a1840 is read"),
    (0x4A1840, 8, "speed_words", "move delay + 1, held to 0-7 (0x423b67 -> 0x423eab; -1 = does not move)", None,
     "index held to 0-7 (0x455e53)"),
    (0x4A1860, 10, "fire_rate_words", "fire delay + 1, held to 0-9 (0x423ba9; -1 = does not shoot)", None,
     "index held to 0-9 (0x455ea7)"),
]
# Register bases: an address loaded into edi, then slots read as [edi+disp] (each read checked by its bytes).
SP_REG_BASES = [
    (0x455E44, 0x4A1888, "bf", [(0x455EF6, "ff37", 0), (0x455F06, "ff7704", 4), (0x455F49, "ff7708", 8),
                                (0x455F6D, "ff770c", 0xC), (0x455F89, "ff7710", 0x10), (0x455FAA, "ff7714", 0x14),
                                (0x455FC6, "ff7718", 0x18), (0x455FE8, "ff771c", 0x1C), (0x455FFE, "8b5720", 0x20),
                                (0x456003, "8b5724", 0x24), (0x45602C, "ff7728", 0x28), (0x456042, "8b572c", 0x2C),
                                (0x456047, "8b5730", 0x30)]),
    (0x43D9C3, 0x4A1A50, "bf", [(0x43DC03, "ff7714", 0x14), (0x43DC06, "ff7710", 0x10), (0x43DC19, "ff7714", 0x14),
                                (0x43DC1C, "ff7718", 0x18), (0x43DC5E, "ff7714", 0x14), (0x43DC61, "ff7710", 0x10),
                                (0x43DC74, "ff771c", 0x1C), (0x43DC77, "ff7718", 0x18)]),
]
# Text buffers stored inside the block: address, size, what, and how the code uses them.
SP_BUFFERS = [
    (0x4A1620, 64, "network game name (initial 'Game 1')",
     "SetDlgItemText(14) 0x43d5b6; GetDlgItemText(14, count 63) 0x43d61a; NetMasterGame 0x43db78, 0x43dc89"),
    (0x4A1660, 32, "player name (initial 'New Player')",
     "copied to player +0x26 at 0x43cd1c and 0x43ce79; GetDlgItemText(14, count 31) 0x43d116 (unused proc 0x43d0a8)"),
    (0x4A178C, 100, "save/load file dialog filter, then the short race names (7 x 6 bytes at 0x4a17c5)",
     "OPENFILENAME lpstrFilter at 0x438409; 0x438380 adds race x 6 to 0x4a17c5 for the default file name '%s%03d'"),
    (0x4A1908, 80, "Send Message custom text (initial 'Type custom messages here.')",
     "SetDlgItemText(8) 0x45d016 (EM_LIMITTEXT 59); GetDlgItemText(8, count 79) 0x45d0b1, 0x45d0ca"),
]


ROUTINES_PATH = os.path.join(HERE, "..", "pseudocode", "routines.tsv")   # set by --routines
ROUTINE_PIECES = None               # [(first address, first address after, routine start)], sorted


def routine_pieces(path):
    """Every piece of every routine's Range cell in routines.tsv (column Range, e.g.
    '0x440c75-0x440ce2 109 + 0x465b93-0x465bbf 44 sha256:...'; the routine start is the Address cell),
    sorted by first address. Stops if a piece's length disagrees with its addresses."""
    pieces = []
    with open(path, encoding="utf-8") as f:
        head = None
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            cells = line.rstrip("\n").split("\t")
            if head is None:
                head = cells
                continue
            start = int(cells[head.index("Address")], 16)
            found = re.findall(r"(0x[0-9a-f]+)-(0x[0-9a-f]+) (\d+)", cells[head.index("Range")])
            if not found or int(found[0][0], 16) != start:
                raise SystemExit("%s: routine 0x%x has no Range starting at its address" % (path, start))
            for lo, hi, length in found:
                lo, hi = int(lo, 16), int(hi, 16)
                if hi - lo != int(length):
                    raise SystemExit("%s: routine 0x%x: piece 0x%x-0x%x is not %s bytes" % (path, start, lo, hi, length))
                pieces.append((lo, hi, start))
    if head is None:
        raise SystemExit("%s: no routines" % path)
    pieces.sort()
    return pieces


def routine_of(exe, a):
    """Start of the routine holding the instruction at a: the routine of routines.tsv (ROUTINES_PATH,
    option --routines) one of whose Range pieces (start, first address after) holds a. Stops with a
    message if no piece or more than one holds a. exe is unused (kept for the callers)."""
    global ROUTINE_PIECES
    if ROUTINE_PIECES is None:
        ROUTINE_PIECES = routine_pieces(ROUTINES_PATH)
    holders = [r for lo, hi, r in ROUTINE_PIECES if lo <= a < hi]
    if len(holders) != 1:
        raise SystemExit("strings.py: the instruction at 0x%x lies in %s of %s" % (
            a, "no routine's Range" if not holders else "the Ranges of " + ", ".join("0x%x" % r for r in holders),
            os.path.normpath(ROUTINES_PATH)))
    return holders[0]


def sp_refs(exe, lo=SP_LO, hi=SP_HI):
    """[(instruction, address, kind, form)] for every instruction holding an address in lo..hi-1."""
    va, _, raw, rsize = exe.secs[0]
    d = exe.data
    out = []
    for o in range(raw, raw + rsize - 3):
        v = struct.unpack_from("<I", d, o)[0]
        if not lo <= v < hi:
            continue
        for p in sorted(SP_FORMS, key=len, reverse=True):
            pb = bytes.fromhex(p)
            if d[o - len(pb):o] == pb:
                kind, form = SP_FORMS[p]
                out.append((va + o - raw - len(pb), v, kind, form))
                break
        else:
            raise ValueError("block address 0x%x at 0x%x in an unknown instruction form %s" % (
                v, va + o - raw, d[o - 4:o].hex()))
    return out


def string_pointers(exe, names):
    refs = sp_refs(exe)
    ptr = lambda a: struct.unpack("<I", exe.read(a, 4))[0]
    rd = lambda a, rt: ["0x%x" % a, "0x%x" % routine_of(exe, a), rt]
    reads = {}                      # slot -> readers
    for at, v, kind, form in refs:
        if kind == "read":
            reads.setdefault(v, []).append(rd(at, form))
    for load, base, op, uses in SP_REG_BASES:
        check_bytes(exe, load, bytes.fromhex(op) + struct.pack("<I", base), "register base load")
        for at, hexb, disp in uses:
            check_bytes(exe, at, bytes.fromhex(hexb), "read through the register base")
            reads.setdefault(base + disp, []).append(
                rd(at, "%s [edi+0x%x] (edi = 0x%x from 0x%x)" % ("push" if hexb[:2] == "ff" else "mov edx,", disp,
                                                                 base, load)))
    # arrays: every indexed read must be an array base
    arr_at = {b: (b, c, nm, ix, kind, why) for b, c, nm, ix, kind, why in SP_ARRAYS}
    idx = {}
    for at, v, kind, form in refs:
        if kind == "index":
            if v not in arr_at:
                raise ValueError("indexed read of 0x%x at 0x%x is not a listed array" % (v, at))
            idx.setdefault(v, []).append(rd(at, form))
    if set(idx) != set(arr_at):
        raise ValueError("arrays without an indexed reader: %s" % sorted(set(arr_at) - set(idx)))
    in_array = {}
    arrays = {}                     # keyed by the array's name
    for b, c, nm, ix, kind, why in SP_ARRAYS:
        vals = []
        for i in range(c):
            s = b + 4 * i
            if s in in_array:
                raise ValueError("arrays overlap at 0x%x" % s)
            in_array[s] = nm
            t = ptr(s)
            row = [i, "0x%x" % t, exe.cstr(t)]
            if kind:
                row.append(names.get((kind, i)))
            vals.append(row)
        direct = [r for s in range(b, b + 4 * c, 4) for r in reads.get(s, [])]
        if nm in arrays:
            raise ValueError("two arrays named %s" % nm)
        arrays[nm] = dict(base="0x%x" % b, count=c, index=ix, count_from=why,
                          fields=["index", "pointer", "text"] + (["%s name (rewrite/data/names.tsv)" % kind] if kind else []),
                          readers=sorted(idx[b]) + sorted(direct), values=vals)
    # buffers
    buf_at = set()
    buffers = []
    for a, size, what, use in SP_BUFFERS:
        raw_b = exe.read(a, size)
        buf_at.update(range(a, a + size))
        if a == 0x4A178C:   # filter pairs ending in a double 0, then 7 fixed 6-byte race names at 0x4a17c5
            cut = raw_b.index(b"\0\0") + 1
            if a + cut != 0x4A17C5 - 2:
                raise ValueError("filter of 0x4a178c ends at 0x%x" % (a + cut))
            initial = dict(filter=[t.decode("cp1252") for t in raw_b[:cut - 1].split(b"\0")],
                           short_race_names_0x4a17c5=[exe.cstr(0x4A17C5 + 6 * r) for r in range(7)])
        else:
            initial = raw_b.split(b"\0")[0].decode("cp1252")
            if raw_b[len(initial) + 1:].strip(b"\0"):
                raise ValueError("buffer 0x%x holds more than one string" % a)
        users = sorted(rd(at, form) + ["0x%x" % v] for at, v, kind, form in refs
                       if kind == "address" and a <= v < a + size)
        buffers.append(dict(address="0x%x" % a, size=size, what=what, use=use, initial=initial, readers=users))
    addr_refs = {v for at, v, kind, form in refs if kind == "address"}
    if not addr_refs <= buf_at | {b for _, b, _, _ in SP_REG_BASES}:
        raise ValueError("address-of references outside buffers and register bases: %s" % sorted(
            "0x%x" % v for v in addr_refs - buf_at - {b for _, b, _, _ in SP_REG_BASES}))
    singles, unread, zero = [], [], 0
    for s in range(SP_LO, SP_HI, 4):
        if s in in_array or s in buf_at:
            if s in reads and s not in in_array:
                raise ValueError("slot 0x%x read inside a buffer" % s)
            continue
        t = ptr(s)
        if t == 0:
            zero += 1
            continue
        rec = dict(slot="0x%x" % s, pointer="0x%x" % t, text=exe.cstr(t))
        if s in reads:
            rec["readers"] = sorted(reads[s])
            singles.append(rec)
        else:
            unread.append(rec)
    if zero:
        raise ValueError("%d zero slots outside the buffers" % zero)
    slots = (SP_HI - SP_LO) // 4
    targets = {ptr(s) for s in range(SP_LO, SP_HI, 4) if s not in buf_at}
    return dict(
        title="String pointer block: single message pointers, pointer arrays, text buffers",
        address="0x%x-0x%x (%d dword slots; the strings they point to follow from 0x%x)" % (
            SP_LO, SP_HI - 1, slots, SP_HI),
        element="dword pointer to a 0-terminated Windows-1252 string, except the four text buffers",
        counts=dict(singles=len(singles), arrays=len(arrays), array_slots=len(in_array),
                    buffers=len(buffers), buffer_slots=len(buf_at) // 4, unread=len(unread),
                    distinct_strings=len(targets), instructions=len(refs) + sum(len(u) for _, _, _, u in SP_REG_BASES)),
        readers_fields=["instruction", "routine", "form"],
        buffer_readers_fields=["instruction", "routine", "form", "address it holds"],
        spec="Appendix .545481 (the block), .535609 (0x4a1148, 0x4a1410), .540420 (0x4a1300), .540970 (0x4a1314)",
        note=["Readers come from a scan of the code section for every address of the block (each hit's "
              "instruction form is checked: %d forms) and from two register bases (edi loaded with 0x4a1888 at "
              "0x455e44 and with 0x4a1a50 at 0x43d9c3, then [edi+disp]); routine = the routine of "
              "rewrite/pseudocode/routines.tsv whose Range holds the instruction." % len({f for _, _, _, f in refs}),
              "Two indexed reads of 0x4a1068 (0x42b092, 0x42b0a7) are hidden in code.asm by a misdecoded stretch.",
              "Many strings are pointed to from several slots (%d distinct strings); a string's own address is "
              "'pointer'." % len(targets),
              "The NetBIOS failure box of 0x43d9b2 (NetTest 0x5748dc without the NetBIOS bit) reads [edi+0x1c] = "
              "0x4a1a6c '%s\\nOwned by: Nobody' as its text, one slot past the network texts 0x4a1a60-0x4a1a68.",
              "unread: slots no instruction reads (no reference in the code and no dword anywhere in the exe "
              "holding their address)."],
        singles=singles, arrays=arrays, buffers=buffers, unread=unread)


# ---------------------------------------------------------------- step 5: territory names, small pointer tables
TN_HEAD, TN_TERRAINS, TN_COUNTERS = 0x49BBEE, 5, 0x499E5C
TN_TERRAIN_NAMES = ["Sea", "Plains", "Forest", "Swamp", "Mountains"]   # also the array 0x4a1084
# (address, bytes) of the reset 0x44e038 and the pick 0x44e07e, checked before use
TN_CODE = [(0x44E03D, "bbeebb4900", "reset: ebx = header"), (0x44E047, "8b444302", "reset: list pointer +2"),
           (0x44E05B, "0fbf3473", "reset: count +0"), (0x44E06D, "685c9e4900", "reset: clear the 5 counters (10 bytes)"),
           (0x44E08E, "66ff045d5c9e4900", "pick: counter of the terrain + 1 first"),
           (0x44E099, "0fbf3445eebb4900", "pick: count of the terrain"), (0x44E0A5, "e8", "pick: random 0x4636fc"),
           (0x44E0B6, "8b3455f0bb4900", "pick: list of the terrain"),
           (0x44E0D3, "ff349d84104a00", "taken: terrain name 0x4a1084"), (0x44E0DA, "6894004a00", "taken: '%s #%d'"),
           (0x44E111, "6a18", "free: copy 24 bytes"), (0x44E11F, "66c7060100", "free: used = 1"),
           (0x43C1DB, "e8", "0x43c170 calls the reset"), (0x43C221, "e8", "0x43c170 calls the pick per territory")]
SP_FORMS.update({"bb": ("address", "mov ebx,a"), "0fbf3445": ("index", "movsx esi,w[eax*2+a]"),
                 "8b3455": ("index", "mov esi,[edx*2+a]")})


def territory_names(exe):
    for at, hexb, what in TN_CODE:
        check_bytes(exe, at, bytes.fromhex(hexb), what)
    for at, tgt in ((0x44E0A5, 0x4636FC), (0x43C1DB, 0x44E038), (0x43C221, 0x44E07E)):
        if at + 5 + struct.unpack("<i", exe.read(at + 1, 4))[0] != tgt:
            raise ValueError("call at 0x%x does not reach 0x%x" % (at, tgt))
    head = [struct.unpack("<hI", exe.read(TN_HEAD + 6 * t, 6)) for t in range(TN_TERRAINS)]
    lo = min(l for _, l in head)
    hi = max(l + 6 * c for c, l in head)
    if hi != TN_HEAD or sum(c for c, _ in head) * 6 != hi - lo:
        raise ValueError("territory name lists are not one run ending at the header")
    refs = sp_refs(exe, lo, TN_HEAD + 6 * TN_TERRAINS)
    want = {0x44E03D, 0x44E099, 0x44E0B6}
    if {at for at, *_ in refs} != want:
        raise ValueError("territory name pool references: %s" % ["0x%x" % at for at, *_ in refs])
    lists, seen = [], {}
    for t, (c, l) in enumerate(head):
        rows = []
        for i in range(c):
            used, p = struct.unpack("<hI", exe.read(l + 6 * i, 6))
            if used:
                raise ValueError("name %d of terrain %d starts used" % (i, t))
            rows.append([i, "0x%x" % p, exe.cstr(p)])
            seen.setdefault(p, []).append("%s %d" % (TN_TERRAIN_NAMES[t], i))
        lists.append(dict(terrain=t, terrain_name=TN_TERRAIN_NAMES[t], list="0x%x" % l, count=c,
                          distinct=len({r[1] for r in rows}), values=rows))
    dup = [[exe.cstr(p)] + v for p, v in seen.items() if len(v) > 1]
    longest = max(len(r[2].encode("cp1252")) for x in lists for r in x["values"])
    return dict(
        title="Territory names: five lists, one per terrain, picked at random when the world is made",
        address="header 0x%x (%d x {word count, dword list}); lists 0x%x-0x%x (entries {word used, dword string}, "
                "6 bytes)" % (TN_HEAD, TN_TERRAINS, lo, hi - 1),
        element="0-terminated Windows-1252 string",
        count=sum(x["count"] for x in lists), distinct_strings=len(seen), longest=longest,
        readers_fields=["instruction", "routine", "form"],
        readers=[["0x%x" % at, "0x%x" % routine_of(exe, at), form] for at, v, kind, form in refs],
        code=[["0x%x" % at, what] for at, hexb, what in TN_CODE],
        spec="F18.2 .448687; Appendix save layout .513075 (name field 0x1a bytes)",
        note=["Reset 0x44e038 (called by the territory records step 0x43c170 before the loop) clears every "
              "used word and the five counters w[0x499e5c + 2 x terrain].",
              "Pick 0x44e07e(territory) for terrain t = territory +0x21: counter[t] += 1; i = 0x4636fc() mod "
              "count[t]; if entry i is used, the name is sprintf('%s #%d', terrain name 0x4a1084[t], counter[t]); "
              "else the entry's string is copied (24 bytes) and the entry marked used. No second draw.",
              "Six names stand in two entries of the same list (both entries point to one string), so two "
              "territories of a world can share a name: " + "; ".join(
                  "%s (%s)" % (d[0], ", ".join(d[1:])) for d in dup) + ".",
              "The longest name has %d bytes; the copy takes 24 bytes (into the 26-byte name field +0x0)." % longest],
        duplicates=dup, lists=lists)


# Small pointer tables: base, count, name, index, how the count is known, (address, bytes) of that bound or None
PT_TABLES = [
    (0x476FA0, 16, "task_force_kinds", "task force kind, dword +0 (0x4b6904 + 0x420 p + 0x84 n)",
     "0x476fe0 follows (the next table, read by its own instruction)", None),
    (0x476FE0, 11, "unit_class_names", "-(entry) of a task force's unit list when < 0: unit class 0-10",
     "the text 0x47700c follows", None),
    (0x477270, 8, "presence_states", "presence value of a race in a region record (dwords +0x18 to +0x30)",
     "the text 0x477290 follows", None),
    (0x477960, 4, "army_list_kinds", "list kind (edi) in the report 'pArmy = NULL' 0x421e95",
     "copied whole, 4 dwords (0x421e88)", (0x421E88, "b904000000")),
    (0x47AF84, 7, "sales_pitches", "0x440696(4, 0) mod 7", "mod 7 (0x436b84)", (0x436B84, "b907000000")),
    (0x4AEC58, 20, "mission_names", "unit byte +0x25 (mission)", "list fill loop 0-19 (0x4562fe)",
     (0x4562FE, "83fb14")),
    (0x4AECA8, 19, "battle_order_names", "unit byte +0x24 (battle order)", "list fill loop 0-18 (0x456462)",
     (0x456462, "83fb13")),
    (0x4AEF90, 6, "minister_minimums", "building byte +0xe", "followed by the dword -1 (0x4aefa8)", None),
    (0x480908, 9, "event_names", "event code 0-8", "text follows; no reader", None),
]
PT_REG = {0x477960: [(0x421E95, "ff74bdf0", "push [ebp+edi*4-0x10] (copy of 0x477960 at ebp-0x10)")]}


def pointer_tables(exe):
    out = {}
    d = exe.data
    for base, count, name, index, why, bound in PT_TABLES:
        if bound:
            check_bytes(exe, bound[0], bytes.fromhex(bound[1]), name + " count")
        if base == 0x4AEF90 and exe.read(base + 4 * count, 4) != b"\xff\xff\xff\xff":
            raise ValueError("minister minimums not followed by -1")
        refs = sp_refs(exe, base, base + 4 * count)
        if any(v != base for _, v, _, _ in refs):
            raise ValueError("%s: a reference inside the table: %s" % (name, refs))
        readers = [["0x%x" % at, "0x%x" % routine_of(exe, at), form] for at, v, kind, form in refs]
        for at, hexb, form in PT_REG.get(base, []):
            check_bytes(exe, at, bytes.fromhex(hexb), name + " register read")
            readers.append(["0x%x" % at, "0x%x" % routine_of(exe, at), form])
        named = [a for a in range(base, base + 4 * count, 4) if d.find(struct.pack("<I", a)) >= 0]
        vals = []
        for i in range(count):
            p = struct.unpack("<I", exe.read(base + 4 * i, 4))[0]
            vals.append([i, "0x%x" % p, exe.cstr(p)])
        rec = dict(base="0x%x" % base, count=count, index=index, count_from=why,
                   readers=readers or "none: no instruction and no data holds an address of the table",
                   values=vals)
        if not readers and named:
            raise ValueError("%s has no reader but its address appears at %s" % (name, named))
        out[name] = rec
    return dict(
        title="Small string pointer tables outside the block 0x4a1054",
        fields=["index", "pointer", "text"], readers_fields=["instruction", "routine", "form"],
        spec="Appendix .548177 (these tables), .545481 (the block); F33 .302196; F14 .173902; U10 .168385",
        note=["Each table's references are found by the same code-section scan as string_pointers; a reference "
              "to any slot but the first would stop the script.",
              "0x476fa0 runs straight on into 0x476fe0 and 0x4aec58 into 0x4aeca8; each part has its own reader.",
              "Earlier notes named the army list table 0x477964: the table starts at 0x477960 ('No')."],
        tables=out)


# ---------------------------------------------------------------- step 6: strings pushed directly in code
# Instruction forms that hold a string address as an immediate: one opcode byte before it, or c7 4r d8 before it
# (mov [reg+d8],imm32). Memory operands (push [a], mov eax,[a], ...) are reads of variables, not literals.
CL_FORMS = {0x68: "push a", 0xB8: "mov eax,a", 0xB9: "mov ecx,a", 0xBA: "mov edx,a", 0xBB: "mov ebx,a",
            0xBD: "mov ebp,a", 0xBE: "mov esi,a", 0xBF: "mov edi,a"}
REGS = ["eax", "ecx", "edx", "ebx", "esp", "ebp", "esi", "edi"]
# Immediates that land on printable bytes but are not text: (first, end, why); each is checked to exist.
CL_NOT_TEXT = [(0x4AF718, 0x4B06C8, "palette data (0x4af718 copy area, 0x4afbf0 base, 0x4afff0 planet schemes, "
                                    "0x4b04f0, 0x4b0508; palette.csv)"),
               (0x477960, 0x477970, "army list kinds pointer table (pointer_tables)"),
               (0x4B3C0C, 0x4B3C10, "runtime pointer table")]
RUNTIME_CODE = 0x45F2BC        # first library routine; the last game routine is the unused picker proc 0x45f0d7
LOADLIB_AT, LOADLIB_END, DLNET_NAMES = 0x447586, 0x4477D1, 0x480134
# What a call does with the string pushed before it; only calls checked to take the pushed string.
CALL_USE = {
    0x430287: "DEBUG.TXT line (0x430140 'Turn N: text', .203002)",
    0x44540C: "DEBUG.TXT line for a dropped network command",
    0x421E69: "army list check error to DEBUG.TXT (debug)",
    0x430296: "developer step label, ignored (.203002)",
    0x440678: "developer label of a random draw, ignored (0x440678 random below n, .203002)",
    0x44066C: "developer label of a random draw, ignored (0x44066c raw random, .203002)",
    0x4512C2: "developer label of a mission result, ignored (F27.6)",
    0x461E8C: "format of sprintf (runtime 0x461e8c)",
    0x461658: "format of fprintf (runtime 0x461658)",
    0x46162C: "fopen name or mode (runtime 0x46162c)",
    0x45F37C: "appended with strcat (runtime 0x45f37c)",
    0x437021: "argument of an event message (0x437021)",
    0x445300: "name of a network send (0x445300)",
    0x45A5FC: "game message box (0x45a5fc, UI U8.1)",
    0x4406C7: "sprite file name (0x4406c7)",
    0x41F1A0: "label of the memory helper 0x41f1a0 (no game effect)",
    0x4540FE: "movie played in a dialog control (0x4540fe, UI U11.4)",
}
# Imports and DLNET functions with a string parameter: the use of a pushed string whose next call is one of them.
# Only for push sites (a push is an argument of the next call); mov forms are not matched, but for RegisterClassA
# the class name is stored into WNDCLASS +0x24 (mov [ebx+0x24],a).
IMPORT_USE = {
    "USER32.DLL!wsprintfA": "format of wsprintfA", "USER32.DLL!MessageBoxA": "MessageBoxA text or title",
    "USER32.DLL!CreateWindowExA": "window class or title (CreateWindowExA)",
    "USER32.DLL!FindWindowA": "window class looked for (FindWindowA)",
    "USER32.DLL!SetDlgItemTextA": "dialog control text (SetDlgItemTextA)",
    "KERNEL32.DLL!LoadLibraryA": "DLL loaded (LoadLibraryA)", "KERNEL32.DLL!GetModuleHandleA": "module name",
    "KERNEL32.DLL!GetProcAddress": "function looked up (GetProcAddress)",
    "KERNEL32.DLL!CreateFileA": "file opened (CreateFileA)", "KERNEL32.DLL!FindFirstFileA": "file looked for",
    "KERNEL32.DLL!DeleteFileA": "file deleted", "KERNEL32.DLL!CreateProcessA": "program started",
    "KERNEL32.DLL!WriteFile": "text written (WriteFile)",
    "DLNET TenAddStringParam": "Mplayer TEN game parameter name (DLNET TenAddStringParam)",
}
CL_CHEATS = (0x44493C, 0x444A07)   # mov edx,code compares of the Command Code Input proc 0x444894 (F37.8)


def imports(exe):
    """{IAT slot: 'DLL!name'} from the import directory; {stub address: name} for each jmp [slot] stub."""
    d = exe.data
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    a = exe.base + struct.unpack_from("<I", d, pe + 24 + 104)[0]
    slots = {}
    while True:
        ilt, _, _, name_rva, iat = struct.unpack("<IIIII", exe.read(a, 20))
        if not name_rva:
            break
        dll, src, i = exe.cstr(exe.base + name_rva), ilt or iat, 0
        while True:
            v = struct.unpack("<I", exe.read(exe.base + src + 4 * i, 4))[0]
            if not v:
                break
            slots[exe.base + iat + 4 * i] = dll + "!" + (
                "#%d" % (v & 0xFFFF) if v & 0x80000000 else exe.cstr(exe.base + v + 2))
            i += 1
        a += 20
    va, _, raw, rsize = exe.secs[0]
    stubs = {}
    for o in range(raw, raw + rsize - 6):
        if d[o] == 0xFF and d[o + 1] == 0x25:
            t = struct.unpack_from("<I", d, o + 2)[0]
            if t in slots:
                stubs[va + o - raw] = slots[t]
    return slots, stubs


def loader_groups(exe, lo, hi, ops, mid, call):
    """[(instruction, disp, variable)] for each group 'op [esi+disp]; mid; call CALL; mov [variable],eax' in
    lo..hi-1; ops = {opcode bytes of the disp0, disp8 and disp32 forms}; every group is checked by its bytes and the
    stretch must hold no other call."""
    d = exe.data
    va, _, raw, _ = exe.secs[0]
    out, o, end = [], exe.off(lo), exe.off(hi)
    calls = 0
    for q in range(o, end - 5):
        if d[q] == 0xE8 and va + q - raw + 5 + struct.unpack_from("<i", d, q + 1)[0] == call:
            calls += 1
    while o < end:
        for op, n in ops:
            if d[o:o + len(op)] == op:
                disp = 0 if n == 0 else (d[o + len(op)] if n == 1 else struct.unpack_from("<I", d, o + len(op))[0])
                q = o + len(op) + n
                if (d[q:q + len(mid) + 1] == mid + bytes([0xE8]) and
                        va + q + len(mid) - raw + 5 + struct.unpack_from("<i", d, q + len(mid) + 1)[0] == call and
                        d[q + len(mid) + 5] == 0xA3):
                    out.append((va + o - raw, disp, struct.unpack_from("<I", d, q + len(mid) + 6)[0]))
                    o = q + len(mid) + 10
                    break
        else:
            o += 1
    if len(out) != calls:
        raise ValueError("loader 0x%x: %d calls of 0x%x, %d groups read" % (lo, calls, call, len(out)))
    return out


GETPROC = 0x465845
DLNET_OPS = [(bytes.fromhex("ff36"), 0), (bytes.fromhex("ff76"), 1), (bytes.fromhex("ffb6"), 4)]  # push [esi], [esi+d8], [esi+d32]
MPS_LOADER, MPS_AT, MPS_END, MPS_HELPER, MPS_BASE = 0x41127D, 0x41129A, 0x411384, 0x41122C, 0x4705E8
MPS_OPS = [(bytes.fromhex("8d46"), 1), (bytes.fromhex("8d86"), 4)]   # lea eax,[esi+d8], [esi+d32]


def dlnet_pointers(exe):
    """{pointer variable: function name} from the DLNET loader 0x447548: push [esi+disp] (esi = 0x480134);
    push [ebx]; call GetProcAddress; mov [var],eax."""
    check_bytes(exe, 0x447553, bytes.fromhex("be") + struct.pack("<I", DLNET_NAMES), "DLNET names base")
    return {var: exe.cstr(struct.unpack("<I", exe.read(DLNET_NAMES + disp, 4))[0])
            for _, disp, var in loader_groups(exe, LOADLIB_AT, LOADLIB_END, DLNET_OPS, bytes.fromhex("ff33"), GETPROC)}


def code_literals(exe):
    d = exe.data
    va, _, raw, rsize = exe.secs[0]
    dva, _, _, drsize = exe.secs[1]
    slots, stubs = imports(exe)
    dlnet = dlnet_pointers(exe)

    def is_routine(t):
        return va <= t < va + rsize and d[t - va + raw:t - va + raw + 3] == b"\x55\x8b\xec"

    def call_at(q):
        """The call at file offset q, if it is one to a routine start, an import stub, an import slot or a
        DLNET pointer: (target, name)."""
        if d[q] == 0xE8:
            t = va + q - raw + 5 + struct.unpack_from("<i", d, q + 1)[0]
            if t in stubs:
                return t, "0x%x %s" % (t, stubs[t])
            if is_routine(t):
                return t, "0x%x" % t
        elif d[q] == 0xFF and d[q + 1] == 0x15:
            m = struct.unpack_from("<I", d, q + 2)[0]
            if m in slots:
                return m, "[0x%x] %s" % (m, slots[m])
            if m in dlnet:
                return m, "[0x%x] DLNET %s" % (m, dlnet[m])
        return None

    def next_call(end):
        o = exe.off(end)
        stop = d.find(b"\x55\x8b\xec", o)
        for q in range(o, (stop if stop >= 0 else raw + rsize) - 5):
            c = call_at(q)
            if c:
                return c
        return None, None

    not_text_hit = set()
    found = {}                      # string address -> [site]
    for o in range(raw + 3, raw + rsize - 3):
        v = struct.unpack_from("<I", d, o)[0]
        if not dva <= v < dva + drsize or SP_LO <= v < SP_HI:
            continue
        if d[o - 1] in CL_FORMS:
            form, start = CL_FORMS[d[o - 1]], o - 1
        elif d[o - 3] == 0xC7 and 0x40 <= d[o - 2] <= 0x47 and d[o - 2] != 0x44:
            form = "mov [%s%s0x%x],a" % (REGS[d[o - 2] - 0x40], "-" if d[o - 1] > 127 else "+",
                                         abs(struct.unpack("b", d[o - 1:o])[0]))
            start = o - 3
        else:
            continue
        to = exe.off(v)
        z = d.find(b"\0", to, to + 1024)
        b = d[to:z]
        if z < 0 or len(b) < 2 or not all(32 <= c < 127 or c in (9, 10, 13) for c in b):
            continue
        skip = next((r for r in CL_NOT_TEXT if r[0] <= v < r[1]), None)
        if skip:
            not_text_hit.add(skip)
            continue
        at = va + start - raw
        tgt, call = next_call(va + o + 4 - raw)
        use = CALL_USE.get(tgt)
        if use is None and call and (form == "push a" or (form == "mov [ebx+0x24],a" and
                                                          call.endswith("RegisterClassA"))):
            use = IMPORT_USE.get(call.split(" ", 1)[1] if " " in call else None)
            if call.endswith("RegisterClassA"):
                use = "window class name (WNDCLASS +0x24, RegisterClassA)"
        site = ["0x%x" % at, "0x%x" % routine_of(exe, at), form, call, use]
        if at >= RUNTIME_CODE:
            site.append("library")
        found.setdefault(v, []).append(site)
    if len(not_text_hit) != len(CL_NOT_TEXT):
        raise ValueError("not-text ranges never met: %s" % [r[2] for r in CL_NOT_TEXT if r not in not_text_hit])
    cheats = [s for v, ss in found.items() for s in ss if CL_CHEATS[0] <= int(s[0], 16) < CL_CHEATS[1]]
    for s in cheats:
        s[4] = "cheat code compared with the typed text (Command Code Input 0x444894, F37.8)"
    recs = []
    for v in sorted(found):
        text = exe.cstr(v)
        r = dict(address="0x%x" % v, text=text, length=len(text), sites=found[v])
        o = exe.off(v)
        if d[o - 1] != 0:
            st = o - 1
            while d[st - 1] != 0 and 32 <= d[st - 1] < 127:
                st -= 1
            if 32 <= d[o - 1] < 127:
                r["inside"] = "0x%x '%s'" % (v - (o - st), d[st:d.index(b"\0", o)].decode("cp1252"))
        if all(len(s) > 5 for s in found[v]):
            r["library"] = True
        recs.append(r)
    sites = [s for r in recs for s in r["sites"]]
    forms = {}
    for s in sites:
        forms[s[2]] = forms.get(s[2], 0) + 1
    return dict(
        title="Strings whose address the code holds as an immediate (push imm32, mov reg,imm32, mov [reg+d8],imm32)",
        element="0-terminated Windows-1252 string",
        counts=dict(strings=len(recs), sites=len(sites), library_strings=sum(1 for r in recs if r.get("library")),
                    library_sites=sum(1 for s in sites if len(s) > 5), forms=forms,
                    sites_with_use=sum(1 for s in sites if s[4]), import_stubs=len(stubs), dlnet_pointers=len(dlnet)),
        sites_fields=["instruction", "routine", "form", "next call", "use of the string (only for calls checked to "
                      "take it)", "'library' when the site is in the runtime code"],
        spec="Developer labels .203002; DEBUG.TXT .205019; command codes F37.8 .406075",
        note=["Found by scanning the code section for every dword that is an address in the data section 0x%x-0x%x "
              "pointing at 2 or more printable bytes (ASCII 0x20-0x7e, tab, newline, return) ended by a 0, held by "
              "one of the forms in counts.forms. The string pointer block 0x4a1054-0x4a1a97 is left out "
              "(string_pointers)." % (dva, dva + drsize - 1),
              "Left out as not text: %s." % "; ".join("0x%x-0x%x %s" % r for r in CL_NOT_TEXT),
              "next call: the first call after the instruction, before the next routine start, that goes to a "
              "routine start (push ebp; mov ebp,esp), an import stub (jmp [slot]), an import slot (call [slot]) or "
              "a DLNET pointer filled by the loader 0x447548 (names at 0x480134). It is the string's user only "
              "where 'use' is given: other arguments, or a random draw, can come between.",
              "library: sites at 0x%x or later are in the Borland runtime code (the last game routine is the unused "
              "picker proc 0x45f0d7); a string is marked library when all its sites are." % RUNTIME_CODE,
              "inside: the string starts inside a longer one (the code points at its tail).",
              "code.asm misdecodes four runtime pushes after padding (0x46343c, 0x464c14, 0x464c19, 0x464c58); "
              "the scan reads the bytes."],
        strings=recs)


# ---------------------------------------------------------------- step 7: library text
RT_COPYRIGHT = 0x470000
RT_ERRORS, RT_ERRORS_COUNT, RT_UNKNOWN = 0x4B35EC, 0x4B36B0, 0x4B3A52
RT_MATH = 0x4B3E00
RT_TIME, RT_TIME_GROUPS = 0x4B4020, [("short day names", 7), ("day names", 7), ("short month names", 12),
                                    ("month names", 12), ("AM and PM", 2)]
# (instruction, bytes before the address, address it holds, what it does)
RT_READERS = {
    "error_messages": [(0x461D6D, "3b15", RT_ERRORS_COUNT, "cmp edx,[count]: errno 0x4b3f64 below the count"),
                       (0x461D7F, "8b1c95", RT_ERRORS, "mov ebx,[edx*4+a]: message of errno 0x4b3f64"),
                       (0x461D88, "bb", RT_UNKNOWN, "mov ebx,a: 'Unknown error' when errno is out of range"),
                       (0x462D9E, "3b05", RT_ERRORS_COUNT, "cmp eax,[count]: DOS error to errno (0x462d78)")],
    "math_error_names": [(0x464237, "8b049d", RT_MATH - 4, "mov eax,[ebx*4+a-4]: matherr type 1-6, printed with "
                                                           "'%s: %s error' 0x4b3e88"),
                         (0x4636BE, "a3", RT_MATH - 4, "mov [a-4],eax: the dword before the table is a runtime "
                                                       "variable (type 0 is never read as a name)")],
}


def code_refs(exe, lo, hi):
    """{address of the instruction byte before the dword: value} for every dword in lo..hi-1 in the code section."""
    va, _, raw, rsize = exe.secs[0]
    d = exe.data
    return {va + o - raw: struct.unpack_from("<I", d, o)[0] for o in range(raw, raw + rsize - 3)
            if lo <= struct.unpack_from("<I", d, o)[0] < hi}


def runtime_strings(exe):
    ptr = lambda a: struct.unpack("<I", exe.read(a, 4))[0]
    out = {}

    def readers(name, lo, hi):
        rs = []
        want = set()
        for at, hexb, a, what in RT_READERS[name]:
            check_bytes(exe, at, bytes.fromhex(hexb) + struct.pack("<I", a), name + " reader")
            want.add(at + len(hexb) // 2)
            rs.append(["0x%x" % at, "0x%x" % routine_of(exe, at), what])
        got = set(code_refs(exe, lo, hi))
        if got - want:
            raise ValueError("%s: other code references %s" % (name, sorted(hex(g) for g in got - want)))
        return rs

    def table(base, count):
        vals = []
        for i in range(count):
            p = ptr(base + 4 * i)
            vals.append([i, "0x%x" % p, exe.cstr(p)])
        return vals

    if code_refs(exe, RT_COPYRIGHT, RT_COPYRIGHT + 1):
        raise ValueError("the Borland copyright has a code reference")
    out["borland_copyright"] = dict(address="0x%x" % RT_COPYRIGHT, text=exe.cstr(RT_COPYRIGHT),
                                    readers="none: the first bytes of the data section; no instruction holds the "
                                            "address")
    n = struct.unpack("<i", exe.read(RT_ERRORS_COUNT, 4))[0]
    if RT_ERRORS + 4 * n != RT_ERRORS_COUNT:
        raise ValueError("error table count %d does not end at the count dword" % n)
    out["error_messages"] = dict(
        base="0x%x" % RT_ERRORS, count=n, index="errno (0x4b3f64)",
        count_from="dword 0x%x (%d), right after the table" % (RT_ERRORS_COUNT, n),
        readers=readers("error_messages", RT_ERRORS, RT_ERRORS_COUNT + 4),
        out_of_range=[ "0x%x" % RT_UNKNOWN, exe.cstr(RT_UNKNOWN)], values=table(RT_ERRORS, n))
    m = 0
    while ptr(RT_MATH + 4 * m) == RT_MATH + 0x18 + sum(len(exe.cstr(ptr(RT_MATH + 4 * k))) + 1 for k in range(m)):
        m += 1
    out["math_error_names"] = dict(
        base="0x%x" % RT_MATH, count=m, index="matherr type 1-%d (entry = type - 1; read as [type*4+0x%x])" % (
            m, RT_MATH - 4), count_from="pointers to the strings that follow the table, in order",
        readers=readers("math_error_names", RT_MATH - 4, RT_MATH + 4 * m), values=table(RT_MATH, m))
    tn = sum(c for _, c in RT_TIME_GROUPS)
    if code_refs(exe, RT_TIME, RT_TIME + 4 * tn):
        raise ValueError("the time name table has a code reference")
    vals, i = [], 0
    for what, c in RT_TIME_GROUPS:
        vals.append(dict(what=what, first=i, values=table(RT_TIME + 4 * i, c)[:]))
        for r in vals[-1]["values"]:
            r[0] += i
        i += c
    out["time_names"] = dict(
        base="0x%x" % RT_TIME, count=tn,
        readers="none: no instruction holds an address of these %d pointers; the runtime reads only the month "
                "lengths after them (0x4b40c0-0x4b40cf)" % tn, groups=vals)
    dl = loader_groups(exe, LOADLIB_AT, LOADLIB_END, DLNET_OPS, bytes.fromhex("ff33"), GETPROC)
    if sorted(disp for _, disp, _ in dl) != list(range(0, 4 * len(dl), 4)):
        raise ValueError("DLNET names: the loader does not read entries 0-%d once each" % (len(dl) - 1))
    out["dlnet_names"] = dict(
        base="0x%x" % DLNET_NAMES, count=len(dl), index="dword offset / 4, read as push [esi+offset] (esi = 0x%x "
                                                         "at 0x447553)" % DLNET_NAMES,
        loader="0x447548: LoadLibraryA DLNETNT.DLL (0x48087a) when 0x4d1c8c == 2, else DLNET.DLL (0x480886); "
               "then GetProcAddress for each name",
        fields=["index", "pointer", "text", "loader instruction", "variable that gets the address"],
        values=[[disp // 4, "0x%x" % ptr(DLNET_NAMES + disp), exe.cstr(ptr(DLNET_NAMES + disp)), "0x%x" % at,
                 "0x%x" % var] for at, disp, var in sorted(dl, key=lambda g: g[1])])
    check_bytes(exe, 0x411282, bytes.fromhex("be") + struct.pack("<I", MPS_BASE), "MPS names base")
    check_bytes(exe, 0x411287, bytes.fromhex("8d4620"), "MPS DLL name")
    check_bytes(exe, 0x41128B, b"\xe8" + struct.pack("<i", 0x46586F - 0x41128B - 5), "LoadLibraryA call")
    mp = loader_groups(exe, MPS_AT, MPS_END, MPS_OPS, bytes.fromhex("5053"), MPS_HELPER)
    out["mps_names"] = dict(
        base="0x%x" % MPS_BASE, element="0-terminated strings read as [esi+disp] (esi = 0x%x at 0x411282), "
                                        "not a pointer table" % MPS_BASE,
        loader="0x%x: LoadLibraryA [esi+0x20] = 0x%x '%s' (the tail of the message 0x%x '%s'); then the helper "
               "0x%x (GetProcAddress; a missing function gives the Warning box with that message) for each name" % (
                   MPS_LOADER, MPS_BASE + 0x20, exe.cstr(MPS_BASE + 0x20), MPS_BASE, exe.cstr(MPS_BASE),
                   MPS_HELPER),
        fields=["disp", "address", "text", "loader instruction", "variable that gets the address"],
        values=[["0x%x" % disp, "0x%x" % (MPS_BASE + disp), exe.cstr(MPS_BASE + disp), "0x%x" % at, "0x%x" % var]
                for at, disp, var in mp])
    return dict(
        title="Library text: Borland C++ runtime tables, the DLNET and MPS sound DLL function names",
        library=True,
        readers_fields=["instruction", "routine", "what it does"],
        spec="DLNET loader: exe_facts.md (sessions 51, 76); no rule depends on this text",
        note=["Text of the Borland C++ 1994 runtime and of the two DLL loaders; a rewrite needs none of it to play, "
              "but it is the complete list of library strings the exe holds in tables.",
              "Each table's references are found by scanning the code section for every dword in its range; any "
              "reference not listed stops the script.",
              "The session 75 list named 0x478a7a as the copyright: it is a table of numbers whose dwords +0, +4 "
              "happen to equal 0x470000; the copyright text is at 0x470000."],
        tables=out)


# ---------------------------------------------------------------- step 9a: names held in record tables
# Instruction forms that hold an address of one of these tables (bytes before the dword: kind, form).
NT_FORMS = {
    "68": ("address", "push a"), "b8": ("address", "mov eax,a"), "bb": ("address", "mov ebx,a"),
    "be": ("address", "mov esi,a"), "81c0": ("address", "add eax,a"), "81c3": ("address", "add ebx,a"),
    "81c6": ("address", "add esi,a"), "81c7": ("address", "add edi,a"),
    "8b04c5": ("index", "mov eax,[eax*8+a]"), "ff3445": ("index", "push [eax*2+a]"),
    "a1": ("read", "mov eax,[a]"), "8b1d": ("read", "mov ebx,[a]"), "3b35": ("read", "cmp esi,[a]"),
    "8935": ("write", "mov [a],esi"),
    "8b0485": ("index", "mov eax,[eax*4+a]"), "8b1c85": ("index", "mov ebx,[eax*4+a]"),
    "8b1c95": ("index", "mov ebx,[edx*4+a]"), "ff3485": ("index", "push [eax*4+a]"),
    "668b0485": ("index", "mov ax,[eax*4+a]"),
}
NT_COINCIDENCE = {0x461031: ("e8", "the bytes e8 0f 48 00 are the call 0x465845 of 0x461031 (opcode and offset), "
                                    "not an address")}
# Computer leader names: the personality table, 24-byte records from 0x470b10; the code indexes it by player
# type (3-7) from 0x470ac8 = 0x470b10 - 3 x 24, or by type - 3 from 0x470b10.
NT_LEADER_BASE, NT_LEADER_SIZE, NT_LEADER_COUNT = 0x470B10, 24, 5
NT_LEADER_FIELDS = {0: "name", 4: "setup routine", 8: "per-turn routine", 0xC: "routine 0x415775",
                    0x10: "routine 0x415a7a", 0x14: "message handler"}
NT_LEADER_CODE = [
    (0x4120BC, "83f8030f8c84000000", "cmp eax,3; jl: only player types 3 and up"),
    (0x4120C9, "c1e0038d0440", "shl eax,3; lea eax,[eax+eax*2]: 24 x type"),
    (0x4120D5, "8b10895342", "mov edx,[eax]; mov [ebx+0x42],edx: the name pointer goes to player +0x42"),
    (0x414BE2, "69c72f010000", "imul eax,edi,0x12f (half a player record, 0x25e)"),
]
NT_PLAYER_NAME = 0x4ED54E          # player 0 +0x42 (player records 0x4ed50c, 0x25e each)
# Stats bar parts (the panels right of the map): 32-byte records from 0x477ed4, name pointer at +0x1c.
NT_PART_BASE, NT_PART_SIZE, NT_PART_COUNT, NT_PART_NAME = 0x477ED4, 32, 5, 0x1C
NT_PART_FIELDS = {0: "on", 4: "+4", 8: "x", 0xC: "y", 0x10: "w", 0x14: "h", 0x18: "draw routine", 0x1C: "name"}
# Toolbars: 48-byte records, name pointer at +2; the list in use is the pointer 0x4816d4.
NT_BAR_SIZE, NT_BAR_NAME, NT_BAR_LIST = 0x30, 2, 0x4816D4
NT_BARS = [(0x480C84, 22, "world"), (0x4810A4, 23, "settlement"), (0x4814F4, 10, "battle")]
NT_BAR_CODE = [
    (0x44C747, "a1d4164800", "mov eax,[0x4816d4]: the list in use"),
    (0x44C74E, "66837806ff7435", "cmp word [eax+6],-1; je next: records without an id are skipped"),
    (0x44C785, "8b4002", "mov eax,[eax+2]: the name of the record under the point is returned"),
    (0x44C78A, "83c030", "add eax,0x30: next record"),
    (0x44C791, "6683780800", "cmp word [eax+8],0: kind 0 ends the list"),
]
# Mercenary offers (F14.1): 36-byte records from 0x478268; the name is text inside the record at +0xa.
NT_MERC_BASE, NT_MERC_SIZE, NT_MERC_COUNT, NT_MERC_NAME = 0x478268, 36, 11, 0xA
NT_MERC_FIELDS = {0: "dword: first turn offered", 4: "dword: unit type", 8: "word: copied to unit +0x28",
                  0xA: "name, 26 bytes of text"}
NT_MERC_USED = 0x4A13B8            # the name a bought unit gets: string_pointers.arrays.mercenary_names
NT_MERC_CODE = [
    (0x427A72, "bb0a000000", "mov ebx,0xa: the offer list runs from record 10 down to 0"),
    (0x427A81, "8d04db", "lea eax,[ebx+ebx*8]: 9 x index, then x 4 = 36 x index"),
    (0x428028, "8d04f6668b0485", "lea eax,[esi+esi*8]; mov ax,[eax*4+0x478270]: word +8"),
    (0x428033, "66894728", "mov [edi+0x28],ax: to unit +0x28"),
    (0x428037, "8d470b8b14b5b8134a00", "lea eax,[edi+0xb]; mov edx,[esi*4+0x4a13b8]: the unit's name +0xb is "
                                       "copied from the pointer array, not from the record"),
]
NT_MERC_WHAT = {
    0x427A3E: "unit type, for the price (0x427a34)", 0x427A84: "turn, compared with the turn counter 0x4ed500",
    0x427B32: "unit type of the selected offer: its type name goes to dialog item 14",
    0x427BF9: "unit type: list line sprintf '%s\n%d cr.' (format [0x4a1404]) with the type name and the price",
    0x427C38: "unit type, as the list item's data (LB_SETITEMDATA 0x19a)",
    0x427E09: "unit type of the chosen offer -> 0x4bf75c", 0x427FDC: "unit type, to create the unit (0x422656)",
    0x42802B: "word +8 -> unit +0x28",
}


def nt_refs(exe, lo, hi):
    """[(instruction, target, kind, form)] for every dword lo..hi-1 in the code section; unknown forms stop."""
    va, _, raw, rsize = exe.secs[0]
    d = exe.data
    out = []
    for o in range(raw, raw + rsize - 3):
        v = struct.unpack_from("<I", d, o)[0]
        if not lo <= v < hi:
            continue
        at = va + o - raw
        if at in NT_COINCIDENCE:
            check_bytes(exe, at, bytes.fromhex(NT_COINCIDENCE[at][0]), "coincidence")
            continue
        for p in sorted(NT_FORMS, key=len, reverse=True):
            pb = bytes.fromhex(p)
            if d[o - len(pb):o] == pb:
                kind, form = NT_FORMS[p]
                out.append((at - len(pb), v, kind, form))
                break
        else:
            raise ValueError("table address 0x%x at 0x%x in an unknown instruction form %s" % (
                v, at, d[o - 4:o].hex()))
    return out


def nt_readers(exe, refs):
    return [["0x%x" % at, "0x%x" % routine_of(exe, at), form.replace("a", "0x%x" % v, 1) if form.count("a") == 1
             else re.sub(r"\ba\b", "0x%x" % v, form)] for at, v, kind, form in refs]


def name_tables(exe):
    d = exe.data
    dw = lambda a: struct.unpack("<I", exe.read(a, 4))[0]
    for at, hexb, what in NT_LEADER_CODE + NT_BAR_CODE + NT_MERC_CODE:
        check_bytes(exe, at, bytes.fromhex(hexb), what)
    # --- computer leader names
    lb, ls, ln = NT_LEADER_BASE, NT_LEADER_SIZE, NT_LEADER_COUNT
    by_type = nt_refs(exe, lb - 3 * ls, lb - 3 * ls + 1) + nt_refs(exe, lb - 3 * ls + 8, lb - 3 * ls + 9)
    direct = nt_refs(exe, lb, lb + ls * ln)
    if [(at, v) for at, v, _, _ in by_type] != [(0x4120CF, lb - 3 * ls), (0x436395, lb - 3 * ls + 8)]:
        raise ValueError("leader table: type-indexed references changed: %s" % by_type)
    if any(v - lb not in (0xC, 0x10, 0x14) for _, v, _, _ in direct):
        raise ValueError("leader table: a reference to a field other than +0xc, +0x10, +0x14: %s" % direct)
    pl = nt_refs(exe, NT_PLAYER_NAME, NT_PLAYER_NAME + 1)
    if [at for at, _, _, _ in pl] != [0x412EB5, 0x412EFE, 0x414BE8, 0x416B43]:
        raise ValueError("player +0x42: references changed: %s" % pl)
    lead = dict(
        base="0x%x" % lb, record_size=ls, count=ln, name_field="+0 (dword pointer)",
        index="player type - 3 (player byte +0x1: 3 Senator Bob ... 7 Spyder the Spoiler)",
        count_from="player types 3-7; the next table 0x%x follows" % (lb + ls * ln),
        fields={"+0x%x" % k: v for k, v in NT_LEADER_FIELDS.items()},
        readers=[r + [w] for r, w in zip(nt_readers(exe, by_type), [
            "0x4120a4 copies the whole record of 24 x type (type >= 3) to player +0x42: name pointer at +0x42",
            "field +8 by type: the per-turn routine is called"])]
        + [r + ["field +0x%x by type - 3: %s" % (v - lb, NT_LEADER_FIELDS[v - lb])]
           for r, (_, v, _, _) in zip(nt_readers(exe, direct), direct)],
        name_readers=[r + [w] for r, w in zip(nt_readers(exe, pl), [
            "player record + 0x42 as the base of the minister slots (+0x18 + 0x56 x slot): the name is not read",
            "the same (minister slots)",
            "the copy of the name pointer at player +0x42: sprintf '%s: %s' (race name 0x4a1068[race], leader "
            "name), fill routine 0x414af8 of the debug dialog 5000 'Minister Stats (Debug)'",
            "the same (minister slots)"])],
        note="The name is read in one place only, the debug dialog; no other instruction reads player +0x42 as a "
             "pointer (no dword read [reg+0x42] of a player record in the code section).",
        spec="F33 .87638, .364794; Appendix .510929 (player +0x42)",
        values=[[i, "0x%x" % (lb + ls * i), "0x%x" % dw(lb + ls * i), exe.cstr(dw(lb + ls * i))]
                for i in range(ln)])
    # --- stats bar parts
    pb, ps, pn = NT_PART_BASE, NT_PART_SIZE, NT_PART_COUNT
    va, _, raw, rsize = exe.secs[0]
    fields = {}
    bases = []
    for o in range(raw, raw + rsize - 3):
        v = struct.unpack_from("<I", d, o)[0]
        if pb <= v < pb + ps * pn:
            at = va + o - raw
            if at in NT_COINCIDENCE:
                continue
            if v == pb and d[o - 1] in (0xBB, 0xBE):
                bases.append((at - 1, {0xBB: 3, 0xBE: 6}[d[o - 1]]))
            elif (v - pb) % ps == NT_PART_NAME:
                raise ValueError("stats bar: a code reference to a name field: 0x%x at 0x%x" % (v, at))
            else:
                fields.setdefault(v, []).append(at)
    if [a for a, _ in bases] != [0x424B14, 0x424D3B, 0x425171, 0x431629, 0x4318BA, 0x432B46, 0x432E05]:
        raise ValueError("stats bar: base loads changed: %s" % bases)
    names_off = {NT_PART_NAME + ps * i for i in range(pn)}
    for at, reg in bases:                      # no [base register + name offset] in the routine that loads it
        o = exe.off(at) + 5
        end = d.find(b"\x55\x8b\xec", o)
        for q in range(o, end - 2):
            if d[q + 1] & 0xC7 == 0x40 | reg and d[q + 2] in names_off and d[q] in (0x8B, 0xFF, 0x8D, 0x3B, 0x83):
                raise ValueError("stats bar: a possible read of a name field at 0x%x" % (at + q - exe.off(at)))
    part = dict(
        base="0x%x" % pb, record_size=ps, count=pn, name_field="+0x1c (dword pointer)",
        index="part 0 world map, 1 satellite map, 2 morale, 3 research, 4 production",
        count_from="5 records; the stockpile slot table 0x%x follows" % (pb + ps * pn),
        fields={"+0x%x" % k: v for k, v in NT_PART_FIELDS.items()},
        base_loads=[["0x%x" % at, "0x%x" % routine_of(exe, at), "mov %s,0x%x" % ({3: "ebx", 6: "esi"}[reg], pb)]
                    for at, reg in bases],
        field_references=[["0x%x" % v, "part %d +0x%x %s" % ((v - pb) // ps, (v - pb) % ps,
                                                           NT_PART_FIELDS.get((v - pb) % ps, "")),
                           len(a), ["0x%x" % x for x in a]] for v, a in sorted(fields.items())],
        readers="none for the names: no instruction holds the address of a name field, and the seven routines "
                "that load the base read no [base + 0x1c + 0x20 x part]",
        note="field_references gives the address of the dword inside each instruction (fixed-address reads and "
             "writes of the on, x, y, w, h and draw fields).",
        spec="UI U2 (stats bar); exe_facts.md line 'Stats bar 0x424d2f'",
        values=[[i, "0x%x" % (pb + ps * i), "0x%x" % dw(pb + ps * i + NT_PART_NAME),
                 exe.cstr(dw(pb + ps * i + NT_PART_NAME)), "0x%x" % dw(pb + ps * i + 0x18)] for i in range(pn)])
    # --- toolbars
    lo, hi = NT_BARS[0][0], NT_BAR_LIST
    if hi != NT_BARS[-1][0] + NT_BAR_SIZE * NT_BARS[-1][1]:
        raise ValueError("toolbar tables do not end at the list pointer")
    brefs = nt_refs(exe, lo, hi)
    if any(v not in [b for b, _, _ in NT_BARS] for _, v, _, _ in brefs):
        raise ValueError("toolbar: a reference inside a table: %s" % brefs)
    lrefs = nt_refs(exe, NT_BAR_LIST, NT_BAR_LIST + 1)
    bars = {}
    for base, count, name in NT_BARS:
        vals = []
        for i in range(count):
            r = base + NT_BAR_SIZE * i
            help_, = struct.unpack("<b", exe.read(r, 1))
            p = dw(r + NT_BAR_NAME)
            id_, kind = struct.unpack("<hh", exe.read(r + 6, 4))
            if (kind == 0) != (i == count - 1):
                raise ValueError("toolbar %s: kind 0 at record %d of %d" % (name, i, count))
            vals.append([i, "0x%x" % r, help_, id_, kind, "0x%x" % p if p else None, exe.cstr(p) if p else None])
        bars[name] = dict(base="0x%x" % base, count=count,
                          count_from="the last record has kind 0 (end of list); the next table follows",
                          readers=[r for r, (_, v, _, _) in zip(nt_readers(exe, brefs), brefs) if v == base],
                          values=vals)
    bar = dict(
        record_size=NT_BAR_SIZE, name_field="+0x2 (dword pointer)",
        fields={"+0x0": "byte: Interface help entry (-1 none)", "+0x2": "name", "+0x6": "word: id (-1 = no button)",
                "+0x8": "word: kind (0 ends the list)"},
        values_fields=["index", "record", "help entry", "id", "kind", "pointer", "text"],
        list_pointer=dict(address="0x%x" % NT_BAR_LIST, readers=nt_readers(exe, lrefs)),
        name_readers=[["0x44c785", "0x%x" % routine_of(exe, 0x44C785), "mov eax,[eax+0x2]",
                       "0x44c701(point): walks the list in use from [0x4816d4]; skips records with id -1; returns "
                       "the name of the record whose rectangle (+0x10 x, +0x12 y, +0x14 w, +0x16 h) holds the "
                       "point; kind 0 ends the list (returns 0). Called from 0x4261e7: the balloon help text"]],
        note="No other instruction reads the name field: the only dword read at +2 in the toolbar routines "
             "0x44bc00-0x44c8ff is 0x44c785. 'Nothing' (0x4816f6) is the name of the records without a button.",
        spec="UI U2.2 (toolbar records); F37.10 .409912 (balloon help)",
        tables=bars)
    # --- mercenary offers
    mb, ms, mn = NT_MERC_BASE, NT_MERC_SIZE, NT_MERC_COUNT
    mrefs = nt_refs(exe, mb, mb + ms * mn)
    if sorted(at for at, _, _, _ in mrefs) != sorted(NT_MERC_WHAT):
        raise ValueError("mercenary offers: references changed: %s" % [hex(r[0]) for r in mrefs])
    if any(v - mb not in (0, 4, 8) for _, v, _, _ in mrefs):
        raise ValueError("mercenary offers: a reference to a field other than +0, +4, +8: %s" % mrefs)
    mvals = []
    for i in range(mn):
        r = mb + ms * i
        turn, utype, w8 = struct.unpack("<iih", exe.read(r, 10))
        raw_name = exe.read(r + NT_MERC_NAME, ms - NT_MERC_NAME)
        text = raw_name.split(b"\0")[0]
        if raw_name[len(text):].strip(b"\0"):
            raise ValueError("mercenary offer %d: bytes after the name" % i)
        mvals.append([i, "0x%x" % r, turn, utype, w8, "0x%x" % (r + NT_MERC_NAME), text.decode("cp1252"),
                      exe.cstr(dw(NT_MERC_USED + 4 * i))])
    merc = dict(
        base="0x%x" % mb, record_size=ms, count=mn, name_field="+0xa (text in the record, 26 bytes)",
        index="offer 0-10 (bit of player +0x3e once bought)",
        count_from="list loop 10 down to 0 (0x427a72); the text 0x%x follows" % (mb + ms * mn),
        fields={"+0x%x" % k: v for k, v in NT_MERC_FIELDS.items()},
        values_fields=["index", "record", "turn", "unit type", "word +8", "name address", "name in the record",
                       "name the unit gets (0x4a13b8)"],
        readers=[r + [NT_MERC_WHAT[at]] for r, (at, _, _, _) in zip(nt_readers(exe, mrefs), mrefs)],
        name_readers="none: every reference to the table reads +0, +4 or +8 by index; no instruction holds an "
                     "address of a name (+0xa)",
        note="The names in the records are not used. The list of offers shows the unit type name and the price; "
             "the purchase 0x427fc0 copies the unit's name from the pointer array 0x4a13b8 "
             "(string_pointers.arrays.mercenary_names), whose texts differ from the names in the records.",
        spec="F14.1 .80120",
        values=mvals)
    return dict(
        mercenary_offer_names=merc,
        title="Names held in record tables: computer leaders, stats bar parts, toolbar buttons, mercenary offers",
        fields=["index", "record", "pointer", "text"], readers_fields=["instruction", "routine", "form", "what"],
        note=["Each table's base and record size are checked in the code that reads it; a code reference in an "
              "instruction form not listed in NT_FORMS, or to a field not expected, stops the script."],
        computer_leader_names=lead, stats_bar_part_names=part, toolbar_names=bar)


# ---------------------------------------------------------------- step 9c: DLL functions loaded by name
LOADLIB = 0x46586F
# loader routine, mov esi,base instruction, base, libraries loaded {disp: handle variable or how it is kept}, spec
DL_LOADERS = [
    ("ctl3d_bwcc_wing", 0x4409DB, 0x4409E0, 0x47FCF4,
     "lea eax,[esi+d]; push eax; push [handle]; call GetProcAddress; mov ebx,eax; test ebx,ebx; je +6; "
     "mov [variable],ebx: a name that is not found leaves its variable as it was"),
    ("wail32", 0x44E1DB, 0x44E1E6, 0x4A06C0,
     "lea eax,[esi+d]; push eax; push [ebx]; call GetProcAddress; mov [variable],eax (ebx = 0x57e0fc, the handle)"),
    ("smackw32", 0x45458F, 0x454599, 0x4A7638,
     "lea eax,[esi+d]; push eax; push [ebx]; call GetProcAddress; mov [variable],eax (ebx = 0x57e998, the handle)"),
]


def dl_end(exe, start):
    """Address of the next routine start (push ebp; mov ebp,esp) after start."""
    o = exe.off(start)
    return start + exe.data.find(b"\x55\x8b\xec", o + 3) - o


def dl_calls(exe, lo, hi, target):
    d, o = exe.data, exe.off(lo)
    return [lo + q - o for q in range(o, exe.off(hi) - 4)
            if d[q] == 0xE8 and lo + q - o + 5 + struct.unpack_from("<i", d, q + 1)[0] == target]


def dl_ctl_groups(exe, lo, hi):
    """Groups of the CTL3D/BWCC/WinG loader: [(instruction, disp, handle variable, variable)]."""
    d, o, end = exe.data, exe.off(lo), exe.off(hi)
    out = []
    while o < end:
        for op, n in MPS_OPS:
            if d[o:o + 2] == op:
                disp = d[o + 2] if n == 1 else struct.unpack_from("<I", d, o + 2)[0]
                q = o + 2 + n
                if (d[q:q + 3] == b"\x50\xff\x35" and d[q + 7] == 0xE8 and
                        lo + q + 7 - exe.off(lo) + 5 + struct.unpack_from("<i", d, q + 8)[0] == GETPROC and
                        d[q + 12:q + 20] == bytes.fromhex("8bd885db7406891d")):
                    out.append((lo + o - exe.off(lo), disp, struct.unpack_from("<I", d, q + 3)[0],
                                struct.unpack_from("<I", d, q + 20)[0]))
                    o = q + 24
                    break
        else:
            o += 1
    return out


def dll_function_names(exe):
    d = exe.data
    out = {}
    for name, start, base_at, base, form in DL_LOADERS:
        check_bytes(exe, start, bytes.fromhex("558bec"), name + " loader start")
        check_bytes(exe, base_at, b"\xbe" + struct.pack("<I", base), name + " names base (mov esi)")
        end = dl_end(exe, start)
        if name == "ctl3d_bwcc_wing":
            groups = dl_ctl_groups(exe, start, end)
        else:
            groups = [(at, disp, None, var)
                      for at, disp, var in loader_groups(exe, start, end, MPS_OPS, bytes.fromhex("50ff33"), GETPROC)]
        if len(groups) != len(dl_calls(exe, start, end, GETPROC)):
            raise ValueError("%s: %d GetProcAddress calls, %d groups read" % (
                name, len(dl_calls(exe, start, end, GETPROC)), len(groups)))
        libs = []
        for c in dl_calls(exe, start, end, LOADLIB):          # push esi / lea eax,[esi+d]; push eax before the call
            o = exe.off(c)
            if d[o - 1] == 0x56:
                at, disp = c - 1, 0
            elif d[o - 4:o - 2] == b"\x8d\x46" and d[o - 1] == 0x50:
                at, disp = c - 4, d[o - 2]
            elif d[o - 7:o - 5] == b"\x8d\x86" and d[o - 1] == 0x50:
                at, disp = c - 7, struct.unpack_from("<I", d, o - 5)[0]
            else:
                raise ValueError("%s: LoadLibraryA call 0x%x with an unknown argument form" % (name, c))
            libs.append(["0x%x" % at, "0x%x" % (base + disp), exe.cstr(base + disp)])
        if len(set(v for _, _, _, v in groups)) != len(groups):
            raise ValueError("%s: a variable is set twice" % name)
        out[name] = dict(
            loader="0x%x" % start, base="0x%x" % base, base_instruction="0x%x" % base_at, form=form,
            libraries=libs,
            functions=[["0x%x" % at, "0x%x" % (base + disp), exe.cstr(base + disp), "0x%x" % var] +
                       (["0x%x" % h] if h else []) for at, disp, h, var in groups])
    c = out["ctl3d_bwcc_wing"]
    hs = [f[4] for f in c["functions"]]
    if [hs.count(h) for h in sorted(set(hs))] != [4, 1, 8]:
        raise ValueError("ctl3d/bwcc/wing: functions per library handle changed: %s" % hs)
    return dict(
        title="Functions the game loads from DLLs by name (GetProcAddress)",
        libraries_fields=["instruction", "name address", "name"],
        functions_fields=["instruction", "name address", "name", "pointer variable", "library handle (first loader)"],
        note=["Each loader keeps the address of its text block in esi and reaches every name as [esi + offset]; "
              "no instruction holds a name's own address. Every GetProcAddress and LoadLibraryA call of a loader "
              "must be read as one of these groups, or the script stops.",
              "The other two loaders by name are in runtime_strings: DLNET (dlnet_names) and Mpsound (mps_names).",
              "WAIL32.DLL and SMACKW32.DLL are loaded at more than one instruction: the branches on the platform "
              "value 0x4d1c8c."],
        spec="exe_facts.md line 'SMACKW32.DLL 0x45458f'; tracker rows 153, 1380 (0x4409db)",
        loaders=out)


# ---------------------------------------------------------------- step 9d: texts read through a base register
# A routine loads the address of a text block into a register and reaches each text as lea eax,[reg+offset].
# name, routine, base instruction, its bytes before the address, register number, base, leas expected, what
RB_BLOCKS = [
    ("shrine_placement_labels", None, 0x43C426, "bf", 7, 0x47F39C, 1,
     "0x43c420 places Native Shrines and artifacts (F10.1): the label of each random draw 0x440678(n, label); "
     "the first draw passes the base itself, 'Place' (push edi at 0x43c43b; in code_literals). The generator "
     "does not use the label"),
    ("ten_parameter_names", None, 0x43D9BE, "be", 6, 0x47F424, 13,
     "0x43d9b2, setup state 12 (host a network game, F29.3): each lea pair is a value and a name for the "
     "DLNET call TenAddStringParam [0x574950]; 'y' / 'n' for a setting that is on / off"),
    ("economy_step_labels", None, 0x4404AF, "be", 6, 0x47F9AC, 17,
     "0x4404a9, the economy step (F23.5): the label before each pass, given to the empty routine 0x430296 "
     "(ret 4): no effect"),
    ("main_routine_texts", None, 0x442DDA, "bb", 3, 0x47FCF4, 49,
     "0x442dd1, the main routine (F23.2). 'MPLAYER', 'TEN', 'PLAYONTEN', '-p': compared with the command "
     "line by 0x45f514 (with a length). 'GetDeviceCaps' to 'GetGameOptions': startup step names written to "
     "DEBUG.TXT by 0x430140 (debug only). '0.1' to '23': turn-loop step labels for the empty routine "
     "0x430296. 'AUTOSAVE.SAV': the file name of the autosave 0x43846e(name, 0) at 0x4432eb. The same base "
     "0x47fcf4 serves the loader 0x4409db (dll_function_names)"),
]


def rb_next_call(exe):
    """next_call(address) -> (target, name) of the first call after it to a routine, an import or a DLNET
    pointer, as code_literals names them."""
    d = exe.data
    va, _, raw, rsize = exe.secs[0]
    slots, stubs = imports(exe)
    dlnet = dlnet_pointers(exe)

    def next_call(a):
        o = exe.off(a)
        stop = d.find(b"\x55\x8b\xec", o)
        for q in range(o, (stop if stop >= 0 else raw + rsize) - 5):
            if d[q] == 0xE8:
                t = va + q - raw + 5 + struct.unpack_from("<i", d, q + 1)[0]
                if t in stubs:
                    return t, "0x%x %s" % (t, stubs[t])
                if va <= t < va + rsize and d[t - va + raw:t - va + raw + 3] == b"\x55\x8b\xec":
                    return t, "0x%x" % t
            elif d[q] == 0xFF and d[q + 1] == 0x15:
                m = struct.unpack_from("<I", d, q + 2)[0]
                if m in slots:
                    return m, "[0x%x] %s" % (m, slots[m])
                if m in dlnet:
                    return m, "[0x%x] DLNET %s" % (m, dlnet[m])
        return None, None
    return next_call


RB_UNREF = 0x47A38E               # 'Windows 3.1 and Win32s'


def rb_unreferenced(exe):
    """The platform name for platform id 0: no instruction reaches it."""
    if RB_UNREF in code_refs(exe, RB_UNREF, RB_UNREF + 1).values():
        raise ValueError("0x%x is referenced" % RB_UNREF)
    check_bytes(exe, 0x4303DF, bytes.fromhex("e8"), "GetVersionExA call")
    check_bytes(exe, 0x4303E4, bytes.fromhex("c746100100000090909090"), "platform id forced to 1")
    check_bytes(exe, 0x4303EF, bytes.fromhex("837e10017505bba5a34700837e10027505bbb1a34700"), "platform names 1, 2")
    return [dict(address="0x%x" % RB_UNREF, text=exe.cstr(RB_UNREF),
                 reason="no reader: no instruction holds this address and no base register reaches it",
                 context="0x4303ce (version text for the debug report): after GetVersionExA(0x4d1c7c) the 11 bytes at "
                         "0x4303e4 are mov [esi+0x10],1 and four nops, so the platform id 0x4d1c8c is always 1; "
                         "then ebx = 0x47a3a5 'Windows 95?' for id 1, 0x47a3b1 'Windows NT' for id 2. This text "
                         "lies right before those two",
                 inference="the 11 bytes are exactly the size of cmp [esi+0x10],0; jne; mov ebx,0x47a38e, the "
                           "same form as the two tests after it: the exe looks patched there to force Windows 95 "
                           "(not provable from this exe alone)")]


def register_base_texts(exe):
    d = exe.data
    nc = rb_next_call(exe)
    out = {}
    for name, start, base_at, op, reg, base, expect, what in RB_BLOCKS:
        check_bytes(exe, base_at, bytes.fromhex(op) + struct.pack("<I", base), name + " base")
        if start is None:
            start = routine_of(exe, base_at)
        elif routine_of(exe, base_at) != start:
            raise ValueError("%s: routine start 0x%x, expected 0x%x" % (name, routine_of(exe, base_at), start))
        o = exe.off(base_at) + 5
        end = d.find(b"\x55\x8b\xec", o)
        sites = []
        for q in range(o, end - 2):
            if d[q] != 0x8D or d[q + 1] & 0x07 != reg or d[q + 1] >> 6 not in (1, 2):
                continue
            n = 1 if d[q + 1] >> 6 == 1 else 4
            disp = d[q + 2] if n == 1 else struct.unpack_from("<I", d, q + 2)[0]
            if n == 4 and disp > 0x1000:
                continue
            t = base + disp
            to = exe.off(t)
            z = d.find(b"\0", to, to + 256)
            if z < 0 or not all(32 <= c < 127 or c in (9, 10, 13) for c in d[to:z]):
                raise ValueError("%s: lea at 0x%x gives 0x%x, not a text" % (
                    name, base_at + q - exe.off(base_at), t))
            at = base_at + q - exe.off(base_at)
            tail = None
            if d[to - 1] != 0:                 # the end of a longer text, shared (here 'n' of 'citiesToWin')
                h = d.rfind(b"\0", 0, to) + 1
                if z - to != 1 or not all(32 <= c < 127 for c in d[h:to]):
                    raise ValueError("%s: lea at 0x%x gives 0x%x, inside a text" % (name, at, t))
                tail = "the last character of the text 0x%x '%s'" % (t - (to - h), d[h:z].decode("cp1252"))
            sites.append([at, t, d[to:z].decode("cp1252"), "lea %s,[%s+0x%x]" % (REGS[(d[q + 1] >> 3) & 7], REGS[reg], disp),
                          nc(at + 2 + n)[1]] + ([tail] if tail else []))
        if len(sites) != expect:
            raise ValueError("%s: %d lea sites, expected %d" % (name, len(sites), expect))
        out[name] = dict(routine="0x%x" % start, base="0x%x" % base, base_instruction="0x%x" % base_at,
                         register=REGS[reg], what=what,
                         sites=[["0x%x" % r[0], "0x%x" % r[1]] + r[2:] for r in sites])
    return dict(
        title="Texts a routine reads through a base register",
        sites_fields=["instruction", "text address", "text", "form", "next call"],
        note=["The routine loads the address of a block of texts into a register (base_instruction) and reaches "
              "each text as lea eax,[register + offset], so no instruction holds the text's own address. Every "
              "lea on the base register in the routine must give the start of a text, or the script stops."],
        unreferenced=rb_unreferenced(exe),
        blocks=out)


# ---------------------------------------------------------------- step 9e: the CD check path buffer
PB_ADDR, PB_WRITE, PB_READ = 0x47FC6C, 0x440781, 0x42FEC9


def path_buffers(exe):
    refs = code_refs(exe, PB_ADDR, PB_ADDR + 0x10)
    if refs != {PB_WRITE + 2: PB_ADDR, PB_READ + 3: PB_ADDR + 2}:
        raise ValueError("path buffer 0x%x: references changed: %s" % (
            PB_ADDR, [(hex(a), hex(v)) for a, v in sorted(refs.items())]))
    check_bytes(exe, PB_WRITE, bytes.fromhex("c7056cfc47002e5c5c44"), "path buffer write")
    check_bytes(exe, PB_READ, bytes.fromhex("0fbe056efc470083f85c"), "path buffer read")
    stored = exe.cstr(PB_ADDR)
    after = exe.read(PB_WRITE + 6, 4).decode("cp1252") + stored[4:]
    return dict(
        title="The CD check's DEADLOCK.TXT path buffer",
        address="0x%x" % PB_ADDR, size=16, text=stored, text_after_the_write=after,
        readers=[["0x%x" % PB_WRITE, "0x%x" % routine_of(exe, PB_WRITE), "mov dword [0x47fc6c],0x445c5c2e",
                  "FindCD 0x440730 writes '.\\\\D' over the first four bytes ('C:\\D'), so the buffer holds "
                  "'.\\\\DEADLOCK.TXT'; the same is done to 'C:\\DEADLOCK.DPE' 0x47fc5c"],
                 ["0x%x" % PB_READ, "0x%x" % routine_of(exe, PB_READ), "movsx eax,byte [0x47fc6e]",
                  "the copy check (Formulas 30 .496108): the third character is compared with '\\' (0x5c), then the third character of 'C:\\' 0x47fc7e"]],
        note="No instruction passes the buffer to a call: no file DEADLOCK.TXT is looked for or opened through "
             "it. Its two neighbours, 'C:\\DEADLOCK.DPE' 0x47fc5c and 'C:\\' 0x47fc7c, are in code_literals.",
        spec="exe_facts.md line 'FindCD 0x440730 (GOG)'")


# ---------------------------------------------------------------- one-character texts (session 81)
# code_literals needs 2 or more characters, because a single printable byte followed by a 0 is also what a
# small number looks like. The exe's base relocation table says which dwords of the code are addresses, so
# here every relocated immediate (CL_FORMS) that points at one printable byte and a 0 is listed and each
# site is named: OC_SITES for the texts, OC_NOT_TEXT for addresses of tables and variables.
STRCAT = "appended with strcat (runtime 0x45f37c)"
LB_ADD = "placeholder text of an owner-drawn list entry (LB_ADDSTRING 0x180; the entry is drawn from its item data)"
OC_SITES = {
    0x414C7F: (STRCAT + " after each minister's line of the Minister Stats debug dialog", "Formulas 33"),
    0x41D426: (STRCAT + " to each line of the AI Task Forces debug dialog", "F33.8"),
    0x42439C: ("measured by 0x44f95f(12, text) for the vertical position of the technology name in the research "
               "panel 0x4242c8", "UI U10.1"),
    0x4276C0: ("name printed by sprintf for a 'leads to' technology that is none (technology offer description)",
               "Formulas 14"),
    0x4300E4: ("fopen mode of DEBUG.TXT: write (startup)", "UI U6.6"),
    0x430144: ("fopen mode of DEBUG.TXT: append (0x430140 'Turn N: text')", ".203002"),
    0x430191: ("fopen mode of DEBUG.TXT: append (new-game settings)", "UI U6.6"),
    0x430606: ("first %-32s argument of the sprintf of the debug table header 0x47a4e7", "debug only"),
    0x4306D7: (STRCAT + " to a line of the debug table", "debug only"),
    0x436D5E: ("text of the still screen 0x43ca91 shown when the game-end movie cannot play (messages 90-91)", ".112891"),
    0x443761: (STRCAT + " once after the price lines of the 'Not enough Stuff!' box, before the technology line", "Formulas 19 .470621"),
    0x447A7F: (LB_ADD + ": Build Unit list", "UI U6.3"),
    0x44A154: ("label of a settlement square with no building type (copied into the label buffer; "
               "DrawSTileBuilding)", "UI U5.3"),
    0x453571: ("value of the Mplayer TEN game parameter 'winner' (DLNET TenAddStringParam [0x574950]): the "
               "winner is the local player", "F25.3"),
    0x453578: ("value of the Mplayer TEN game parameter 'winner' (DLNET TenAddStringParam [0x574950]): the "
               "winner is another player", "F25.3"),
    0x454509: (STRCAT + " to the movie name: high-resolution version", "Assets: Videos"),
    0x45451C: (STRCAT + " to the movie name: low-resolution version", "Assets: Videos"),
    0x456F81: (LB_ADD + ": Unit Queue list", "UI U6.3"),
    0x457C32: ("text argument of the still picture 0x43c940 drawn by the world creation progress dialog 9850 "
               "(0x457b5c)", "UI U10.1"),
    0x4580AB: (LB_ADD + ": Statistics tree", "F23.6"), 0x458105: (LB_ADD + ": Statistics tree", "F23.6"),
    0x45816A: (LB_ADD + ": Statistics tree", "F23.6"), 0x4581B1: (LB_ADD + ": Statistics tree", "F23.6"),
    0x458230: (LB_ADD + ": Statistics tree", "F23.6"), 0x4582D0: (LB_ADD + ": Statistics tree", "F23.6"),
    0x45830D: (LB_ADD + ": Statistics tree", "F23.6"), 0x4583E3: (LB_ADD + ": Statistics tree", "F23.6"),
    0x458EAF: (LB_ADD + ": Event Log list", "UI U7.1"),
    0x45AB13: ("name printed by sprintf for a 'leads to' technology that is none (research dialog panel)", "F37.5"),
    0x45C023: (LB_ADD + ": Select Building list", "Formulas 19"),
    0x45E9DD: (STRCAT + " after the number of a World Creation slider", "UI U6.1"),
    0x461DC9: ("written after an error text by the runtime (0x461748)", "library"),
}
OC_NOT_TEXT = {
    0x4759F4: "reply table of the computer players (computer_players.json reply_tables): its first dword is 60",
    0x475A24: "reply table of the computer players (computer_players.json reply_tables): its first dword is 50",
    0x476A44: "minister wish list (computer_players.json minister_wish_lists): its first dword is 10",
    0x47FB84: "setup variable (setup.json): a dword holding 60",
    0x499184: "race table (races.csv): its first word is 100",
}
OC_NOT_IMMEDIATE = {0x457C1E: ("6683b9", "cmp word [ecx+0x484f70],imm8: the byte before the address is a ModRM byte, "
                                         "not the opcode of mov ecx,imm32; 0x484f70 is a word table")}


def one_character_texts(exe):
    d = exe.data
    va, _, raw, rsize = exe.secs[0]
    dva, _, _, drsize = exe.secs[1]
    fx = fixups(exe)
    texts, not_text, other_forms, seen = {}, [], 0, set()
    for x in sorted(fx):
        if not va <= x < va + rsize:
            continue
        o = exe.off(x)
        v = struct.unpack_from("<I", d, o)[0]
        if not dva <= v < dva + drsize or SP_LO <= v < SP_HI:
            continue
        to = exe.off(v)
        if d[to + 1] != 0 or not (32 <= d[to] < 127 or d[to] in (9, 10, 13)):
            continue
        at = x - 1
        if d[o - 1] not in CL_FORMS:
            other_forms += 1            # a memory operand: the byte is read as a number, or as one character of a longer text
            continue
        if at in OC_NOT_IMMEDIATE:
            check_bytes(exe, x - 3, bytes.fromhex(OC_NOT_IMMEDIATE[at][0]), "not an immediate")
            other_forms += 1
            seen.add(at)
            continue
        site = ["0x%x" % at, "0x%x" % routine_of(exe, at), CL_FORMS[d[o - 1]]]
        if v in OC_NOT_TEXT:
            not_text.append(["0x%x" % v] + site + [OC_NOT_TEXT[v]])
            seen.add(v)
            continue
        if at not in OC_SITES:
            raise ValueError("one-character text 0x%x %r at 0x%x: site not named" % (v, chr(d[to]), at))
        seen.add(at)
        use, ref = OC_SITES[at]
        site += [use, ref]
        if at >= RUNTIME_CODE:
            site.append("library")
        texts.setdefault(v, []).append(site)
    missing = [hex(k) for k in list(OC_SITES) + list(OC_NOT_TEXT) + list(OC_NOT_IMMEDIATE) if k not in seen]
    if missing:
        raise ValueError("one-character texts: named but not met: %s" % missing)
    recs = []
    for v in sorted(texts):
        o = exe.off(v)
        r = dict(address="0x%x" % v, text=chr(d[o]), code=d[o], sites=texts[v])
        if 32 <= d[o - 1] < 127:
            st = o - 1
            while d[st - 1] != 0 and 32 <= d[st - 1] < 127:
                st -= 1
            r["inside"] = "0x%x '%s'" % (v - (o - st), d[st:o + 1].decode("cp1252"))
        recs.append(r)
    return dict(
        title="Texts of one character whose address the code holds as an immediate",
        element="one Windows-1252 character and a 0",
        counts=dict(texts=len(recs), sites=sum(len(r["sites"]) for r in recs), not_text=len(not_text),
                    relocated_addresses_in_other_forms=other_forms),
        sites_fields=["instruction", "routine", "form", "use", "spec or UI reference", "'library' when the site is in "
                      "the runtime code"],
        note=["code_literals lists strings of 2 or more characters. Here: every dword of the code section that the "
              "exe's base relocation table marks as an address, that points at one printable byte (ASCII 0x20-0x7e, "
              "tab, newline, return) followed by a 0 in the data section, and that is held by one of the immediate "
              "forms of code_literals. Every site is named in the script, which stops on one it does not know.",
              "not_text: the same forms holding the address of a table or variable whose first byte happens to be "
              "printable: [address, instruction, routine, form, what it is].",
              "relocated_addresses_in_other_forms counts the addresses of such bytes held as memory operands "
              "(indexed table reads, variables, one character read out of a longer text): numbers and tables of "
              "the other data files, not texts passed to a routine. One of them looks like mov ecx,imm32: %s."
              % "; ".join("0x%x %s" % (k, w) for k, (_, w) in OC_NOT_IMMEDIATE.items()),
              "inside: the character is the end of a longer text of code_literals (the code points at its tail)."],
        texts=recs, not_text=not_text)


# ---------------------------------------------------------------- step 8: where each string of the data section lives
DATA_DIR = os.path.join(HERE, "..", "data")   # the other data files (main sets it to the folder of --out)
NAMES_PATH = None                # names.tsv, set by main (check reads the unit names from it)
EW_MIN = 4                       # shortest run the scan reports (shorter ones are counted only when a file holds them)


# Runs that are the unused rest of a text whose start another file holds: run start -> address the file gives.
# The byte after that address's first character is 0, so the text the code compares ends there.
EW_TAILS = {0x4792DA: 0x4792D8, 0x4792E9: 0x4792E7, 0x4792F9: 0x4792F7}
# Runs that are not text: start, end, reason (each checked in elsewhere).
EW_CTYPE = 0x4B3C48                # the C library's character class table: 1 byte, then 256 class bytes
EW_NOT_TEXT = [(EW_CTYPE, EW_CTYPE + 257,
                "not text: the C library's character class table 0x4b3c48 (257 bytes, read as [char + 0x4b3c49]): "
                "the run is the class bytes of '{', '|', '}', '~' (0x40, punctuation) and of 0x7f (0x20, control)")]


def data_runs(exe):
    """[(address, text)] for every run of EW_MIN or more printable bytes (ASCII, tab, newline, return) ended by a 0
    in the data section."""
    va, _, raw, rsize = exe.secs[1]
    d = exe.data
    out, o, end = [], raw, raw + rsize
    while o < end:
        z = o
        while z < end and (32 <= d[z] < 127 or d[z] in (9, 10, 13)):
            z += 1
        if z < end and d[z] == 0 and z - o >= EW_MIN:
            out.append((va + o - raw, d[o:z].decode("cp1252")))
        o = z + 1
    return out


FILE_OFFSET_KEYS = {"file_offset", "file_end"}   # JSON keys whose values are file offsets: sprite_groups.json,
                                                # fonts.json (SPRITELG.DAT) and dialogs.json (resources in the exe file)


def file_addresses(path):
    """{address: owner} for every 0x4xxxxx value in a data file: 'file:column' for CSV, 'file:top/second key' for
    JSON. File offsets are left out: the values of FILE_OFFSET_KEYS and the last item of each frame record."""
    name = os.path.basename(path)
    out = {}
    if path.endswith(".csv"):
        rows = [l for l in open(path, encoding="utf-8").read().splitlines() if not l.startswith("#")]
        import csv
        rd = list(csv.reader(rows))
        for row in rd[1:]:
            for col, v in zip(rd[0], row):
                for a in re.findall(r"0x4[0-9a-f]{5}\b", v):
                    out.setdefault(int(a, 16), "%s:%s" % (name, col))
        return out

    def walk(o, keys, last=None):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in FILE_OFFSET_KEYS:          # offsets in a file (SPRITELG.DAT, the exe file), not addresses
                    continue
                walk(v, keys + [k] if len(keys) < 2 else keys, k)
        elif isinstance(o, list):
            for v in o:
                if last == "frame_records" and isinstance(v, list) and len(v) == 5:
                    v = v[:4]                      # [hot x, hot y, width, height, SPRITELG.DAT offset]
                walk(v, keys, last)
        elif isinstance(o, str):
            for a in re.findall(r"0x4[0-9a-f]{5}\b", o):
                out.setdefault(int(a, 16), "%s:%s" % (name, "/".join(keys)))
    walk(json.load(open(path, encoding="utf-8")), [])
    return out


def elsewhere(exe, T, data_dir):
    runs = data_runs(exe)
    starts = [a for a, _ in runs]
    owners = []                                     # in priority order: {address: owner}

    def walk(o, key, acc):
        if isinstance(o, dict):
            for v in o.values():
                walk(v, key, acc)
        elif isinstance(o, list):
            for v in o:
                walk(v, key, acc)
        elif isinstance(o, str):
            for a in re.findall(r"0x4[0-9a-f]{5}\b", o):
                acc.setdefault(int(a, 16), key)
    sj = {}
    for k, v in T.items():
        walk(v, "strings.json:" + k, sj)
    for a, size, _, _ in SP_BUFFERS:              # a buffer owns every byte of it (initial texts inside)
        for b in range(a, a + size):
            sj.setdefault(b, "strings.json:string_pointers")
    owners.append(sj)
    # data_section.json holds the whole section's bytes by address, not strings: it owns none of them
    files = sorted(f for f in os.listdir(data_dir) if f.endswith((".csv", ".json"))
                   and f not in ("strings.json", "data_section.json"))
    fo = {}
    for f in files:
        for a, o in file_addresses(os.path.join(data_dir, f)).items():
            fo.setdefault(a, o)
    owners.append(fo)
    import bisect
    keys = [sorted(acc) for acc in owners]
    count = {}
    unassigned = []
    not_text = []
    ct = exe.read(EW_CTYPE + 1, 128)               # the class bytes of the ASCII characters
    if not (all(ct[c] == 0x12 for c in range(0x30, 0x3A)) and all(ct[c] == 0x14 for c in range(0x41, 0x47)) and
            all(ct[c] == 0x04 for c in range(0x47, 0x5B)) and all(ct[c] == 0x18 for c in range(0x61, 0x67)) and
            all(ct[c] == 0x08 for c in range(0x67, 0x7B)) and ct[0x7B:0x80] == b"@@@@ " and ct[0x20] == 0x81 and
            all(ct[c] == 0x40 for c in range(0x21, 0x30))):
        raise ValueError("0x%x is not the character class table" % EW_CTYPE)
    for (a, text) in runs:
        who = None
        for acc, ks in zip(owners, keys):
            i, j = bisect.bisect_left(ks, a), bisect.bisect_right(ks, a + len(text))
            if i < j:
                who = acc[ks[i]]                   # the first address inside the run: its start before a tail
                break
        if who is None and a in EW_TAILS:
            h = EW_TAILS[a]
            if exe.read(h, 2)[1] != 0 or h + 2 != a or h not in fo:
                raise ValueError("tail run 0x%x: 0x%x is not a 1-character string held by a data file" % (a, h))
            who = fo[h] + " (unused bytes after the 1-character name)"
        if who is None:
            for lo, hi, why in EW_NOT_TEXT:
                if lo <= a and a + len(text) < hi:
                    who = why
                    not_text.append(["0x%x" % a, text, why])
        if who is None:
            unassigned.append(["0x%x" % a, text])
            who = "unassigned"
        count[who] = count.get(who, 0) + 1
    # strings a file holds that are shorter than EW_MIN (so not runs): start after a 0, printable, ended by a 0
    dva, _, _, drs = exe.secs[1]
    d = exe.data
    short = set()
    for acc in owners[:2]:
        for b in acc:
            if dva <= b < dva + drs:
                o = exe.off(b)
                z = d.find(b"\0", o, o + EW_MIN)
                if d[o - 1] == 0 and 0 < z - o < EW_MIN and all(32 <= c < 127 or c in (9, 10, 13) for c in d[o:z]):
                    short.add(b)
    return dict(
        title="Where each string of the data section lives",
        method="every run of %d or more printable bytes (ASCII 0x20-0x7e, tab, newline, return) ended by a 0 in the "
               "data section 0x%x-0x%x; a run belongs to the first owner holding an address inside it (its start "
               "or a tail): a strings.json table, then the other data files (CSV column or JSON key, read from the "
               "files; the sound, music and movie file names are in audio_video.json)" % (
                   EW_MIN, exe.secs[1][0], exe.secs[1][0] + exe.secs[1][3] - 1),
        data_files_read=files,
        counts=dict(runs=len(runs), unassigned=len(unassigned), not_text=len(not_text), shorter_strings_held_by_files=len(short),
                    by_owner=dict(sorted(count.items()))),
        note=["Runs that only look like text (bytes of a table that happen to be printable) are in not_text "
              "with the reason; step 9 (session 78) gave every other run an owner, so unassigned is empty.",
              "The scan does not see strings in the resources (dialogs, menus, string tables: string_resources, "
              "dialogs.json, menus_keys.json).",
              "A run's owner is the owner of the first address inside it, so the holder of a string's start comes "
              "before the holder of a tail or of its ending 0 (dialogs.json uses the 0 that ends 'No event.' "
              "0x47afa0 as an empty text, 0x47afa9; the run stays with events.json).",
              "shorter_strings_held_by_files counts the addresses the files hold whose bytes read as a string "
              "shorter than the run length; many of them are table bytes or pointers that happen to be printable "
              "(a newline byte, a frame record), so it is a count of what the run scan cannot see, not of texts."],
        not_text=not_text,
        unassigned=unassigned)


def dumps(obj):
    """Indented JSON; short number and string lists on one line; each string and help record on one line."""
    rec = {}

    def mark(o):
        if isinstance(o, dict):
            if ("number" in o and "text" in o) or ("index" in o and "level" in o) or ("slot" in o and "text" in o):
                k = "@@%d@@" % len(rec)
                rec[k] = json.dumps(o, ensure_ascii=False)
                return k
            return {k: mark(v) for k, v in o.items()}
        if isinstance(o, list):
            rows = [mark_row(v) for v in o]
            return rows
        return o

    def mark_row(o):
        """A list inside a list (a table row) with no dict in it goes on one line."""
        if isinstance(o, list) and not any(isinstance(v, dict) for v in o):
            k = "@@%d@@" % len(rec)
            rec[k] = json.dumps(o, ensure_ascii=False)
            return k
        return mark(o)
    s = json.dumps(mark(obj), indent=2, ensure_ascii=False)
    s = re.sub(r"\"(@@\d+@@)\"", lambda m: rec[m.group(1)], s)
    s = re.sub(r"\[\s+(-?\d+(?:,\s+-?\d+)*)\s+\]", lambda m: "[" + re.sub(r",\s+", ", ", m.group(1)) + "]", s)
    s = re.sub(r"\[\s+(\"[^\"\n]*\"(?:,\s+(?:\"[^\"\n]*\"|-?\d+|null))*)\s+\]",
               lambda m: "[" + re.sub(r",\s+", ", ", m.group(1)) + "]", s)
    return s


# ---------------------------------------------------------------- spec check
def ranges(t):
    """'2-3' -> [2, 3]; '5' -> [5]."""
    a, _, b = t.replace("–", "-").partition("-")
    return list(range(int(a), int(b or a) + 1))


def check(T, spec_path, exe):
    global EXE
    EXE = exe
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    bad, n = [], [0]
    R = {r["number"]: r for r in T["string_resources"]["records"]}

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    def para(bid):
        return next(l for l in lines if l.startswith("[%s]" % bid)).replace("−", "-").replace("–", "-")

    def find(p, pat, what):
        m = re.search(pat, p)
        if not m:
            bad.append("%s: pattern %r not found" % (what, pat))
        return m

    def nums_of(prefix):
        return sorted(k for k, r in R.items() if any(u.startswith(prefix) for u in r["used_by"]))

    # F37.3: help entries and their string range
    p = para(".394762")
    m = find(p, r"a tree of (\d+) entries of (\d+) bytes", "F37.3 entries")
    if m:
        cmp("F37.3 help entries in the tree", HELP_COUNT - 1, int(m.group(1)))
        cmp("F37.3 help entry size", HELP_SIZE, int(m.group(2)))
    m = find(p, r"RT_STRING (\d+)-(\d+)", "F37.3 string range")
    h = nums_of("help_tree")
    if m:
        cmp("F37.3 help string numbers", (h[0], h[-1]), (int(m.group(1)), int(m.group(2))))
    cmp("F37.3 three strings per entry", len(h), 3 * HELP_COUNT)
    m = find(p, r"the root (\d+)-(\d+), the topics (\d+)-(\d+), Time Dilation's entry (\d+)-(\d+); "
                r"the help texts (\d+)-(\d+) and (\d+)-(\d+) have no entry, so they never show: ([^)]+)\)", "F37.3 parts")
    if m:
        g = [int(x) for x in m.groups()[:10]]
        root = HELP_COUNT - 1
        cmp("F37.3 root strings", [x for x in range(g[0], g[1] + 1)],
            sorted(k for k, r in R.items() if any(u.startswith("help_tree[%d]." % root) for u in r["used_by"])))
        topics = ["help_tree[%d]." % i for i in range(root - 12, root)]
        cmp("F37.3 topic strings", list(range(g[2], g[3] + 1)),
            sorted(k for k, r in R.items() if any(u.startswith(tuple(topics)) for u in r["used_by"])))
        td = (0x47EC00 - HELP_FIRST) // HELP_SIZE
        cmp("F37.3 Time Dilation strings", list(range(g[4], g[5] + 1)),
            sorted(k for k, r in R.items() if any(u.startswith("help_tree[%d]." % td) for u in r["used_by"])))
        orphan = list(range(g[6], g[7] + 1)) + list(range(g[8], g[9] + 1))
        cmp("F37.3 help texts without entry are unused", [R[k]["used_by"] for k in orphan], [[]] * len(orphan))
        cmp("F37.3 their names", [R[k]["text"] for k in orphan[::3]], m.group(11).split(", "))
    # F37.3: help tree records
    H = T["help_tree"]["records"]
    root = next(r for r in H if r["level"] == "root")
    topics = sorted((r for r in H if r["level"] == "topic"), key=lambda r: r["place_at_start"])
    m = find(p, r'the root "([^"]+)" \(0x([0-9a-f]+)\), (\d+) topics \(0x([0-9a-f]+): ([^)]+)\) and (\d+) entries under them',
             "F37.3 tree")
    if m:
        cmp("F37.3 root name", root["name_text"], m.group(1))
        cmp("F37.3 root address", int(root["address"], 16), int(m.group(2), 16))
        cmp("F37.3 topic count", len(topics), int(m.group(3)))
        cmp("F37.3 first topic address", int(topics[0]["address"], 16), int(m.group(4), 16))
        cmp("F37.3 topic names", [r["name_text"] for r in topics], m.group(5).split(", "))
        cmp("F37.3 entries under the topics", sum(r["child_count"] for r in topics), int(m.group(6)))
    for off, word in ((6, "a narrator clip"), (0xC, "button flags"), (0xE, "its children"), (0x12, "its parent"),
                      (0x16, "its number of children"), (0x18, "its place among its parent's children")):
        mm = find(p, re.escape(word) + r"[^(]*\(\+(?:0x)?([0-9a-f]+)", "F37.3 field " + word)
        if mm:
            cmp("F37.3 offset of " + word, off, int(mm.group(1), 16))
    m = find(p, r"\+0xc: 0x(\d+) Previous, 0x(\d+) Next, 0x(\d+) Overview, 0x(\d+) Detail", "F37.3 flags")
    if m:
        cmp("F37.3 button bits", [b for b, _ in BUTTONS], [int(x, 16) for x in m.groups()])
    m = find(p, r"topics can use all four, the (\d+) entries all but Detail, the root only Detail", "F37.3 buttons")
    if m:
        cmp("F37.3 topic buttons", {tuple(r["buttons"]) for r in topics}, {("Previous", "Next", "Overview", "Detail")})
        ent = [r for r in H if r["level"] == "entry" and r["index"] != (HELP_TIME_DILATION - HELP_FIRST) // HELP_SIZE]
        cmp("F37.3 entries in the tree", len(ent), int(m.group(1)))
        cmp("F37.3 entry buttons", {tuple(r["buttons"]) for r in H if r["level"] == "entry"}, {("Previous", "Next", "Overview")})
        cmp("F37.3 root buttons", root["buttons"], ["Detail"])
    m = find(p, r"The Interface topic's (\d+) entries name the main screen's parts: (.+)\.$", "F37.3 Interface")
    if m:
        kids = [r for r in H if r["parent_index"] == topics[0]["index"]]
        cmp("F37.3 Interface entries", len(kids), int(m.group(1)))
        names = [norm(r["name_text"]) for r in kids]
        for part in re.split(r", (?:and )?| and ", m.group(2)):
            part = re.sub(r"( buttons?)$", "", part)
            cmp("F37.3 Interface part %r named" % part, any(norm(part.replace("the ", "")) in nm or nm in norm(part)
                                                           for nm in names), True)
    m = find(p, r"the root and the (.+?) entry hold (\d+), the first NOPEN clip", "F37.3 random clip")
    if m:
        cmp("F37.3 entries with the random clip", sorted(r["name_text"] for r in H if r["clip"] == HELP_RANDOM_CLIP),
            sorted([root["name_text"], m.group(1)]))
        cmp("F37.3 random clip number", HELP_RANDOM_CLIP, int(m.group(2)))
    m = find(p, r"a picture \(\+8: a sprite frame record, 0 in (\d+) entries", "F37.3 pictures")
    if m:
        cmp("F37.3 entries without a picture", sum(1 for r in H if r["picture"] is None), int(m.group(1)))
    m = find(p, r"InitHelp 0x([0-9a-f]+), run by the main routine before every start menu .*? numbers the (\d+) topics and their children, so Time Dilation's entry "
                r"keeps 0, and its Previous opens the Technology topic's last entry, ([^,]+), and its Next the second, ([^)]+)\)\. "
                r"When the small-sprites flag 0x([0-9a-f]+) is set, InitHelp also clears the pictures of the Technology "
                r"topic's (\d+) entries", "F37.3 InitHelp")
    if m:
        tech = next(r for r in H if r["name_text"] == "Technology")
        kids = H[tech["first_child"]:tech["first_child"] + tech["child_count"]]
        td = H[(HELP_TIME_DILATION - HELP_FIRST) // HELP_SIZE]
        cmp("F37.3 InitHelp address", 0x43B318, int(m.group(1), 16))
        cmp("F37.3 topics numbered", len(topics), int(m.group(2)))
        cmp("F37.3 Time Dilation place", td["place_at_start"], 0)
        cmp("F37.3 Time Dilation Previous", kids[-1]["name_text"], m.group(3))
        cmp("F37.3 Time Dilation Next", kids[1]["name_text"], m.group(4))
        cmp("F37.3 small sprites flag", 0x47FA80, int(m.group(5), 16))
        cmp("F37.3 pictures cleared", sum(1 for r in H if r["picture_cleared_by_small_sprites"]), int(m.group(6)))
        cmp("F37.3 Time Dilation keeps its picture", td["picture_cleared_by_small_sprites"], False)
    p5 = para(".398272")
    m = find(p5, r"The Technology topic lists (\d+) entries \(technologies 1-(\d+)\); Time Dilation's entry \(0x([0-9a-f]+)\) "
                 r"lies right after them", "F37.5 Time Dilation")
    if m:
        tech = next(r for r in topics if r["name_text"] == "Technology")
        cmp("F37.5 Technology entries", tech["child_count"], int(m.group(1)))
        td = next(r for r in H if r["address"] == "0x%x" % int(m.group(3), 16))
        cmp("F37.5 Time Dilation right after them", td["index"], tech["first_child"] + tech["child_count"])
        cmp("F37.5 Time Dilation name", td["name_text"], "Time Dilation")
    # F37.12: tutorial strings
    p = para(".414072")
    m = find(p, r"(\d+) records of (\d+) bytes", "F37.12 step table")
    if m:
        cmp("F37.12 tutorial records", TUT_COUNT, int(m.group(1)))
        cmp("F37.12 tutorial record size", TUT_SIZE, int(m.group(2)))
    m = find(p, r"strings (\d+)-(\d+), step-table records (\d+) and (\d+) both (\d+); records ([\d, and-]+) hold (\d+), "
                r"a single space; (\d+) \"([^\"]+)\" and (\d+) exist but no record names them", "F37.12 strings")
    t = nums_of("tutorial_texts")
    if m:
        lo, hi, s1, s2, both, steps, blank, u1, u1text, u2 = m.groups()
        blank = int(blank)
        cmp("F37.12 first and last text", (t[0], max(x for x in t if x != blank)), (int(lo), int(hi)))
        cmp("F37.12 records sharing a text", sorted(int(u.split("[")[1][:-1]) for u in R[int(both)]["used_by"]),
            [int(s1), int(s2)])
        cmp("F37.12 records with the blank string", sorted(int(u.split("[")[1][:-1]) for u in R[blank]["used_by"]),
            sorted(sum((ranges(x) for x in re.split(r", (?:and )?| and ", steps)), [])))
        cmp("F37.12 blank string %d" % blank, R[blank]["text"], " ")
        cmp("F37.12 string %s text" % u1, R[int(u1)]["text"], u1text)
        cmp("F37.12 strings %s, %s unused" % (u1, u2), (R[int(u1)]["used_by"], R[int(u2)]["used_by"]), ([], []))
    for row in lines:
        mm = re.match(r"\[\.(\d+)\] \| [\d–-]+ \| .*\| (50\d\d [^|]*)\|", row)
        if mm and int(mm.group(1)) >= 415421 and int(mm.group(1)) < 417700:
            for k in re.findall(r"\b(50\d\d)\b", mm.group(2)):
                cmp("F37.12 table string %s is a tutorial text" % k, any(
                    u.startswith("tutorial_texts") for u in R[int(k)]["used_by"]), True)
    # F37.12 step table: the rows' messages in order are the records the step machine shows, in code order
    recs_shown = sorted((int(c[0], 16), r[0]) for r in T["tutorial_texts"]["values"] for c in [r[7][:1]] if c)
    strs = {r[0]: r[5] for r in T["tutorial_texts"]["values"]}
    blank = next(k for k, r in R.items() if r["text"] == " " and any(u.startswith("tutorial") for u in r["used_by"]))
    items = []
    for row in lines:
        mm = re.match(r"\[\.(\d+)\] \| (\d+)(?:[–-]\d+)? \| \d+ \| [^|]*\| ([^|]*)\|", row)
        if not mm or not 415421 <= int(mm.group(1)) < 417700 or mm.group(3).strip() == "—":
            continue
        for item in (x.strip() for x in mm.group(3).split(";")):
            if item.startswith("(clip only)"):
                items.append(blank)
            elif re.match(r"50\d\d\b", item):
                items.append(int(item[:4]))
    cmp("F37.12 step table messages = records shown, in order", items, [strs[k] for _, k in recs_shown])
    m = find(p, r"turn 1 → (\d+), turn 2 → (\d+), turn 3 → (\d+), turn 4 → (\d+) \(0x44275c\)", "F37.12 new-turn steps")
    if m:
        for at in (0x44276E, 0x442779, 0x442784, 0x44278F):
            check_bytes(EXE, at, bytes.fromhex("c705349c4900"), "mov [0x499c34], imm32")
        got = [struct.unpack("<i", EXE.read(at + 6, 4))[0] for at in (0x44276E, 0x442779, 0x442784, 0x44278F)]
        cmp("F37.12 new-turn steps", got, [int(x) for x in m.groups()])
    m = find(p, r"step 25 shows records (\d+) and (\d+), step 44 records (\d+), (\d+) and (\d+), step 49 records (\d+)-(\d+); "
                r"records (\d+)-(\d+) and (\d+) are never shown", "F37.12 records shown")
    if m:
        g = [int(x) for x in m.groups()]
        by_call = sorted((int(c, 16), r[0]) for r in T["tutorial_texts"]["values"] for c in r[7])
        # case entry addresses (jump tables 0x44d827, 0x44db1e) of steps 25, 26, 44, 48, 49
        cases = {0x44D85F: 25, 0x44D8AA: 26, 0x44DBC2: 44, 0x44DC12: 48, 0x44DC3C: 49}
        def case_records(start):
            nxt = min([a for a in cases if a > start] + [0x44DC74])
            return [k for a, k in by_call if start <= a < nxt]
        cmp("F37.12 step 25 records", case_records(0x44D85F), g[0:2])
        cmp("F37.12 step 44 records", case_records(0x44DBC2), g[2:5])
        cmp("F37.12 step 49 records", case_records(0x44DC3C), list(range(g[5], g[6] + 1)))
        cmp("F37.12 records never shown", [r[0] for r in T["tutorial_texts"]["values"] if not r[7]],
            list(range(g[7], g[8] + 1)) + [g[9]])
    # F33.15: diplomacy table and ChCh-t range
    p = para(".343381")
    m = find(p, r"word table 0x([0-9a-f]+) \+ race × (\d+) \+ kind × (\d+) \+ (\d+) × rand\(0-(\d+)\)[^;]*; ChCh-t (\d+)-(\d+)",
             "F33.15 diplomacy")
    d = nums_of("diplomacy_texts")
    if m:
        cmp("F33.15 table", DIPLO_TABLE, int(m.group(1), 16))
        cmp("F33.15 strides", (54, 6, 2, DIPLO_VARIANTS - 1), tuple(int(m.group(i)) for i in (2, 3, 4, 5)))
        r0 = sorted(k for k, r in R.items() if any(u.startswith("diplomacy_texts[race 0]") for u in r["used_by"]))
        cmp("F33.15 ChCh-t strings", (r0[0], r0[-1]), (int(m.group(6)), int(m.group(7))))
    # Appendix: clip table count, transcript range
    p = para(".120248")
    m = find(p, r"([\d,]+) entries", ".120248 clip count")
    if m:
        cmp(".120248 clips", CLIP_COUNT, int(m.group(1).replace(",", "")))
    p = para(".122535")
    m = find(p, r"string numbers (\d+)-(\d+)", ".122535 transcript range")
    c = nums_of("clip_transcripts")
    if m:
        cmp(".122535 clip transcript numbers", (c[0], c[-1]), (int(m.group(1)), int(m.group(2))))
    m = find(p, r"(\d+) clips hold 0 \(no transcript\)", ".122535 clips without transcript")
    if m:
        cmp(".122535 clips without transcript", sum(1 for _, k in T["clip_transcripts"]["values"] if k == 0), int(m.group(1)))
    m = find(p, r"No clip names ([\d, or]+) \(each \"([^\"]+)\"\) or (\d+) of the Skirineen commando bidding lines "
                r"\(([\d, and–-]+); clips (\d+)-(\d+) use the other (\w+)\)", ".122535 unused")
    if m:
        ks = [int(x) for x in re.findall(r"\d+", m.group(1))]
        cmp(".122535 unused clip texts", [(R[k]["text"], R[k]["used_by"]) for k in ks], [(m.group(2), [])] * len(ks))
        bid = sorted(sum((ranges(x) for x in re.split(r", (?:and )?| and ", m.group(4))), []))
        cmp(".122535 bidding lines unused", [R[k]["used_by"] for k in bid], [[]] * len(bid))
        cmp(".122535 count of unused bidding lines", len(bid), int(m.group(3)))
        lo, hi = bid[0], bid[-1]
        other = [k for k in range(lo, hi + 1) if k in R and k not in bid]
        cmp(".122535 the other bidding lines' clips", sorted(int(u.split("[")[1][:-1]) for k in other for u in R[k]["used_by"]),
            list(range(int(m.group(5)), int(m.group(6)) + 1)))
        cmp(".122535 number of the other lines", len(other), {"five": 5}.get(m.group(7), m.group(7)))
        unused = sorted(k for k, r in R.items() if not r["used_by"])
        named = set(ks) | set(bid) | {5037, 5042} | set(range(547, 568)) | set(range(667, 682))
        cmp(".122535 + F37.3 + F37.12 name every unused string", unused, sorted(named & set(R)))
    m = find(p, r"the defeat speech (\d+) \(loaded by number at 0x([0-9a-f]+)\), the tutorial texts (\d+)-(\d+) \(F37.12\) "
                r"and the computer diplomatic notices (\d+)-(\d+) \(F33.15\)\. All are loaded with LoadStringA \((\d+) calls\)",
             ".122535 others")
    if m:
        cmp(".122535 defeat speech", (int(m.group(1)), int(m.group(2), 16)),
            (struct.unpack("<i", bytes.fromhex(READERS[10][6][1])[1:])[0], READERS[10][6][0]))
        tt = nums_of("tutorial_texts")
        cmp(".122535 tutorial range", (5001, 5045), (int(m.group(3)), int(m.group(4))))
        cmp(".122535 tutorial strings within range", all(5001 <= k <= 5045 for k in tt), True)
        dd = nums_of("diplomacy_texts")
        cmp(".122535 diplomacy range", (dd[0], dd[-1]), (int(m.group(5)), int(m.group(6))))
        cmp(".122535 LoadStringA calls", len(READERS), int(m.group(7)))
    m = find(para(".112891"), r"string (\d+), \"([^…\"]+)", ".112891 defeat speech")
    if m:
        cmp(".112891 defeat speech text", R[int(m.group(1))]["text"].startswith(m.group(2)), True)
    # step 4: string pointer block
    SP = T["string_pointers"]
    A = {a["base"]: a for a in SP["arrays"].values()}
    texts = lambda b: [v[2] for v in A[b]["values"]]
    has_reader = lambda b, at: any(r[0] == at for r in A[b]["readers"])
    p = para(".535609")
    m = find(p, r"computer skill names \((\d+), ([^;]+) to ([^;]+); 0x([0-9a-f]+)\) and the Racial Abilities choices "
                r"\((\d+), (.+?) to (.+?); 0x([0-9a-f]+)\)", ".535609 skill and abilities")
    if m:
        for b, c, f, l, at in (("0x4a1148",) + m.groups()[0:4], ("0x4a1410",) + m.groups()[4:8]):
            cmp(".535609 %s count" % b, A[b]["count"], int(c))
            cmp(".535609 %s first and last" % b, (texts(b)[0], texts(b)[-1]), (f, l))
            cmp(".535609 %s reader 0x%s" % (b, at), has_reader(b, "0x" + at), True)
    p = para(".540420")
    m = find(p, r"(\d+) string pointers \(([^;]+); 0x([0-9a-f]+), 0x([0-9a-f]+)\)", ".540420 deposit words")
    if m:
        cmp(".540420 0x4a1300 count", A["0x4a1300"]["count"], int(m.group(1)))
        cmp(".540420 0x4a1300 texts", texts("0x4a1300"), re.findall(r'"([^"]+)"', m.group(2)))
        for at in m.group(3, 4):
            cmp(".540420 0x4a1300 reader 0x" + at, has_reader("0x4a1300", "0x" + at), True)
    p = para(".540970")
    m = find(p, r"(\d+) string pointers: (.+?); index 0 without damage.*\(0x([0-9a-f]+);", ".540970 damage words")
    if m:
        cmp(".540970 0x4a1314 count", A["0x4a1314"]["count"], int(m.group(1)))
        cut = lambda t: t.replace(" amounts of", "")
        cmp(".540970 0x4a1314 words", [cut(t) for t in texts("0x4a1314")],
            [cut(t) for t in re.findall(r'"([^"]+)"', m.group(2))])
        cmp(".540970 0x4a1314 reader 0x" + m.group(3), has_reader("0x4a1314", "0x" + m.group(3)), True)
    p = para(".191838")
    m = find(p, r'under 20% "([^"]+)", then "([^"]+)", "([^"]+)", "([^"]+)", "([^"]+)" for each further 20%, '
                r'and "([^"]+)" at 100%\. With no damage the word is "([^"]+)".*word table 0x([0-9a-f]+), entry 0', "F15.4 words")
    if m:
        got = [t.replace(" amounts of", "") for t in texts("0x4a1314")]
        cmp("F15.4 damage words", got, [m.group(7)] + list(m.groups()[:6]))
        cmp("F15.4 word table", "0x" + m.group(8), "0x4a1314")
    p = para(".431347")
    m = find(p, r"Racial Abilities: (.+?), or All use one race \(([^;]+); 0x([0-9a-f]+)\)", "F18 racial abilities")
    if m:
        first = re.split(r", ", m.group(1))
        races = m.group(2).split(", ")
        cmp("F18 racial abilities list", texts("0x4a1410"), first + ["All use " + r for r in races])
        cmp("F18 racial abilities table", "0x" + m.group(3), "0x4a1410")
    p = para(".135537")
    m = find(p, r"move delay (\d+) ultra fast, (\d+) very fast, (\d+) fast, (\d+) slow, (\d+) very slow, (\d+) ultra slow\. "
                r'Its shots per second map to fire delay (\d+) = "([^"]+)", (\d+) = "([^"]+)", (\d+) = "([^"]+)", '
                r'(\d+) = "([^"]+)", (\d+) = "([^"]+)"', ".135537 speed and fire words")
    if m:
        g = m.groups()
        sp = texts("0x4a1840")
        for d, w in zip(g[:6], ["ultra fast", "very fast", "fast", "slow", "very slow", "ultra slow"]):
            cmp(".135537 move delay %s word (index delay + 1)" % d, sp[int(d) + 1].lower(), w)
        fr = texts("0x4a1860")
        for d, w in zip(g[6::2], g[7::2]):
            cmp(".135537 fire delay %s word (index delay + 1)" % d, fr[int(d) + 1], w)
    for b, kind in (("0x4a1068", "race"), ("0x4a14ec", "unit"), ("0x4a1098", "res")):
        for v in A[b]["values"]:
            if v[3] is not None and kind != "race":
                # the short unit words: 'Commander' for Command Corps, 'Trooper.' for Battle Trooper
                cmp("%s entry %d against names.tsv" % (b, v[0]), norm(v[2])[:7] in norm(v[3]) or norm(v[3]) in norm(v[2])
                    or v[0] == 0, True)
    # step 5: territory names and small pointer tables
    TN = T["territory_names"]
    m = find(para(".448687"), r'a random one of (\d+) names for its terrain, or "<terrain> #n" when that name is taken',
             "F18.2 territory names")
    if m:
        cmp("F18.2 names per terrain", sorted({x["count"] for x in TN["lists"]}), [int(m.group(1))])
    m = find(para(".513075"), r"\| 0x00 \| 0x([0-9A-Fa-f]+) \| Name \|", ".513075 name field")
    if m:
        cmp(".513075 name field holds the 24-byte copy", int(m.group(1), 16) >= 24, True)
    PT = T["pointer_tables"]["tables"]
    words = lambda k: [v[2] for v in PT[k]["values"]]
    m = find(para(".302196"), r"table 0x476fa0\): (.+?)\. A task", "F33 task-force kinds")
    if m:
        last = re.search(r" \(the table's last name, (\d+), is ([^)]+)\)$", m.group(1))
        if last:
            cmp("F33 task-force kind %s" % last.group(1), words("task_force_kinds")[int(last.group(1))], last.group(2))
            cmp("F33 task-force kinds count", PT["task_force_kinds"]["count"], int(last.group(1)) + 1)
        kinds = [re.sub(r"^\d+ ", "", x) for x in m.group(1)[:last.start() if last else None].split(", ")]
        cmp("F33 task-force kinds 0-%d" % (len(kinds) - 1), words("task_force_kinds")[:len(kinds)], kinds)
    m = find(para(".173902"), r"mission list \(0x4aec58\) is (.+?) and Transfer to each race", "F14 mission list")
    if m:
        ms = re.split(r", ", m.group(1))
        cmp("F14 missions", words("mission_names")[:len(ms)], ms)
        cmp("F14 one Transfer per race", [w.startswith("Transfer to ") for w in words("mission_names")[len(ms):]],
            [True] * 7)
    m = find(para(".168385"), r"in the code's order: ((?:[A-Z][\w ]+, )+)and attack one kind of building: (.+?) \(list 0x4aeca8\)",
             "U10 battle orders")
    if m:
        first = [x for x in m.group(1).split(", ") if x]
        kinds = [x.strip() for x in m.group(2).split(", ")]
        got = words("battle_order_names")
        cmp("U10 battle orders, first ones", got[:len(first)], first)
        cmp("U10 battle orders, building kinds", [norm(x.replace("Attack ", "")) for x in got[len(first):]],
            [norm(x.replace("centre", "center")) for x in kinds])
    # step 6: code literals
    CL = T["code_literals"]["strings"]
    cheats = [r["text"] for r in CL for s in r["sites"] if s[4] and s[4].startswith("cheat code")]
    m = find(para(".406075"), r"compares the whole text with five codes in this order; .+?command_codes\): (.+?); any other text",
             "F37.8 command codes")
    if m:
        cmp("F37.8 command codes, in the code's order", cheats,
            re.findall(r"(?:^|; )([A-Z][A-Z ]*[A-Z]) (?:adds|completes|learns|sets|opens|gives)", m.group(1)))
    m = find(para(".205019"), r"names the setup values the code keeps: (.+?)\. ", ".205019 settings dump")
    if m:
        dump = next(r["text"] for r in CL if r["text"].startswith("Players\t"))
        cmp(".205019 settings dump names", [x.split("\t")[0] for x in dump.splitlines()],
            m.group(1).replace(" and ", ", ").split(", "))
    # a quote the spec puts right after (or before) a literal's address or one of its instructions
    at = {}
    for r in CL:
        at[int(r["address"], 16)] = r["text"]
        for s in r["sites"]:
            at[int(s[0], 16)] = r["text"]
    pairs = 0
    for l in lines:
        for pat in (r"(0x4[0-9a-f]{5})\)?[ :,]*\(?['\"“]([^'\"”\n]{2,120})['\"”]",
                    r"['\"“]([^'\"”\n]{2,120})['\"”] \((0x4[0-9a-f]{5})\)"):
            for g in re.findall(pat, l):
                a, q = (g if g[0].startswith("0x") else g[::-1])
                if int(a, 16) not in at:
                    continue
                pairs += 1
                txt = " ".join(at[int(a, 16)].split())
                q = " ".join(q.replace("\\n", " ").split())
                cmp("quote at %s (%s)" % (a, l[:9].strip()),
                    txt if not q.endswith("...") or not txt.startswith(q[:-3]) else q, q)
    if not pairs:
        bad.append("code literals: no quote next to a literal's address found in the spec")
    # step 8: every run has exactly one owner
    ec = T["elsewhere"]["counts"]
    cmp("elsewhere: runs counted once each", sum(ec["by_owner"].values()), ec["runs"])
    cmp("elsewhere: unassigned list", len(T["elsewhere"]["unassigned"]), ec["unassigned"])
    # step 9 (session 78): names in record tables, mercenary offers, startup step names, no run left over
    NT = T["name_tables"]
    p = para(".87638")
    m = find(p, r"set by its player type: (.+?) and (.+?)\. The names", "F33 personality names")
    if m:
        cmp("F33 personality names", [v[3].rstrip(".") for v in NT["computer_leader_names"]["values"]],
            m.group(1).split(", ") + [m.group(2)])
    cmp("F33 'William the Cool.' stored with a full stop",
        ("stored with a full stop" in p, NT["computer_leader_names"]["values"][1][3]), (True, "William the Cool."))
    MV = NT["mercenary_offer_names"]["values"]
    p = para(".80120")
    m = find(p, r"not shown in the list\. (.+?, 75)\. The unit is created", "F14.1 offers")
    if m:
        offers = [re.match(r"(.+), ([^,]+?),(?: turn)? (\d+)$", x) for x in m.group(1).split("; ")]
        cmp("F14.1 offers parsed", all(offers), True)
        if all(offers):
            unit = {k[1]: v for k, v in load_names(NAMES_PATH).items() if k[0] == "unit"}
            cmp("F14.1 names the units get", [v[7] for v in MV], [o.group(1) for o in offers])
            cmp("F14.1 turns", [v[2] for v in MV], [int(o.group(3)) for o in offers])
            cmp("F14.1 unit types", [unit[v[3]] for v in MV], [o.group(2) for o in offers])
    m = find(p, r"a name of its own at \+0xa: (.+?)\. No instruction reads those names", "F14.1 names in the records")
    if m:
        cmp("F14.1 names in the records", [v[6] for v in MV], m.group(1).split(", "))
    cmp("F14.1 word +8 is 0 in every record", ("which is 0 in every record" in p, {v[4] for v in MV}), (True, {0}))
    m = find(para(".203407"), r"written to DEBUG\.TXT\) \| (.+?) \|", "Appendix startup step names")
    if m:
        cmp("Appendix startup step names",
            [s[2].strip() for s in T["register_base_texts"]["blocks"]["main_routine_texts"]["sites"]
             if s[4] == "0x430140"], m.group(1).split(", "))
    cmp("elsewhere: nothing unassigned", T["elsewhere"]["unassigned"], [])
    print("checked %d values against %s: %d differences" % (n[0], os.path.normpath(spec_path), len(bad)))
    for b in bad:
        print("  " + b)
    return not bad


def main():
    global DATA_DIR, NAMES_PATH, ROUTINES_PATH
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "strings.json"))
    ap.add_argument("--routines", default=ROUTINES_PATH,
                    help="routines.tsv whose Range cells give each instruction's routine")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    DATA_DIR = os.path.dirname(os.path.abspath(a.out))
    NAMES_PATH = a.names
    ROUTINES_PATH = a.routines
    exe = Exe(a.exe)
    data = dict(file="strings.json", source="DEADLOCK.exe v1.31 (GOG), SHA-256 c60867df...",
                made_by="rewrite/tools/strings.py",
                notes=["Values as stored in the exe; addresses are virtual addresses (image base 0x400000).",
                       "readers: [instruction, routine, what it does, ...].",
                       "Elsewhere: building, unit, technology and race names in the CSV files; event message texts "
                       "and earthquake words in events.json; skill and racial-ability names in setup.json; special "
                       "unit names in battle_tables.json; file names in audio_video.json; dialog and menu texts in "
                       "dialogs.json and menus_keys.json."],
                tables=build(exe, load_names(a.names)))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    print("wrote %d tables to %s" % (len(data["tables"]), os.path.normpath(a.out)))
    if a.check and not check(data["tables"], a.spec, exe):
        sys.exit(1)


if __name__ == "__main__":
    main()
