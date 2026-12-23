"""setup.py - write rewrite/data/setup.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 6. Reads the game-setup tables straight from the exe, each at the
address its reader in the code uses (checked in session 72): Planet Type presets, the
Terrain Color paintings, the World Creation sliders, the Victory choices and the
difficulty rating, the computer skill flags, the option names, the version limits, the
setup defaults and the timer limits, the message switch defaults and the tutorial's
fixed setup. Values that the code holds as instruction constants are read from the
instruction bytes. Uses the exe reader of buildings.py (same folder).

Usage (any Python 3.8+, no packages):
  python -I setup.py [--exe PATH] [--names PATH] [--out PATH]
  python -I setup.py --check [--spec PATH]   also compares with the rules spec
Defaults as in buildings.py; out = ../data/setup.json.
--check compares every value the spec gives and prints each difference; exit code 1 if any.
"""
import argparse, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, load_names, TOOLS, DEF_EXE, EXE_SHA  # noqa: E402

PLANET_TYPES = ["Small", "Medium", "Large", "Huge", "Custom"]
TERRAIN_SLIDERS = ["Oceans", "Plains", "Forests", "Marshes", "Mountains"]
TERRAIN_COLORS = ["Earth like", "Tropical", "Martian", "Icy", "Dry"]   # dialog 9750 radios 11-15
SKILLS = ["Hog Tied", "Hindered", "Fair Fight", "Boosted", "Supercharged"]
FLAG_BITS = {0x8: "-20% production", 0x20: "AI doesn't research techs",
             0x40: "Computers Ally vs. Humans", 0x80: "Extra Starting Resources",
             0x100: "+20% production", 0x200: "Start with extra people",
             0x400: "Have Orbital Surveillance", 0x800: "Start with Technology"}
MESSAGE_CATEGORIES = ["Combat Results", "Technology Results", "Special Events",
                      "Building Completions", "Unit Completions", "Unit Mission Updates",
                      "Transportation Records", "New Turn Announcement", "Morale Warnings",
                      "Empty Queue Warnings", "Spy Mission Results", "New Settlement Built",
                      "Population Warnings", "Energy Shortage Warnings", None, None]
SWITCH_STATES = {0: "unchecked (ignore)", 1: "checked (log and show)", 2: "gray (log only)"}
VERSION_KEYS = {
    1: "players cap: key + 1 (0x43d1c4)",
    2: "last Planet Type that can be chosen (0x43d73f, 0x43d152)",
    3: "visible technology level cap; black market tech and arms buttons need 10",
    4: "key - 1 = last Victory choice index (0x43d1eb)",
    5: "key - 1 = last computer skill (0x43d223); Custom enabled only if key = 6",
    6: "0 disables Load Game on the start menu (0x45e0c4)",
}
# World block 0x47fb60 (20 bytes; save-file world block, F18.2): offset, size, name
WORLD_BLOCK = [(0x0, 4, "world_seed_1"), (0x4, 4, "world_seed_2"), (0x8, 2, "territory_count"),
               (0xa, 1, "width"), (0xb, 1, "height"), (0xc, 1, "terrain_color"),
               (0xd, 1, "oceans"), (0xe, 1, "plains"), (0xf, 1, "forests"),
               (0x10, 1, "marshes"), (0x11, 1, "mountains"), (0x12, 1, "territory_size"),
               (0x13, 1, "unused")]


def u(exe, addr, fmt):
    return struct.unpack(fmt, exe.read(addr, struct.calcsize(fmt)))[0]


def words(exe, addr, n):
    return list(struct.unpack("<%dh" % n, exe.read(addr, 2 * n)))


def dwords(exe, addr, n, signed=True):
    return list(struct.unpack("<%d%s" % (n, "i" if signed else "I"), exe.read(addr, 4 * n)))


def world_block(exe, addr):
    b = exe.read(addr, 20)
    out = {}
    for o, n, name in WORLD_BLOCK:
        v = int.from_bytes(b[o:o + n], "little")
        out[name] = "0x%x" % v if name.startswith("world_seed") else v
    return out


def imm_mov_eax(exe, addr):
    """Value an instruction at addr puts in eax: mov eax,imm32 (b8) or xor eax,eax."""
    op = exe.read(addr, 5)
    if op[0] == 0xB8:
        return struct.unpack_from("<i", op, 1)[0]
    if op[:2] in (b"\x33\xc0", b"\x31\xc0"):
        return 0
    raise ValueError("0x%x: not mov eax,imm32 / xor eax,eax" % addr)


def version_function(exe, func):
    """The switch in 0x42fdf4 / 0x42fd99: cmp eax,6; ja; jmp [eax*4+table]."""
    code = exe.read(func, 0x30)
    m = re.search(rb"\xff\x24[\x85\x95]", code)   # jmp d[eax*4+table] or d[edx*4+table]
    if not m:
        raise ValueError("no jump table in 0x%x" % func)
    table = struct.unpack_from("<I", code, m.start() + 3)[0]
    cases = dwords(exe, table, 7, signed=False)
    return table, cases


def check_imm(exe, addr, expect_bytes, what):
    got = exe.read(addr, len(expect_bytes))
    if got != expect_bytes:
        raise ValueError("%s at 0x%x: bytes %s, expected %s" % (what, addr, got.hex(), expect_bytes.hex()))


def build(exe, names):
    T = {}
    # 1. Planet Type presets (F18.1 .229680). Word tables, read one byte at a time.
    check_imm(exe, 0x43d85a, b"\x8a\x04\x45" + struct.pack("<I", 0x47f3da), "size preset read")
    check_imm(exe, 0x43d87b, b"\x8d\x14\x55" + struct.pack("<I", 0x47f3e2), "slider preset read")
    tsize_add = u(exe, 0x43d899, "<B")   # 0x43d896 add eax,eax; 0x43d898 add al,imm8
    check_imm(exe, 0x43d896, b"\x03\xc0\x04", "territory size 12 + 2 x type")
    color_mod = u(exe, 0x43d8a5, "<I")   # 0x43d8a4 mov ecx,imm32 (rand % ecx)
    sizes = words(exe, 0x47f3da, 4)
    sliders = words(exe, 0x47f3e2, 20)
    T["planet_type_presets"] = {
        "title": "Planet Type presets Small to Huge (Custom opens World Creation instead)",
        "addresses": {"size": "0x47f3da", "terrain": "0x47f3e2", "selection": "0x47f3c4"},
        "element": "int16 tables; only the low byte of each word is read",
        "index": ["Planet Type 0-3 (0x47f3c4; 4 Custom has no preset: 0x43d84c)"],
        "readers": [
            ["0x43d85a", "0x43d7fc Planet Type screen OK (F29.3)", "size word [type] -> width 0x47fb6a and height 0x47fb6b"],
            ["0x43d882", "0x43d7fc (F18.1)", "terrain word [5 x type + k] -> 0x47fb6d + k, k = 0-4"],
            ["0x43d17d", "0x43d13b Quick Start (limited version only)", "the same size read"],
            ["0x43d1a5", "0x43d13b Quick Start", "the same terrain read"],
        ],
        "derived": {
            "territory_size": "12 + 2 x type (0x43d896: add eax,eax; add al,%d) -> 0x47fb72" % tsize_add,
            "terrain_color": "random %% %d (0x43d89f rand, 0x43d8a4) -> 0x47fb6c" % color_mod,
            "territory_count": "width x height / max(territory size, 12), at least 2 x players + 1, at most 104 (F18.2)",
        },
        "spec": "F18.1 .229273, table .229680",
        "default_selection": u(exe, 0x47f3c4, "<i"),
        "columns": ["width_height"] + [s.lower() for s in TERRAIN_SLIDERS] + ["territory_size"],
        "rows": {PLANET_TYPES[t]: [sizes[t]] + sliders[5 * t:5 * t + 5] + [12 + 2 * t] for t in range(4)},
    }
    # 2. Terrain Color paintings 0x4af448 (World Creation picture, control 7)
    ptrs = dwords(exe, 0x4af448, 5, signed=False)
    lists = {}
    for c, p in enumerate(ptrs):
        recs = []
        for k in range(5):
            r = exe.read(p + 16 * k, 16)
            w, h = struct.unpack_from("<HH", r, 4)
            recs.append({"record": "0x%x" % (p + 16 * k), "w": w, "h": h,
                         "spritelg_offset": "0x%x" % struct.unpack_from("<I", r, 12)[0]})
        end = exe.read(p + 80, 12)
        lists[TERRAIN_COLORS[c]] = {"list": "0x%x" % p, "end_marker_empty": end == bytes(12),
                                    "paintings": recs}
    T["terrain_color_paintings"] = {
        "title": "Planet paintings by Terrain Color: one 5-record list (148x148 frames, 16-byte "
                 "frame records) per colour",
        "address": "0x4af448", "element": "uint32 pointer", "shape": [5],
        "index": ["Terrain Color 0-4 (0x57f80c in World Creation; 0x47fb6c in the world block)"],
        "names": TERRAIN_COLORS,
        "readers": [["0x45ecd7", "0x45ec40 World Creation proc, WM_DRAWITEM control 7",
                     "list[colour] + 0x20 (record 2) when Small Spr. 0x47fa80 = 0"],
                    ["0x45ece8", "0x45ec40", "list[colour] record 0 when Small Spr. is on"]],
        "spec": "UI paintings .270416",
        "note": "The Planet Type dialog (0x43d678) and the start menu (0x45e01e) use the first list "
                "0x484a8c directly (record = Planet Type; start menu record 2). Each list has five "
                "records and an empty end record; the table does not follow memory order "
                "(colour 1 -> the third list, colour 2 -> the second).",
        "values": ["0x%x" % p for p in ptrs],
        "lists": lists,
    }
    # 3. World Creation sliders 0x4af45c: 8 rows x 14 bytes
    rows = []
    targets = ["0x47fb6a", "0x47fb6b", "0x47fb72", "0x47fb6d", "0x47fb6e", "0x47fb6f", "0x47fb70", "0x47fb71"]
    labels = ["Width", "Height", "Territory Size"] + TERRAIN_SLIDERS
    for r in range(8):
        a = 0x4af45c + 14 * r
        mn, mx, val, old, pct = words(exe, a, 5)
        rows.append({"row": r, "label": labels[r], "control": 16 + r, "min": mn, "max": mx,
                     "value_in_exe": val, "old_in_exe": old, "percent": pct,
                     "hwnd_in_exe": u(exe, a + 10, "<I"), "world_block_field": targets[r]})
    T["world_creation_sliders"] = {
        "title": "World Creation (dialog 9750) slider rows",
        "address": "0x4af45c", "element": "14-byte records: +0 min, +2 max, +4 value, +6 old value "
                   "(int16), +8 percent flag (int16), +0xa control window (dword, set at open)",
        "shape": [8],
        "readers": [["0x45eadf", "0x45ead6 dialog init", "value <- world block bytes; +0xa <- GetDlgItem(16 + row)"],
                    ["0x45e750", "0x45e724 slider drag", "min +0, max +2, value +4 per row"],
                    ["0x45ea52", "0x45ea2f button down", "rows 3-7: old +6 <- value +4"],
                    ["0x45e9d2", "0x45e926 paint", "'%d' (0x4af4cc), then '%' (0x4af4cf) when +8 != 0"],
                    ["0x45eba2", "0x45eb74 OK", "value low bytes -> world block"]],
        "spec": "F18.1 .229965",
        "note": "Values in the exe are placeholders: the dialog fills them from the world block when it "
                "opens. The five terrain rows always total 100 (F18.1).",
        "rows": rows,
    }
    # 4. Victory choices and the difficulty rating
    T["victory_cities"] = {
        "title": "Victory Condition: City Centers to win, by choice",
        "address": "0x4af08c", "element": "int32", "shape": [5],
        "index": ["choice 0x4af088 (Game Options radios 0x2a-0x2e)"],
        "default_index": u(exe, 0x4af088, "<i"),
        "readers": [["0x459750", "0x45957c Game Options command 42-46", "choice -> 0x47fb4c"],
                    ["0x4592da", "0x459273 Game Options init", "finds 0x47fb4c among entries 0-3 only"],
                    ["0x4592fc", "0x459273", "choice -> 0x47fb4c"],
                    ["0x43d215", "0x43d13b Quick Start", "choice capped by version key 4 - 1"]],
        "spec": "V1 .174451, Game Options .431347",
        "note": "The init loop checks only entries 0-3, so a target of 10 (from DEADLOCK.PRF) leaves "
                "the choice as it was (1 at the first opening: 3 Cities) and resets 0x47fb4c to it.",
        "values": dwords(exe, 0x4af08c, 5),
    }
    T["difficulty_rating_victory"] = {
        "title": "Current Difficulty Rating: term by Victory choice",
        "address": "0x4af0a4", "element": "int16", "shape": [5],
        "index": ["choice 0x4af088"],
        "readers": [["0x45917d", "0x45915c rating (Game Options control 0x3e)",
                     "5 x players + term - 5 + flag terms (F18.1 .431347)"]],
        "spec": "Game Options .431347",
        "values": words(exe, 0x4af0a4, 5),
    }
    # 5. Computer skill flags
    T["skill_flags"] = {
        "title": "Computer skill preset -> computer flags 0x47fb5c",
        "address": "0x4af074", "element": "int32", "shape": [5],
        "index": ["skill 0x47fb58 0-4 (5 Custom keeps its own flags)"], "names": SKILLS,
        "readers": [["0x459729", "0x45957c Game Options command 36-40", "skill picked"],
                    ["0x45943c", "0x459273 Game Options init", "skill < 5"],
                    ["0x43d24d", "0x43d13b Quick Start", "skill capped by version key 5 - 1"],
                    ["0x4416d8", "0x441680 game setup (every new game, tutorial too)", "skill < 5"]],
        "spec": "F29.2 .247763, presets .83458, flag bits .397667",
        "flag_bits": {"0x%x" % k: v for k, v in sorted(FLAG_BITS.items())},
        "values": ["0x%x" % v for v in dwords(exe, 0x4af074, 5)],
        "value_bits": [[FLAG_BITS[b] for b in sorted(FLAG_BITS) if v & b] for v in dwords(exe, 0x4af074, 5)],
    }
    # 6. Option names (pointer tables to strings)
    T["skill_names"] = {
        "title": "Computer skill names (game options summary 0x433511)", "address": "0x4a1148",
        "element": "uint32 pointer to string", "shape": [6], "index": ["skill 0x47fb58 0-5"],
        "readers": [["0x433511", "0x433420 game options summary (dialog 18000)", "skill"]],
        "values": [exe.cstr(p) for p in dwords(exe, 0x4a1148, 6, signed=False)],
    }
    T["racial_abilities_names"] = {
        "title": "Racial Abilities choices (Game Options combo box 6)", "address": "0x4a1410",
        "element": "uint32 pointer to string", "shape": [10], "index": ["option 0x47fb88 0-9"],
        "readers": [["0x4594de", "0x459273 Game Options init", "fills combo box 6"],
                    ["0x433529", "0x433420 game options summary", "option"]],
        "spec": "Game Options .431347",
        "values": [exe.cstr(p) for p in dwords(exe, 0x4a1410, 10, signed=False)],
    }
    # 7. Version limits: switch constants in the two functions
    vl = {}
    for name, func in (("full", 0x42fdf4), ("limited", 0x42fd99)):
        table, cases = version_function(exe, func)
        vl[name] = {"function": "0x%x" % func, "jump_table": "0x%x" % table,
                    "keys_1_6": [imm_mov_eax(exe, cases[k]) for k in range(1, 7)],
                    "key_0_or_above_6": "0x%x calls 0x42fd99 (0)" % func if name == "full" else 0}
    T["version_limits"] = {
        "title": "Version limits: game option getter, pointer 0x479338(key)",
        "address": "0x479338", "element": "pointer to function(key), values are code constants",
        "pointer_in_exe": "0x%x" % u(exe, 0x479338, "<I"),
        "keys": {str(k): v for k, v in VERSION_KEYS.items()},
        "functions": vl,
        "spec": "Appendix .138917, T8 .150875",
        "note": "The full function returns its constants only while 0x479338 points to it, else it "
                "calls the limited one. Startup always sets the full one (0x4407fc), so v1.31 plays "
                "as the full game.",
    }
    # 8. Setup defaults (data values) and limits from the code
    T["setup_defaults"] = {
        "title": "Game option values the exe starts with (then DEADLOCK.PRF, F29.2)",
        "spec": "F29.2 .247763, timers .230556",
        "fields": [
            {"address": "0x47fb44", "name": "prf_version", "value": "0x%x" % u(exe, 0x47fb44, "<I")},
            {"address": "0x47fb48", "name": "players", "value": u(exe, 0x47fb48, "<i")},
            {"address": "0x47fb4c", "name": "city_centers_to_win", "value": u(exe, 0x47fb4c, "<i")},
            {"address": "0x47fb50", "name": "random_events", "value": u(exe, 0x47fb50, "<i")},
            {"address": "0x47fb54", "name": "fast_production", "value": u(exe, 0x47fb54, "<i")},
            {"address": "0x47fb58", "name": "computer_skill", "value": u(exe, 0x47fb58, "<i")},
            {"address": "0x47fb5c", "name": "computer_flags", "value": "0x%x" % u(exe, 0x47fb5c, "<I"),
             "note": "replaced from skill_flags at every new game while skill < 5 (0x4416ca)"},
            {"address": "0x47fb74", "name": "send_message_recipients", "value": "0x%x" % u(exe, 0x47fb74, "<I")},
            {"address": "0x47fb78", "name": "auto_end_on", "value": u(exe, 0x47fb78, "<i")},
            {"address": "0x47fb7c", "name": "auto_end_seconds", "value": u(exe, 0x47fb7c, "<i")},
            {"address": "0x47fb80", "name": "last_player_on", "value": u(exe, 0x47fb80, "<i")},
            {"address": "0x47fb84", "name": "last_player_seconds", "value": u(exe, 0x47fb84, "<i")},
            {"address": "0x47fb88", "name": "racial_abilities", "value": u(exe, 0x47fb88, "<i")},
            {"address": "0x47f3c4", "name": "planet_type", "value": u(exe, 0x47f3c4, "<i")},
        ],
        "world_block": {"address": "0x47fb60", "values": world_block(exe, 0x47fb60)},
        "timer_limits": {
            "min": u(exe, 0x459656, "<i"), "max": u(exe, 0x459634, "<i"),
            "readers": [["0x459631", "0x45957c Game Options OK", "Last Player seconds (control 0x32) min(v, max)"],
                        ["0x459653", "0x45957c", "max(v, min)"],
                        ["0x459688", "0x45957c", "Auto End seconds (control 0x31) min(v, max)"],
                        ["0x4596aa", "0x45957c", "max(v, min)"]],
        },
    }
    # 9. Message switch defaults 0x47fafc
    sw = dwords(exe, 0x47fafc, 16)
    T["message_switches"] = {
        "title": "Message Viewing Options switches (dialog 14500), values the exe starts with",
        "address": "0x47fafc", "element": "int32", "shape": [16], "index": ["message category 0-15"],
        "names": MESSAGE_CATEGORIES, "states": {str(k): v for k, v in SWITCH_STATES.items()},
        "spec": "Message categories .245134",
        "values": sw,
    }
    # 10. Tutorial fixed setup (0x44d018)
    tw = world_block(exe, 0x499c0c)
    imms = {"computer_flags": (0x44d088, 6), "city_centers_to_win": (0x44d092, 6),
            "players": (0x44d09c, 6), "random_events": (0x44d0a6, 6)}
    fixed = {}
    for k, (a, o) in imms.items():
        check_imm(exe, a, b"\xc7\x05", "tutorial mov d[...],imm32")
        fixed[k] = u(exe, a + o, "<i")
    fixed["computer_flags"] = "0x%x" % fixed["computer_flags"]
    T["tutorial_setup"] = {
        "title": "Tutorial's fixed setup (0x44d018, from start menu button 15)",
        "spec": "F29.2 .249289, F37.12",
        "set_by_code": dict(fixed, computer_skill=0, auto_end_on=0, last_player_on=0, racial_abilities=0),
        "effective_computer_flags": "0x%x" % dwords(exe, 0x4af074, 1)[0],
        "note": "Game setup 0x441680 then runs as for any new game: skill 0 < 5, so 0x4416ca replaces "
                "the flags with skill_flags[0] (Hog Tied). The second generator is seeded with 0 (0x4416ab) "
                "and the world seeds are not redrawn (0x4416e4).",
        "world_block": {"address": "0x499c0c", "copied_to": "0x47fb60 (20 bytes, 0x44d04f)", "values": tw},
        "message_switches": {"address": "0x499bcc", "copied_to": "0x47fafc (64 bytes, 0x44d063)",
                             "values": dwords(exe, 0x499bcc, 16)},
    }
    return {
        "file": "setup.json",
        "source": "DEADLOCK.exe v1.31 (GOG), SHA-256 %s..." % EXE_SHA,
        "made_by": "rewrite/tools/setup.py",
        "notes": ["Values as stored in the exe; addresses are virtual addresses (image base 0x400000).",
                  "readers: [address of the instruction that reads the table, routine, how it indexes].",
                  "World block 0x47fb60 (20 bytes): +0 world seed 1, +4 world seed 2, +8 territory count "
                  "(word), +0xa width, +0xb height, +0xc terrain colour, +0xd-0x11 oceans, plains, forests, "
                  "marshes, mountains, +0x12 territory size, +0x13 unused (F18.2, save-file world block)."],
        "tables": T,
    }


def dumps(obj):
    """JSON with every list of numbers, and short lists of strings, on one line."""
    s = json.dumps(obj, indent=2, ensure_ascii=False)
    s = re.sub(r"\[\s+(-?\d+(?:,\s+-?\d+)*)\s+\]",
               lambda m: "[" + re.sub(r",\s+", ", ", m.group(1)) + "]", s)

    def short(m):
        one = "[" + ", ".join(x.strip() for x in re.split(r",\s*\n\s*", m.group(1))) + "]"
        return one if len(one) <= 240 else m.group(0)
    return re.sub(r'\[\s+((?:"|null)[^\[\]{}]*?(?:"|null))\s+\]', short, s)


def check(data, spec_path):
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    text = "\n".join(lines)
    bad, n = [], [0]
    T = data["tables"]

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    def para(bid):
        return next(l for l in lines if l.startswith("[%s]" % bid))

    def ints(s):
        return [int(x.replace("−", "-")) for x in re.findall(r"[−-]?\d+", s)]

    def hexes(s):
        return [int(x, 16) if x.startswith("0x") else int(x) for x in re.findall(r"0x[0-9a-f]+|\b0\b", s)]

    # A. Planet Type preset table (.229680)
    i = next(k for k, l in enumerate(lines) if l.startswith("[.229681] |"))
    P = T["planet_type_presets"]
    for l in lines[i + 1:i + 5]:
        c = [x.strip() for x in l.split("|")[1:-1]]
        name = c[0]
        w, h = ints(c[1])
        row = P["rows"][name]
        cmp("%s width (.229680)" % name, row[0], w)
        cmp("%s height (.229680)" % name, row[0], h)
        cmp("%s territory size (.229680)" % name, row[6], int(c[2]))
        for k in range(5):
            cmp("%s %s (.229680)" % (name, TERRAIN_SLIDERS[k]), row[1 + k], int(c[3 + k]))
        cmp("%s territories W x H / size (.229680)" % name, min(104, row[0] * row[0] // max(row[6], 12)), int(c[8]))
    hdr = [x.strip() for x in lines[i].split("|")[1:-1]]
    cmp("preset slider column names (.229681)", hdr[3:8], TERRAIN_SLIDERS)
    p = para(".229273")
    cmp("default Planet Type (Medium, 0x47f3c4 = 1)", P["default_selection"],
        int(re.search(r"0x47f3c4 = (\d+)", p).group(1)))
    cmp("terrain colour choices (five)", P["derived"]["terrain_color"].split("% ")[1].split(" ")[0], "5")
    # B. World Creation sliders (.229965)
    p = para(".229965")
    R = {r["label"]: r for r in T["world_creation_sliders"]["rows"]}
    rng = dict(re.findall(r"(width|height|territory size|Oceans) (\d+–\d+)", p))
    for lab, key in (("Width", "width"), ("Height", "height"), ("Territory Size", "territory size"), ("Oceans", "Oceans")):
        lo, hi = map(int, rng[key].split("–"))
        cmp("slider %s min (.229965)" % lab, R[lab]["min"], lo)
        cmp("slider %s max (.229965)" % lab, R[lab]["max"], hi)
    lo, hi = map(int, re.search(r"each terrain (\d+)–(\d+)", p).groups())
    for lab in TERRAIN_SLIDERS[1:]:
        cmp("slider %s min (.229965)" % lab, R[lab]["min"], lo)
        cmp("slider %s max (.229965)" % lab, R[lab]["max"], hi)
    for lab in ["Width", "Height", "Territory Size"]:
        cmp("slider %s is not a percent" % lab, R[lab]["percent"], 0)
    for lab in TERRAIN_SLIDERS:
        cmp("slider %s is a percent" % lab, R[lab]["percent"], 1)
    cmp("slider table address (.229965)", T["world_creation_sliders"]["address"],
        re.search(r"slider table (0x[0-9a-f]+)", p).group(1))
    m = re.search(r"the exe holds (\d+) × (\d+), territory size (\d+), and ([\d, ]+)\.", p)
    wb = T["setup_defaults"]["world_block"]["values"]
    cmp("world block width before presets", wb["width"], int(m.group(1)))
    cmp("world block height before presets", wb["height"], int(m.group(2)))
    cmp("world block territory size before presets", wb["territory_size"], int(m.group(3)))
    cmp("world block terrain sliders before presets",
        [wb[k] for k in ("oceans", "plains", "forests", "marshes", "mountains")], ints(m.group(4)))
    # C. Victory choices, rating (.431347)
    p = para(".431347")
    cmp("victory choices (.431347)", T["victory_cities"]["values"],
        ints(re.search(r"Victory Condition: ([\d, or]+) Cities", p).group(1)))
    cmp("victory choice index starts at (.431347)", T["victory_cities"]["default_index"],
        int(re.search(r"index 0x4af088 starts at (\d+)", p).group(1)))
    m = re.search(r"5 × players \+ ([\d, or]+) for ([\d, or]+) Cities − 5", p)
    cmp("difficulty rating victory terms (.431347)", T["difficulty_rating_victory"]["values"], ints(m.group(1)))
    cmp("difficulty rating victory order (.431347)", T["victory_cities"]["values"], ints(m.group(2)))
    races = re.search(r"Racial Abilities: Standard abilities, No abilities, All have best, or All use one race \(([^;]+);", p)
    want = ["Standard abilities", "No abilities", "All have best"] + ["All use " + r.strip() for r in races.group(1).split(",")]
    cmp("racial abilities names (.431347)", T["racial_abilities_names"]["values"], want)
    m = re.search(r"Computer Skill Level: (\w[\w ]*?) to (\w[\w ]*?), or Custom", p)
    cmp("skill name range (.431347)", [T["skill_names"]["values"][0], T["skill_names"]["values"][4]], list(m.groups()))
    m = re.search(r"Number of Players: Two to Seven", p)
    cmp("Game Options players text present", bool(m), True)
    # D. Skill flags (F29.2 .247763) and names (.83517), flag bits (.397667)
    p = para(".247763")
    flags = dict((nm, int(v, 16)) for nm, v in re.findall(r"(Hog Tied|Hindered|Fair Fight|Boosted|Supercharged) (0x[0-9a-f]+|0)\b", p))
    for k, nm in enumerate(SKILLS):
        cmp("skill flags %s (F29.2)" % nm, int(T["skill_flags"]["values"][k], 16), flags.get(nm))
    cmp("skill flags address (F29.2)", T["skill_flags"]["address"], re.search(r"from table (0x[0-9a-f]+)", p).group(1))
    i = next(k for k, l in enumerate(lines) if l.startswith("[.83518] |"))
    preset_names = [l.split("|")[1].strip() for l in lines[i + 1:i + 7]]
    cmp("skill names (.83517 table)", T["skill_names"]["values"], preset_names)
    p = para(".397667")
    bits = {int(v, 16): nm.replace("−", "-") for nm, v in
            re.findall(r"([A-Za-z+%\-−'. 0-9]+?) (0x[0-9a-f]+) \(box \d+\)", p)}
    for b, nm in FLAG_BITS.items():
        cmp("flag bit 0x%x name (.397667)" % b, nm, bits.get(b, "").strip().lstrip(":").strip())
    # E. Defaults (F29.2 .247763) and timers (.230556)
    D = {f["name"]: f["value"] for f in T["setup_defaults"]["fields"]}
    p = para(".247763")
    cmp("default players (F29.2)", D["players"], int(re.search(r"starts with (\d+) players", p).group(1)))
    cmp("default City Centers (F29.2)", D["city_centers_to_win"], int(re.search(r"(\d+) City Centers to win", p).group(1)))
    cmp("default Random Events on (F29.2)", D["random_events"], 1 if "Random Events on" in p else 0)
    cmp("default Fast Production off (F29.2)", D["fast_production"], 0 if "Fast Production off" in p else 1)
    cmp("default computer skill (F29.2)", D["computer_skill"], int(re.search(r"computer skill (\d+) = Hog Tied", p).group(1)))
    m = re.search(r"both timers off \(Last Player (\d+) seconds, Auto End (\d+) seconds\)", p)
    cmp("default timers off", [D["last_player_on"], D["auto_end_on"]], [0, 0])
    cmp("default Last Player seconds (F29.2)", D["last_player_seconds"], int(m.group(1)))
    cmp("default Auto End seconds (F29.2)", D["auto_end_seconds"], int(m.group(2)))
    cmp("default racial abilities (F29.2)", D["racial_abilities"], int(re.search(r"racial abilities option (\d+)", p).group(1)))
    p = para(".248312")
    cmp("PRF version (F29.2)", D["prf_version"], re.search(r"version (0x[0-9a-f]+) \(0x47fb44\)", p).group(1))
    p = para(".230556")
    lo, hi = map(int, re.search(r"held to (\d+)–(\d+) seconds", p).groups())
    cmp("timer min (.230556)", T["setup_defaults"]["timer_limits"]["min"], lo)
    cmp("timer max (.230556)", T["setup_defaults"]["timer_limits"]["max"], hi)
    m = re.search(r"Last Player (\d+) seconds .*?Auto End (\d+) seconds", p)
    cmp("Last Player seconds (.230556)", D["last_player_seconds"], int(m.group(1)))
    cmp("Auto End seconds (.230556)", D["auto_end_seconds"], int(m.group(2)))
    # F. Version limits (Appendix .138917)
    p = para(".138917")
    m = re.search(r"full game (0x[0-9a-f]+) \(keys 1–6 give ([\d, ]+)\), limited mode (0x[0-9a-f]+) \(([\d, ]+)\)", p)
    V = T["version_limits"]["functions"]
    cmp("version full function (.138917)", V["full"]["function"], m.group(1))
    cmp("version full keys 1-6 (.138917)", V["full"]["keys_1_6"], ints(m.group(2)))
    cmp("version limited function (.138917)", V["limited"]["function"], m.group(3))
    cmp("version limited keys 1-6 (.138917)", V["limited"]["keys_1_6"], ints(m.group(4)))
    cmp("version pointer in exe (data value, .138917)", T["version_limits"]["pointer_in_exe"],
        re.search(r"data value (0x[0-9a-f]+)", p).group(1))
    # G. Message switch defaults (.245134)
    p = para(".245134")
    gray = re.search(r"Defaults: all checked except ([\w ]+) and ([\w ]+), which are gray", p).groups()
    for k, nm in enumerate(MESSAGE_CATEGORIES[:14]):
        cmp("message switch %d %s default (.245134)" % (k, nm), T["message_switches"]["values"][k], 2 if nm in gray else 1)
    cats = dict((int(a), b.strip()) for a, b in re.findall(r"(\d+) ([A-Z][A-Za-z ]+?)(?:,|;)", p.split("Categories:")[1]))
    for k, nm in enumerate(MESSAGE_CATEGORIES[:14]):
        cmp("message category %d name (.245134)" % k, nm, cats.get(k))
    # H. Tutorial (.249289)
    p = para(".249289")
    TS = T["tutorial_setup"]
    cmp("tutorial players (.249289)", TS["set_by_code"]["players"], int(re.search(r"(\d+) players", p).group(1)))
    cmp("tutorial City Centers (.249289)", TS["set_by_code"]["city_centers_to_win"], int(re.search(r"(\d+) City Centers", p).group(1)))
    cmp("tutorial Random Events on (.249289)", TS["set_by_code"]["random_events"], 1 if "Random Events on" in p else 0)
    m = re.search(r"computer flags (0x[0-9a-f]+)", p)
    cmp("tutorial computer flags written (.249289)", TS["set_by_code"]["computer_flags"], m.group(1))
    m = re.search(r"in play (0x[0-9a-f]+)", p)
    cmp("tutorial computer flags in play (.249289)", TS["effective_computer_flags"], m.group(1) if m else None)
    cmp("tutorial message switches = defaults (.249289)", TS["message_switches"]["values"], T["message_switches"]["values"])
    m = re.search(r"world \(0x499c0c[;:,]? ([^)]*)\)", p)
    if m:
        tw = TS["world_block"]["values"]
        got = [tw["width"], tw["height"], tw["territory_size"]] + [tw[k] for k in ("oceans", "plains", "forests", "marshes", "mountains")] + [tw["terrain_color"]]
        cmp("tutorial world (.249289)", got, ints(m.group(1))[:len(got)])
    else:
        bad.append("tutorial world values: not in .249289")

    for b in bad:
        print("DIFF " + b)
    print("checked %d values against %s: %d difference(s)" % (n[0], os.path.normpath(spec_path), len(bad)))
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "setup.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    names = load_names(a.names)
    data = build(Exe(a.exe), names)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    print("wrote %d tables to %s" % (len(data["tables"]), os.path.normpath(a.out)))
    if a.check and not check(data, a.spec):
        sys.exit(1)


if __name__ == "__main__":
    main()
