"""computer_players.py - write rewrite/data/computer_players.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 10. Reads the computer players' tables straight from the exe, each at
the address its reader in the code uses (checked in session 79; every reader's bytes are
compared before the table is read). One object per table: address, element, index, readers
[instruction, routine, how it indexes], spec ref, note and values, names beside codes.
Values the code holds as instruction constants (the personalities' setup routines) are read
from the instruction bytes: each routine is walked instruction by instruction and stops on
any form it does not know. Uses the exe reader of buildings.py (same folder).

Objects: personalities (0x470b10), personality_setup, ministers, minister_order,
minister_weight_lists, research_lists, research_list_override, the opening scripts with their
runner, address and choice tables (session 79); build_up_lists and build_up_one_step_list,
site_distances, minister_wish_lists, minister_start_wishes, the Commerce minister's two tables,
wanted_unit_types, task_force_templates, class_substitutes, expand_purposes, reply_tables,
message_reactions, not_tables and cross_references (session 80); personality_by_roll (0x4994ac,
session 138). From build_up_lists on, the
instructions that hold a table's address come from the exe's base relocation table (fixups).
cross_references reads the other data files beside --out, so run it where they are.

Usage (any Python 3.8+, no packages):
  python -I computer_players.py [--exe PATH] [--names PATH] [--out PATH]
  python -I computer_players.py --check [--spec PATH]   also compares with the rules spec
Defaults as in buildings.py; out = ../data/computer_players.json.
--check compares every value the spec gives and prints each difference; exit code 1 if any.
"""
import argparse, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, load_names, TOOLS, DEF_EXE  # noqa: E402

PLAYERS = 7
FIRST_TYPE = 3                   # player types 3-7 are the five personalities (player +0x1)
PERSONALITIES = 0x470B10         # 5 records of 24 bytes
RECORD = 24
FIELDS = [(0x0, "name"), (0x4, "setup"), (0x8, "per_turn"), (0xC, "clip_reply"),
          (0x10, "custom_message"), (0x14, "message_reaction")]
SET_MINISTERS, OPENING_SCRIPT, RANDOM = 0x412DE5, 0x417774, 0x440696


def h(v):
    return "0x%x" % v


def a32(v):
    return struct.pack("<I", v)


def check_bytes(exe, addr, expect, what):
    got = exe.read(addr, len(expect))
    if got != expect:
        raise ValueError("%s at 0x%x: bytes %s, expected %s" % (what, addr, got.hex(), expect.hex()))


def dwords(exe, addr, n, signed=True):
    return list(struct.unpack("<%d%s" % (n, "i" if signed else "I"), exe.read(addr, 4 * n)))


def routine_of(exe, a):
    """Start of the routine holding a: the nearest push ebp; mov ebp,esp before it."""
    o = exe.off(a)
    s = exe.data.rfind(b"\x55\x8b\xec", max(exe.secs[0][2], o - 0x4000), o + 1)
    if s < 0:
        raise ValueError("no routine start before 0x%x" % a)
    return a - (o - s)


# Every instruction form that holds the address of one of the per-player arrays, by the bytes
# before the address: (kind, form).
REF_FORMS = {
    "c7049d": ("write", "mov d[ebx*4+a],imm32"), "89049d": ("write", "mov d[ebx*4+a],eax"),
    "89349d": ("write", "mov d[ebx*4+a],esi"), "8b349d": ("read", "mov esi,d[ebx*4+a]"),
    "8b049d": ("read", "mov eax,d[ebx*4+a]"), "8b0485": ("read", "mov eax,d[eax*4+a]"),
    "8b0495": ("read", "mov eax,d[edx*4+a]"), "833c9d": ("read", "cmp d[ebx*4+a],imm8"),
    "833c95": ("read", "cmp d[edx*4+a],imm8"), "68": ("address", "push a"),
    "833c85": ("read", "cmp d[eax*4+a],imm8"), "83049d": ("write", "add d[ebx*4+a],imm8"),
    "8904bd": ("write", "mov d[edi*4+a],eax"),
}


def refs(exe, lo, hi, forms=None):
    """[(instruction, address, kind, form)] for every instruction holding an address in lo..hi-1."""
    va, _, raw, rsize = exe.secs[0]
    d = exe.data
    out = []
    forms = forms or REF_FORMS
    for o in range(raw, raw + rsize - 3):
        v = struct.unpack_from("<I", d, o)[0]
        if not lo <= v < hi:
            continue
        for p in sorted(forms, key=len, reverse=True):
            pb = bytes.fromhex(p)
            if d[o - len(pb):o] == pb:
                kind, form = forms[p]
                out.append((va + o - raw - len(pb), v, kind, form))
                break
        else:
            raise ValueError("address 0x%x at 0x%x in an unknown instruction form %s" % (
                v, va + o - raw, d[o - 4:o].hex()))
    return out


def walk_setup(exe, start):
    """Walk a personality setup routine (argument: player number in ebx) to its ret 4.

    Returns (events, end): events are ("write", instruction, array, value), ("call", instruction,
    target, pushed values) and ("jump", instruction, form, target), in address order. The routines
    are straight-line code with short forward jumps; any other instruction form stops the walk."""
    check_bytes(exe, start, bytes.fromhex("558bec538b5d08"), "setup routine start (ebx = player)")
    a = start + 7
    ev, pushes, eax = [], [], None
    while True:
        b = exe.read(a, 12)
        if b[:3] == b"\xc7\x04\x9d":                     # mov d[ebx*4+a],imm32
            ev.append(("write", a, struct.unpack_from("<I", b, 3)[0], struct.unpack_from("<i", b, 7)[0]))
            a += 11
        elif b[:2] == b"\x33\xc0":                       # xor eax,eax
            eax = 0
            a += 2
        elif b[:3] == b"\x89\x04\x9d":                   # mov d[ebx*4+a],eax
            if eax is None:
                raise ValueError("0x%x: eax not known" % a)
            ev.append(("write", a, struct.unpack_from("<I", b, 3)[0], eax))
            a += 7
        elif b[0] == 0x6A:                               # push imm8
            pushes.append(struct.unpack_from("<b", b, 1)[0])
            a += 2
        elif b[0] == 0x68:                               # push imm32
            pushes.append(struct.unpack_from("<I", b, 1)[0])
            a += 5
        elif b[0] == 0x53:                               # push ebx (the player)
            pushes.append("player")
            a += 1
        elif b[0] == 0xE8:                               # call
            ev.append(("call", a, a + 5 + struct.unpack_from("<i", b, 1)[0], pushes[::-1]))
            pushes, eax = [], None
            a += 5
        elif b[:2] == b"\xa8\x01":                       # test al,1
            ev.append(("jump", a, "test al,1", None))
            a += 2
        elif b[0] in (0x75, 0xEB, 0x7C, 0x7D):           # jne / jmp / jl / jge rel8
            ev.append(("jump", a, {0x75: "jne", 0xEB: "jmp", 0x7C: "jl", 0x7D: "jge"}[b[0]],
                       a + 2 + struct.unpack_from("<b", b, 1)[0]))
            eax = None
            a += 2
        elif b[:6] == bytes.fromhex("69c32f010000"):     # imul eax,ebx,0x12f
            eax = None
            a += 6
        elif b[:4] == bytes.fromhex("803c450e") or b[:4] == bytes.fromhex("0fbe0445"):
            # cmp b[eax*2+0x4ed50e],0 / movsx eax,b[eax*2+0x4ed50e]: the player's race (+0x2)
            if struct.unpack_from("<I", b, 4 if b[0] == 0x0F else 3)[0] != 0x4ED50E:
                raise ValueError("0x%x: not the race byte" % a)
            ev.append(("race", a, b[0], None))
            a += 8
        elif b[:2] == b"\x83\xf8":                       # cmp eax,imm8
            ev.append(("cmp", a, b[2], None))
            a += 3
        elif b[:5] == bytes.fromhex("5b5dc20400"):       # pop ebx; pop ebp; ret 4
            return ev, a + 5
        else:
            raise ValueError("0x%x: unknown instruction form %s in setup routine 0x%x" % (a, b[:6].hex(), start))


def personalities(exe):
    # Readers, each checked by its bytes. Four of them index from a base below the table.
    R = [
        (0x4120C5, "0fbe4301c1e0038d044081c0" + a32(PERSONALITIES - FIRST_TYPE * RECORD).hex(),
         0x4120CF, "type x 24 + 0x470ac8 (player +0x1, only when 3 or more: 0x4120bc)",
         "copies the whole record to player +0x42 to +0x59, then calls the copy's setup (player +0x46, 0x412146)"),
        (0x436354, "0fbe1c450dd54e0083fb037c", None, None, None),
        (0x436392, "8d045b8b04c5" + a32(PERSONALITIES - FIRST_TYPE * RECORD + 8).hex() + "ffd0",
         0x436395, "type x 24 + 0x470ad0 = record +0x8 (type 3 or more: 0x43635c)",
         "calls the per-turn routine for each computer colony, on the host (F23.2, F33.16)"),
        (0x42AECE, "83c0fd", None, None, None),
        (0x42AEDF, "8d04408b04c5" + a32(PERSONALITIES + 0xC).hex() + "ffd0",
         0x42AEE2, "(type - 3) x 24 + 0x470b1c = record +0xc (skipped when type < 3: 0x42aed3)",
         "calls the clip reply routine for each recipient of a diplomacy clip (F33.16)"),
        (0x42AFC5, "83c0fd", None, None, None),
        (0x42AFD3, "8d04408b04c5" + a32(PERSONALITIES + 0x10).hex() + "ffd0",
         0x42AFD6, "(type - 3) x 24 + 0x470b20 = record +0x10 (skipped when type < 3: 0x42afca)",
         "calls the custom message routine for each recipient of a custom message (an empty routine)"),
        (0x4370E8, "83c2fd", None, None, None),
        (0x437101, "8d04528b04c5" + a32(PERSONALITIES + 0x14).hex(),
         0x437104, "(type - 3) x 24 + 0x470b24 = record +0x14 (host only; skipped when type < 3: 0x4370ed)",
         "calls the message reaction for an event message posted to a computer colony (F33.16)"),
        (0x43717B, "83c0fd", None, None, None),
        (0x437198, "8d04408b04c5" + a32(PERSONALITIES + 0x14).hex() + "ffd0",
         0x43719B, "(type - 3) x 24 + 0x470b24 = record +0x14 (host only; skipped when type < 3: 0x437180)",
         "the same for a message posted with the other colony and a territory number"),
    ]
    readers = []
    for at, hexbytes, ins, how, what in R:
        check_bytes(exe, at, bytes.fromhex(hexbytes), "personality table reader")
        if ins:
            readers.append([h(ins), h(routine_of(exe, ins)), how, what])
    recs = []
    for i in range(5):
        d = dwords(exe, PERSONALITIES + RECORD * i, 6, signed=False)
        rec = {"index": i, "player_type": FIRST_TYPE + i, "name_address": h(d[0]), "name": exe.cstr(d[0])}
        for (off, name), v in list(zip(FIELDS, d))[1:]:
            rec[name] = h(v)
        recs.append(rec)
    # The record after the last one must not be a sixth record: the minister table starts there.
    if PERSONALITIES + RECORD * 5 != 0x470B88:
        raise ValueError("personality table does not end at the minister table")
    check_bytes(exe, 0x415A7A, bytes.fromhex("558bec5dc20c00"), "custom message routine is empty")
    return {
        "title": "Personality table: the five computer personalities, by player type 3-7",
        "address": h(PERSONALITIES),
        "element": "24-byte records of 6 dwords: " + ", ".join("+0x%x %s" % f for f in FIELDS),
        "shape": [5, 6],
        "index": ["player type - 3 (player +0x1): 3 Senator Bob, 4 William the Cool, 5 Psycho Psusie, "
                  "6 Techademus, 7 Spyder the Spoiler"],
        "readers": readers,
        "spec": "Computer personalities .87638; F33.16 Setup .364794, Message reactions .376168; "
                "save layout player +0x42 .510929",
        "note": ["The name is read only by the Minister Stats debug dialog (0x414be8, through the copy at "
                 "player +0x42); 'William the Cool.' is stored with a full stop.",
                 "clip_reply 0x415775 is the same routine in all five records; custom_message 0x415a7a is "
                 "an empty routine (push ebp; mov ebp,esp; pop ebp; ret 0xc) in all five.",
                 "message_reaction: Psycho Psusie 0x415138; the other four 0x4153dd, which ends by running "
                 "0x415138 too."],
        "records": recs,
    }


ARRAYS = [   # address, name, where it lies, what it holds
    (0x470C30, "research_building_cap", "initialised data (7 dwords, all 4 in the file)",
     "most research buildings the Tech minister asks for (F33.2)"),
    (0x4B5218, "research_list", "uninitialised data",
     "address of the personality's research list, 0 = none (F33.1); each per-turn routine swaps in "
     "the override list of 0x415084 for the turn and puts the setup's value back at its end"),
    (0x4B5234, "defense_level", "uninitialised data", "picks the Defense thresholds (F33.15)"),
    (0x4B5250, "aggression", "uninitialised data",
     "set and never read as such; 0x41447d with q = -1 writes -1 to it as 0x4b526c[-1][p] (F33.15 .342651)"),
    (0x4B534C, "worker_mask", "uninitialised data",
     "extra worker mask (F33.7); only Techademus's setup sets it, Spyder's turn also writes 0x20 or 0x4000"),
]


def personality_setup(exe, pers):
    arr = {a: n for a, n, _, _ in ARRAYS}
    rows = []
    sites = {}
    for rec in pers["records"]:
        start = int(rec["setup"], 16)
        ev, end = walk_setup(exe, start)
        row = {"player_type": rec["player_type"], "name": rec["name"], "setup": rec["setup"], "end": h(end)}
        vals = {}
        for k, e in enumerate(ev):
            if e[0] == "write" and e[2] in arr:
                vals.setdefault(arr[e[2]], []).append(e[3])
                sites.setdefault(e[2], []).append(e[1])
        for a, n, _, _ in ARRAYS:
            v = vals.get(n)
            if n == "research_list":
                # Two writes only where a random bit picks between them: call 0x440696; test al,1; jne.
                if len(v) == 2:
                    i = next(k for k, e in enumerate(ev) if e[0] == "write" and e[2] == a)
                    pat = [(e[0], e[2]) for e in ev[i - 3:i]]
                    if pat != [("call", RANDOM), ("jump", "test al,1"), ("jump", "jne")] or \
                            ev[i + 1][:3:2] != ("jump", "jmp"):
                        raise ValueError("0x%x: two research lists without the random choice" % start)
                    row["research_list"] = {"random bit 0 (0x440696 & 1) = 0": h(v[0]), "random bit 0 = 1": h(v[1])}
                elif len(v) == 1:
                    row["research_list"] = h(v[0]) if v[0] else None
                else:
                    raise ValueError("0x%x: research list written %d times" % (start, len(v)))
            elif v is None:
                row[n] = None            # the setup does not write it
            elif len(v) == 1:
                row[n] = h(v[0]) if n == "worker_mask" else v[0]
            else:
                raise ValueError("0x%x: %s written %d times" % (start, n, len(v)))
        calls = [e for e in ev if e[0] == "call"]
        m = [e for e in calls if e[2] == SET_MINISTERS]
        if len(m) != 1 or m[0][3][0] != "player":
            raise ValueError("0x%x: not one minister list call" % start)
        row["minister_list"] = h(m[0][3][1])
        row["clear_slots_first"] = m[0][3][2]
        o = [e for e in calls if e[2] == OPENING_SCRIPT]
        if len(o) != 1 or o[0][3] != ["player"]:
            raise ValueError("0x%x: not one opening script call" % start)
        own = [e for e in ev if e[0] == "write" and e[2] == 0x4B56C4]
        if own:
            # Senator Bob: call 0x440696; test al,1; jne -> own script when the bit is 1 and the race is 0-6.
            i = ev.index(m[0])
            if [(e[0], e[2]) for e in ev[i + 1:i + 4]] != [("call", RANDOM), ("jump", "test al,1"), ("jump", "jne")]:
                raise ValueError("0x%x: own script without the random choice" % start)
            flags = sorted((e[1], e[3]) for e in ev if e[0] == "write" and e[2] == 0x4B56FC)
            if [f[1] for f in flags] != [1, 0] or [e[2] for e in ev if e[0] == "cmp"] != [7]:
                raise ValueError("0x%x: own script flag writes changed" % start)
            row["opening"] = {"random bit 0 (0x440696 & 1) = 0": "race script (0x417774)",
                              "random bit 0 = 1": {"race 0-6 (player +0x2)": "own script %s: 0x4b56c4 = script, "
                                                   "0x4b56fc = 1" % h(own[0][3] & 0xFFFFFFFF),
                                                   "any other race": "no script: 0x4b56fc = 0"}}
        else:
            row["opening"] = "race script (0x417774)"
        known = set(arr) | {0x4B56C4, 0x4B56FC}
        for e in ev:
            if e[0] == "write" and e[2] not in known:
                raise ValueError("0x%x writes an array not listed: 0x%x" % (e[1], e[2]))
            if e[0] == "call" and e[2] not in (SET_MINISTERS, OPENING_SCRIPT, RANDOM):
                raise ValueError("0x%x calls a routine not listed: 0x%x" % (e[1], e[2]))
        rows.append(row)
    arrays = []
    for a, n, where, what in ARRAYS:
        found = refs(exe, a, a + 4 * PLAYERS)
        if any(v != a for _, v, _, _ in found):
            raise ValueError("%s: a reference into the middle of the array" % n)
        setup_sites = set(sites.get(a, []))
        entry = {"name": n, "address": h(a), "element": "int32 x 7, index = player number", "where": where,
                 "holds": what,
                 "setup_writes": [h(i) for i, _, _, _ in found if i in setup_sites],
                 "other_writes": [[h(i), h(routine_of(exe, i)), f] for i, _, k, f in found
                                  if k == "write" and i not in setup_sites],
                 "reads": [[h(i), h(routine_of(exe, i)), f] for i, _, k, f in found if k == "read"],
                 "address_taken": [[h(i), h(routine_of(exe, i)), f] for i, _, k, f in found if k == "address"]}
        if setup_sites - {i for i, _, _, _ in found}:
            raise ValueError("%s: a setup write the scan did not find" % n)
        if a == 0x470C30:
            entry["file_values"] = dwords(exe, a, PLAYERS)
        arrays.append(entry)
    return {
        "title": "Personality setup: the constants each setup routine stores, per player",
        "address": "instruction constants in the five setup routines (personality table +0x4)",
        "element": "one row per personality; the arrays are indexed by player number (ebx x 4)",
        "index": ["player type - 3"],
        "readers": [["0x412146", "0x4120a4", "call d[ebx+0x46]: the setup of the record copied to the player",
                     "new game 0x4418b2, when each computer player's record is made (the loop 0x41214f, over players of type 3 or more, finds none yet, .364794); again after a load (0x4387a1), when a human player's place becomes a computer player's (0x43827f, 0x410556) and when a player's personality changes (0x415076)"]],
        "spec": "F33.16 Setup .364794; F33.1 .291722; F33.2 .294953; F33.15 .303382; personality table .88488",
        "note": ["Each setup routine was walked instruction by instruction to its ret 4; it writes only the "
                 "arrays listed, calls only 0x412de5 (minister slots from the list; third argument 1 = clear "
                 "each slot first), 0x417774 (race opening script) and the random generator 0x440696.",
                 "null = the setup does not write that array: it keeps the value it had, which is 0 in a new game (0x41214f) "
                 "and the old personality's value after a change of personality. Only research_list differs: the two "
                 "setups with null there write 0 (0x4117c4, 0x411cb1), no research list."],
        "arrays": arrays,
        "rows": rows,
    }


MINISTERS = 0x470B88             # 6 entries of 16 bytes, up to the order table
MINISTER_ORDER = 0x470BE8        # 6 dwords, up to the list override 0x470c00
PHASES = ["score", "orders", "follow_up"]


def calls_of(exe, target):
    """Addresses of every E8 call of target in the code section."""
    va, _, raw, rsize = exe.secs[0]
    d = exe.data
    return [va + o - raw for o in range(raw, raw + rsize - 5)
            if d[o] == 0xE8 and va + o - raw + 5 + struct.unpack_from("<i", d, o + 1)[0] == target]


def dword_hits(exe, lo, hi):
    """Exe addresses of every dword, in any section, whose value is in lo..hi-1."""
    out = []
    for va, _, raw, rsize in exe.secs:
        d = exe.data
        for o in range(raw, raw + rsize - 3):
            if lo <= struct.unpack_from("<I", d, o)[0] < hi:
                out.append(va + o - raw)
    return out


def ministers(exe, names):
    # 0x412de5(player, list, clear): entry address = list[i].id x 16 + table, fields +4, +8, +0xc copied.
    check_bytes(exe, 0x412E07, bytes.fromhex("8b450c8b3cf0c1e70481c7") + a32(MINISTERS), "minister table reader")
    check_bytes(exe, 0x412E29, bytes.fromhex("8b450c8a44f0048843018bc688038b47048943028b47088943068b470c89430a4683fe067c"),
                "minister slot fill")
    if MINISTERS + 16 * 6 != MINISTER_ORDER:
        raise ValueError("minister table does not end at the order table")
    recs = []
    for i in range(6):
        d = dwords(exe, MINISTERS + 16 * i, 4, signed=False)
        if d[0] != i:
            raise ValueError("minister entry %d has id %d" % (i, d[0]))
        recs.append({"id": d[0], "name": names[("minister", i)], "score": h(d[1]), "orders": h(d[2]),
                     "follow_up": h(d[3])})
    return {
        "title": "Minister table: the three routines of each of the six ministers",
        "address": h(MINISTERS),
        "element": "16-byte entries of 4 dwords: +0x0 id, +0x4 score, +0x8 orders, +0xc follow_up",
        "shape": [6, 4],
        "index": ["minister id 0-5, taken from a weight list entry (minister_weight_lists)"],
        "readers": [["0x412e10", "0x412de5", "list[i].id x 16 + 0x470b88, i = 0-5 (0x412e0a, 0x412e0d)",
                     "copies +0x4, +0x8, +0xc to the minister slot i of the player (player +0x5a + 0x56 x i: "
                     "+0x2 score, +0x6 orders, +0xa follow_up); slot +0x0 = i, slot +0x1 = the list's weight byte"]],
        "spec": "Computer personalities .88396; F33.9 to F33.14 (.302473, .303941, .305243, .305974, .308430, "
                ".311612); save layout minister slot .511431",
        "note": ["The id field +0x0 is never read: the slot number written to the slot is the position in "
                 "the weight list, and every list holds ids 0-5 in order.",
                 "Names are those of the Minister Stats debug dialog columns (rewrite/data/names.tsv minister)."],
        "records": recs,
    }


def minister_order(exe, names):
    check_bytes(exe, 0x412F04, bytes.fromhex("33db6b049d") + a32(MINISTER_ORDER) + bytes.fromhex("5603c683c018"),
                "minister order reader")
    check_bytes(exe, 0x412F35, bytes.fromhex("4383fb067c"), "minister order loop")
    check_bytes(exe, 0x412EF8, bytes.fromhex("69f75e02000081c6") + a32(0x4ED54E), "minister slot base")
    order = dwords(exe, MINISTER_ORDER, 6)
    if sorted(order) != list(range(6)):
        raise ValueError("minister order is not a permutation of 0-5")
    phase_calls = []
    for c in calls_of(exe, 0x412EEF):
        b = exe.read(c - 3, 3)
        if b[0] != 0x6A or b[2] != 0x53:
            raise ValueError("0x%x: phase runner call without push phase; push ebx" % c)
        phase_calls.append([h(c), h(routine_of(exe, c)), PHASES[b[1]]])
    per = {}
    for c, r, p in phase_calls:
        per.setdefault(r, []).append(p)
    if any(v != PHASES for v in per.values()) or len(per) != 5:
        raise ValueError("phase runner calls are not score, orders, follow_up in each of five routines")
    return {
        "title": "Minister order: the order in which the six ministers run in each phase",
        "address": h(MINISTER_ORDER),
        "element": "int32 x 6: minister slot number",
        "shape": [6],
        "index": ["step 0-5 of the phase runner"],
        "readers": [["0x412f06", "0x412eef", "d[step x 4 + 0x470be8] x 0x56 + player +0x5a (0x412efe adds "
                     "player +0x42, 0x412f10 adds 0x18)",
                     "phase 0 calls slot +0x2 (score), 1 slot +0x6 (orders), 2 slot +0xa (follow_up), each with "
                     "(player, slot address); any other phase calls nothing"]],
        "spec": "F33.6 .297342",
        "note": ["The phase runner is called three times, with phases 0, 1 and 2 in that order, by each of the "
                 "five per-turn routines (phase_calls)."],
        "values": order,
        "names": [names[("minister", i)] for i in order],
        "phase_calls": phase_calls,
    }


# Weight lists: address -> (personality, when it is used). The conditions are checked by their bytes below.
WEIGHT_LISTS = {
    0x4707B4: ("Senator Bob", "setup; each turn while credits (player +0xc) are 1,000 or less"),
    0x4707E4: ("Senator Bob", "each turn while credits are above 1,000"),
    0x4708B0: ("William the Cool", "setup; each turn while credits are 1,000 or less and the enemy mask 0x4b5330 is 0"),
    0x4708E0: ("William the Cool", "each turn while credits are 1,000 or less and the enemy mask is not 0"),
    0x470910: ("William the Cool", "each turn while credits are above 1,000"),
    0x470940: ("Psycho Psusie", "setup only (the one call that clears the slots first)"),
    0x470A04: ("Spyder the Spoiler", "setup; every turn"),
    0x470AE0: ("Techademus", "setup; every turn"),
}


def minister_weight_lists(exe, names, setup):
    # The two routines that choose by credits: cmp d[player +0xc],1000; jle.
    credit = bytes.fromhex("8b450869d02f010000813c55") + a32(0x4ED518) + bytes.fromhex("e80300007e0f")
    check_bytes(exe, 0x411423, credit, "Senator Bob's weights: credits above 1,000")
    check_bytes(exe, 0x4117FA, credit, "William's weights: credits above 1,000")
    check_bytes(exe, 0x41181F, bytes.fromhex("833c85") + a32(0x4B5330) + bytes.fromhex("00740f"),
                "William's weights: enemy mask")
    chooser = {0x411420: ("0x411668", "0x411652"), 0x4117F7: ("0x41196e", "0x411957")}
    for r, (c, _) in chooser.items():
        if [h(x) for x in calls_of(exe, r)] != [c]:
            raise ValueError("0x%x: callers changed" % r)
    sites = {}
    for c in calls_of(exe, SET_MINISTERS):
        b = exe.read(c - 8, 8)
        if b[0] != 0x6A or b[2] != 0x68 or b[7] not in (0x50, 0x53):
            raise ValueError("0x%x: minister list call without push clear; push list; push player" % c)
        lst = struct.unpack_from("<I", b, 3)[0]
        r = routine_of(exe, c)
        via = " (called at %s in %s)" % chooser[r] if r in chooser else ""
        sites.setdefault(lst, []).append([h(c - 6), h(r), "push 0x%x; clear = %d%s" % (lst, b[1], via)])
    if set(sites) != set(WEIGHT_LISTS):
        raise ValueError("weight lists pushed: %s" % sorted(h(x) for x in sites))
    setup_lists = {int(r["minister_list"], 16): r["name"].rstrip(".") for r in setup["rows"]}
    lists = []
    for a in sorted(WEIGHT_LISTS):
        d = dwords(exe, a, 12)
        if d[0::2] != list(range(6)):
            raise ValueError("list 0x%x ids %s" % (a, d[0::2]))
        if any(not 0 <= w <= 127 for w in d[1::2]):
            raise ValueError("list 0x%x: a weight outside a signed byte" % a)
        who, when = WEIGHT_LISTS[a]
        if (a in setup_lists) != when.startswith("setup") or setup_lists.get(a, who) != who:
            raise ValueError("list 0x%x: setup use does not match" % a)
        lists.append({"address": h(a), "personality": who, "used": when, "ids": d[0::2], "weights": d[1::2],
                      "sum": sum(d[1::2]), "pushed_at": sites[a]})
    return {
        "title": "Minister weight lists: the six ministers with their weights, per personality and situation",
        "address": "eight lists: " + ", ".join(h(a) for a in sorted(WEIGHT_LISTS)),
        "element": "6 pairs of dwords: +0x0 minister id, +0x4 weight (only its low byte is read)",
        "shape": [8, 6, 2],
        "index": ["list", "slot position 0-5 = minister id (" +
                  ", ".join("%d %s" % (i, names[("minister", i)]) for i in range(6)) + ")"],
        "readers": [["0x412e0a", "0x412de5", "d[list + 8 x i]: minister id -> minister table entry", "i = 0-5"],
                    ["0x412e2c", "0x412de5", "b[list + 8 x i + 4]: weight -> slot byte +0x1", "i = 0-5"]],
        "spec": "Personality settings table .88488; F33.5 .296520; William's turn .360058; Psusie's turn .361463; Spyder's turn .362799; Techademus's turn .363763; "
                "F33.16 Setup .364794",
        "note": ["Every call of 0x412de5 in the exe pushes one of these eight lists (pushed_at: the push "
                 "instruction, its routine, the clear argument).",
                 "The weights of a list do not always sum to 100 (sum)."],
        "lists": lists,
    }


RESEARCH_LIST = 0x4B5218         # per-player pointer to the list in use
OVERRIDE_LIST = 0x470C00
TECH_TABLE = 0x498BE4            # 40-byte records: word +0 = players who know it, word +2 = players who may research it


def tech_list(exe, names, addr):
    """A research list: dwords of technology numbers up to a 0."""
    out = []
    while True:
        v = dwords(exe, addr + 4 * len(out), 1)[0]
        if v == 0:
            break
        if ("tech", v) not in names or v in out or len(out) > 40:
            raise ValueError("research list 0x%x: entry %d is not a new technology number" % (addr, v))
        out.append(v)
    return out


def research_lists(exe, names, setup):
    # 0x41983b(player): the list pointer of the player, then each entry until a 0:
    # the first technology whose word +2 has the player's bit is started (0x4197d4).
    check_bytes(exe, 0x419875, bytes.fromhex("833c95") + a32(RESEARCH_LIST) + bytes.fromhex("0074388b0495") +
                a32(RESEARCH_LIST) + bytes.fromhex("eb2a8bcabb01000000d3e38b088d0c890fbf0ccd") + a32(TECH_TABLE + 2) +
                bytes.fromhex("23d9740dff3052e8"), "research list reader")
    check_bytes(exe, 0x4198AF, bytes.fromhex("83c00483380075d1"), "research list step and end test")
    if [h(c) for c in calls_of(exe, 0x41983B)] != ["0x419ef7"]:
        raise ValueError("research choice 0x41983b: callers changed")
    where = {}
    for r in setup["rows"]:
        v = r["research_list"]
        name = r["name"].rstrip(".")
        if isinstance(v, dict):
            for cond, a in v.items():
                where[a] = (name, "setup " + r["setup"] + ", " + cond)
        elif v:
            where[v] = (name, "setup " + r["setup"])
    lists = []
    for a in sorted(where):
        ids = tech_list(exe, names, int(a, 16))
        lists.append({"address": h(int(a, 16)), "personality": where[a][0], "chosen": where[a][1],
                      "count": len(ids), "end": h(int(a, 16) + 4 * len(ids) + 4),
                      "technologies": ids, "names": [names[("tech", t)] for t in ids]})
    return {
        "title": "Research lists: the technologies a personality researches first, in order",
        "address": "four lists: " + ", ".join(l["address"] for l in lists),
        "element": "int32 technology numbers, ended by a 0",
        "shape": [4, "variable"],
        "index": ["list", "position (first researchable entry wins)"],
        "readers": [
            ["0x419875", "0x41983b", "d[player x 4 + 0x4b5218]: the list pointer; 0 = no list",
             "Tech minister's research choice (called at 0x419ef7 in the orders 0x419eb9)"],
            ["0x419891", "0x41983b", "d[pointer], pointer += 4 until d[pointer] = 0 (0x4198b2)",
             "starts the first technology whose word +0x2 (0x498be6 + 40 x number) has the player's bit: "
             "0x4197d4(player, number)"],
        ],
        "spec": "F33.1 .291722; F33.16 Setup .364794",
        "note": ["The pointer 0x4b5218 is set by the personality's setup (personality_setup); William the Cool "
                 "and Psycho Psusie get 0. Each per-turn routine swaps in the override list for the turn "
                 "(research_list_override).",
                 "end = the address after the list's 0; each list ends where the next table starts."],
        "lists": lists,
    }


def research_list_override(exe, names):
    # 0x415084(player) returns 0x470c00 or 0.
    check_bytes(exe, 0x41510C, bytes.fromhex("837dfc00741b8bcbb801000000d3e00fbf15") + a32(TECH_TABLE + 40 * 6) +
                bytes.fromhex("23c27507b8") + a32(OVERRIDE_LIST) + bytes.fromhex("eb0233c0"), "override list choice")
    check_bytes(exe, 0x4150B0, bytes.fromhex("66833c41fc743a"), "task-force slot word = 0xfffc")
    check_bytes(exe, 0x4150E8, bytes.fromhex("0fbe490783f9047509"), "unit byte +7 = 4")
    after = bytes.fromhex("89049d") + a32(RESEARCH_LIST) + bytes.fromhex("833c9d") + a32(RESEARCH_LIST) + \
        bytes.fromhex("00750789349d") + a32(RESEARCH_LIST)
    uses = []
    for c in calls_of(exe, 0x415084):
        check_bytes(exe, c + 5, after, "override list stored after the call")
        uses.append([h(c), h(routine_of(exe, c)),
                     "0x4b5218[player] = result; when 0, the saved pointer (esi) is put back at once"])
    if len(uses) != 5:
        raise ValueError("override list: %d calls, expected the five per-turn routines" % len(uses))
    ids = tech_list(exe, names, OVERRIDE_LIST)
    return {
        "title": "Research list override: the list a personality uses for the turn while it wants Shockwave Projector",
        "address": h(OVERRIDE_LIST),
        "element": "int32 technology numbers, ended by a 0",
        "shape": [len(ids)],
        "index": ["position (first researchable entry wins)"],
        "readers": [["0x415126", "0x415084", "mov eax,0x470c00: the routine returns the list's address or 0",
                     "returned when one of the player's 8 task forces has a slot word 0xfffc (task force +0x24 "
                     "+ 2 x slot, 16 slots; -4 = an empty slot asking for unit class 4, Sea Transport) or a unit "
                     "(pointer +0x44 + 4 x slot) whose class byte +0x7 is 4, and the "
                     "player's bit is not in technology 6's word +0x0 (0x498cd4: Shockwave Projector not known)"]],
        "spec": "F33.1 .291722",
        "note": ["Each per-turn routine saves 0x4b5218[player] at its start, stores this routine's result "
                 "(uses), and puts the saved pointer back at its end (personality_setup, research_list "
                 "other_writes).",
                 "The list is then read like any research list (research_lists readers)."],
        "technologies": ids,
        "names": [names[("tech", t)] for t in ids],
        "end": h(OVERRIDE_LIST + 4 * len(ids) + 4),
        "uses": uses,
    }


BOB_SCRIPT = 0x470814            # 13 entries, up to William's first weight list 0x4708b0
RACE_SCRIPTS = 0x475AA4          # 12 scripts, 264 entries, up to the address table
SCRIPT_ADDRESSES = 0x476704      # 12 dwords, up to the choice table
SCRIPT_CHOICE = 0x476734         # 12 dwords per race
ZERO_BARS = 0x4768E4             # 4 zero dwords the runner copies for operation 2
SCRIPT_POINTER, SCRIPT_INDEX, SCRIPT_RUNNING = 0x4B56C4, 0x4B56E0, 0x4B56FC
RUNNER, CHOOSER = 0x417800, 0x417774
ENTRY = 12
OPS = ["start a building", "add workers", "set production bars", "queue a unit", "Expand task force",
       "new task force", "start research", "set the tax level", "Skirineen trade", "buy a mercenary",
       "end of turn", "end of script"]
# Argument bytes each operation reads (checked against the runner's code); operation 2 reads up to four pairs.
OP_BYTES = {0: {1, 2, 3}, 1: {1, 2}, 2: {1, 2, 3}, 3: {1, 2}, 4: {2, 3}, 5: {2}, 6: {2}, 7: {2}, 8: {2, 3},
            9: {2}, 10: set(), 11: set()}
FARMS, MINES = (4, 5, 6), (7, 8, 9)
# Expand purposes: code -> (building type, purpose) in 0x4771a8 / 0x4771b4, and the words used for them.
EXPAND = {0: "housing", 1: "farm for food", 2: "farm for wood", 3: "mine for iron", 4: "Nuclear Plant for energy",
          5: "mine for endurium"}
EXPAND_BYTES = {0: (1, -1), 1: (4, 12), 2: (4, 13), 3: (7, 3), 4: (10, 15), 5: (7, 4)}


def sbytes(exe, addr, n):
    return list(struct.unpack("<%db" % n, exe.read(addr, n)))


def bar_name(names, code):
    return names[("bar", code)].split(":")[0]


def site_purpose(btype, purpose):
    """What the purpose byte of operation 0 means to the square score (F33.8)."""
    if btype in FARMS:
        return "wood" if purpose == 13 else "food"
    if btype in MINES:
        return "endurium" if purpose == 4 else "iron"
    return None


def describe(row, names):
    op, b = row[0], row
    bl = lambda t: "%d %s" % (t, names[("bldg", t)])
    if op == 0:
        p = site_purpose(b[1], b[3])
        return "start building %s for minister %d %s, purpose %d%s" % (
            bl(b[1]), b[2], names[("minister", b[2])], b[3], " (%s)" % p if p else "")
    if op == 1:
        return "add %d workers to the first building %s" % (b[2], bl(b[1]))
    if op == 2:
        pairs = []
        for k in range(2, 10, 2):
            if b[k] == 0:
                break
            pairs.append("bar %d %s = %d" % (b[k], bar_name(names, b[k]), b[k + 1]))
        return "set the bars of the first building %s: %s; its other bars 0" % (bl(b[1]), ", ".join(pairs))
    if op == 3:
        return "queue unit %d %s at the first finished building %s" % (b[2], names[("unit", b[2])], bl(b[1]))
    if op == 4:
        return "Expand task force of the War minister, purpose %d (%s), lowest score %d" % (b[2], EXPAND[b[2]], b[3])
    if op == 5:
        return "new task force of kind %d" % b[2]
    if op == 6:
        return "start researching technology %d %s" % (b[2], names[("tech", b[2])])
    if op == 7:
        return "set the tax level to %d" % b[2]
    if op == 8:
        return "Skirineen trade of resource %d %s: %s %d" % (b[2], names[("res", b[2])],
                                                             "buy" if b[3] >= 0 else "sell", abs(b[3]))
    if op == 9:
        return "buy mercenary %d" % b[2]
    return OPS[op]


def read_script(exe, names, addr):
    """Entries from addr up to and including the first that ends the script (operation 11 or outside 0-11)."""
    rows = []
    while True:
        r = sbytes(exe, addr + ENTRY * len(rows), ENTRY)
        if not 0 <= r[0] <= 11 or len(rows) > 60:
            raise ValueError("script 0x%x: entry %d has operation %d" % (addr, len(rows), r[0]))
        used = set(OP_BYTES[r[0]])
        if r[0] == 2:                      # pairs b2/b3 ... b8/b9 up to a type of 0
            k = 2
            while k < 10 and r[k] != 0:
                used |= {k, k + 1}
                k += 2
        extra = [k for k in range(1, ENTRY) if k not in used and r[k] != 0]
        if extra:
            raise ValueError("script 0x%x entry %d: bytes %s are set but not read" % (addr, len(rows), extra))
        rows.append(r)
        if r[0] == 11:
            return rows


def script_object(exe, names, addr):
    rows = read_script(exe, names, addr)
    return {"address": h(addr), "entries": len(rows), "last_entry": h(addr + ENTRY * (len(rows) - 1)),
            "end": h(addr + ENTRY * len(rows)),
            "turns": sum(1 for r in rows if r[0] == 10) + 1,
            "rows": [[h(addr + ENTRY * i), r, describe(r, names)] for i, r in enumerate(rows)]}


def opening_script_runner(exe, names):
    # Dispatch: esi = d[player x 4 + 0x4b56c4]; movsx eax,b[esi]; cmp eax,0xb; ja end; jmp d[eax*4 + table].
    check_bytes(exe, 0x417825, bytes.fromhex("8b349d") + a32(SCRIPT_POINTER) + bytes.fromhex("0fbe0683f80b0f87cc030000ff2485") +
                a32(0x41783F), "script runner dispatch")
    cases = dwords(exe, 0x41783F, 12, signed=False)
    if cases != sorted(cases) or cases[0] != 0x41783F + 48:
        raise ValueError("script runner jump table changed")
    check_bytes(exe, 0x417C0D, bytes.fromhex("833c9d") + a32(SCRIPT_RUNNING) + bytes.fromhex("00740a83049d") +
                a32(SCRIPT_POINTER) + bytes.fromhex("0c"), "script runner step of 12 bytes")
    check_bytes(exe, 0x4179E1, bytes.fromhex("5657be") + a32(ZERO_BARS) + bytes.fromhex("8d7dccb904000000f3a5"),
                "operation 2 zero bars")
    check_bytes(exe, 0x417A18, bytes.fromhex("83c7020fbe443e028945e00fbe443e038945dc837de000740583ff087cc0"),
                "operation 2 pair loop: step 2, up to four pairs")
    if dwords(exe, ZERO_BARS, 4) != [0, 0, 0, 0]:
        raise ValueError("0x4768e4 is not four zero dwords")
    # Which argument bytes each case reads: movsx r,b[esi+n], cmp b[esi+n],0 and (operation 2) b[esi+edi+n].
    ends = cases[1:] + [0x417C0D]
    ops = []
    for op, (lo, hi) in enumerate(zip(cases, ends)):
        code = exe.read(lo, hi - lo)
        got = {m[0] for m in re.findall(rb"\x0f\xbe[\x46\x56](.)", code, re.S)}
        got |= {m[0] for m in re.findall(rb"\x80\x7e(.)\x00", code, re.S)}
        got |= {m[0] for m in re.findall(rb"\x0f\xbe\x44\x3e(.)", code, re.S)}
        if got != OP_BYTES[op]:
            raise ValueError("operation %d reads bytes %s, expected %s" % (op, sorted(got), sorted(OP_BYTES[op])))
        ops.append({"op": op, "does": OPS[op], "case": h(lo), "argument_bytes": sorted(got)})
    args = {0: "b1 building type, b2 minister, b3 purpose for the site finder 0x4176bd",
            1: "b1 building type, b2 number of workers",
            2: "b1 building type, then up to four pairs (bar code, value) in b2-b9, ended by a bar code of 0 "
               "(read as b[esi+edi+2], b[esi+edi+3], edi = 0, 2, 4, 6)",
            3: "b1 building type, b2 unit type", 4: "b2 purpose code, b3 lowest score (0x41bc04(player, 1, b2, b3))",
            5: "b2 task-force kind (0x41cec4(player, -1, -1, 0, b2, 100))", 6: "b2 technology", 7: "b2 tax level",
            8: "b2 resource, b3 amount: 0 or more buys, negative sells", 9: "b2 mercenary", 10: "none", 11: "none"}
    for o in ops:
        o["arguments"] = args[o["op"]]
    calls = [[h(c), h(routine_of(exe, c))] for c in calls_of(exe, RUNNER)]
    if len(calls) != 5:
        raise ValueError("script runner: %d calls, expected the five per-turn routines" % len(calls))
    state = []
    for a, name, what in ((SCRIPT_POINTER, "script_pointer", "address of the player's current script entry"),
                          (SCRIPT_INDEX, "script_index", "index of the race script chosen (0-11)"),
                          (SCRIPT_RUNNING, "script_running", "1 while the player's opening script runs; not saved: "
                                                             "the load clears it (0x4381ed) and then runs every computer player's setup again (0x4387a1), "
                                                             "which chooses a script anew (0x417774, or Senator Bob's own, 0x41162c) and starts it at its first step (.89100)")):
        found = refs(exe, a, a + 4 * PLAYERS)
        if any(v != a for _, v, _, _ in found):
            raise ValueError("%s: a reference into the middle of the array" % name)
        state.append({"name": name, "address": h(a), "element": "int32 x 7, index = player number", "holds": what,
                      "writes": [[h(i), h(routine_of(exe, i)), f] for i, _, k, f in found if k == "write"],
                      "reads": [[h(i), h(routine_of(exe, i)), f] for i, _, k, f in found if k == "read"],
                      "address_taken": [[h(i), h(routine_of(exe, i)), f] for i, _, k, f in found if k == "address"]})
    return {
        "title": "Opening script operations: what the runner does with each 12-byte script entry",
        "address": "runner 0x417800, jump table 0x41783f (12 cases)",
        "element": "script entry = 12 signed bytes: b0 operation, b1-b9 arguments, b10-b11 never read",
        "shape": [12],
        "index": ["operation 0-11 (b0; a value outside 0-11 ends the script like 11: unsigned compare at 0x41782f)"],
        "readers": [["0x417825", "0x417800", "esi = d[player x 4 + 0x4b56c4]: the current entry",
                     "while 0x4b56fc[player] is not 0 and no end of turn was met"],
                    ["0x41782c", "0x417800", "movsx eax,b[esi]; jmp d[eax x 4 + 0x41783f]", "the operation"],
                    ["0x417c17", "0x417800", "add d[player x 4 + 0x4b56c4],0xc",
                     "next entry, only while the script is still running (0x4b56fc not 0)"]],
        "spec": "F33.16 Opening script runner .366860",
        "note": ["The argument bytes of each operation were taken from the instructions of its case "
                 "(argument_bytes) and every script entry was checked to have 0 in the bytes its operation "
                 "does not read.",
                 "The runner is called once a turn by each of the five per-turn routines (calls).",
                 "state: the three per-player arrays of a running script (uninitialised data), with every "
                 "instruction that holds their address."],
        "operations": ops,
        "calls": calls,
        "state": state,
    }


def opening_scripts(exe, names):
    for code, (t, p) in EXPAND_BYTES.items():
        if (struct.unpack("<h", exe.read(0x4771A8 + 2 * code, 2))[0],
                struct.unpack("<h", exe.read(0x4771B4 + 2 * code, 2))[0]) != (t, p):
            raise ValueError("Expand purpose %d is not building %d, purpose %d" % (code, t, p))
    # Senator Bob's own script: mov d[ebx*4+0x4b56c4],0x470814 in his setup (walked in personality_setup).
    check_bytes(exe, 0x411637, bytes.fromhex("c7049d") + a32(SCRIPT_POINTER) + a32(BOB_SCRIPT), "Senator Bob's script")
    bob = script_object(exe, names, BOB_SCRIPT)
    if bob["end"] != "0x4708b0":
        raise ValueError("Senator Bob's script does not end at 0x4708b0")
    # 0x417774: index = d[race x 48 + 0x476734 + 4 x (random % 12)]; script = d[index x 4 + 0x476704].
    check_bytes(exe, 0x41778B, bytes.fromhex("69c32f0100000fbe04450ed54e0083f8077d54c7049d") + a32(SCRIPT_RUNNING) +
                bytes.fromhex("01000000e8"), "race script choice: race 0-6")
    check_bytes(exe, 0x4177AE, bytes.fromhex("b90c00000033d2f7f169c32f0100000fbe04450ed54e0003c08d04408d04c5") +
                a32(SCRIPT_CHOICE) + bytes.fromhex("8b049089049d") + a32(SCRIPT_INDEX) + bytes.fromhex("8b049d") +
                a32(SCRIPT_INDEX) + bytes.fromhex("8b0485") + a32(SCRIPT_ADDRESSES) + bytes.fromhex("89049d") +
                a32(SCRIPT_POINTER), "race script choice")
    ptrs = dwords(exe, SCRIPT_ADDRESSES, 12, signed=False)
    if SCRIPT_ADDRESSES + 48 != SCRIPT_CHOICE or ptrs[0] != RACE_SCRIPTS:
        raise ValueError("script address table changed")
    scripts = []
    for i, a in enumerate(ptrs):
        s = script_object(exe, names, a)
        nxt = ptrs[i + 1] if i < 11 else SCRIPT_ADDRESSES
        if int(s["end"], 16) != nxt:
            raise ValueError("script %d does not end where the next one starts" % i)
        scripts.append(dict(index=i, **s))
    choice = [dwords(exe, SCRIPT_CHOICE + 48 * r, 12) for r in range(9)]
    if SCRIPT_CHOICE + 48 * 9 != ZERO_BARS or any(not 0 <= v < 12 for row in choice for v in row):
        raise ValueError("script choice table changed")
    inner = [hex(x) for x in dword_hits(exe, SCRIPT_CHOICE + 1, ZERO_BARS)]
    if inner:
        raise ValueError("an address inside the choice table is held at %s" % inner)
    for s in scripts:
        s["chosen"] = {names[("race", r)]: "%d in 12" % choice[r].count(s["index"])
                       for r in range(7) if s["index"] in choice[r]}
    calls = [[h(c), h(routine_of(exe, c))] for c in calls_of(exe, CHOOSER)]
    if len(calls) != 5:
        raise ValueError("race script choice: %d calls, expected the five setups" % len(calls))
    return {
        "bob": {
            "title": "Senator Bob's own opening script",
            "address": h(BOB_SCRIPT),
            "element": "12-byte entries (opening_script_operations), ended by an entry with operation 11",
            "shape": [bob["entries"], 12],
            "index": ["entry"],
            "readers": [["0x411637", "0x4115ba", "mov d[player x 4 + 0x4b56c4],0x470814",
                         "Senator Bob's setup, when random bit 0 is 1 and the race is 0-6 (personality_setup); "
                         "then read entry by entry by the runner 0x417800"]],
            "spec": "F33.16 Senator Bob's own opening script .369182; choice .365891",
            "note": ["rows: [entry address, the 12 bytes, what the entry does]."],
            "entries": bob["entries"], "turns": bob["turns"], "end": bob["end"], "rows": bob["rows"],
        },
        "addresses": {
            "title": "Race opening scripts: the 12 script addresses",
            "address": h(SCRIPT_ADDRESSES),
            "element": "uint32 x 12: address of a script's first entry",
            "shape": [12],
            "index": ["script index 0-11 (a value of the choice table, kept in 0x4b56e0[player])"],
            "readers": [["0x4177e2", "0x417774", "d[index x 4 + 0x476704] -> 0x4b56c4[player]",
                         "the race script choice, called by the five setups (calls)"]],
            "spec": "F33.16 Opening script choice .365891; Race opening scripts .371133",
            "note": ["The scripts lie one after another from 0x475aa4; the last entry of the last script is "
                     "0x4766f8 and the table follows it."],
            "values": [h(p) for p in ptrs],
            "calls": calls,
        },
        "choice": {
            "title": "Race opening script choice: 12 script indexes per race",
            "address": h(SCRIPT_CHOICE),
            "element": "int32, 12 per race",
            "shape": [9, 12],
            "index": ["race 0-6 (player +0x2); rows 7 and 8 lie in the table's block but cannot be reached",
                      "random number % 12 (0x4177a9 call 0x440696, 0x4177b5 div)"],
            "readers": [["0x4177ca", "0x417774", "lea eax,[race x 48 + 0x476734]; 0x4177d1 mov eax,d[eax + 4 x (random % 12)]",
                         "only for a race of 0-6 (0x417781 jl, 0x417799 cmp 7, jge): otherwise 0x4b56fc[player] = 0 "
                         "and no script runs"]],
            "spec": "F33.16 Opening script choice .365891",
            "note": ["Rows 7 and 8 (0x476884, 0x4768b4) repeat the Human row and the Cyth row; the code never "
                     "indexes them, because the race is held to 0-6 and nothing in the exe (code or data) holds an "
                     "address in 0x476735-0x4768e3 (scanned).",
                     "rows: one per row of the table, in address order; race: the race number the row is read for "
                     "(its address is 0x476734 + 48 x race), 7 and 8 for the two rows no race reaches; race_name: "
                     "its name (rewrite/data/names.tsv race), null for rows 7 and 8; script_indexes: the 12 entries."],
            "rows": [{"race": r, "race_name": names[("race", r)] if r < 7 else None,
                      "address": h(SCRIPT_CHOICE + 48 * r), "script_indexes": choice[r]} for r in range(9)],
        },
        "scripts": {
            "title": "Race opening scripts 0-11",
            "address": "%s to %s (264 entries)" % (h(RACE_SCRIPTS), h(SCRIPT_ADDRESSES - ENTRY)),
            "element": "12-byte entries (opening_script_operations), each script ended by an entry with operation 11",
            "shape": [12, "variable", 12],
            "index": ["script index 0-11", "entry"],
            "readers": [["0x417825", "0x417800", "esi = d[player x 4 + 0x4b56c4], stepped by 12",
                         "the runner; the pointer is set from the address table by 0x417774"]],
            "spec": "F33.16 Race opening scripts .371133, scripts 0-11 .371897 to .375268, .375596",
            "note": ["rows: [entry address, the 12 bytes, what the entry does]. chosen: how many of a race's 12 "
                     "choice entries name the script."],
            "scripts": scripts,
        },
    }


# ---- Step 6 (session 80): the other tables of the session 79 inventory ----
TF_KIND_NAMES = 0x476FA0         # 16 string pointers (strings.json pointer_tables): the task-force kind names


def cstr(exe, a):
    out = b""
    while exe.read(a + len(out), 1) != b"\0":
        out += exe.read(a + len(out), 1)
    return out.decode("cp1252")


def tf_kinds(exe):
    return [cstr(exe, p) for p in dwords(exe, TF_KIND_NAMES, 16, signed=False)]


BUILD_UP_RUNNER, BUILD_UP_PICK, BUILD_UP_START = 0x4163B4, 0x41483C, 0x41634E
ONE_STEP = 0x470CDC              # one step and its end entry, up to the variable 0x470ce4
ENEMY_MASK = 0x4B5330
# address, the next table, personality, when it is run
BUILD_UP = [
    (0x470770, 0x47079C, "Senator Bob", "the one-step list gives nothing and the enemy mask 0x4b5330 is 0"),
    (0x47079C, 0x4707B4, "Senator Bob", "the one-step list gives nothing and the enemy mask is not 0"),
    (0x470970, 0x470994, "Psycho Psusie", "the enemy mask is 0 (no one-step list)"),
    (0x470994, 0x4709B0, "Psycho Psusie", "the enemy mask is not 0 (no one-step list)"),
    (0x4709D4, 0x470A04, "Spyder the Spoiler", "the one-step list gives nothing"),
    (0x470AA0, 0x470ACC, "Techademus", "the one-step list gives nothing and Techademus knows neither technology 25 nor 29"),
    (0x470ACC, 0x470AE0, "Techademus", "the one-step list gives nothing and Techademus knows technology 25 or 29 "
                                       "(after declaring war, 0x41447d)"),
]
BU_FORMS = {
    "b8": ("address", "mov eax,a"), "bf": ("address", "mov edi,a"), "be": ("address", "mov esi,a"),
    "c605": ("write", "mov b[a],imm8"), "81c0": ("base", "add eax,a"), "8b04c5": ("base", "mov eax,d[eax*8+a]"),
}
STEP_KINDS = {0: "end", 2: "building", 3: "unit", 4: "task force", 5: "skip"}


def step_text(names, kinds, b):
    k, t, m, c = b
    if k == 0:
        return "end"
    if k == 2:
        return "building: %d x %s, owner %s" % (c, names[("bldg", t)], names[("minister", m)])
    if k == 3:
        return "unit: %d x %s" % (c, names[("unit", t)])
    if k == 4:
        return "task force: %d x %s" % (c, kinds[t])
    if k == 5:
        return "skip"
    return "kind %d: not a step kind, the run ends" % k


def read_steps(exe, names, kinds, addr, end):
    """Follow the runner from addr: [address, [kind, type, minister, count], text] up to the end entry
    or a kind the runner does not know. Rows at or after end (the next table) are 'read on' rows."""
    own, on = [], []
    a = addr
    while True:
        b = list(sbytes(exe, a, 4))
        row = [h(a), b, step_text(names, kinds, b)]
        (own if a < end else on).append(row)
        if b[0] not in (2, 3, 4, 5):
            return own, on
        if a >= end and not (b[0] == 3 and b[3] <= 0):
            raise ValueError("list 0x%x reads on into a live step at 0x%x" % (addr, a))
        a += 4
        if len(own) + len(on) > 40:
            raise ValueError("list 0x%x does not end" % addr)


def build_up(exe, names, T):
    kinds = tf_kinds(exe)
    # The runner 0x4163b4(player, list): kind byte, then the loop tail.
    check_bytes(exe, 0x4163E1, bytes.fromhex("8a032c02741dfec80f849d010000fec80f8455020000fec80f8498020000e98f020000"),
                "build-up runner: kind 2 building, 3 unit, 4 task force, 5 skip, other")
    check_bytes(exe, 0x416693, bytes.fromhex("33c0eb1283c30485db7409803b000f853afdffff8bc3"),
                "build-up runner: other kind returns 0; next entry +4; a 0 list or a 0 kind ends")
    check_bytes(exe, 0x416381, bytes.fromhex("0fbe4602508d45cc500fbe46015057e8"), "building start: minister byte +2, type byte +1")
    body = exe.read(BUILD_UP_RUNNER, 0x4166B2 - BUILD_UP_RUNNER)
    if body[-3:] != b"\xc2\x08\x00":
        raise ValueError("build-up runner does not end at 0x4166b2")
    field = {1: [], 3: []}
    for m in re.finditer(rb"\x0f\xbe[\x43\x4b\x53\x5b\x73\x7b]([\x00-\x7f])", body):
        if m.group(1)[0] not in field:
            raise ValueError("build-up runner reads entry +%d at 0x%x" % (m.group(1)[0], BUILD_UP_RUNNER + m.start()))
        field[m.group(1)[0]].append(h(BUILD_UP_RUNNER + m.start()))
    if [h(c) for c in calls_of(exe, BUILD_UP_RUNNER)] != ["0x41174d", "0x411c3f", "0x411e1c", "0x412043"]:
        raise ValueError("build-up runner: callers changed")
    if [h(c) for c in calls_of(exe, BUILD_UP_PICK)] != ["0x41172c", "0x411e0c", "0x411f74"]:
        raise ValueError("one-step list picker: callers changed")
    if [h(c) for c in calls_of(exe, BUILD_UP_START)] != ["0x416439", "0x416500", "0x416547"]:
        raise ValueError("building start 0x41634e: callers changed")
    # The four choices, by their bytes.
    mask = bytes.fromhex("833c9d") + a32(ENEMY_MASK) + bytes.fromhex("007407")
    check_bytes(exe, 0x41172C, bytes.fromhex("e80b31000085c07516") + mask + b"\xb8" + a32(0x47079C) + bytes.fromhex("eb05b8") +
                a32(0x470770) + bytes.fromhex("5053e8"), "Senator Bob's list choice")
    check_bytes(exe, 0x411BC1, mask + b"\xbf" + a32(0x470994) + bytes.fromhex("eb05bf") + a32(0x470970), "Psusie's list choice")
    check_bytes(exe, 0x411C3D, bytes.fromhex("5753e8"), "Psusie's runner call: push edi; push ebx")
    check_bytes(exe, 0x411E0C, bytes.fromhex("e82b2a000085c07505b8") + a32(0x4709D4) + bytes.fromhex("5053e8"), "Spyder's list choice")
    know = lambda t: bytes.fromhex("8bcbb801000000d3e00fbf15") + a32(TECH_TABLE + 40 * t) + bytes.fromhex("23c2")
    check_bytes(exe, 0x411F74, bytes.fromhex("e8c32800008bf885ff7544bf") + a32(0x470AA0) + know(25) + bytes.fromhex("7514") +
                know(29) + bytes.fromhex("741768") + a32(0x4B4D60) + bytes.fromhex("53e8a2f4ffff5053e8bf240000bf") +
                a32(0x470ACC), "Techademus's list choice")
    check_bytes(exe, 0x412041, bytes.fromhex("5753e8"), "Techademus's runner call: push edi; push ebx")
    chosen = {0x47079C: ["0x41173f", "0x411652"], 0x470770: ["0x411746", "0x411652"], 0x470994: ["0x411bcb", "0x411b81"],
              0x470970: ["0x411bd2", "0x411b81"], 0x4709D4: ["0x411e15", "0x411d33"], 0x470AA0: ["0x411f7f", "0x411f14"],
              0x470ACC: ["0x411fbe", "0x411f14"]}
    # Every instruction holding an address inside the lists.
    lo, hi = BUILD_UP[0][0], BUILD_UP[-1][1]
    spans = [(a, e) for a, e, _, _ in BUILD_UP] + [(ONE_STEP, ONE_STEP + 8)]
    inside = lambda v: any(a <= v < e for a, e in spans)
    found = sorted(r for a, e in spans for r in span_refs(exe, a, e, "build-up lists", BU_FORMS))
    other = []
    for i, v, k, f in found:
        if v in chosen:
            if [h(i), h(routine_of(exe, i))] != chosen[v] or k != "address":
                raise ValueError("list 0x%x: reference at 0x%x not expected" % (v, i))
        elif k == "base":
            other.append([h(i), h(routine_of(exe, i)), f.replace(",a", ",%s" % h(v)).replace("+a", "+%s" % h(v))])
        elif not ONE_STEP <= v < ONE_STEP + 8:
            raise ValueError("reference to 0x%x at 0x%x" % (v, i))
    if sorted(v for _, v, _, _ in found if v in chosen) != sorted(chosen):
        raise ValueError("build-up lists: not every list is referenced exactly once")
    if [o[0] for o in other] != ["0x4120cf", "0x436395"]:
        raise ValueError("build-up lists: other references %s" % other)
    # Each list starts where the table before it ends.
    before = {int(l["end"], 16) for l in T["research_lists"]["lists"]} | {a + 48 for a in WEIGHT_LISTS} | {e for _, e, _, _ in BUILD_UP}
    after = {int(l["address"], 16) for l in T["research_lists"]["lists"]} | set(WEIGHT_LISTS) | {a for a, _, _, _ in BUILD_UP}
    lists = []
    for a, e, who, when in BUILD_UP:
        if a not in before or e not in after:
            raise ValueError("list 0x%x-0x%x does not lie between two known tables" % (a, e))
        own, on = read_steps(exe, names, kinds, a, e)
        if (e - a) != 4 * len(own):
            raise ValueError("list 0x%x: %d own entries for %d bytes" % (a, len(own), e - a))
        d = {"address": h(a), "personality": who, "run_when": when, "chosen_at": chosen[a], "next_table": h(e),
             "end_entry": own[-1][0] if own[-1][1][0] == 0 else None, "steps": own}
        if on:
            d["reads_on"] = on
            d["reads_on_note"] = ("no end entry of its own: the runner reads on into the next table; " +
                                  ("its first dword is 0 (minister id 0 of the weight list), which ends the run"
                                   if on[0][1][0] == 0 else
                                   "a unit step with count 0 is always met and skipped; a kind the runner does "
                                   "not know ends the run (it returns 0)"))
        lists.append(d)
    return {
        "title": "Build-up lists: the buildings, units and task forces a personality brings itself up to, in order",
        "address": "seven lists: " + ", ".join(h(a) for a, _, _, _ in BUILD_UP),
        "element": "4-byte steps of signed bytes: +0x0 kind, +0x1 type (building type, unit type or task-force "
                   "kind), +0x2 minister (building steps only), +0x3 count",
        "shape": [7, "variable", 4],
        "index": ["list", "step, in the order run"],
        "kinds": {str(k): v for k, v in STEP_KINDS.items()},
        "readers": [
            ["0x4163e1", "0x4163b4", "b[entry]: kind; entry += 4 (0x416697) until the kind is 0 (0x41669e)",
             "2 building, 3 unit, 4 task force, 5 skip; any other kind returns 0 (0x416693); a list address of 0 "
             "runs nothing (0x41669a)"],
            [", ".join(field[1]), "0x4163b4", "movsx b[entry +0x1]: type",
             "building steps: 21 (0x416408) and 4 (0x416449) have their own tests; the counts are "
             "0x4b54a0[type] finished + 0x4b5590[type] under construction (buildings), 0x4b552c[type] owned + "
             "0x4b561c[type] queued (units), 0x4b5680[kind] (task forces)"],
            [", ".join(field[3]), "0x4163b4", "movsx b[entry +0x3]: count", "the step is met when the counted "
             "number is at least this (signed compare); the runner goes on to the next step only when the finished "
             "buildings or the owned units alone reach it (0x416553-0x416564, 0x41661a-0x41662b): when it is reached "
             "only with those under way, the run ends for this turn (.355010); a task-force step makes what is missing and the "
             "run always goes on (0x41664c-0x416697)"],
            ["0x416363, 0x41638a", "0x41634e", "movsx b[entry +0x1]: type", "cost (0x4295cd) and start "
             "(0x416039) of a building step; called at 0x416439, 0x416500 and 0x416547 with the entry"],
            ["0x416381", "0x41634e", "movsx b[entry +0x2]: minister", "the minister that owns the started "
             "building; the runner itself never reads +0x2"],
        ],
        "spec": "F33.16 build-up script .355010; Psusie's turn .361463; Spyder's turn .362799; Techademus's turn "
                ".363763; task-force kinds .302196",
        "note": ["The runner is called once a turn by four per-turn routines (0x41174d Senator Bob, 0x411c3f "
                 "Psycho Psusie, 0x411e1c Spyder, 0x412043 Techademus); William the Cool has no build-up list.",
                 "Each list's address is held by exactly one instruction (chosen_at: instruction, routine); "
                 "no data in the exe holds an address inside a list.",
                 "Two other instructions hold an address inside Techademus's lists; both are readers of the "
                 "personality table that index from a base below it (personalities): other_references.",
                 "Task-force kind names are the strings of the pointer table 0x476fa0 (strings.json).",
                 "A Farm step's count is not read (0x416449 branch); a unit step's minister byte is 0."],
        "other_references": other,
        "task_force_kind_names": kinds,
        "lists": lists,
    }


def build_up_one_step(exe, names):
    kinds = tf_kinds(exe)
    check_bytes(exe, 0x414848, bytes.fromhex("33f6"), "one-step picker: result 0")
    patch = lambda t, m, tail: (b"\xbe" + a32(ONE_STEP) + b"\xc6\x05" + a32(ONE_STEP + 1) + bytes([t]) +
                                b"\xc6\x05" + a32(ONE_STEP + 2) + bytes([m]) + bytes.fromhex(tail))
    check_bytes(exe, 0x4148CE, bytes.fromhex("e8bcfdffff85c07515") + patch(4, 5, "eb52"), "one-step list: Farm for Labor")
    check_bytes(exe, 0x4148EC, b"\x68" + a32(0x4B4D60) + bytes.fromhex("53e875feffff85c07415") + patch(21, 5, "eb2e"),
                "one-step list: Museum for Labor")
    check_bytes(exe, 0x414910, bytes.fromhex("69c32f01000066833c45") + a32(0x4ED656) + bytes.fromhex("17740a53e8c0feffff85c07413") +
                patch(23, 2, "8bc6"), "one-step list: Shipyard for Gov.")
    check_bytes(exe, 0x414888, bytes.fromhex("66833c45") + a32(0x4B8726) + bytes.fromhex("00750233ff85ff7453"),
                "one-step list: no Farm for a race whose word 0x4b8726 is 0")
    file_bytes = list(sbytes(exe, ONE_STEP, 8))
    if file_bytes[0] != 2 or file_bytes[3] != 1 or file_bytes[4:] != [0, 0, 0, 0]:
        raise ValueError("one-step list in the file: %s" % file_bytes)
    cases = []
    for at, t, m, cond in [
        ("0x4148d7", 4, 5, "the race's word 0x4b8726 + 2 x race is not 0, the food shortfall max(0, (0x4b4cec + 99) "
                           "/ 100 - 0x4b4d0c) is above 0 and 0x41468f(player, 12, shortfall, min(credits, 25), "
                           "list 0x4b4d60) returns 0"),
        ("0x4148fb", 21, 5, "else 0x41476c(player, list 0x4b4d60) returns non-zero"),
        ("0x41492b", 23, 2, "else the Gov. minister's wish (player +0x14a, word) is 23, or 0x4147e7(player) returns non-zero"),
    ]:
        b = [file_bytes[0], t, m, file_bytes[3]]
        cases.append({"at": at, "writes": {h(ONE_STEP + 1): t, h(ONE_STEP + 2): m}, "step": b,
                      "text": step_text(names, kinds, b), "when": cond})
    return {
        "title": "One-step build-up list: the list the picker patches for an urgent Farm, Museum or Shipyard",
        "address": h(ONE_STEP),
        "element": "one 4-byte step (kind, type, minister, count) and its end entry (a 0 dword)",
        "shape": [2, 4],
        "index": ["entry 0 = the step, entry 1 = the end entry"],
        "readers": [
            ["0x4148d7, 0x4148fb, 0x41492b", "0x41483c", "mov esi,0x470cdc: the routine returns the list's address, or 0 "
             "(0x414848) when no case applies", "called at 0x41172c (Senator Bob), 0x411e0c (Spyder) and 0x411f74 "
             "(Techademus); a non-zero result is run by 0x4163b4 in place of the personality's own list"],
            ["0x4148dc, 0x414900, 0x414930", "0x41483c", "mov b[0x470cdd],imm8: writes the type byte", "4, 21, 23"],
            ["0x4148e3, 0x414907, 0x414937", "0x41483c", "mov b[0x470cde],imm8: writes the minister byte", "5, 5, 2"],
        ],
        "spec": "F33.16 build-up script .355010",
        "note": ["The kind byte (2, building) and the count byte (1) are never written: they are the file's values. "
                 "The type and minister bytes in the file (file_values) are the Shipyard case's and are "
                 "overwritten before every use.",
                 "The first case that applies wins (cases, in the code's order).",
                 "The dword after the end entry, 0x470ce4, is a variable (not_tables)."],
        "file_values": [[h(ONE_STEP), file_bytes[:4], step_text(names, kinds, file_bytes[:4])],
                        [h(ONE_STEP + 4), file_bytes[4:], "end"]],
        "cases": cases,
    }


BLDG_TABLE, UNIT_TABLE = 0x4979A4, 0x498540     # 40-byte and 24-byte records
SITE_DISTANCES = 0x470C4C        # 36 dwords, from the 7 dwords of 0x470c30 up to the one-step list 0x470cdc
T6_FORMS = {
    "6b04b5": ("read", "imul eax,d[esi*4+a],imm8"), "68": ("address", "push a"), "be": ("address", "mov esi,a"),
    "8b0485": ("read", "mov eax,d[eax*4+a]"), "ff3485": ("read", "push d[eax*4+a]"),
    "8b1485": ("read", "mov edx,d[eax*4+a]"), "8b0c85": ("read", "mov ecx,d[eax*4+a]"),
    "833c85": ("read", "cmp d[eax*4+a],imm8"), "8b05": ("read", "mov eax,d[a]"),
    "0fbf04c5": ("read", "movsx eax,w[eax*8+a]"), "8b14c5": ("read", "mov edx,d[eax*8+a]"),
}


_FIXUPS = {}


def fixups(exe):
    """Every address the exe's base relocation table marks as holding a 32-bit address (type 3, HIGHLOW)."""
    if id(exe) not in _FIXUPS:
        d = exe.data
        pe = struct.unpack_from("<I", d, 0x3C)[0]
        rva, size = struct.unpack_from("<II", d, pe + 24 + 96 + 5 * 8)
        o, out = exe.off(exe.base + rva), set()
        stop = o + size
        while o < stop:
            page, block = struct.unpack_from("<II", d, o)
            if block == 0:
                break
            for e in struct.unpack_from("<%dH" % ((block - 8) // 2), d, o + 8):
                if e >> 12 == 3:
                    out.add(exe.base + page + (e & 0xFFF))
                elif e >> 12 != 0:
                    raise ValueError("relocation type %d" % (e >> 12))
            o += block
        _FIXUPS[id(exe)] = out
    return _FIXUPS[id(exe)]


LOOKALIKES = {}                  # what -> addresses of byte patterns that read as an address in the table but are none


def span_refs(exe, lo, hi, what, forms=None):
    """Every instruction holding an address in lo..hi-1: [(instruction, address, kind, form)].

    An address is a dword the relocation table lists (fixups). One held by data stops the script, and so
    does one in an instruction form not in forms. Other dwords with such a value are byte patterns inside
    other instructions, texts or numbers; their addresses are kept in LOOKALIKES."""
    forms = forms or T6_FORMS
    fx = fixups(exe)
    code_va, _, raw, code_size = exe.secs[0]
    found, stray = [], []
    for x in dword_hits(exe, lo, hi):
        if x not in fx:
            LOOKALIKES.setdefault(what, []).append(h(x))
            continue
        if not code_va <= x < code_va + code_size:
            stray.append(h(x))
            continue
        v = struct.unpack("<I", exe.read(x, 4))[0]
        for p in sorted(forms, key=len, reverse=True):
            pb = bytes.fromhex(p)
            if exe.read(x - len(pb), len(pb)) == pb:
                found.append((x - len(pb), v, forms[p][0], forms[p][1]))
                break
        else:
            raise ValueError("%s: address 0x%x at 0x%x in an unknown instruction form %s" % (what, v, x, exe.read(x - 4, 4).hex()))
    if stray:
        raise ValueError("%s: an address inside it is stored as data at %s" % (what, stray))
    return found


def expect_refs(found, want, what):
    got = [[h(i), h(v)] for i, v, _, _ in found]
    if got != want:
        raise ValueError("%s: references %s, expected %s" % (what, got, want))


def families(exe, names):
    """family number -> the names of its building types (building table byte +0x7)."""
    fam = {}
    for t in range(35):
        fam.setdefault(sbytes(exe, BLDG_TABLE + 40 * t + 7, 1)[0], []).append(names[("bldg", t)])
    return fam


def site_distances(exe, names):
    check_bytes(exe, 0x412FB8, bytes.fromhex("8b45fc8b3485") + a32(0x478418), "square score: square = order list[rank] in esi")
    check_bytes(exe, 0x41305B, bytes.fromhex("8b55ec83fa0e0f873e040000ff2495") + a32(0x41306E), "square score: family switch")
    targets = dwords(exe, 0x41306E, 15, signed=False)
    default = 0x41305B + 12 + 0x43E
    if default != 0x4134A5:
        raise ValueError("square score: default case")
    starts = sorted(set(targets))
    fam = families(exe, names)
    if max(fam) != 14 or min(fam) != 0:
        raise ValueError("building families are not 0-14")
    found = span_refs(exe, SITE_DISTANCES, SITE_DISTANCES + 144, "site distances")
    readers = []
    for i, v, kind, form in found:
        if v != SITE_DISTANCES or form != "imul eax,d[esi*4+a],imm8" or routine_of(exe, i) != 0x412F75:
            raise ValueError("site distances: reference at 0x%x" % i)
        mul = exe.read(i + 7, 1)[0]
        nxt = exe.read(i + 8, 3)
        sign = {b"\x29\x45\xf8": "-", b"\x01\x45\xf8": "+"}[bytes(nxt)]      # sub / add d[ebp-8],eax
        case = max(s for s in starts if s <= i)
        fams = [f for f in range(15) if targets[f] == case]
        who = "; ".join("family %d (%s)" % (f, ", ".join(fam[f])) for f in fams)
        readers.append([h(i), "0x412f75", "d[square x 4 + 0x470c4c] x %d, %s the square's score" % (
            mul, "added to" if sign == "+" else "taken from"), "case %s: %s" % (h(case), who)])
    if len(readers) != 8:
        raise ValueError("site distances: %d readers" % len(readers))
    v = dwords(exe, SITE_DISTANCES, 36)
    rule = [c + min(r, 5 - r, 2) if not (c == 5 and r in (0, 5)) else 4 for r in range(6) for c in range(6)]
    if v != rule:
        raise ValueError("site distances do not follow column + min(row, 5 - row, 2)")
    return {
        "title": "Site distances: the distance number of each settlement square in the computer players' square score",
        "address": h(SITE_DISTANCES),
        "element": "int32",
        "shape": [6, 6],
        "index": ["row 0-5", "column 0-5 (square = 6 x row + column, as in formula_tables.json placement_order)"],
        "readers": readers,
        "spec": "F33.8 square score .312915",
        "note": ["Every value is column + min(row, 5 - row, 2), except the two corners of column 5, which hold 4 "
                 "(the rule would give 5).",
                 "The family switch 0x413067 (15 cases, jump table 0x41306e) sends families 1, 2 and 3 to cases "
                 "that do not read the table; families 0, 9, 11, 12 and 13 share the default case 0x4134a5.",
                 "The table lies between the 7 dwords of 0x470c30 (personality_setup) and the one-step build-up "
                 "list 0x470cdc."],
        "values": [v[6 * r:6 * r + 6] for r in range(6)],
    }


PERSONALITY_ROLL = 0x4994AC      # reader base: + 56 x computer count + 7 x roll + n (session 138)
PERSONALITY_ROLL_READER = 0x441897


def personality_by_roll(exe, names):
    """The personality type each computer slot gets at a new game, by computer count and the 'AiTeam' roll."""
    check_bytes(exe, 0x4417E3, b"\x68" + a32(0x47FDEF) + bytes.fromhex("6a08e889eeffffa3") + a32(0x4ED4F8),
                "new-game setup: roll 'AiTeam' = random below 8, kept at 0x4ed4f8")
    check_bytes(exe, 0x441881, b"\xa1" + a32(0x4ED4F8) + bytes.fromhex("8bd0c1e0032bc28b55fc8bcac1e2032bd18d14d5")
                + a32(PERSONALITY_ROLL) + bytes.fromhex("8d04028a0418"),
                "new-game setup: type = b[0x4994ac + 56 x count [ebp-4] + 7 x roll + pass ebx]")
    if cstr(exe, 0x47FDEF) != "AiTeam":
        raise ValueError("personality roll: the roll name at 0x47fdef")
    lo, hi = PERSONALITY_ROLL + 56, PERSONALITY_ROLL + 56 * 7
    code, data = holders(exe, PERSONALITY_ROLL, hi)
    if code != [h(PERSONALITY_ROLL_READER + 3)] or data:
        raise ValueError("personality roll: held by %s %s" % (code, data))
    raw = sbytes(exe, lo, hi - lo)
    rows = []
    for n in range(1, 7):
        rolls = []
        for r in range(8):
            v = list(raw[56 * (n - 1) + 7 * r:56 * (n - 1) + 7 * r + 7])
            if not all(FIRST_TYPE <= t <= FIRST_TYPE + 4 for t in v[:n]) or any(v[n:]):
                raise ValueError("personality roll: count %d roll %d holds %s" % (n, r, v))
            rolls.append(v[:n])
        rows.append({"computers": n, "types_by_roll": rolls})
    return {
        "title": "Personality types the computer slots get at a new game, by the number of computers and the roll",
        "address": h(lo),
        "end": h(hi),
        "element": "uint8",
        "index": ["computer count n 1-6 (0x4994ac + 56 n; the 56 bytes for n = 0 are never read)",
                  "roll 0-7: 'AiTeam', a random number below 8 (0x4417ea, kept at 0x4ed4f8); 7 bytes a roll",
                  "pass 0 to n - 1: the n-th slot filled takes entry n (only the first n bytes of a roll are read)"],
        "readers": [[h(PERSONALITY_ROLL_READER), "0x441680 NewGamePlayersAndWorldSetup",
                     "b[0x4994ac + 56 x count + 7 x roll + pass]; the value goes to player +0x1 and 0x4120a4 runs"]],
        "spec": "F33 personality at a new game .639921, personalities .364794",
        "type_names": {str(FIRST_TYPE + k): SPEC_NAMES[k] for k in range(5)},
        "note": ["Each pass gives its type to the slot from 1 up with the lowest route cost from the local player's "
                 "home (route search 0x422f48, mode 3, budget 50, at 0x441815; only costs below 1,000 count). When "
                 "no such slot is left the pass logs 'Bad Controller' (0x4418b9) and the slot keeps type 0x7f.",
                 "One computer never gets Spyder the Spoiler (type 7)."],
        "rows": rows,
    }


WISH_READER, WISH_STORE = 0x419AE0, 0x419AC3
WISHES = 0x4B58F0                # [7 players][6 ministers] dwords: each minister's technology wish
WISH_LISTS = [  # address, minister, end (the next table)
    (0x4768F4, 0, 0x476914), (0x476920, 3, 0x476958), (0x476A0C, 5, 0x476A44), (0x476A44, 4, 0x476A58),
    (0x476AAC, 1, 0x476AF8)]
START_WISHES = 0x476A58          # 6 dwords, up to the string 0x476a70


def minister_wish_lists(exe, names):
    check_bytes(exe, 0x419AF6, bytes.fromhex("8b049685c074248d1c800fbf1cdd") + a32(TECH_TABLE + 2) + bytes.fromhex("85cb740f8d1c800fbf1cdd") +
                a32(TECH_TABLE) + bytes.fromhex("85cb74064283fa247cd550ff750cff7508e896ffffff"), "wish list reader")
    check_bytes(exe, WISH_STORE, bytes.fromhex("558bec8b45088d04408d04c5") + a32(WISHES) + bytes.fromhex("8b550c8b4d10890c905dc20c00"),
                "wish store: 0x4b58f0[player][minister]")
    sites = {}
    for c in calls_of(exe, WISH_READER):
        b = exe.read(c - 8, 8)
        if b[0] != 0x68 or b[5] != 0x6A or b[7] not in (0x53, 0x56):
            raise ValueError("0x%x: wish list call without push list; push minister; push player" % c)
        sites[struct.unpack_from("<I", b, 1)[0]] = (c, b[6])
    if sorted(sites) != [a for a, _, _ in WISH_LISTS]:
        raise ValueError("wish lists pushed: %s" % sorted(h(x) for x in sites))
    lists = []
    for a, minister, end in WISH_LISTS:
        c, m = sites[a]
        if m != minister:
            raise ValueError("wish list 0x%x is pushed for minister %d" % (a, m))
        ids = []
        while dwords(exe, a + 4 * len(ids), 1)[0] != 0:
            ids.append(dwords(exe, a + 4 * len(ids), 1)[0])
            if ("tech", ids[-1]) not in names or len(ids) >= 36:
                raise ValueError("wish list 0x%x: entry %d" % (a, ids[-1]))
        if a + 4 * len(ids) + 4 != end:
            raise ValueError("wish list 0x%x ends at 0x%x, not 0x%x" % (a, a + 4 * len(ids) + 4, end))
        expect_refs(span_refs(exe, a, end, "wish list 0x%x" % a), [[h(c - 8), h(a)]], "wish list 0x%x" % a)
        lists.append({"address": h(a), "minister": minister, "minister_name": names[("minister", minister)],
                      "pushed_at": [h(c - 8), h(routine_of(exe, c))], "count": len(ids), "end": h(end),
                      "technologies": ids, "names": [names[("tech", t)] for t in ids],
                      "repeated": sorted({t for t in ids if ids.count(t) > 1})})
    return {
        "title": "Minister wish lists: the technologies each minister asks the Tech minister for, in order",
        "address": "five lists: " + ", ".join(h(a) for a, _, _ in WISH_LISTS),
        "element": "int32 technology numbers, ended by a 0",
        "shape": [5, "variable"],
        "index": ["list (one per minister; the Gov. minister, 2, has none)", "position (the first entry the colony "
                  "may research and does not know wins)"],
        "readers": [
            ["0x419af6", "0x419ae0", "d[list + 4 x i], i = 0-35 (0x419b1c)", "0x419ae0(player, minister, list): a 0 "
             "ends the list with no wish; an entry whose technology word +0x2 (0x498be6 + 40 x number) lacks the "
             "player's bit is passed over; the first other entry whose word +0x0 (0x498be4) lacks the bit is the wish"],
            ["0x419ad9", "0x419ac3", "0x4b58f0[player x 6 + minister] = the wish (0 when the list ran out)",
             "called at 0x419b28 with the reader's result"],
        ],
        "spec": "F33.1 .293153",
        "note": ["Each list is pushed by one instruction, in its minister's orders routine (pushed_at: instruction, "
                 "routine), and no data holds a list's address.",
                 "The reader stops after 36 entries; no list is that long, so each ends at its 0 (end = the "
                 "address after it, where the next table starts).",
                 "Labor's list names Metallurgy twice (repeated)."],
        "lists": lists,
    }


def minister_start_wishes(exe, names):
    check_bytes(exe, 0x419A87, b"\xbb" + a32(WISHES) + b"\xbe" + a32(START_WISHES) + bytes.fromhex("6a546a0068") + a32(0x4B5998) +
                bytes.fromhex("e8ad58040083c40c33d233c08b0c868d3c528d3cfb890c874083f8067cee4283fa077ce6"),
                "starting wishes: 7 players x 6 ministers copied")
    if [h(c) for c in calls_of(exe, 0x419A81)] != ["0x412dde"]:
        raise ValueError("starting wishes 0x419a81: callers changed")
    expect_refs(span_refs(exe, START_WISHES, START_WISHES + 24, "starting wishes"), [["0x419a8c", h(START_WISHES)]], "starting wishes")
    if exe.read(START_WISHES + 24, 5) != b"Tech ":
        raise ValueError("starting wishes do not end at the string 0x476a70")
    v = dwords(exe, START_WISHES, 6)
    return {
        "title": "Starting wishes: each minister's technology wish at a new game",
        "address": h(START_WISHES),
        "element": "int32 technology number",
        "shape": [6],
        "index": ["minister 0-5"],
        "readers": [["0x419aa6", "0x419a81", "d[0x476a58 + 4 x minister] -> 0x4b58f0[player x 6 + minister], "
                     "players 0-6 (0x419ab9), ministers 0-5 (0x419ab3)",
                     "also clears the 0x54 bytes of the turn counters 0x4b5998; called at 0x412dde (0x412dc2, the "
                     "computer players' new-game reset)"]],
        "spec": "F33.1 .293153",
        "note": ["The table ends at the string 0x476a70 (strings.json)."],
        "values": v,
        "names": [names[("tech", t)] for t in v],
        "minister_names": [names[("minister", i)] for i in range(6)],
    }


NEED_BUILDING = 0x4769A0         # 12 dwords, from the bar table 0x476958 up to 0x4769d0
FAMILY_PURPOSE = 0x4769D0        # 15 dwords, up to Labor's wish list 0x476a0c


def commerce_tables(exe, names):
    check_bytes(exe, 0x418344, bytes.fromhex("8b049d") + a32(0x4B57A4) + bytes.fromhex("8b1485") + a32(0x4B5804) + bytes.fromhex("0fbf0c45") +
                a32(0x4B5758) + bytes.fromhex("3bd17d508b0485") + a32(NEED_BUILDING) + bytes.fromhex("85c0743a"),
                "Commerce list: building by resource")
    check_bytes(exe, 0x4183B3, bytes.fromhex("4383fb0c7c8b"), "Commerce list: 12 resources")
    check_bytes(exe, 0x4183EB, bytes.fromhex("8d04920fbe04c5") + a32(BLDG_TABLE + 7) + bytes.fromhex("8b0485") + a32(FAMILY_PURPOSE) +
                bytes.fromhex("83f803751b8b0e8a09bf01000000d3e70fbf0d") + a32(TECH_TABLE + 40 * 15) + bytes.fromhex("23f97405b804000000"),
                "Commerce orders: purpose by family")
    expect_refs(span_refs(exe, NEED_BUILDING, FAMILY_PURPOSE, "building by resource"), [["0x41835e", h(NEED_BUILDING)]], "building by resource")
    expect_refs(span_refs(exe, FAMILY_PURPOSE, 0x476A0C, "purpose by family"), [["0x4183f6", h(FAMILY_PURPOSE)]], "purpose by family")
    fam = families(exe, names)
    need = dwords(exe, NEED_BUILDING, 12)
    purpose = dwords(exe, FAMILY_PURPOSE, 15)
    fam_of = lambda t: sbytes(exe, BLDG_TABLE + 40 * t + 7, 1)[0]
    reach = sorted({fam_of(t) for t in need if t})
    bar = lambda c: bar_name(names, c) if c else None
    a = {
        "title": "Commerce minister: the building it adds for a resource whose forecast is below the demand",
        "address": h(NEED_BUILDING),
        "element": "int32 building type, 0 = none",
        "shape": [12],
        "index": ["resource 0-11 (11 = energy upkeep, word 11 of the ministers' requests)"],
        "readers": [["0x41835e", routine_of_name(exe, 0x41835E), "d[resource x 4 + 0x4769a0], resource = "
                     "0x4b57a4[i], i = 0-11 in priority order (0x4183b4)",
                     "read when the forecast 0x4b5804[resource] is below the demand word 0x4b5758[resource]; a "
                     "type of 0, or one already on the list (flag [ebp - 0xac + 4 x type]), adds nothing"]],
        "spec": "F33.12 .306613",
        "note": ["The table lies between the bar table 0x476958 (formula_tables.json bar_resource) and "
                 "commerce_purpose_by_family."],
        "values": need,
        "names": [names[("bldg", t)] if t else None for t in need],
        "resource_names": [names[("res", r)] for r in range(12)],
    }
    b = {
        "title": "Commerce minister: the purpose it passes to the site finder, by building family",
        "address": h(FAMILY_PURPOSE),
        "element": "int32 purpose (a bar code for families 1-3), 0 = none",
        "shape": [15],
        "index": ["building family 0-14 (building table byte +0x7)"],
        "readers": [["0x4183f6", "0x4183cc", "d[family x 4 + 0x4769d0], family = b[0x4979ab + 40 x type] of each "
                     "type on the Commerce list 0x4b5834",
                     "a value of 3 becomes 4 when the player's bit is in technology 15's word +0x0 (0x498e3c, "
                     "Endurium Mining); the purpose goes to 0x41372f(player, slot, 0, purpose)"]],
        "spec": "F33.12 .307060; F33.8 square score .312915",
        "note": ["Only the families of the building types in commerce_building_by_resource can be on the list: "
                 "families %s (reachable)." % ", ".join(str(f) for f in reach),
                 "The square score reads a purpose only for families 1 (13 = wood), 2 (4 = endurium) and 7 "
                 "(a side of the territory). The placing routine 0x41372f reads it for every family when the site found is "
                 "poor and the 3 turns of waiting are not over (0x41379a-0x4137c4). A purpose with a case in 0x4137de then "
                 "asks for an Expand task force of its kind (15, energy: kind 4), but only when the site is worth less than "
                 "15, and builds at once if none is made (0x41385a-0x413878); wood with a stock below the limit builds at "
                 "once (0x41380f-0x41381a); a purpose without a case asks for one for housing (0x41383e-0x413857).",
                 "The table has one entry for each of the 15 families and ends at Labor's wish list 0x476a0c."],
        "values": purpose,
        "value_names": [bar(c) for c in purpose],
        "family_buildings": [fam[f] for f in range(15)],
        "reachable": reach,
    }
    return a, b


def routine_of_name(exe, a):
    return h(routine_of(exe, a))


WANTED_TYPES = 0x476B08          # 10 dwords, from the 4 zero dwords of 0x476af8 up to the templates 0x476b30
CLASS_NAMES = {1: "infantry", 2: "artillery", 3: "aircraft", 4: "Sea Transport", 5: "warship", 6: "Command Corps",
               7: "Scout", 8: "Colonizer", 9: "warhead", 10: "fortification"}


def wanted_unit_types(exe, names):
    check_bytes(exe, 0x41D245, bytes.fromhex("66837c5e24007d1b0fbf445e24f7d8ff3485") + a32(WANTED_TYPES) + bytes.fromhex("0fbf460a50e811680000"),
                "task-force strength: wanted slot -> type")
    check_bytes(exe, 0x41D2A6, bytes.fromhex("837c9e440074258b449e440fbe40068d04400fbe04c5") + a32(UNIT_TABLE + 0x11) +
                bytes.fromhex("83f802740dff749e44e83167000003f8eb4166837c5e24007d390fbf445e24f7d88b0485") + a32(WANTED_TYPES) +
                bytes.fromhex("8d04400fbe04c5") + a32(UNIT_TABLE + 0x11) + bytes.fromhex("83f802741b0fbf445e24f7d8ff3485") + a32(WANTED_TYPES) +
                bytes.fromhex("0fbf460a50e866670000"), "task-force strength without ships: wanted slot -> type")
    expect_refs(span_refs(exe, WANTED_TYPES, WANTED_TYPES + 40, "wanted unit types"),
                [["0x41d254", h(WANTED_TYPES)], ["0x41d2e1", h(WANTED_TYPES)], ["0x41d2ff", h(WANTED_TYPES)]], "wanted unit types")
    v = dwords(exe, WANTED_TYPES, 10)
    cls = lambda t: sbytes(exe, UNIT_TABLE + 24 * t + 0xB, 1)[0]
    mv = lambda t: sbytes(exe, UNIT_TABLE + 24 * t + 0x11, 1)[0]
    rows = [{"wanted_class": k, "class_name": CLASS_NAMES.get(k), "unit_type": t, "unit_name": names[("unit", t)],
             "unit_class": cls(t), "move_type": mv(t), "counted_without_ships": mv(t) != 2} for k, t in enumerate(v)]
    return {
        "title": "Wanted unit types: the unit type whose strength stands for a task-force slot still wanting a unit class",
        "address": h(WANTED_TYPES),
        "element": "int32 unit type",
        "shape": [10],
        "index": ["k = the class a slot wants (member word +0x24 + 2 x slot = -k), 0-9"],
        "readers": [
            ["0x41d254", "0x41d20c", "push d[k x 4 + 0x476b08], k = -(member word), slots 0-15 with a negative word",
             "0x423a76(owner word +0xa, type): the strength of a new unit of that type, added to the second sum "
             "(units still wanted)"],
            ["0x41d2e1", "0x41d281", "mov eax,d[k x 4 + 0x476b08]", "the type's move type (unit table byte +0x11) "
             "is tested: 2 (sea) leaves the slot out"],
            ["0x41d2ff", "0x41d281", "push d[k x 4 + 0x476b08]", "0x423a76 as in 0x41d20c, for the types that do "
             "not move by sea"],
        ],
        "spec": "F33.8 .302196 (.484419); F33.15 Attack task forces .326108; save layout members .524476",
        "note": ["The table has no entry for Sea Transport: from k = 4 on the type belongs to the class after k "
                 "(rows: wanted_class against unit_class). A wanted Sea Transport (k = 4) counts as a Shockwave "
                 "Dreadnought, a wanted warship (5) as a Command Corps, and so on.",
                 "k = 10 (fortification) would read the first dword of the task-force templates 0x476b30.",
                 "0x41d281 also leaves out members that move by sea; in a slot holding such a member it goes on to "
                 "the wanted-slot test, which a filled slot (a positive word) fails."],
        "values": v,
        "rows": rows,
    }


TEMPLATES = 0x476B30             # 15 kinds x 16 dwords, up to the substitutes
SUBSTITUTES = 0x476EF0           # 11 classes x 4 dwords, up to the kind-name pointers 0x476fa0
TF_FORMS = {"81c1": ("base", "add ecx,a"), "81c2": ("base", "add edx,a"), "81c3": ("base", "add ebx,a"), "05": ("base", "add eax,a")}


def task_force_tables(exe, names):
    kinds = tf_kinds(exe)
    # Five readers put -template[kind][slot] (the low word) back into a slot; the fill routine reads the dword.
    back = lambda r, idx, modrm, neg, store: (bytes.fromhex("c1e%s0681c%s" % (r, r)) + a32(TEMPLATES) + bytes.fromhex("668b") +
                                              bytes.fromhex(modrm) + bytes.fromhex("66f7") + bytes.fromhex(neg) + bytes.fromhex(store))
    check_bytes(exe, 0x41C064, bytes.fromhex("8b0a") + back("1", "", "0c81", "d9", "66894c4224"), "template reader 0x41c069")
    check_bytes(exe, 0x41C0EE, bytes.fromhex("8b0a") + back("1", "", "0c81", "d9", "66894c4224"), "template reader 0x41c0f3")
    check_bytes(exe, 0x41CCC3, bytes.fromhex("8b18") + back("3", "", "1c93", "db", "66895c5024"), "template reader 0x41ccc8")
    check_bytes(exe, 0x41CD25, bytes.fromhex("8b18") + back("3", "", "1c93", "db", "66895c5024"), "template reader 0x41cd2a")
    check_bytes(exe, 0x450C7A, bytes.fromhex("8b03c1e00605") + a32(TEMPLATES) + bytes.fromhex("668b04b066f7d866894473 24".replace(" ", "")),
                "template reader 0x450c7f")
    check_bytes(exe, 0x41C311, bytes.fromhex("0fbf747b2485f60f8f7201000085f6750f8b03c1e00605") + a32(TEMPLATES) + bytes.fromhex("8b34b8eb02f7de85f60f8455010000"),
                "fill routine: an empty slot takes the template's class")
    check_bytes(exe, 0x41C11F, bytes.fromhex("0fbf445f24f7d88945fc837dfc007e5d33c08b55fcc1e20481c2") + a32(SUBSTITUTES) +
                bytes.fromhex("8b14820fbe4e073bd1753e"), "substitutes reader 0x41c137")
    check_bytes(exe, 0x41C186, bytes.fromhex("4083f8047ca54383fb107c8d"), "substitutes reader 0x41c137: 4 entries, 16 slots")
    check_bytes(exe, 0x41C20B, bytes.fromhex("8bc7c1e00405") + a32(SUBSTITUTES) + bytes.fromhex("8b550c8b04908945f8837df8000f84"),
                "substitutes reader 0x41c210")
    if [h(c) for c in calls_of(exe, 0x41C1F7)] != ["0x41c340"]:
        raise ValueError("unit finder 0x41c1f7: callers changed")
    expect_refs(span_refs(exe, TEMPLATES, SUBSTITUTES, "task-force templates", TF_FORMS),
                [[x, h(TEMPLATES)] for x in ("0x41c069", "0x41c0f3", "0x41c327", "0x41ccc8", "0x41cd2a", "0x450c7f")], "task-force templates")
    expect_refs(span_refs(exe, SUBSTITUTES, TF_KIND_NAMES, "class substitutes", TF_FORMS),
                [["0x41c137", h(SUBSTITUTES)], ["0x41c210", h(SUBSTITUTES)]], "class substitutes")
    if SUBSTITUTES - TEMPLATES != 15 * 64 or TF_KIND_NAMES - SUBSTITUTES != 11 * 16:
        raise ValueError("task-force tables: sizes")
    cname = lambda c: CLASS_NAMES[c] if c else None
    tv = [dwords(exe, TEMPLATES + 64 * k, 16) for k in range(15)]
    if any(not 0 <= c <= 10 for row in tv for c in row):
        raise ValueError("task-force templates: a value that is not a unit class")
    if any(c and not all(row[:i]) for row in tv for i, c in enumerate(row)):
        raise ValueError("task-force templates: a class after an empty slot")
    sv = [dwords(exe, SUBSTITUTES + 16 * c, 4) for c in range(11)]
    if any(not 0 <= c <= 10 for row in sv for c in row):
        raise ValueError("class substitutes: a value that is not a unit class")
    templates = {
        "title": "Task-force templates: the unit class each of a task force's 16 slots wants, by kind",
        "address": h(TEMPLATES),
        "element": "int32 unit class, 0 = the slot is not used",
        "shape": [15, 16],
        "index": ["task-force kind 0-14 (task force dword +0x0)", "member slot 0-15"],
        "readers": [
            ["0x41c327", "0x41c2f8", "d[kind x 64 + 0x476b30 + 4 x slot]", "filling: a slot whose member word "
             "(+0x24 + 2 x slot) is 0 wants the template's class; a negative word wants its own -word; 0 = nothing wanted"],
            ["0x41c069", "0x41c00e", "w[kind x 64 + 0x476b30 + 4 x slot], negated into the member word",
             "a unit leaving its task force: its slot wants the template's class again"],
            ["0x41c0f3", "0x41c0b8", "the same", "the check run before each task-force step and before saving: a "
             "slot whose unit is gone or changed owner"],
            ["0x41ccc8", "0x41cc48", "the same", "task-force upkeep"],
            ["0x41cd2a", "0x41cc48", "the same", "task-force upkeep"],
            ["0x450c7f", routine_of_name(exe, 0x450C7F), "the same", "a member handed to another task force"],
        ],
        "spec": "F33.15 filling task forces .320042; kinds .302196; save layout members .524476",
        "note": ["The five routines that put a class back read only the low word of the dword.",
                 "Kinds 0 (None) and 14 (Suicide) want nothing. The table has no row for kind 15, the last "
                 "name of the kind-name table: it would read the first rows of class_substitutes.",
                 "A filled slot holds the unit's number, so the stored classes are seen only as -class.",
                 "Six places in the exe hold the bytes 69 6e 47 00 (the end of the text 'XenoWinG'), which read as "
                 "0x476e69, an address inside the table; the relocation table lists none of them (lookalikes)."],
        "lookalikes": LOOKALIKES.get("task-force templates", []),
        "kind_names": kinds[:15],
        "values": tv,
        "classes": [[cname(c) for c in row if c] for row in tv],
    }
    substitutes = {
        "title": "Class substitutes: the unit classes a slot wanting a class accepts, in the order tried",
        "address": h(SUBSTITUTES),
        "element": "int32 unit class, 0 = no further substitute",
        "shape": [11, 4],
        "index": ["wanted unit class 0-10", "pass 0-3 (pass 0 is the class itself, except in the fortification row)"],
        "readers": [
            ["0x41c210", "0x41c1f7", "d[class x 16 + 0x476ef0 + 4 x pass]", "0x41c1f7(task force, pass, class), "
             "called at 0x41c340 by the fill routine: the class looked for in this pass; 0 = none; in a pass for class 7 (Scout) "
             "any unit that may spy fits too (0x455cc5, 0x41c23b-0x41c24c)"],
            ["0x41c137", "0x41c110", "d[k x 16 + 0x476ef0 + 4 x i], i = 0-3, k = -(member word) of each of the 16 slots",
             "adding a unit to a task force: it takes the first wanting slot one of whose four classes is the "
             "unit's class (unit byte +0x7)"],
        ],
        "spec": "F33.15 filling task forces .320042",
        "note": ["The table ends at the task-force kind names 0x476fa0 (strings.json pointer_tables).",
                 "No template wants a fortification (class 10), so its row is never used. The fill routine "
                 "writes the debug line 'Bad unit class in FillTaskForce' for a wanted class of 11 or more (0x41c477)."],
        "class_names": [cname(c) for c in range(11)],
        "values": sv,
        "names": [[cname(c) for c in row if c] for row in sv],
    }
    return templates, substitutes


EXPAND_TYPES, EXPAND_PURPOSES = 0x4771A8, 0x4771B4      # 6 words each, up to the string 0x4771c0


def expand_purposes(exe, names):
    check_bytes(exe, 0x41DEF6, bytes.fromhex("0fbf1445") + a32(EXPAND_TYPES) + bytes.fromhex("0fbf0445") + a32(EXPAND_PURPOSES) +
                bytes.fromhex("8d4dfc518d4df851505253e85f50ffff"), "Expand value: type and purpose by code")
    forms = {"0fbf1445": ("read", "movsx edx,w[eax*2+a]"), "0fbf0445": ("read", "movsx eax,w[eax*2+a]")}
    expect_refs(span_refs(exe, EXPAND_TYPES, 0x4771C0, "Expand tables", forms),
                [["0x41def6", h(EXPAND_TYPES)], ["0x41defe", h(EXPAND_PURPOSES)]], "Expand tables")
    if [h(c) for c in calls_of(exe, 0x41DEDD)] != ["0x41e012"]:
        raise ValueError("Expand value 0x41dedd: callers changed")
    if exe.read(0x4771C0, 6) != b"Memory" or exe.read(0x4771A5, 3) != b"\0\0\0":
        raise ValueError("Expand tables: neighbours")
    words = lambda a: list(struct.unpack("<6h", exe.read(a, 12)))
    types, purposes = words(EXPAND_TYPES), words(EXPAND_PURPOSES)
    if {c: (t, p) for c, (t, p) in enumerate(zip(types, purposes))} != EXPAND_BYTES:
        raise ValueError("Expand tables: %s %s" % (types, purposes))
    return {
        "title": "Expand purposes: the building type and site purpose an Expand task force values a territory by",
        "address": "two tables: %s (building types), %s (purposes)" % (h(EXPAND_TYPES), h(EXPAND_PURPOSES)),
        "element": "int16",
        "shape": [2, 6],
        "index": ["table: 0 building type, 1 purpose (a bar code, -1 none)", "Expand purpose code 0-5"],
        "readers": [
            ["0x41def6", "0x41dedd", "movsx w[code x 2 + 0x4771a8]: building type", "0x41dedd(territory, code), called at "
             "0x41e012 (0x41df7a): the type passed to the square score 0x412f75"],
            ["0x41defe", "0x41dedd", "movsx w[code x 2 + 0x4771b4]: purpose", "the purpose passed to the square score"],
        ],
        "spec": "F33.8 Expand task forces .301634; opening script operation 4 .366860",
        "note": ["The tables lie between two strings (0x477176 and 0x4771c0, strings.json).",
                 "The opening scripts' operation 4 names an Expand purpose by the same code (opening_script_operations)."],
        "building_types": types,
        "building_names": [names[("bldg", t)] for t in types],
        "purposes": purposes,
        "purpose_names": [bar_name(names, p) if p >= 0 else None for p in purposes],
        "code_names": [EXPAND[c] for c in range(6)],
    }


REPLY_PICK, REPLY_ROUTINE = 0x415727, 0x415775
DIPLOMACY_VALUE = 0x4B526C       # [7][7] dwords: p's diplomacy value toward q, -1 to 1
SITUATIONS = {35: "insult", 36: "threaten", 37: "brag", 38: "complain"}
# situation received -> (case start, push instruction, table)
REPLY_TABLES = {35: (0x4157B7, 0x415806, 0x475A54), 36: (0x415819, 0x415868, 0x4759C4),
                37: (0x41587B, 0x415914, 0x4759F4), 38: (0x415927, 0x4159C0, 0x475A24)}


def reply_tables(exe, names):
    check_bytes(exe, 0x415799, bytes.fromhex("8b451083e823741648747548 0f84d000000048 0f8475010000e9 17020000".replace(" ", "")),
                "reply routine: situations 35-38")
    if [0x41579F + 2 + 0x16, 0x4157A2 + 2 + 0x75, 0x4157A5 + 6 + 0xD0, 0x4157AC + 6 + 0x175] != [REPLY_TABLES[s][0] for s in range(35, 39)]:
        raise ValueError("reply routine: case addresses")
    check_bytes(exe, 0x41572F, bytes.fromhex("e8") + exe.read(0x415730, 4) + bytes.fromhex("b96400000033d2f7f18b45088bc8c1e0032bc18d0485") +
                a32(DIPLOMACY_VALUE) + bytes.fromhex("8b4d0c8b0c884133c08bf1c1e6048d34332b148685d27e064083f8037ceb83c023"),
                "reply picker: row V + 1, three weights, 35 + i")
    if 0x41572F + 5 + struct.unpack("<i", exe.read(0x415730, 4))[0] != RANDOM:
        raise ValueError("reply picker: not the random routine")
    starts = sorted(v[0] for v in REPLY_TABLES.values()) + [0x4159CE]
    calls = calls_of(exe, REPLY_PICK)
    tables = []
    for s in range(35, 39):
        case, push, table = REPLY_TABLES[s]
        check_bytes(exe, push, b"\x68" + a32(table) + bytes.fromhex("5653e8"), "reply table push for situation %d" % s)
        if not case <= push < starts[starts.index(case) + 1] or push + 7 not in calls:
            raise ValueError("reply table 0x%x is not pushed in the case of situation %d" % (table, s))
        expect_refs(span_refs(exe, table, table + 48, "reply table 0x%x" % table), [[h(push), h(table)]], "reply table 0x%x" % table)
        rows = [dwords(exe, table + 16 * r, 4) for r in range(3)]
        tables.append({"address": h(table), "received": s, "received_name": SITUATIONS[s], "pushed_at": h(push),
                       "weights": rows,
                       "complain_share": [max(0, 99 - sum(r[:3])) for r in rows], "row_sums": [sum(r) for r in rows]})
    if len(calls) != 4:
        raise ValueError("reply picker: %d calls" % len(calls))
    order = sorted(t["address"] for t in tables)
    if [int(a, 16) for a in order] != [0x4759C4 + 48 * i for i in range(4)] or exe.read(0x475A84, 2) == b"\0\0":
        raise ValueError("reply tables are not four tables of 48 bytes up to the string 0x475a84")
    return {
        "title": "Reply tables: the weights of a computer player's answer to a diplomacy message, by the type received",
        "address": "four tables: " + ", ".join(order),
        "element": "int32 weight; rows of 4 (the fourth is never read)",
        "shape": [4, 3, 4],
        "index": ["table = the type received", "row = diplomacy value V + 1 (V = -1, 0, 1, after this message's change)",
                  "column 0-3 = the answer: insult (35), threaten (36), brag (37), complain (38)"],
        "readers": [
            ["0x41575f", "0x415727", "r -= d[table + 16 x (V + 1) + 4 x i], i = 0-2 (0x415767)",
             "0x415727(p, q, table): r = random number mod 100 (0x41572f); the first i at which r is 0 or less "
             "gives answer 35 + i, else 38; V = 0x4b526c[p x 7 + q]"],
            ["0x415806, 0x415868, 0x415914, 0x4159c0", "0x415775", "push table; push q; push p; call 0x415727",
             "one push in each of the cases of situations 35, 36, 37, 38 (0x4157b7, 0x415819, 0x41587b, 0x415927)"],
        ],
        "spec": "F33.16 replies to diplomacy messages .379612",
        "note": ["complain_share = 99 less the first three weights: the chance in 100 of the answer 38. r is 0-99 and an "
                 "answer is taken as soon as r less the weights so far is 0 or less (0x415762), so the first answer has "
                 "one more chance than its weight and the last one less than the stored fourth weight (which nothing "
                 "reads), where the row sums to 100 (row_sums).",
                 "The tables lie between the reaction table (message_reactions, ends 0x4759c4) and the string "
                 "0x475a84 (strings.json)."],
        "answer_names": [SITUATIONS[s] for s in range(35, 39)],
        "tables": tables,
    }


REACTIONS = 0x470F1E             # 7 races x 21 kinds x 0x82 bytes, from the notice table 0x470da4 up to the reply tables
REACT, REACT_KINDS, REACT_ENTRY = 0x415138, 21, 0x82


def message_reactions(exe, names):
    check_bytes(exe, 0x415188, bytes.fromhex("83f8580f87d30100008a80") + a32(0x41519E) + bytes.fromhex("ff2485") + a32(0x4151F7),
                "reaction switch: messages 0-88")
    check_bytes(exe, 0x415364, bytes.fromhex("83fbff746de8") + exe.read(0x41536A, 4) + bytes.fromhex("b96400000033d2f7f13bd7735b69c62f0100000fbe0445") +
                a32(0x4ED50E) + bytes.fromhex("69f8aa0a000069c38200000003f881c7") + a32(REACTIONS) + bytes.fromhex("807f04007433e8") +
                exe.read(0x4153A4, 4) + bytes.fromhex("33d28a57048bca33d2f7f10fbf445706c704b5") + a32(0x4B53C8) +
                bytes.fromhex("01000000ff751cff7518ff751450536a7f56e8"), "reaction: chance, entry, count byte, clip word")
    for c in (0x415369, 0x4153A3):
        if c + 5 + struct.unpack("<i", exe.read(c + 1, 4))[0] != RANDOM:
            raise ValueError("0x%x: not the random routine" % c)
    if 0x4153D1 + 5 + struct.unpack("<i", exe.read(0x4153D2, 4))[0] != 0x42B204:
        raise ValueError("reaction: not the message queue 0x42b204")
    case_of = exe.read(0x41519E, 89)
    jumps = dwords(exe, 0x4151F7, 22, signed=False)
    if max(case_of) != 21 or 0x41519E + 89 != 0x4151F7 or 0x4151F7 + 88 != 0x41524F or jumps[0] != 0x415364:
        raise ValueError("reaction switch tables")
    reactions = []
    for msg in range(89):
        t = jumps[case_of[msg]]
        if t == 0x415364:
            continue
        b = exe.read(t, 12)
        if b[0] != 0xBF:
            raise ValueError("reaction case 0x%x: no mov edi,imm32" % t)
        chance = struct.unpack_from("<i", b, 1)[0]
        if b[5:7] == b"\x33\xdb":
            kind, n = 0, 7
        elif b[5] == 0xBB:
            kind, n = struct.unpack_from("<i", b, 6)[0], 10
        else:
            raise ValueError("reaction case 0x%x: no kind" % t)
        if b[n] not in (0xE9, 0xEB) and t + n != 0x415364:
            raise ValueError("reaction case 0x%x does not go to 0x415364" % t)
        reactions.append({"message": msg, "chance_percent": chance, "kind": kind, "case": h(t)})
    if len(reactions) != 21 or sorted({r["kind"] for r in reactions}) != [0] + list(range(2, 21)):
        raise ValueError("reactions: %d messages, kinds %s" % (len(reactions), sorted({r["kind"] for r in reactions})))
    expect_refs(span_refs(exe, REACTIONS, REACTIONS + 7 * REACT_KINDS * REACT_ENTRY, "reaction table", {"81c7": ("base", "add edi,a")}),
                [["0x415397", h(REACTIONS)]], "reaction table")
    if REACTIONS + 7 * REACT_KINDS * REACT_ENTRY != 0x4759C4 or REACTIONS != 0x470DA4 + 7 * 54:
        raise ValueError("reaction table: neighbours")
    if [h(c) for c in calls_of(exe, REACT)] != ["0x415592"]:
        raise ValueError("reaction routine: callers changed")
    races = []
    for r in range(7):
        rows = []
        for k in range(REACT_KINDS):
            a = REACTIONS + r * REACT_KINDS * REACT_ENTRY + k * REACT_ENTRY
            b = exe.read(a, REACT_ENTRY)
            head = struct.unpack_from("<hBBBB", b, 0)
            clips = list(struct.unpack_from("<62h", b, 6))
            if head[0] != k or head[1:3] != (100, 100) or head[4] != 0 or head[3] > 62 or any(clips[head[3]:]) or not all(clips[:head[3]]):
                raise ValueError("reaction entry 0x%x: %s" % (a, head))
            rows.append([h(a), k, head[3], clips[:head[3]]])
        allc = [c for row in rows for c in row[3]]
        races.append({"race": r, "race_name": names[("race", r)], "address": h(REACTIONS + r * REACT_KINDS * REACT_ENTRY),
                      "lowest_clip": min(allc), "highest_clip": max(allc),
                      "empty_kinds": [row[1] for row in rows if row[2] == 0], "entries": rows})
    return {
        "title": "Message reactions: the video comments a computer player sends on a game message, by race and comment kind",
        "address": h(REACTIONS),
        "element": "0x82-byte entries: +0x0 int16 kind, +0x2 and +0x3 bytes (100 in every entry), +0x4 byte count, +0x5 byte 0, "
                   "+0x6 int16 clip numbers x 62 (0 after the count)",
        "shape": [7, 21, "entry"],
        "index": ["race 0-6 (player byte +0x2)", "comment kind 0-20"],
        "readers": [
            ["0x415397", "0x415138", "entry = race x 0xaaa + kind x 0x82 + 0x470f1e (0x415389, 0x41538f)",
             "reached when the game is not being left (0x4dd918 = 0, 0x41514a), the player's comment flag 0x4b53c8 is 0 (0x415156), the message has a reaction (reactions) and a random number mod 100 (0x415369) is below its chance"],
            ["0x41539d, 0x4153aa", "0x415138", "b[entry +0x4]: count (unsigned)", "0 = no comment and the flag stays clear"],
            ["0x4153b3", "0x415138", "movsx w[entry +0x6 + 2 x (random number mod count)]: clip number", "second draw 0x4153a3; "
             "0x4b53c8[player] = 1, then the message queue 0x42b204(player, 0x7f, kind, clip, and the routine's "
             "arguments 4, 5 and 6)"],
        ],
        "spec": "F33.16 message reactions .377888",
        "note": ["reactions: the switch at 0x415197 (byte table 0x41519e for messages 0-88, jump table 0x4151f7) "
                 "gives each message its chance (mov edi) and comment kind (mov ebx, or xor ebx,ebx for kind 0), "
                 "read here from the instruction bytes; a message above 88 or without a case has no reaction.",
                 "Kind 1 has entries for every race but no message leads to it.",
                 "Entry bytes +0x0 to +0x3 (the kind and two bytes of 100) and +0x5 are never read.",
                 "Clip numbers are plain numbers here; audio_video.json will name them (rewrite plan, file 14).",
                 "entries rows: address, kind, count, clip numbers. The routine is Psusie's message reaction "
                 "(personality table slot +0x14) and is also called at 0x415592, at the end of the other four's "
                 "reaction 0x4153dd.",
                 "The table lies between the diplomatic notice table 0x470da4 (strings.json) and the reply tables.",
                 "The table is 19,110 bytes long, so many byte patterns in the exe read as an address inside it "
                 "(lookalikes: %d places, in other instructions, texts, colours and numbers); the relocation "
                 "table lists only the reader's." % len(LOOKALIKES.get("reaction table", []))],
        "reactions": reactions,
        "races": races,
    }


CP_CODE = (0x411000, 0x41E200)   # the code range of the session 79 inventory (0x411000-0x4113d0 is the Mplayer hook)
OTHER_FILES = ["buildings.csv", "units.csv", "technologies.csv", "races.csv", "formula_tables.json", "setup.json",
               "battle_tables.json", "events.json", "strings.json"]
# Tables of other data files that the computer players' code indexes at a field or a record, not at the base.
OTHER_SPANS = [(0x4979A4, 0x497F1C, "buildings.csv", "building table"), (0x498540, 0x498798, "units.csv", "unit table"),
               (0x498798, 0x498BE4, "units.csv", "unit cost table"),
               (0x498BE4, 0x499184, "technologies.csv", "technology table"), (0x476958, 0x4769A0, "formula_tables.json", "bar_resource"),
               (0x4781BC, 0x4781E8, "formula_tables.json", "skirineen_sale_price"),
               (0x4781E8, 0x478214, "formula_tables.json", "skirineen_purchase_price"),
               (0x498520, 0x498530, "formula_tables.json", "unit_limit_land"),
               (0x498530, 0x498540, "formula_tables.json", "unit_limit_ocean")]


# Addresses of the inventory that lie in no table of a data file: class, what it is, and the bytes that show it.
OUTSIDE = {
    0x470104: ("not a table", "Mplayer hook variable", None),
    0x47010C: ("not a table", "Mplayer hook variable", None),
    0x470110: ("not a table", "Mplayer hook variable (a countdown, 31 in the file)", None),
    0x47FB68: ("not a table", "variable of the world code: the number of territories (a word)", None),
    0x481B0C: ("in no data file yet", "frame record 3 of sprite group 014 (list 0x481adc, 16 bytes a frame): the 64 x 64 picture of "
               "a message box 0x45a5fc, its last argument (UI U8.1, U10.6); for sprite_groups.json",
               struct.pack("<4h", -32, -64, 64, 64)),
    0x481BAC: ("in no data file yet", "frame record 13 of sprite group 014, as 0x481b0c", struct.pack("<4h", -32, -64, 64, 64)),
}


def holders(exe, lo, hi):
    """Addresses of the relocated dwords whose value is in lo..hi-1, split into (code, data)."""
    code_va, _, _, code_size = exe.secs[0]
    hit = [x for x in dword_hits(exe, lo, hi) if x in fixups(exe)]
    return ([h(x) for x in hit if code_va <= x < code_va + code_size],
            [h(x) for x in hit if not code_va <= x < code_va + code_size])


def table_spans(T):
    """(lo, hi, object) for every table of this file."""
    S = [(PERSONALITIES, MINISTERS, "personalities"), (MINISTERS, MINISTER_ORDER, "ministers"),
         (MINISTER_ORDER, OVERRIDE_LIST, "minister_order"), (OVERRIDE_LIST, 0x470C0C, "research_list_override"),
         (0x470C30, SITE_DISTANCES, "personality_setup"), (SITE_DISTANCES, ONE_STEP, "site_distances"),
         (ONE_STEP, ONE_STEP + 8, "build_up_one_step_list"), (BOB_SCRIPT, 0x4708B0, "bob_opening_script"),
         (RACE_SCRIPTS, SCRIPT_ADDRESSES, "race_opening_scripts"), (SCRIPT_ADDRESSES, SCRIPT_CHOICE, "race_script_addresses"),
         (SCRIPT_CHOICE, ZERO_BARS, "race_script_choice"), (REACTIONS, 0x4759C4, "message_reactions"),
         (0x4759C4, 0x475A84, "reply_tables"), (START_WISHES, START_WISHES + 24, "minister_start_wishes"),
         (NEED_BUILDING, FAMILY_PURPOSE, "commerce_building_by_resource"), (FAMILY_PURPOSE, 0x476A0C, "commerce_purpose_by_family"),
         (WANTED_TYPES, TEMPLATES, "wanted_unit_types"), (TEMPLATES, SUBSTITUTES, "task_force_templates"),
         (SUBSTITUTES, TF_KIND_NAMES, "class_substitutes"), (EXPAND_TYPES, 0x4771C0, "expand_purposes"),
         (PERSONALITY_ROLL + 56, PERSONALITY_ROLL + 56 * 7, "personality_by_roll")]
    S += [(a, a + 48, "minister_weight_lists") for a in WEIGHT_LISTS]
    S += [(int(l["address"], 16), int(l["end"], 16), "research_lists") for l in T["research_lists"]["lists"]]
    S += [(a, e, "build_up_lists") for a, e, _, _ in BUILD_UP]
    S += [(a, e, "minister_wish_lists") for a, _, e in WISH_LISTS]
    S.sort()
    for (a, b, n), (c, d, m) in zip(S, S[1:]):
        if b > c:
            raise ValueError("tables %s and %s overlap" % (n, m))
    return S


NOT_TABLES = [   # address, dwords, kind, what
    (0x4705E0, 1, "variable", "set and tested by the Mplayer hook code 0x411000-0x4113d0, which is not computer-player code"),
    (0x4705E4, 1, "variable", "as 0x4705e0"),
    (0x470C0C, 1, "variable", "follows the research list override"),
    (0x470C10, 1, "variable", "follows 0x470c0c"),
    (0x470C14, 7, "debug data", "a value per player, shown and edited only by the Minister Stats debug dialog 5000 "
                                "(control 56; UI U6.6)"),
    (0x470CE4, 1, "variable", "the page of the Minister Stats debug dialog (initial 1)"),
    (0x4768E4, 4, "zero initialiser", "copied by the opening-script runner for operation 2 (opening_script_operations)"),
    (0x476914, 3, "zero initialiser", "three dwords copied one by one at 0x417cc5-0x417cd7"),
    (0x476AF8, 4, "zero initialiser", "copied at 0x41aff6 (mov esi,a) in the War minister's bars routine 0x41afa1"),
    (0x477928, 1, "variable", "initialised variable of the unit-move code"),
]


def not_tables(exe, names):
    rows = []
    for a, n, kind, what in NOT_TABLES:
        v = dwords(exe, a, n)
        if kind == "zero initialiser" and any(v):
            raise ValueError("0x%x is not all zero" % a)
        code, data = holders(exe, a, a + 4 * n)
        if data:
            raise ValueError("0x%x: held by data at %s" % (a, data))
        rows.append({"address": h(a), "dwords": n, "kind": kind, "file_values": v, "what": what, "held_by": code})
    return {
        "title": "Not tables: initialised data the computer players' code refers to that holds no table",
        "address": "ten places, 0x4705e0 to 0x477928",
        "element": "int32",
        "readers": "held_by: every instruction operand the relocation table lists for the place",
        "spec": "none (no rule); UI U6.6 for 0x470c14 and 0x470ce4",
        "note": ["Listed so that a rewrite does not look for tables here: the zero initialisers are local arrays' "
                 "starting values, the variables are globals whose starting value is file_values."],
        "rows": rows,
    }


def cross_references(exe, names, T, data_dir):
    def text(f):
        with open(os.path.join(data_dir, f), encoding="utf-8") as fh:
            return fh.read()
    spans = table_spans(T)
    nt = {(a, a + 4 * n): kind for a, n, kind, _ in NOT_TABLES}
    files = {f: text(f) for f in OTHER_FILES}
    lo, hi = exe.secs[1][0], exe.secs[1][0] + exe.secs[1][3]
    seen = {}
    for x in sorted(fixups(exe)):
        if CP_CODE[0] <= x < CP_CODE[1]:
            v = struct.unpack("<I", exe.read(x, 4))[0]
            if lo <= v < hi:
                seen.setdefault(v, []).append(x)
    rows, counts = [], {}
    for v in sorted(seen):
        own = [n for a, b, n in spans if a <= v < b]
        other = [(f, w) for a, b, f, w in OTHER_SPANS if a <= v < b]
        named = [f for f in OTHER_FILES if re.search(r"\b%s\b" % h(v), files[f])]
        if own:
            cls, where = "this file", own[0]
        elif any(a <= v < b for a, b in nt):
            cls, where = "not a table", "not_tables"
        elif other:
            cls, where = "another data file", "%s (%s)" % other[0]
        elif named:
            cls, where = "another data file", ", ".join(named)
        elif v in OUTSIDE:
            cls, where, expect = OUTSIDE[v]
            if expect is not None:
                check_bytes(exe, v, expect, "inventory address 0x%x" % v)
        else:
            raise ValueError("inventory: 0x%x (held at 0x%x) is in no table, data file or list" % (v, seen[v][0]))
        counts[cls] = counts.get(cls, 0) + 1
        rows.append([h(v), cls, where, len(seen[v]), h(seen[v][0])])
    # The two tables the session 79 inventory names as already in a data file.
    named = []
    for a, b, f, obj, what in [(0x476958, 0x4769A0, "formula_tables.json", "bar_resource", "resource a production bar's output counts as"),
                               (0x470DA4, REACTIONS, "strings.json", None, "string numbers of the computer players' diplomatic notices, "
                                "[7 races][9 kinds][3 variants]")]:
        if h(a) not in files[f]:
            raise ValueError("%s does not hold %s" % (f, h(a)))
        code, data = holders(exe, a, b)
        if data:
            raise ValueError("0x%x: held by data" % a)
        named.append({"address": h(a), "end": h(b), "file": f, "object": obj, "what": what, "held_by": code})
    return {
        "title": "Cross-references: every initialised-data address the computer players' code holds, and where it is recorded",
        "address": "code 0x411000-0x41e200 (the range of the session 79 inventory)",
        "element": "rows: data address, class, where, number of instructions holding it, the first of them",
        "readers": "taken from the exe's base relocation table: each listed dword in the code range whose value lies "
                   "in the file-backed part of the data section (0x470000-0x4b4400)",
        "spec": "F33 (computer players); the tables of other systems are cited in their own data files",
        "note": ["this file = a table of computer_players.json (where = the object); another data file = found by its "
                 "address in that file, or inside a table that file holds; not a table = not_tables.",
                 "in no data file yet: two picture records of the message box, for data file 13 (sprite_groups.json). "
                 "Session 81 placed the other six addresses of this class: the Skirineen prices and the unit limits "
                 "are in formula_tables.json, the two one-character texts in strings.json (one_character_texts), and "
                 "0x498bc4 is the Colonizer's wood cost in the unit cost table (units.csv).",
                 "An address in none of these classes stops the script.",
                 "0x411000-0x4113d0 is the Mplayer hook, not computer-player code; its addresses are the first rows.",
                 "tables_in_other_files: the two tables the computer players' code is the main reader of that an earlier "
                 "data file already holds."],
        "counts": dict(sorted(counts.items())),
        "addresses": len(rows),
        "tables_in_other_files": named,
        "rows": rows,
    }


def build(exe, names, data_dir):
    T = {}
    T["personalities"] = personalities(exe)
    T["personality_setup"] = personality_setup(exe, T["personalities"])
    T["ministers"] = ministers(exe, names)
    T["minister_order"] = minister_order(exe, names)
    T["minister_weight_lists"] = minister_weight_lists(exe, names, T["personality_setup"])
    T["research_lists"] = research_lists(exe, names, T["personality_setup"])
    T["research_list_override"] = research_list_override(exe, names)
    T["opening_script_operations"] = opening_script_runner(exe, names)
    o = opening_scripts(exe, names)
    T["bob_opening_script"] = o["bob"]
    T["race_script_addresses"] = o["addresses"]
    T["race_script_choice"] = o["choice"]
    T["race_opening_scripts"] = o["scripts"]
    T["build_up_lists"] = build_up(exe, names, T)
    T["build_up_one_step_list"] = build_up_one_step(exe, names)
    T["site_distances"] = site_distances(exe, names)
    T["personality_by_roll"] = personality_by_roll(exe, names)
    T["minister_wish_lists"] = minister_wish_lists(exe, names)
    T["minister_start_wishes"] = minister_start_wishes(exe, names)
    T["commerce_building_by_resource"], T["commerce_purpose_by_family"] = commerce_tables(exe, names)
    T["wanted_unit_types"] = wanted_unit_types(exe, names)
    T["task_force_templates"], T["class_substitutes"] = task_force_tables(exe, names)
    T["expand_purposes"] = expand_purposes(exe, names)
    T["reply_tables"] = reply_tables(exe, names)
    T["message_reactions"] = message_reactions(exe, names)
    T["not_tables"] = not_tables(exe, names)
    T["cross_references"] = cross_references(exe, names, T, data_dir)
    return {
        "_names": {"%s %d" % k: v for k, v in names.items() if k[0] in ("bldg", "minister", "unit", "tech", "bar", "res", "race")},
        "source": "DEADLOCK.exe v1.31 (GOG), SHA-256 c60867df...",
        "made_by": "rewrite/tools/computer_players.py",
        "notes": ["Rewrite plan data file 10: the computer players' tables (rules spec Formulas 33).",
                  "Addresses are exe virtual addresses. Routine = the nearest push ebp; mov ebp,esp before "
                  "the instruction.",
                  "For the tables added in session 80 (build_up_lists onward) the instructions holding a "
                  "table's address are taken from the exe's base relocation table: every dword it lists whose "
                  "value lies inside the table must be in a known instruction form of the code section, and "
                  "one in data stops the script."],
        "tables": T,
    }


def dumps(obj):
    """JSON with every list of numbers, and short lists of strings, on one line."""
    def one(v):
        return json.dumps(v, ensure_ascii=False)

    def go(v, ind):
        pad = "  " * (ind + 1)
        if isinstance(v, dict) and v:
            return "{\n" + ",\n".join(pad + one(k) + ": " + go(x, ind + 1) for k, x in v.items()) + "\n" + "  " * ind + "}"
        if isinstance(v, list) and v:
            flat = not any(isinstance(x, dict) or (isinstance(x, list) and not all(isinstance(y, int) for y in x))
                           for x in v)
            if flat and (all(isinstance(x, int) for x in v) or len(one(v)) <= 240):
                return one(v)
            return "[\n" + ",\n".join(pad + go(x, ind + 1) for x in v) + "\n" + "  " * ind + "]"
        return one(v)
    return go(obj, 0)


SPEC_NAMES = ["Senator Bob", "William the Cool", "Psycho Psusie", "Techademus", "Spyder the Spoiler"]


def check(data, spec_path):
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    bad, n = [], [0]
    T = data["tables"]

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    def para(bid):
        return next(l for l in lines if l.startswith("[%s]" % bid))

    def num(s):
        return int(s.replace("−", "-"), 0)

    def by_name(seg, what):
        """{name: value} from 'A 1, B and C 2' style text: every spec name followed by a number."""
        out = {}
        for part in seg.split(","):
            m = re.search(r"(0x[0-9a-f]+|[−-]?\d+)\s*$", part.strip())
            found = [s for s in SPEC_NAMES if s in part]
            if not m or not found:
                raise ValueError("%s: cannot read %r" % (what, part))
            for s in found:
                out[s] = num(m.group(1))
        return out

    P = T["personalities"]["records"]
    S = {r["player_type"]: r for r in T["personality_setup"]["rows"]}
    spec_name = {r["player_type"]: r["name"].rstrip(".") for r in P}
    for r in P:
        cmp("personality name, type %d" % r["player_type"], spec_name[r["player_type"]] in SPEC_NAMES, True)
    # A. Personalities paragraph (.87638): the five names in type order, the stored full stop.
    p = para(".87638")
    m = re.search(r"player type: (.+?)\. The names", p)
    cmp("names in type order (.87638)", [spec_name[t] for t in range(3, 8)],
        re.split(r", | and ", m.group(1)))
    m = re.search(r"'([^']+)' is stored with a full stop", p)
    cmp("name stored with a full stop (.87638)", [r["name"] for r in P if r["name"].endswith(".")], [m.group(1)])
    cmp("table address (.87638)", T["personalities"]["address"] in p, True)
    # B. Setup paragraph (.364794)
    p = para(".364794")
    m = re.search(r"setups (.+?)\)\.", p)
    for name, v in by_name(m.group(1), "setups").items():
        cmp("%s setup (.364794)" % name, next(r["setup"] for r in P if spec_name[r["player_type"]] == name), h(v))
    m = re.search(r"\(0x4120a4: (.+?);", p)
    cmp("type of each personality (.364794)", {int(x): y for x, y in re.findall(r"(\d) ([A-Z][A-Za-z ]+)", m.group(1))},
        spec_name)
    m = re.search(r"Techademus takes (0x[0-9a-f]+) or (0x[0-9a-f]+) on a 1 in 2 roll; (.+?) have none", p)
    cmp("Techademus research lists (.364794)", list(S[6]["research_list"].values()), [m.group(1), m.group(2)])
    cmp("personalities without a research list (.364794)",
        [spec_name[t] for t in range(3, 8) if S[t]["research_list"] is None], m.group(3).split(" and "))
    m = re.search(r"read at 0x413cde: (.+?); nothing else reads it\)", p)
    for name, v in by_name(m.group(1), "defense level").items():
        cmp("%s defense level (.364794)" % name, next(S[t]["defense_level"] for t in S if spec_name[t] == name), v)
    m = re.search(r"the aggression value \(([^;)]+)", p)
    for name, v in by_name(m.group(1), "aggression").items():
        cmp("%s aggression (.364794)" % name, next(S[t]["aggression"] for t in S if spec_name[t] == name), v)
    m = re.search(r"\(0x412de5; (.+?); weights", p)
    for name, v in by_name(m.group(1), "weight lists").items():
        cmp("%s minister list (.364794)" % name, next(S[t]["minister_list"] for t in S if spec_name[t] == name), h(v))
    m = re.search(r"where only ([A-Za-z ]+)'s setup first clears each slot", p)
    cmp("setup that clears the slots (.364794)", [spec_name[t] for t in S if S[t]["clear_slots_first"]], [m.group(1)])
    m = re.search(r"; for ([A-Za-z ]+) only, the extra worker mask (0x[0-9a-f]+) = (0x[0-9a-f]+)", p)
    cmp("worker mask (.364794)", {spec_name[t]: S[t]["worker_mask"] for t in S if S[t]["worker_mask"]},
        {m.group(1): m.group(3)})
    cmp("worker mask address (.364794)", next(a["address"] for a in T["personality_setup"]["arrays"]
                                              if a["name"] == "worker_mask"), m.group(2))
    # C. Research-building cap (.294953) and research lists (.291722)
    p = para(".294953")
    m = re.search(r"cap \((0x[0-9a-f]+): (.+?)\)", p)
    cmp("cap address (.294953)", T["personality_setup"]["arrays"][0]["address"], m.group(1))
    for name, v in by_name(m.group(2), "caps").items():
        cmp("%s research-building cap (.294953)" % name,
            next(S[t]["research_building_cap"] for t in S if spec_name[t] == name), v)
    p = para(".291722")
    for t in (3, 7):
        m = re.search(re.escape(spec_name[t]) + r": [^()]+\((0x[0-9a-f]+)\)", p)
        cmp("%s research list (.291722)" % spec_name[t], S[t]["research_list"], m.group(1))
    # D. Personality settings table (.88488): aggression column
    i = next(k for k, l in enumerate(lines) if l.startswith("[.88489] |"))
    for l in lines[i + 1:i + 6]:
        c = [x.strip() for x in l.split("|")[1:-1]]
        cmp("%s aggression (table .88488)" % c[0],
            next(S[t]["aggression"] for t in S if spec_name[t] == c[0]), int(c[2].split(" (")[0]))
    # E. Message reactions (.376168) and the defense thresholds' personality groups (.303382)
    p = para(".376168")
    m = re.search(r"slot 6: (.+?) (0x[0-9a-f]+), the other four (0x[0-9a-f]+)", p)
    for r in P:
        cmp("%s message reaction (.376168)" % r["name"], r["message_reaction"],
            m.group(2) if spec_name[r["player_type"]] == m.group(1) else m.group(3))
    p = para(".303382")
    groups = [sorted(s for s in SPEC_NAMES if s in part) for part in p.split(":", 1)[1].split(";")]
    levels = {}
    for t in S:
        levels.setdefault(S[t]["defense_level"], []).append(spec_name[t])
    cmp("personalities sharing a defense level (.303382)", sorted(sorted(v) for v in levels.values()), sorted(groups))
    # F. Ministers: names and order (.88396, .297342), routines (F33.9 to F33.14)
    M = T["ministers"]["records"]
    m = re.search(r"heads the six columns (.+?), so minister", para(".88396"))
    cmp("minister names in id order (.88396)", [r["name"] for r in M],
        [x.rstrip(".") if x == "Tech." else x for x in re.split(r", | and ", m.group(1))])
    p = para(".297342")
    m = re.search(r"always in the order (.+?) \((0x[0-9a-f]+)\)", p)
    cmp("minister order (.297342)", T["minister_order"]["names"], m.group(1).split(", "))
    cmp("minister order address (.297342)", T["minister_order"]["address"], m.group(2))
    m = re.search(r"phase runner (0x[0-9a-f]+)", p)
    cmp("phase runner (.297342)", T["minister_order"]["readers"][0][1], m.group(1))
    for i, bid in enumerate([".302473", ".303941", ".305243", ".305974", ".311612", ".308430"]):
        head = para(bid)[:260]
        cmp("minister %d name in its rule (%s)" % (i, bid), M[i]["name"] in head, True)
        for key, word in (("score", "score"), ("orders", "orders"), ("follow_up", "follow-up")):
            m = re.search(word + r" (0x[0-9a-f]+)", head)
            cmp("%s %s (%s)" % (M[i]["name"], key, bid), M[i][key], m.group(1) if m else None)
    # G. Weight lists: settings table (.88488), Senator Bob (.296520), William (.360058), Spyder (.362799)
    L = {l["address"]: l for l in T["minister_weight_lists"]["lists"]}
    i = next(k for k, l in enumerate(lines) if l.startswith("[.88489] |"))
    for l in lines[i + 1:i + 6]:
        c = [x.strip() for x in l.split("|")[1:-1]]
        t = next(t for t in S if spec_name[t] == c[0])
        cmp("%s setup weights (table .88488)" % c[0], L[S[t]["minister_list"]]["weights"],
            [int(x) for x in c[1].split(" (")[0].split(" / ")])
    named = r"Defense (\d+), War (\d+), Gov\. (\d+), Commerce (\d+), Tech (\d+), Labor (\d+)[^()]*\((0x[0-9a-f]+)"
    bare = r"(?<![\d.] )(\d+), (\d+), (\d+), (\d+), (\d+), (\d+) \((0x[0-9a-f]+)"
    seen = set()
    for bid in (".296520", ".360058", ".362799", ".363763"):
        p = para(bid)
        for m in list(re.finditer(named, p)) + list(re.finditer(bare, p)):
            seen.add(m.group(7))
            cmp("weights of list %s (%s)" % (m.group(7), bid), L[m.group(7)]["weights"], [int(x) for x in m.groups()[:6]])
    cmp("weight lists the rules give with their address",
        sorted(seen), ["0x4707e4", "0x4708b0", "0x4708e0", "0x470910", "0x470a04", "0x470ae0"])
    cmp("Psusie has no weights step (.361463)", ["no weights step" in para(".361463"), L["0x470940"]["used"].startswith("setup only")], [True, True])
    p = para(".296520")
    cmp("Senator Bob's weight routine (.296520)", "0x411420" in p[:60], True)
    cmp("credit limit (.296520)", "1,000 or less" in p and "above 1,000" in p, True)
    p = para(".360058")
    cmp("William's weight routine (.360058)", "weights from 0x4117f7" in p, True)
    m = re.search(r"\(0x4708e0; these sum to (\d+)\)", p)
    cmp("sum of William's at-war weights (.360058)", L["0x4708e0"]["sum"], int(m.group(1)))
    # H. Research lists and the override (.291722, .291462)
    p = para(".291722")

    def listed(addr):
        """The technology names the rule gives just before '(addr)'."""
        seg = p[:p.index(" (%s)" % addr)]
        start = max(seg.rfind(k) + len(k) for k in (": ", ", or ", "replaced by "))
        return seg[start:].split(", ")
    for l in T["research_lists"]["lists"]:
        cmp("research list %s (.291722)" % l["address"], l["names"], listed(l["address"]))
        own = re.search(r"([A-Z][A-Za-z ]+?)(?:, chosen at random at the start)?: [^:]*\(%s\)" % l["address"], p)
        cmp("owner of research list %s (.291722)" % l["address"], l["personality"],
            "Techademus" if l["address"] in ("0x470a34", "0x470a78") else own.group(1))
    O = T["research_list_override"]
    cmp("override list (.291722)", O["names"], listed(O["address"]))
    cmp("override routine (.291722)", "(%s)" % O["readers"][0][1] in p, True)
    cmp("override condition names Shockwave Projector (.291722)",
        "while the colony lacks " + O["names"][0] in p, True)
    p = para(".291462")
    cmp("research choice routine (.291462)", "choice " + T["research_lists"]["readers"][0][1] in p, True)
    # I. Opening scripts: choice (.365891), runner (.366860), Senator Bob's (.369182), race scripts (.371133 on)
    C = T["race_script_choice"]
    A = T["race_script_addresses"]
    R = T["race_opening_scripts"]["scripts"]
    p = para(".365891")
    m = re.search(r"Rows: ChCh-t ([\d, ]+); Cyth 5 ten times, then 11, 11; (.+?) ((?:\d+, )+\d+)\. ", p)
    by_name = {row["race_name"]: row["script_indexes"] for row in C["rows"] if row["race_name"] is not None}
    cmp("choice rows: race number, address 0x476734 + 48 x race",
        [(row["race"], row["address"]) for row in C["rows"]], [(r, h(SCRIPT_CHOICE + 48 * r)) for r in range(9)])
    cmp("ChCh-t choice row (.365891)", by_name["ChCh-t"], [int(x) for x in m.group(1).split(", ")])
    cmp("Cyth choice row (.365891)", by_name["Cyth"], [5] * 10 + [11, 11])
    others = re.split(r", | and ", m.group(2))
    cmp("races 0-6 in race order (.365891: ChCh-t, Cyth, then the races sharing the third row)",
        ["ChCh-t", "Cyth"] + others, [row["race_name"] for row in C["rows"] if row["race"] < 7])
    for r in others:
        cmp("%s choice row (.365891)" % r, by_name[r], [int(x) for x in m.group(3).split(", ")])
    m = re.search(r"entry rand % (\d+) of the race's (\d+)-entry row in table (0x[0-9a-f]+); the entry is an index "
                  r"\(kept in (0x[0-9a-f]+)\) into the (\d+) script addresses at (0x[0-9a-f]+) \(scripts "
                  r"(0x[0-9a-f]+) to (0x[0-9a-f]+)\)", p)
    cmp("choice table, address table and script range (.365891)",
        [12, 12, C["address"], h(SCRIPT_INDEX), 12, A["address"], A["values"][0], A["values"][-1]],
        [int(m.group(1)), int(m.group(2)), m.group(3), m.group(4), int(m.group(5)), m.group(6), m.group(7), m.group(8)])
    cmp("choice routine and Senator Bob's own script (.365891)",
        ["(0x417774;" in p, "his own script %s" % T["bob_opening_script"]["address"] in p, "when rand & 1 is 0" in p],
        [True, True, True])
    p = para(".366860")
    cmp("runner, entry size and pointer (.366860)",
        ["(0x417800;" in p, "12-byte entries" in p, "(0x4b56c4)" in p, "(0x4b56fc)" in p], [True] * 4)
    for o in T["opening_script_operations"]["operations"]:
        k = o["op"]
        m = re.search(r"(?:Operations: |; )%d (?:\(or any [^)]*\) )?([^;]*)" % k, p)
        want = sorted({int(x) for x in re.findall(r"\bb(\d)\b", m.group(1))})
        got = o["argument_bytes"]
        if k == 2:
            # The rule names b1 and the range b2-b9; the code reads pairs b[2 + e], b[3 + e] for e = 0, 2, 4, 6
            # (pair loop bound checked by its bytes in opening_script_runner).
            got = [got[0], got[1], got[2] + 6]
        cmp("argument bytes of operation %d (.366860)" % k, got, want)

    def notation(rows, bob=False):
        """A script in the words of the rules: turns of items."""
        turns, cur, i = [], [], 0
        bl = lambda t: names_of("bldg", t)
        while i < len(rows):
            b = rows[i][1]
            op = b[0]
            if op == 0:
                pur = site_purpose(b[1], b[3])
                mn = names_of("minister", b[2])
                if bob:
                    cur.append("%s%s for %s" % (bl(b[1]), " (%s)" % pur if pur else "", mn))
                else:
                    item = "%s (%s%s)" % (bl(b[1]), mn, ", " + pur if pur else "")
                    nxt = rows[i + 1][1]
                    if nxt[0] == 1 and nxt[1] == b[1]:
                        item += " +%d" % nxt[2]
                        i += 1
                    cur.append(item)
            elif op == 1:
                cur.append("%d workers to the %s" % (b[2], bl(b[1])) if bob else "%s +%d" % (bl(b[1]), b[2]))
            elif op == 2:
                cur.append("%s: %s" % (bl(b[1]), ", ".join("%s %d" % (bar_of(b[k]), b[k + 1])
                                                          for k in range(2, 10, 2) if b[k])))
            elif op == 3:
                cur.append("queue a %s (unit type %d) at the %s (operation 3)" % (names_of("unit", b[2]), b[2], bl(b[1])))
            elif op == 4:
                if bob:
                    cur.append("Expand task force for purpose %d (%s) with lowest score %d" % (b[2], EXPAND[b[2]], b[3]))
                else:
                    cur.append("Expand (%s%s)" % (EXPAND[b[2]], ", lowest score %d" % b[3] if b[3] else ""))
            elif op == 6:
                cur.append("research %s" % names_of("tech", b[2]))
            elif op == 7:
                cur.append("tax level %d" % b[2] if bob else "tax %s" % TAX[b[2]])
            elif op == 10:
                turns.append(cur)
                cur = []
            elif op == 11:
                cur.append("end")
                turns.append(cur)
            else:
                cur.append("operation %d" % op)
            i += 1
        return turns

    name_map = data["_names"]
    names_of = lambda kind, k: name_map["%s %d" % (kind, k)]
    bar_of = lambda k: name_map["bar %d" % k].split(":")[0]
    p = para(".371133")
    m = re.search(r"rows (0x[0-9a-f]+)\u2013(0x[0-9a-f]+);", p)
    cmp("first and last script entry (.371133)", [R[0]["address"], R[-1]["last_entry"]], [m.group(1), m.group(2)])
    m = re.search(r"bar codes ([^)]+)\)", p)
    bars = {w: int(c) for w, c in re.findall(r"([a-z]+) (\d+)", m.group(1))}
    cmp("bar codes (.371133)", {bar_of(c): c for c in bars.values()}, bars)
    m = re.search(r"Tax levels set: ([^.]+)\.", p)
    TAX = {int(c): w for w, c in re.findall(r"([a-z]+) (\d+)", m.group(1))}
    used_tax = sorted({r[1][2] for s in R for r in s["rows"] if r[1][0] == 7})
    cmp("tax levels the race scripts set (.371133)", used_tax, sorted(TAX))
    # Senator Bob's own script, in the sentence form of .369182
    p = para(".369182")
    bt = notation(T["bob_opening_script"]["rows"], bob=True)
    text = ""
    for k, t in enumerate(bt[:-1]):
        text += ("" if k == 0 else " Next turn: ") + "; ".join(t) + "; end of turn."
    text += " Then the script ends."
    cmp("Senator Bob's own script (.369182)", text, p.split("(%s): " % T["bob_opening_script"]["address"], 1)[1])
    cmp("Senator Bob's last turn holds only the end (.369182)", bt[-1], ["end"])
    # Race scripts 0-11, in the notation of .371133
    bids = [".371897", ".372172", ".372362", ".372789", ".373002", ".373348", ".373525", ".373891", ".374307",
            ".374657", ".375003", ".375268"]
    spec_turns = {}
    for s, bid in zip(R, bids):
        p = para(bid)
        m = re.match(r"\[%s\] - Script (\d+) \((0x[0-9a-f]+); ([^)]+)\): (.+)\.$" % re.escape(bid), p)
        cmp("script %d number and address (%s)" % (s["index"], bid), [s["index"], s["address"]], [int(m.group(1)), m.group(2)])
        want = {}
        for part in m.group(3).split(", "):
            who, cnt = re.match(r"(.+) (\d+ in 12)$", part).groups()
            for race in (others if who == "the other five" else [who]):
                want[race] = cnt
        cmp("who gets script %d (%s)" % (s["index"], bid), s["chosen"], want)
        body = m.group(4).replace("a second ", "")
        body = re.sub(r"three turns of (.+?) and (.+?)(?= \||$)", lambda q: " | ".join(["%s; %s" % q.groups()] * 3), body)
        ref = re.match(r"as script (\d+) for the first turn; then (.+)$", body)
        turns = [t.split("; ") for t in (ref.group(2) if ref else body).split(" | ")]
        if ref:
            turns = [spec_turns[int(ref.group(1))][0]] + turns
        spec_turns[s["index"]] = turns
        got = notation(s["rows"])
        cmp("script %d turns (%s)" % (s["index"], bid), len(got), len(turns))
        for k, (g, w) in enumerate(zip(got, turns)):
            cmp("script %d turn %d (%s)" % (s["index"], k + 1, bid), g, w)
    p = para(".375596")
    ops_used = lambda rows: {r[1][0] for r in rows}
    allr = set().union(*[ops_used(s["rows"]) for s in R]) | ops_used(T["bob_opening_script"]["rows"])
    cmp("operations 5, 8 and 9 in no script (.375596)",
        [sorted(allr & {5, 8, 9}), "(operation 5)" in p and "(8)" in p and "(9)" in p], [[], True])
    m = re.search(r"Only script (\d+) queues a unit", p)
    cmp("scripts that queue a unit (.375596)", [s["index"] for s in R if 3 in ops_used(s["rows"])], [int(m.group(1))])
    # ---- Step 6 (session 80) ----
    # Build-up lists: each list as the spec's sentences give it (.355010, .361463, .362799, .363763).
    B = {l["address"]: l for l in T["build_up_lists"]["lists"]}
    m = re.search(r"table 0x476fa0\): (.+?) \(the table's last name, (\d+), is ([^)]+)\)", para(".302196"))
    tf_kind = {x.split(" ", 1)[1]: int(x.split(" ", 1)[0]) for x in m.group(1).split(", ")}
    tf_kind[m.group(3)] = int(m.group(2))
    cmp("task-force kind names (.302196)", {w: k for k, w in enumerate(T["build_up_lists"]["task_force_kind_names"])}, tf_kind)
    plain = lambda kind: {v: int(k.split()[1]) for k, v in name_map.items() if k.startswith(kind + " ")}
    bldg_no, unit_no, min_no = plain("bldg"), plain("unit"), plain("minister")

    def spec_steps(text, what):
        """[(kind, type, count or None, minister or None)] from a list sentence of the spec."""
        text = re.sub(r"then one task force each of (\w+), (\w+) and (\w+)", r"a \1 task force, a \2 task force, a \3 task force", text)
        text = re.sub(r"an? (\w+), an? (\w+) and an? (\w+) task force", r"a \1 task force, a \2 task force, a \3 task force", text)
        text = re.sub(r"an? (\w+) and an? (\w+) task force", r"a \1 task force, a \2 task force", text)
        out = []
        for part in text.split(", "):
            m = re.match(r"an? (\w+) task force$", part)
            if m:
                out.append((4, tf_kind[m.group(1)], 1, None))
                continue
            m = re.match(r"(?:(\d+) )?(.+?)(?: \(([^)]+)\))?$", part)
            cnt, name, par = m.group(1), m.group(2), m.group(3)
            cnt = int(cnt) if cnt else None
            if name == "infantry":
                out.append((3, 1, cnt, None))
                if par:
                    cmp("infantry is unit type 1 (%s)" % what, par, "unit type 1")
                continue
            for cand in (name, name[:-1], name[:-3] + "y"):
                if cand in unit_no:
                    out.append((3, unit_no[cand], cnt, None))
                    break
                if cand in bldg_no:
                    out.append((2, bldg_no[cand], cnt, min_no[par] if par else None))
                    break
            else:
                raise ValueError("%s: cannot read step %r" % (what, part))
        return out

    def cmp_list(addr, text, what):
        want = spec_steps(text, what)
        got = [r[1] for r in B[addr]["steps"] if r[1][0] != 0]
        cmp("%s: number of steps" % what, len(got), len(want))
        for i, (g, w) in enumerate(zip(got, want)):
            exp = [w[0], w[1], g[2] if w[3] is None else w[3],
                   w[2] if w[2] is not None else (g[3] if (g[0], g[1]) == (2, 4) else 1)]
            cmp("%s step %d" % (what, i + 1), g, exp)

    p = para(".355010")
    m = re.search(r"kind \(([^)]+)\), type, minister, count", p)
    cmp("step kinds (.355010)", T["build_up_lists"]["kinds"],
        {k: v for k, v in re.findall(r"(\d) ([a-z ]+?)(?:,|$)", m.group(1))})
    m = re.search(r"the default: at peace, (.+?), one of each; at war with anyone, (.+?) \(scripts (0x[0-9a-f]+), (0x[0-9a-f]+)\)", p)
    cmp_list(m.group(3), m.group(1), "Senator Bob's peace list (.355010)")
    cmp_list(m.group(4), m.group(2), "Senator Bob's war list (.355010)")
    m = re.search(r"a (\w+) \(([\w.]+)\) when .+? else a (\w+) \(([\w.]+)\) when .+? else a (\w+) \(([\w.]+)\) when", p)
    cmp("one-step list cases (.355010)", [c["step"][1:3] for c in T["build_up_one_step_list"]["cases"]],
        [[bldg_no[m.group(i)], min_no[m.group(i + 1)]] for i in (1, 3, 5)])
    cmp("one-step list: a building step with count 1", [c["step"][0::3] for c in T["build_up_one_step_list"]["cases"]], [[2, 1]] * 3)
    p = para(".361463")
    m = re.search(r"at peace (0x[0-9a-f]+) \((.+?)\); at war (0x[0-9a-f]+) \((.+?)\)\. The war script", p)
    cmp_list(m.group(1), m.group(2), "Psusie's peace list (.361463)")
    cmp_list(m.group(3), m.group(4), "Psusie's war list (.361463)")
    m = re.search(r"\(a unit step with count (\d+), then op (\d+), which the runner does not know", p)
    on = B[m and "0x470994"]["reads_on"]
    cmp("Psusie's war list reads on (.361463)", [[r[1][0], r[1][3]] if r[1][0] == 3 else [r[1][0]] for r in on],
        [[3, int(m.group(1))], [int(m.group(2))]])
    cmp("Psusie's war list has no end entry (.361463)", [B["0x470994"]["end_entry"], "has no end entry" in p], [None, True])
    p = para(".362799")
    m = re.search(r"at peace and at war (0x[0-9a-f]+) \((.+?)\)\. After the script", p)
    cmp_list(m.group(1), m.group(2), "Spyder's list (.362799)")
    p = para(".363763")
    m = re.search(r"runs the war script (0x[0-9a-f]+) \((.+?)\); otherwise the default (0x[0-9a-f]+) \((.+?)\)\. No other war decision", p)
    cmp_list(m.group(1), m.group(2), "Techademus's war list (.363763)")
    cmp_list(m.group(3), m.group(4), "Techademus's default list (.363763)")
    cmp("Techademus's war technologies (.363763)", ["(tech 25)" in p, "(tech 29)" in p], [True, True])
    cmp("every build-up list is in the spec", sorted(B), sorted(a for a in re.findall(r"0x47[0-9a-f]{4}", " ".join(
        para(x) for x in (".355010", ".361463", ".362799", ".363763"))) if a in B))
    cmp("no list holds a skip step", [a for a, l in B.items() if any(r[1][0] == 5 for r in l["steps"])], [])
    # Site distances (.312915)
    p = para(".312915")
    SD = T["site_distances"]
    m = re.search(r"\((0x[0-9a-f]+): column \+ min\(row, (\d) − row, (\d)\), with square = (\d) × row \+ column, rows and columns "
                  r"0–5, except that the two corners of column (\d) hold (\d); so (\d) at the two corners of column 0 and (\d) at "
                  r"the two middle squares of column 5\)", p)
    a, b, w, col, val = (int(m.group(i)) for i in (2, 3, 4, 5, 6))
    cmp("site distance table address (.312915)", SD["address"], m.group(1))
    cmp("site distances (.312915)", SD["values"],
        [[val if (c == col and r in (0, a)) else c + min(r, a - r, b) for c in range(w)] for r in range(6)])
    cmp("site distances at the corners of column 0 and the middle of column 5 (.312915)",
        [SD["values"][0][0], SD["values"][5][0], SD["values"][2][5], SD["values"][3][5]],
        [int(m.group(7))] * 2 + [int(m.group(8))] * 2)
    take = sorted({int(re.search(r"x (\d+), taken", r[2]).group(1)) for r in SD["readers"] if "taken" in r[2]})
    add = [(int(re.search(r"x (\d+), added", r[2]).group(1)), r[3]) for r in SD["readers"] if "added" in r[2]]
    cmp("distance taken at 50 a step (.312915)", [take, "− Q − 50d" in p], [[50], True])
    m = re.search(r"Defense: (\d+)d − Q", p)
    cmp("defenses add 100 a step (.312915)", [(x, "family 14" in c) for x, c in add], [(int(m.group(1)), True)])
    for fam_word, fam_no in (("Factory", 4), ("Research building", 5), ("Culture building and Missile Base", 6), ("Shipyard", 7)):
        seg = p.split(fam_word + ":", 1)[1].split(". ", 1)[0]
        cmp("%s takes 50d (.312915)" % fam_word, ["50d" in seg, any("family %d " % fam_no in r[3] for r in SD["readers"])], [True, True])
    # Minister wish lists and starting wishes (.293153)
    p = para(".293153")
    tech_no = plain("tech")
    W = {l["address"]: l for l in T["minister_wish_lists"]["lists"]}
    m = re.search(r"doesn't know: (.+?)\. Gov\. names none", p)
    seen = []
    for part in m.group(1).split("; "):
        q = re.match(r"(Defense|War|Commerce|Tech|Labor) (.+) \((0x[0-9a-f]+)\)$", part)
        l = W[q.group(3)]
        seen.append(q.group(3))
        cmp("wish list %s minister (.293153)" % q.group(3), l["minister_name"], q.group(1))
        cmp("wish list %s (.293153)" % q.group(3), l["technologies"], [tech_no[x] for x in q.group(2).split(", ")])
    cmp("every wish list is in the spec (.293153)", sorted(seen), sorted(W))
    cmp("Gov. has no wish list (.293153)", [l["minister_name"] for l in W.values() if l["minister"] == 2], [])
    m = re.search(r"wish starts as (.+?) \((0x[0-9a-f]+), set by (0x[0-9a-f]+)\)", p)
    SW = T["minister_start_wishes"]
    cmp("starting wishes (.293153)", ["%s %s" % x for x in zip(SW["minister_names"], SW["names"])], m.group(1).split(", "))
    cmp("starting wishes address and routine (.293153)", [SW["address"], SW["readers"][0][1]], [m.group(2), m.group(3)])
    # Commerce tables (.306613, .307060)
    p = para(".306613")
    CB = T["commerce_building_by_resource"]
    res_no = {("upkeep" if v.startswith("energy upkeep") else v.lower()): int(k.split()[1])
              for k, v in name_map.items() if k.startswith("res ")}
    m = re.search(r"nothing more is added: (.+?); nothing for (.+?) \(table (0x[0-9a-f]+), by resource; read at (0x[0-9a-f]+)\)", p)
    want = [None] * 12
    for bname, rs in re.findall(r"([A-Z][A-Za-z ]+?) for ([a-z, -]+?)(?=, [A-Z]|$)", m.group(1)):
        for r in re.split(r", | or ", rs):
            want[res_no[r]] = bname
    cmp("building by resource (.306613)", CB["names"], want)
    cmp("resources with no building (.306613)", sorted(i for i, t in enumerate(CB["values"]) if t == 0),
        sorted(res_no[r] for r in m.group(2).split(" or ")))
    cmp("building by resource address and reader (.306613)", [CB["address"], CB["readers"][0][0]], [m.group(3), m.group(4)])
    p = para(".307060")
    CP = T["commerce_purpose_by_family"]
    m = re.search(r"a mine is wanted for (\w+) once the colony knows Endurium Mining, else for (\w+); a farm is always wanted "
                  r"for (\w+), .+? and a Nuclear Plant for (\w+) \((0x[0-9a-f]+), purpose by family (0x[0-9a-f]+)\)", p)
    cmp("purpose by family: farm, mine, power plant (.307060)", CP["value_names"][1:4], [m.group(3), m.group(2), m.group(4)])
    cmp("a mine's purpose once Endurium Mining is known (.307060)", bar_of(4), m.group(1))
    cmp("purpose by family address and reader (.307060)", [CP["address"], CP["readers"][0][1]], [m.group(6), m.group(5)])
    # Wanted unit types (.302196)
    p = para(".302196")
    WT = T["wanted_unit_types"]
    m = re.search(r"type (0x[0-9a-f]+)\[k\] \(0x423a76\): k = (.+?)\. k is the unit class", p)
    cmp("wanted unit types address (.302196)", WT["address"], m.group(1))
    cmp("wanted unit types (.302196)", [r["unit_name"] for r in WT["rows"][1:]],
        [x.split(" ", 1)[1] for x in m.group(2).split(", ")])
    cmp("wanted unit types k (.302196)", [r["wanted_class"] for r in WT["rows"][1:]],
        [int(x.split(" ", 1)[0]) for x in m.group(2).split(", ")])
    m = re.search(r"no entry for Sea Transport \(class (\d)\), so from k = (\d) on .+?: (.+?)\. The second strength routine", p)
    shift = re.findall(r"a wanted ([A-Za-z ]+?)(?: \((\d)\))? (?:counts )?as an? ([A-Z][A-Za-z ]+?)(?=,| and|$)", m.group(3))
    cmp("wanted classes that get a type of the next class (.302196)",
        [(r["class_name"], r["unit_name"]) for r in WT["rows"] if r["wanted_class"] != r["unit_class"]],
        [(c, u) for c, _, u in shift])
    cmp("the shift starts at Sea Transport (.302196)",
        [min(r["wanted_class"] for r in WT["rows"] if r["wanted_class"] != r["unit_class"])] * 2, [int(m.group(1)), int(m.group(2))])
    m = re.search(r"type moves by sea, which is only k = (\d)\.", p)
    cmp("wanted slot left out of the strength without ships (.302196)",
        [r["wanted_class"] for r in WT["rows"] if not r["counted_without_ships"]], [int(m.group(1))])
    # Task-force templates and class substitutes (.320042)
    p = para(".320042")
    TT, CS = T["task_force_templates"], T["class_substitutes"]
    word_class = {"colonizer": 8, "infantry": 1, "artillery": 2, "transport": 4, "scout": 7, "warhead": 9, "aircraft": 3,
                  "warship": 5, "command corps": 6}
    cmp("class words (.320042)", {w: CS["class_names"][c].lower().replace("sea ", "") for w, c in word_class.items()},
        {w: w for w in word_class})
    m = re.search(r"template \((0x[0-9a-f]+)\): (.+?)\. (?:First, .+?\. )?In (\d) passes it takes the colony's units of that class, then "
                  r"substitutes \((0x[0-9a-f]+)\): (.+?)\. The table's row for a wanted fortification \((.+?)\) is never used", p)
    cmp("template and substitute addresses (.320042)", [TT["address"], CS["address"]], [m.group(1), m.group(4)])
    cmp("passes (.320042)", CS["shape"][1], int(m.group(3)))
    want = {}
    for part in m.group(2).split("; "):
        kind = max((k for k in TT["kind_names"] if part.startswith(k + " ")), key=len)
        row = []
        for item in part[len(kind) + 1:].split(", "):
            q = re.match(r"(?:(\d) )?([a-z]+?)s?$", item)
            row += [word_class[q.group(2)]] * int(q.group(1) or 1)
        want[TT["kind_names"].index(kind)] = row
    cmp("task-force templates (.320042)", {k: [c for c in row if c] for k, row in enumerate(TT["values"]) if any(row)}, want)
    cmp("templates: nothing after the first empty slot", [k for k, row in enumerate(TT["values"]) if 0 in row and any(row[row.index(0):])], [])
    subs = {}
    for part in m.group(5).split("; "):
        row = [word_class[w.lower()] for w in part.split(" → ")]
        subs[row[0]] = row
    subs[10] = [word_class[w.lower()] for w in m.group(6).split(" → ")]
    cmp("class substitutes (.320042)", {c: [x for x in row if x] for c, row in enumerate(CS["values"])
                                          if [x for x in row if x] not in ([], [c])}, subs)
    cmp("classes with no substitute hold only themselves", sorted(c for c, row in enumerate(CS["values"]) if [x for x in row if x] == [c]),
        sorted(set(range(1, 10)) - set(subs)))
    # Expand purposes (.301634)
    p = para(".301634")
    EP = T["expand_purposes"]
    m = re.search(r"at most one per purpose.*? \((0 housing, .+?); (0x[0-9a-f]+)\)", p)
    cmp("Expand table address (.301634)", EP["address"].split(": ")[1].split(" ")[0], m.group(2))
    got = []
    for c in range(6):
        b, r = EP["building_names"][c], EP["purpose_names"][c]
        b = {"Housing": "housing", "Farm": "farm", "Surface Mine": "mine"}.get(b, b)
        got.append("%d %s%s" % (c, b, " for %s" % r if r else ""))
    cmp("Expand purposes (.301634)", got, m.group(1).split(", "))
    cmp("Expand code names used for the opening scripts", EP["code_names"], [x.split(" ", 1)[1] for x in m.group(1).split(", ")])
    # Reply tables (.379612)
    p = para(".379612")
    RT = {t["received_name"]: t for t in T["reply_tables"]["tables"]}
    m = re.search(r"\(situation (.+?)\) and the clip", p)
    cmp("situations (.379612)", {t["received"]: t["received_name"] for t in RT.values()},
        {int(n): w for n, w in re.findall(r"(\d+) (\w+)", m.group(1))})
    word = {"insult": "insult", "threat": "threaten", "brag": "brag", "complaint": "complain"}
    seen = re.findall(r"(insult|threat|brag|complaint) \((0x[0-9a-f]+)\) ([\d, /]+\d)", p.split("Weights for insult, threaten and brag", 1)[1])
    cmp("reply tables in the spec (.379612)", sorted(word[w] for w, _, _ in seen), sorted(RT))
    for w, addr, nums in seen:
        t = RT[word[w]]
        cmp("reply table answering a %s: address (.379612)" % w, t["address"], addr)
        cmp("reply table answering a %s: weights (.379612)" % w, [r[:3] for r in t["weights"]],
            [[int(x) for x in row.split(", ")] for row in nums.split(" / ")])
    m = re.search(r"on a (\d+)% roll \(random number mod 100 below (\d+)\)", p)
    cmp("three weights are read, complain takes the rest (.379612)", ["first three weights" in p, "otherwise complain" in p], [True, True])
    # Message reactions (.377888)
    p = para(".377888")
    MR = T["message_reactions"]
    m = re.search(r"table (0x[0-9a-f]+) \(race × (0x[0-9a-f]+) \+ k × (0x[0-9a-f]+): count byte \+(\d), clip numbers from \+(\d)\), "
                  r"shown by 0x42ad8b\. (.+?)\. Kind (\d) is never used\. .+?\): (.+?)\.$", p)
    cmp("reaction table address and sizes (.377888)", [MR["address"], 21 * 0x82, 0x82, 4, 6],
        [m.group(1), int(m.group(2), 16), int(m.group(3), 16), int(m.group(4)), int(m.group(5))])
    want = []
    for part in m.group(6).split("; "):
        q = re.match(r"(?:Message )?(\d+)(?: and (\d+))?(?: \([^)]*\))? (\d+)%, k (\d+)$", part)
        for msg in (q.group(1), q.group(2)):
            if msg:
                want.append((int(msg), int(q.group(3)), int(q.group(4))))
    cmp("reactions: message, chance, kind (.377888)", sorted((r["message"], r["chance_percent"], r["kind"]) for r in MR["reactions"]),
        sorted(want))
    cmp("comment kind never used (.377888)", sorted(set(range(21)) - {r["kind"] for r in MR["reactions"]}), [int(m.group(7))])
    empty = {}
    for part in m.group(8).split("; "):
        q = re.match(r"(.+?) ([\d, ]+)$", part)
        empty[q.group(1)] = [int(x) for x in q.group(2).split(", ")]
    cmp("kinds with no clips, by race (.377888)", {r["race_name"]: r["empty_kinds"] for r in MR["races"] if r["empty_kinds"]}, empty)
    cmp("reaction entries: 7 races x 21 kinds", [len(MR["races"])] + sorted({len(r["entries"]) for r in MR["races"]}), [7, 21])

    # Personality types at a new game (.639921): rows by computer count, eight rolls each
    PR = T["personality_by_roll"]
    p = para(".639921")
    cmp("personality roll table address (.639921)", h(PERSONALITY_ROLL),
        re.search(r"picks a row of the table (0x[0-9a-f]+)", p).group(1))
    m = re.search(r"\((\d+) bytes per computer count, (\d+) per roll\)", p)
    cmp("personality roll sizes (.639921)", [56, 7], [int(m.group(1)), int(m.group(2))])
    cmp("personality roll draw (.639921)", 8, int(re.search(r"a random number below (\d+)", p).group(1)))
    types = {nm: int(k) for k, nm in re.findall(r"(\d) (%s)" % "|".join(SPEC_NAMES), p)}
    cmp("personality type numbers (.639921)", {v: int(k) for k, v in PR["type_names"].items()}, types)
    seg = re.search(r"Rows for rolls 0 to 7: (.+?)\. When", p).group(1)
    words = ["one computer", "two computers", "three", "four", "five", "six"]
    for count, w in enumerate(words, 1):
        part = re.search(r"%s ([\d ,]+)" % w, seg).group(1).strip(" ,")
        want = [[int(x) for x in roll.split()] for roll in part.split(", ")]
        cmp("personality types, %d computer(s), rolls 0-7 (.639921)" % count, PR["rows"][count - 1]["types_by_roll"],
            want)
    for b in bad:
        print("DIFF " + b)
    print("checked %d values against %s: %d difference(s)" % (n[0], os.path.normpath(spec_path), len(bad)))
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "computer_players.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    names = load_names(a.names)
    data = build(Exe(a.exe), names, os.path.dirname(os.path.abspath(a.out)))
    name_map = data.pop("_names")          # names.tsv names for --check; not part of the file
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    print("wrote %d tables to %s" % (len(data["tables"]), os.path.normpath(a.out)))
    data["_names"] = name_map
    if a.check and not check(data, a.spec):
        sys.exit(1)


if __name__ == "__main__":
    main()
