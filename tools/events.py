"""events.py - write rewrite/data/events.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 8. Reads the event tables straight from the exe, each at the
address its reader in the code uses (checked in session 74): the event message table
(0x47a8a0, 98 records of 18 bytes, looked up by message number at 0x436440), the
places that post each message, the random-event handlers by type (0x4808e4), the bonus
kinds and their names and square types (0x4808a0, 0x4a1300, 0x47f2ec), the earthquake
damage words (0x4a1314), the black-market scandal tables (0x4808b4, 0x4808c4), and the
event, log and scandal values the code holds as instruction constants (read from the
instruction bytes after checking each byte pattern). The message switches 0x47fafc are
in setup.json. Uses the exe reader of buildings.py.

Post sites: every call of 0x437021 and 0x437118 is found by scanning the exe's code
section for E8 rel32; the message number each call passes is read from code.asm (the
disassembly of the same exe, made by mkasm.py), and the two lists of call sites must match.

Usage (any Python 3.8+, no packages):
  python -I events.py [--exe PATH] [--names PATH] [--asm PATH] [--out PATH]
  python -I events.py --check [--spec PATH]   also compares with the rules spec
Defaults as in buildings.py; code.asm in the Deadlock Tools folder; out = ../data/events.json.
--check compares every value the spec gives and prints each difference; exit code 1 if any.
"""
import argparse, json, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, load_names, TOOLS, DEF_EXE  # noqa: E402

MSG_TABLE, MSG_SIZE, MSG_COUNT = 0x47A8A0, 18, 98
POST, POST_EXTRA = 0x437021, 0x437118

# Message Viewing Options switches (spec .245134); -1 = always logged (.245980).
CATEGORIES = {-1: "always logged (shown while 0x47faf8 = 1)", 0: "Combat Results", 1: "Technology Results",
              2: "Special Events", 3: "Building Completions", 4: "Unit Completions", 5: "Unit Mission Updates",
              6: "Transportation Records", 7: "New Turn Announcement", 8: "Morale Warnings",
              9: "Empty Queue Warnings", 10: "Spy Mission Results", 11: "New Settlement Built",
              12: "Population Warnings", 13: "Energy Shortage Warnings"}
# Race advisor situations (spec table .110006; the clip tables belong to audio_video.json).
SITUATIONS = [
    ("Advisor idle loop (also used for minor messages with no clip of their own)", "MISC <letter>IDLEA–E"),
    ("Advisor window opening", "MISC <letter>HEADA"), ("Advisor window closing", "MISC <letter>TAILA"),
    ("Game start greeting", "STAR"), ("Warning (problem building up)", "WARN"), ("Great news (windfall)", "GRAN"),
    ("Bad news (disaster or loss)", "BRAN"), ("Good news (our action succeeded)", "GCON"),
    ("Bad news (our action failed)", "BCON"), ("Routine report", "EVNT"), ("City Center news", "XENO"),
    ("Advisor sign-off / asks for orders", "EXIT"), ("News opener", "EVNT / CURR mixed"),
    ("Research advisor: opened", "CURR"), ("Research advisor: research changed", "CURR"),
    ("Research advisor: keep studying", "CURR G–I, TECH G–I"), ("Research finished", "TECH"),
    ("Research advisor: what next?", "TECH"), ("Research advisor: let's get started", "TECH"),
    ("Skirineen commandos landing (black-market units arrive)", "ANNO"), ("Damage report (light/heavy damage)", "DAMA"),
    ("Retaliation threat for hiring Skirineen units", "TRIB"), ("Battle taunt: we overran you", "DCDE"),
    ("Battle taunt: you are conquered", "DCDE"), ("Battle taunt: unwise move", "DCDE"),
    ("Reaction to the Surrender command", "3 picked clips per race"), ("Victory in battle (enemy will leave)", "WAIT"),
    ("Battle result: enemy driven away", "RSLT"), ("Battle result: enemy still holding", "RSLT"),
    ("A colony has been eliminated", "ELIM"), ("Defeat: lost the war", "DFTW"),
    ("Defeat: another colony won by City Centers", "DFTC"), ("Victory (unused copy of 33)", "VICT"),
    ("Victory movie", "VICT"), ("Defeat movie", "MISC DEFEATH/L"), ("Diplomacy message: Insult", "INST"),
    ("Diplomacy message: Threaten", "THRT"), ("Diplomacy message: Brag", "BRAG"),
    ("Diplomacy message: Complain", "CMPT"), ("Diplomacy message: Custom", "CUST")]
# Message handlers (record bytes 2-5): exe_facts.md, UI U7.2, Assets: Videos.
HANDLERS = {0: "none (record 0 only)",
            0x436AA8: "empty: nothing beyond the text (Current Events OK skips it)",
            0x436AAF: "battle report: closes the video and the Events box, opens the Combat Report (UI U7.2)",
            0x436B07: "research dialog, only when the player's present research (+0x3a) is still the one stored with the message (log entry +8) and 0x44ddb9 finds a next technology (0x436b19-0x436b34); advisor situation 17",
            0x436C04: "research dialog, only when the player's present research (+0x3a) is still the one stored with the message (log entry +8) and 0x44ddb9 finds a next technology (0x436c1f-0x436c36); advisor situation 17",
            0x436C85: "research dialog, only when the player's present research (+0x3a) equals log entry +8 and 0x44ddb9 finds a next technology (0x436ca0-0x436cb7); message 65 is posted by 0x437021, which leaves +8 at 0, so only when nothing is being researched; advisor situation 17",
            0x436D06: "game end: defeat or victory movie, still screen if it can't play; quit flag (Cancel still shows these)"}
EVENT_TYPES = ["none (frees the record)", "plague", "earthquake", "crop plague", "ion storm",
               "faulty scan", "celebration", "new resources", "natives join"]
DEAL_KINDS = ["information", "resources", "technology", "units"]
DEAL_LOGGERS = [["0x45dbf1", "Skirineen Spy Report purchase", 0], ["0x426677", "resource trade (command 41)", 1],
                ["0x427633", "technology purchase", 2], ["0x4280a0", "unit purchase", 3]]
SQUARE_TYPES = ["Clear", "Rough", "Lightly wooded", "Densely wooded", "Rocky", "Worthless"]


def u(exe, addr, fmt):
    return struct.unpack(fmt, exe.read(addr, struct.calcsize(fmt)))[0]


def words(exe, addr, n):
    return list(struct.unpack("<%dh" % n, exe.read(addr, 2 * n)))


def dwords(exe, addr, n):
    return list(struct.unpack("<%dI" % n, exe.read(addr, 4 * n)))


def check_bytes(exe, addr, expect, what):
    got = exe.read(addr, len(expect))
    if got != expect:
        raise ValueError("%s at 0x%x: bytes %s, expected %s" % (what, addr, got.hex(), expect.hex()))


def imm(exe, addr, prefix, size, what):
    """Check the opcode bytes at addr, then read the signed immediate after them."""
    pre = bytes.fromhex(prefix.replace(" ", ""))
    check_bytes(exe, addr, pre, what)
    return struct.unpack("<" + {1: "b", 2: "h", 4: "i"}[size], exe.read(addr + len(pre), size))[0]


def text(exe, ptr):
    return None if ptr == 0 else exe.cstr(ptr)


# Instruction constants: name -> (address, opcode bytes before the immediate, size, routine, meaning, spec)
CONSTANTS = [
    # Message table, log and display (Appendix: Event messages)
    ("message_records", 0x43645a, "83f8", 1, "0x436440 find by number", "records searched (0-97); no match gives record 0", ".118282"),
    ("log_entries", 0x43706a, "833dd8205700", 1, "0x437021 post", "log full at this count (0x5720d8); entries of 16 bytes at 0x571db8", ".246251"),
    ("log_text_end", 0x436fb4, "", 4, "0x436f73 log", "text buffer 0x4d1ed4 is full when the next-free pointer 0x47a85c reaches this", ".246251"),
    ("advisor_video_mod", 0x436530, "", 4, "0x4364c0 show", "first video of the dialog: plays when an even draw (test al,1) or draw mod this is 0; later only the mod test", ".247584"),
    # Event step (F15.1)
    ("events_after_turn", 0x448783, "", 1, "0x448774 event step", "events are created only when TURN (0x4ed500) is above this", "F15.1 .190189"),
    ("create_roll", 0x44879e, "", 1, "0x448774", "'CreateRnd': a draw below this, compared with the same value at 0x4487a6, so it always passes but uses one draw", "F15.1 .190189"),
    ("create_roll_compare", 0x4487a6, "", 1, "0x448774", "cmp eax,100 / jae: never taken", "F15.1 .190189"),
    ("event_types", 0x4487af, "", 1, "0x448774", "'CreateRnd2': type = draw below this + 1", "F15.1 .190189"),
    ("event_slots_run", 0x4487db, "", 1, "0x448774", "slots 0 to this - 1 of 0x5749a0 run each step", "F15.1 .190189"),
    ("event_slots", 0x447ef3, "", 1, "0x447eb7 create", "slots of 28 bytes at 0x5749a0; a new event takes the first with dword +0 = 0", "F15.1 .190189"),
    # Plague (F15.2)
    ("plague_min_colonists", 0x447f6c, "", 1, "0x447f22 plague", "start: colonists (+0x30) above this", "F15.2 .190828"),
    ("plague_length_random", 0x447f75, "", 1, "0x447f22", "'Plague': length = draw below this + plague_length_add", "F15.2 .190828"),
    ("plague_length_add", 0x447f7d, "", 1, "0x447f22", "", "F15.2 .190828"),
    ("plague_cure_below", 0x447f92, "", 1, "0x447f22", "each step: colonists below this -> cured, message 72", "F15.2 .190828"),
    ("plague_death_shift", 0x447fcf, "", 1, "0x447f22", "deaths = colonists >> this (a quarter, rounded down)", "F15.2 .190828"),
    # Earthquake (F15.4)
    ("quake_roll", 0x448342, "", 1, "0x448271 earthquake", "'Earthquake2': another 50 labor of damage while a draw below this is under quake_chance", "F15.4 .191838"),
    ("quake_chance", 0x44834a, "", 1, "0x448271", "", "F15.4 .191838"),
    ("quake_damage", 0x44830e, "", 1, "0x448271", "labor of damage per hit, up to the building's full labor cost (0x4295cd)", "F15.4 .191838"),
    ("quake_percent", 0x448360, "", 1, "0x448271", "damage x this / labor built", "F15.4 .191838"),
    ("quake_word_step", 0x448366, "", 4, "0x448271", "word index = percent / this, + 1 when there is any damage", "F15.4 .191838"),
    # Celebration (F15.6)
    ("celebration_min_morale", 0x448058, "", 1, "0x44800e celebration", "morale (+0x27) at least this", "F15.6 .192623"),
    ("celebration_divisor", 0x448060, "", 4, "0x44800e", "credits = larger of celebration_credits and colonists / this", "F15.6 .192623"),
    ("celebration_credits", 0x44806d, "", 4, "0x44800e", "", "F15.6 .192623"),
    ("celebration_morale", 0x448097, "", 1, "0x44800e", "morale set to this", "F15.6 .192623"),
    # New resources, faulty scan (F15.7)
    ("bonus_kind_count", 0x4480ff, "", 1, "0x4480bf new resources", "'Bonus2': kind index = draw below this (0x44813d faulty scan the same, 0x44817d)", "F15.7 .192842"),
    ("bonus_squares", 0x43c4b6, "", 1, "0x43c4a4 add bonus", "'AddB': start square = draw below this, then forward, wrapping", "F15.7 .192842"),
    # Natives join (F15.8)
    ("natives_min_morale", 0x44820c, "", 1, "0x4481bb natives join", "morale above this", "F15.8 .193495"),
    ("natives_random", 0x448215, "", 1, "0x4481bb", "'Natives2': joiners = (draw below this + 1) x morale, cut to free housing", "F15.8 .193495"),
    # Black-market scandals (Formulas 14)
    ("scandal_percent", 0x4485c2, "", 4, "0x448560 scandal roll", "chance = base x race row 45 / this + deal word +6 / scandal_credit_divisor", "Formulas 14 .59302"),
    ("scandal_credit_divisor", 0x4485d0, "", 4, "0x448560", "deal word +6 is never written", "Formulas 14 .59302"),
    ("scandal_roll", 0x44860b, "", 1, "0x448560", "'Scandal': scandal when a draw below this is under the chance", "Formulas 14 .59302"),
    ("scandal_max_severity", 0x448634, "", 4, "0x448560", "severity = player +0xa + deal severity, at most this", "Formulas 14 .59443"),
    ("scandal_riot_roll", 0x4486bc, "", 1, "0x448560", "'Scandal3': riot when a draw below this is under the row's riot chance", "Formulas 14 .59589"),
    ("scandal_riot_add", 0x4486d2, "", 1, "0x448560", "'Scandal4': riot size = draw below (colonists + this) >> scandal_riot_shift; message 62; 0x440045", "Formulas 14"),
    ("scandal_riot_shift", 0x4486dd, "", 1, "0x448560", "", "Formulas 14"),
    ("deal_log_entries", 0x448754, "", 1, "0x448560", "entries per colony in the deal log 0x574c5c (8 bytes each)", "Formulas 14 .59302"),
    ("deal_log_players", 0x448761, "", 1, "0x448560", "colonies", "Formulas 14 .59302"),
]
# Opcode bytes of each constant's instruction, ending just before the immediate.
OPCODES = {
    "message_records": (0x436458, "83f8"), "log_entries": (0x437064, "833dd8205700"),
    "log_text_end": (0x436fb3, "3d"), "advisor_video_mod": (0x43652f, "b9"),
    "events_after_turn": (0x44877d, "833d00d54e00"), "create_roll": (0x44879d, "6a"),
    "create_roll_compare": (0x4487a4, "83f8"), "event_types": (0x4487ae, "6a"),
    "event_slots_run": (0x4487d9, "83fb"), "event_slots": (0x447ef1, "83f8"),
    "plague_min_colonists": (0x447f68, "66837830"), "plague_length_random": (0x447f74, "6a"),
    "plague_length_add": (0x447f7b, "83c0"), "plague_cure_below": (0x447f8e, "66837830"),
    "plague_death_shift": (0x447fcd, "c1fe"), "quake_roll": (0x448341, "6a"), "quake_chance": (0x448348, "83f8"),
    "quake_damage": (0x44830c, "83c0"), "quake_percent": (0x44835d, "6b45fc"), "quake_word_step": (0x448365, "b9"),
    "celebration_min_morale": (0x448056, "83f8"), "celebration_divisor": (0x44805f, "b9"),
    "celebration_credits": (0x44806a, "c745f8"), "celebration_morale": (0x448094, "c64327"),
    "bonus_kind_count": (0x4480fe, "6a"), "bonus_squares": (0x43c4b5, "6a"),
    "natives_min_morale": (0x44820a, "83f8"), "natives_random": (0x448214, "6a"),
    "scandal_percent": (0x4485c1, "b9"), "scandal_credit_divisor": (0x4485cf, "b9"), "scandal_roll": (0x44860a, "6a"),
    "scandal_max_severity": (0x448631, "c745ec"), "scandal_riot_roll": (0x4486bb, "6a"),
    "scandal_riot_add": (0x4486d0, "83c0"), "scandal_riot_shift": (0x4486db, "c1ef"),
    "deal_log_entries": (0x448751, "837df8"), "deal_log_players": (0x44875e, "837dfc"),
}


def read_constants(exe):
    C = {}
    for name, a, _pre, size, routine, meaning, spec in CONSTANTS:
        at, pre = OPCODES[name]
        if at + len(bytes.fromhex(pre)) != a:
            raise ValueError("%s: opcode 0x%x + %d bytes is not 0x%x" % (name, at, len(pre) // 2, a))
        v = imm(exe, at, pre, size, name)
        C[name] = dict(value=v if name != "log_text_end" else "0x%x" % v, at="0x%x" % at, routine=routine, spec=spec)
        if meaning:
            C[name]["meaning"] = meaning
    # Instructions without an immediate, checked as bytes.
    check_bytes(exe, 0x448460, bytes.fromhex("d1ff"), "crop plague sar edi,1")
    C["crop_food_shift"] = dict(value=1, at="0x448460", routine="0x448417 crop plague",
                                meaning="food burned = stored food (+0x3e) >> this (sar edi,1)", spec="F15.3 .191532")
    check_bytes(exe, 0x436526, bytes.fromhex("a801"), "advisor even test")
    C["advisor_first_even_test"] = dict(value=1, at="0x436526", routine="0x4364c0 show",
                                        meaning="test al,1: an even draw plays the first video (1/2 + 1/2 x 1/5 = 3 in 5)", spec=".247584")
    check_bytes(exe, 0x4364cd, bytes.fromhex("c1e004"), "log entry shl 4")
    C["log_entry_bytes"] = dict(value=16, at="0x4364cd", routine="0x4364c0", meaning="shl eax,4: log entry size", spec=".246251")
    C["log_text_start"] = dict(value="0x%x" % u(exe, 0x47a85c, "<I"), at="0x47a85c", routine="0x436f73",
                               meaning="next-free text pointer as the exe starts it (reset when the log is cleared)", spec=".246251")
    check_bytes(exe, 0x44878f, bytes.fromhex("833d209c490000"), "tutorial test")
    C["no_events_in_tutorial"] = dict(value="0x499c20", at="0x44878f", routine="0x448774",
                                      meaning="cmp d[0x499c20],0 / jne: no event is created while the tutorial runs", spec="F15.1")
    return C


def post_sites(exe, asm_path):
    """Calls of 0x437021 / 0x437118: E8 rel32 scan of the code section, message numbers from code.asm."""
    va, size, raw, rsize = exe.secs[0]
    d = exe.data
    found = set()
    for o in range(raw, raw + rsize - 5):
        if d[o] == 0xE8:
            tgt = (va + o - raw + 5 + struct.unpack_from("<i", d, o + 1)[0]) & 0xFFFFFFFF
            if tgt in (POST, POST_EXTRA):
                found.add(va + o - raw)
    lines = open(asm_path, encoding="utf-8", errors="replace").read().splitlines()
    sites = []
    rx = re.compile(r"^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*(\w+)\s*(.*)$")
    for i, l in enumerate(lines):
        m = rx.match(l)
        if not m or m.group(2) != "call":
            continue
        tgt = m.group(3).strip()
        if tgt not in ("0x437021", "0x437118"):
            continue
        at = int(m.group(1), 16)
        pushes = []
        for k in range(i - 1, max(i - 40, 0), -1):
            mm = rx.match(lines[k])
            if mm and mm.group(2) == "push":
                pushes.append(mm.group(3).strip())
                if len(pushes) == 2:
                    break
        msg = pushes[1] if len(pushes) == 2 else None
        sites.append((at, int(tgt, 16), msg))
    asm_set = {a for a, _, _ in sites}
    if asm_set != found:
        raise ValueError("post sites: exe scan %d, code.asm %d, differ at %s" %
                         (len(found), len(asm_set), sorted("0x%x" % a for a in asm_set ^ found)[:10]))
    return sorted(sites)


def build(exe, names, asm_path):
    T = {}
    unit = lambda c: names.get(("unit", c))
    res = lambda c: names.get(("res", c))
    sites = post_sites(exe, asm_path)
    by_msg = {}
    passthrough = []
    for at, tgt, msg in sites:
        if msg and re.fullmatch(r"0x[0-9a-f]+", msg):
            by_msg.setdefault(int(msg, 16), []).append(["0x%x" % at, "0x%x" % tgt])
        else:
            passthrough.append(["0x%x" % at, "0x%x" % tgt, msg])
    # 1. Event message table.
    check_bytes(exe, 0x43644b, bytes.fromhex("0fbf0c4d") + struct.pack("<I", MSG_TABLE + 6), "lookup by number")
    check_bytes(exe, 0x436448, bytes.fromhex("8d0cc0"), "lookup stride lea ecx,[eax+eax*8]")
    recs = []
    for i in range(MSG_COUNT):
        b = exe.read(MSG_TABLE + MSG_SIZE * i, MSG_SIZE)
        pri, handler, num, cat, pic, sit, tptr = struct.unpack("<hIhhhhI", b)
        r = dict(index=i, number=num, priority=pri, category=cat, category_name=CATEGORIES.get(cat),
                 picture=pic, advisor_situation=sit, advisor_situation_name=SITUATIONS[sit][0],
                 advisor_code=SITUATIONS[sit][1], handler="0x%x" % handler, handler_does=HANDLERS.get(handler),
                 text_ptr="0x%x" % tptr, text=text(exe, tptr), posted_at=by_msg.get(num, []))
        recs.append(r)
    T["event_messages"] = dict(
        title="Event messages: priority, handler, number, category, picture, advisor situation, text",
        address="0x47a8a0", element="18-byte record x 98 (records 0-97; record i holds message i)",
        fields=[["0-1", "priority", "int16"], ["2-5", "handler", "code pointer, called with the log index"],
                ["6-7", "number", "int16, the message number (the key every lookup uses)"],
                ["8-9", "category", "int16, Message Viewing Options switch 0-13, or -1 (stored 0xffff) = always logged"],
                ["10-11", "picture", "int16, frame of sprite group 014 (64x64; the Event Log uses the 32x32 frame of 0x483fcc)"],
                ["12-13", "advisor_situation", "int16, race advisor clip situation (Assets: Race advisor situations)"],
                ["14-17", "text_ptr", "pointer to the message text, a printf-style format filled by 0x461e8c (message 30's is \"%s\")"]],
        index=["record = message number; 0x436440 searches 98 records by bytes 6-7 and returns 0 when none matches"],
        readers=[["0x43644b", "0x436440 find by number", "number w[+6], stride 18 (lea [n+n*8], x2)"],
                 ["0x437049", "0x437021 post", "category w[+8]; -1 skips the switch test"],
                 ["0x437070", "0x437021", "priority w[+0] when the log is full (0x436e83 make room)"],
                 ["0x437099", "0x437021", "text pointer d[+14] as the format for 0x461e8c (arguments 3-6)"],
                 ["0x436ea8", "0x436e83 make room", "priority of entry 0 only, after the log is sorted highest first (0x436e95)"],
                 ["0x436f88", "0x436f73 log", "priority"],
                 ["0x436481", "0x436463 sort compare", "priority, highest first"],
                 ["0x4364e4", "0x4364c0 show one", "category w[+8], advisor situation w[+12], handler d[+2]"],
                 ["0x43668f", "0x4364c0 show one", "picture w[+10]"],
                 ["0x4367f4", "0x4366e5 Events dialog", "handler d[+2], called unless 0x436aa8 (and on Cancel only 0x436d06 ones)"],
                 ["0x437232", "0x43722d any shown?", "category and handler of each logged message"],
                 ["0x458f20", "0x458efa Event Log", "picture w[+10] -> 32x32 frame of 0x483fcc"]],
        spec="Appendix: Event messages .118267 (tables .118380, .118890); Assets: Event messages .107777 (table .108114)",
        note=("Record 0 (\"No event.\", picture 1) is what an unknown number finds. Messages 4, 11, 12, 35, 36, 37, 68, 77, 78, 80 to 83, 87 to 89 and 91 have "
              "no post site. Text arguments (%s, %d) come from the post call's arguments 3-6; 0x437118 also stores two extra "
              "dwords in the log entry (+8, +0xc). Message switches: setup.json table message_switches (0x47fafc); category -1 "
              "is shown only while 0x47faf8 = 1. Computer players get the message through their handler table 0x470b24 "
              "(computer_players.json). Message texts are also in strings.json."),
        records=recs)
    T["post_sites"] = dict(
        title="Every call that posts an event message",
        routines={"0x437021": "post(player, message, a3, a4, a5, a6)", "0x437118": "post with two extra log fields (player, message, a3..a6, x, y)"},
        method="E8 rel32 scan of the exe code section; message = the second push before the call (code.asm)",
        count=len(sites), never_posted=[r["number"] for r in recs if r["index"] and not r["posted_at"]],
        passthrough=passthrough,
        spec="Appendix: Event messages .441024; dumps/message_posts.txt",
        note="by message: see posted_at in event_messages.records ([call address, routine]).")
    # 2. Random event handlers.
    check_bytes(exe, 0x4487cf, bytes.fromhex("8b0485") + struct.pack("<I", 0x4808E4), "event handler read")
    h = dwords(exe, 0x4808E4, 9)
    T["random_event_handlers"] = dict(
        title="Random event routine by event type (record +0 of the 50 x 28-byte slots at 0x5749a0)",
        address="0x4808e4", element="code pointer x 9", index=["event type 0-8 (type = random below 8 + 1)"],
        readers=[["0x4487cf", "0x448774 event step", "slot dword +0 x 4; each routine gets the slot"]],
        spec="F15.1 .190189 - F15.8",
        values=[[t, "0x%x" % a, EVENT_TYPES[t]] for t, a in enumerate(h)],
        slot_fields=[["+0", "type (0 = free)"], ["+4", "territory pointer (0 = pick one: random below TERR_COUNT, + 1)"],
                     ["+8", "plague turns left; ion storm count"]])
    # 3. Bonus kinds, names, square types.
    for a in (0x448107, 0x448185):
        check_bytes(exe, a, bytes.fromhex("ff34bd") + struct.pack("<I", 0x4808A0), "bonus kind read")
    for a in (0x44811d, 0x44819b):
        check_bytes(exe, a, bytes.fromhex("ff34bd") + struct.pack("<I", 0x4A1300), "bonus name read")
    check_bytes(exe, 0x43c4c0, bytes.fromhex("8b3cb5") + struct.pack("<I", 0x47F2EC), "bonus square type read")
    kinds = list(struct.unpack("<5i", exe.read(0x4808A0, 20)))
    bnames = [text(exe, p) for p in dwords(exe, 0x4A1300, 5)]
    sq = list(struct.unpack("<7i", exe.read(0x47F2EC, 28)))
    T["bonus_kinds"] = dict(
        title="Bonus kinds of the new-resources and faulty-scan events, their message names and square types",
        addresses={"kinds": "0x4808a0", "names": "0x4a1300", "square_type": "0x47f2ec"},
        element="kinds int32 x 5 (resource codes); names char* x 5; square_type int32 x 7 by resource code",
        index=["kinds and names: draw below 5 ('Bonus2' / 'NoBonus2')", "square_type: resource code 0-6"],
        readers=[["0x448107", "0x4480bf new resources", "kinds[draw] -> 0x43c4a4"], ["0x448185", "0x44813d faulty scan", "kinds[draw] -> 0x43c515"],
                 ["0x451813", "0x4517e2 Shaman mission (F27.6)", "kinds[draw]"], ["0x44811d", "0x4480bf", "names[draw], message 85"],
                 ["0x44819b", "0x44813d", "names[draw], message 79"],
                 ["0x43c4c0", "0x43c4a4 add bonus", "square type (+0x142 & 0xfff) must equal square_type[kind]; bonus byte +0x144 = kind"]],
        spec="F15.7 .192842; F27.6 .435527",
        note="0x43c515 (faulty scan) starts at a random square (0x43c521) and, going on from there round the 36 squares, removes the first whose bonus byte is the kind, with no square-type test.",
        values=[dict(draw=i, kind=k, resource=res(k), message_name=bnames[i], square_type=sq[k],
                     square_type_name=SQUARE_TYPES[sq[k]]) for i, k in enumerate(kinds)],
        square_type=sq)
    # 4. Earthquake words.
    check_bytes(exe, 0x448386, bytes.fromhex("ff3485") + struct.pack("<I", 0x4A1314), "quake word read")
    qw = [text(exe, p) for p in dwords(exe, 0x4A1314, 7)]
    T["earthquake_words"] = dict(
        title="Damage words of message 75", address="0x4a1314", element="char* x 7",
        index=["0 when no damage, else damage x 100 / labor built / 20 + 1 (1-6)"],
        readers=[["0x448386", "0x448271 earthquake", "d[index x 4]"]],
        spec="F15.4 .191838", note="0x4a1330 after it is the 'Waiting for Game' title, not part of this table.",
        values=qw)
    # 5. Scandals.
    check_bytes(exe, 0x4485a8, bytes.fromhex("0fbf0485") + struct.pack("<I", 0x4808B4), "scandal base read")
    check_bytes(exe, 0x448624, bytes.fromhex("0fbf1495") + struct.pack("<I", 0x4808B6), "scandal severity read")
    check_bytes(exe, 0x44864d, bytes.fromhex("0fbf3c55") + struct.pack("<I", 0x4808C4), "severity row read")
    check_bytes(exe, 0x4485b7, bytes.fromhex("0fbf1455") + struct.pack("<I", 0x4B8876), "race row 45 read")
    base = words(exe, 0x4808B4, 8)
    sev = words(exe, 0x4808C4, 15)
    T["scandal_deals"] = dict(
        title="Black-market scandal chance and severity by kind of deal", address="0x4808b4",
        element="2 x int16 per kind (base chance %, severity) x 4",
        index=["deal kind (deal log word +4): " + ", ".join("%d %s" % (i, k) for i, k in enumerate(DEAL_KINDS))],
        readers=[["0x4485a8", "0x448560 scandal roll", "base w[kind x 4]"], ["0x448624", "0x448560", "severity w[kind x 4 + 2]"]],
        loggers=DEAL_LOGGERS,
        spec="Formulas 14 .59302, .59443",
        note="Race factor: races.csv row 45 (working table 0x4b8600 + 14 x 45 = 0x4b8876, read at 0x4485b7).",
        values=[dict(kind=i, name=DEAL_KINDS[i], base_chance=base[2 * i], severity=base[2 * i + 1]) for i in range(4)])
    T["scandal_severity"] = dict(
        title="What a scandal of each severity does", address="0x4808c4", element="3 x int16 per row x 5 (severity 0-4)",
        index=["severity = player +0xa (never written, 0) + the deal's severity, at most 4"],
        readers=[["0x44864d", "0x448560", "w[sev x 6]: morale lost here = draw below it ('Scandal2') + it"],
                 ["0x448658", "0x448560", "w[sev x 6 + 2]: same in each other territory of the colony ('Scandal5'), 0 = none"],
                 ["0x448666", "0x448560", "w[sev x 6 + 4]: riot chance % ('Scandal3')"]],
        spec="Formulas 14 table .59588",
        note=("Here: morale cut held at 0 or more, message 70; riot: (draw below colonists + 3) >> 2 colonists die, message 62, "
              "0x440045 building damage. Elsewhere: the cut is not held at 0 (0x448730). Severity 0 is never used."),
        values=[dict(severity=s, morale_here=sev[3 * s], morale_elsewhere=sev[3 * s + 1], riot_chance=sev[3 * s + 2])
                for s in range(5)])
    # 6. Constants.
    T["constants"] = dict(title="Event, log and scandal values held as instruction constants (opcode bytes checked before each read)",
                          values=read_constants(exe))
    return dict(file="events.json", source="DEADLOCK.exe v1.31 (GOG), SHA-256 c60867df...",
                made_by="rewrite/tools/events.py",
                notes=["Values as stored in the exe; addresses are virtual addresses (image base 0x400000).",
                       "readers: [address of the instruction that reads the table, routine, how it indexes].",
                       "Random draws: every draw named here ('CreateRnd', 'Plague', ...) is a 'random below n' of the second generator, the game's own stream (0x440678, which draws from 0x4636fc; Formulas 30).",
                       "Elsewhere: message switches 0x47fafc in setup.json; advisor clip tables in audio_video.json; computer players' message reactions (0x470b24) in computer_players.json; Event Log frames 0x483fcc in sprite_groups.json; race row 45 in races.csv."],
                tables=T)


def dumps(obj):
    s = json.dumps(obj, indent=2, ensure_ascii=False)
    s = re.sub(r"\[\s+(-?\d+(?:,\s+-?\d+)*)\s+\]", lambda m: "[" + re.sub(r",\s+", ", ", m.group(1)) + "]", s)
    return re.sub(r"\[\s+(\"[^\"\n]*\"(?:,\s+(?:\"[^\"\n]*\"|-?\d+|null))*)\s+\]",
                  lambda m: "[" + re.sub(r",\s+", ", ", m.group(1)) + "]", s)


def ranges(text_):
    """'2–3' -> [2, 3]; '5' -> [5]."""
    a, _, b = text_.replace("–", "-").partition("-")
    return list(range(int(a), int(b or a) + 1))


def check(data, spec_path):
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    bad, n = [], [0]
    T = data["tables"]
    R = {r["number"]: r for r in T["event_messages"]["records"]}
    C = {k: v["value"] for k, v in T["constants"]["values"].items()}

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    def para(bid):
        return next(l for l in lines if l.startswith("[%s]" % bid)).replace("−", "-")

    def table(bid):
        i = next(k for k, l in enumerate(lines) if l.startswith("[%s]" % bid))
        out = []
        for l in lines[i + 1:]:
            if not re.match(r"\[\.\d+\] \|", l):
                break
            out.append([c.strip().replace("−", "-") for c in l.split("|")[1:-1]])
        return out

    def num(p, pat, what):
        m = re.search(pat, p)
        if not m:
            bad.append("%s: pattern %r not found" % (what, pat))
            return None
        return int(m.group(1))

    # A. Record layout (.118282, .118380)
    p = para(".118282")
    cmp("record size (.118282)", num(p, r"tables? of (\d+)-byte records", "size"), 18)
    cmp("table address (.118282)", re.search(r"at (0x[0-9a-f]+)", p).group(1), T["event_messages"]["address"])
    cmp("messages 1-97 (.118282)", sorted(k for k in R if k), list(range(1, num(p, r"numbered 1[–-](\d+)", "97") + 1)))
    cmp("record i holds message i", [r["number"] for r in T["event_messages"]["records"]], list(range(98)))
    cmp("lookup count", C["message_records"], 98)
    offs = {row[1].split(" ")[0]: row[0].replace("–", "-") for row in table(".118381")}
    cmp("field offsets (.118380)", [offs.get("Priority"), offs.get("Code"), offs.get("Message"), offs.get("Category"),
                                   offs.get("Picture:"), offs.get("Advisor"), offs.get("Pointer")],
        ["0", "2-5", "6", "8", "10", "12", "14-17"])
    # B. Priority and category (.118890)
    for msgs, pri, cat in table(".118891"):
        for m in ranges(msgs):
            cmp("message %d priority (.118890)" % m, R[m]["priority"], int(pri))
            cmp("message %d category (.118890)" % m, R[m]["category"], int(cat))
    # C. Picture and advisor situation (.108114)
    for msgs, pic, sit in table(".108115"):
        for m in ranges(msgs):
            cmp("message %d picture (.108114)" % m, R[m]["picture"], int(pic))
            cmp("message %d advisor situation (.108114)" % m, R[m]["advisor_situation"], int(sit))
    # D. Situation names and their message lists (.110006)
    for row in table(".110006"):
        s = int(row[0])
        cmp("situation %d name (.110006)" % s, SITUATIONS[s][0], row[1])
        cmp("situation %d code (.110006)" % s, SITUATIONS[s][1], row[2])
        m = re.match(r"messages? ([\d, –-]+?)(?:;|$)", row[4])
        if m:
            want = sorted(x for part in m.group(1).split(",") if part.strip() for x in ranges(part.strip()))
            got = sorted(k for k, r in R.items() if k and r["advisor_situation"] == s)
            cmp("situation %d messages (.110006)" % s, got, want)
    # E. Categories (.245134, .245980)
    p = para(".245134")
    cats = dict((int(a), b.strip()) for a, b in re.findall(r"(\d+) ([A-Z][A-Za-z ]+?)(?:,|;)", p.split("Categories:")[1]))
    cmp("category names (.245134)", {k: v for k, v in CATEGORIES.items() if k >= 0}, cats)
    cmp("switch count (.245134)", num(p, r"There are (\d+) three-state switches", "16"), 16)
    p = para(".245980")
    m = re.search(r"messages (\d+)[–-](\d+)", p)
    cmp("category -1 messages (.245980)", sorted(k for k, r in R.items() if r["category"] == -1),
        list(range(int(m.group(1)), int(m.group(2)) + 1)))
    # F. Log and display (.246251, .247584)
    p = para(".246251")
    cmp("log entries (.246251)", C["log_entries"], num(p, r"at most (\d+) messages", "50"))
    cmp("log entry bytes (.246251)", C["log_entry_bytes"], num(p, r"(\d+) bytes each", "16"))
    kb = num(p, r"(\d+) KB of text", "3")
    cmp("log text (.246251)", int(C["log_text_end"], 16) + 1 - int(C["log_text_start"], 16), kb * 1024 if kb else None)
    cmp("log text start (.246251)", C["log_text_start"], re.search(r"text \((0x[0-9a-f]+)\)", p).group(1))
    p = para(".247584")
    cmp("advisor odds first (.247584)", (num(p, r"(\d+) times in 5 for the first", "3")), 3)
    cmp("advisor mod (.247584)", C["advisor_video_mod"], num(p, r"then 1 time in (\d+)", "5"))
    # G. Handlers (.244936 rows; exe_facts)
    cmp("handler message 30", R[30]["handler"], "0x436aaf")
    cmp("handler messages 92-94", [R[m]["handler"] for m in (92, 93, 94)], ["0x436d06"] * 3)
    # H. Never posted (.441024)
    p = para(".441024")
    m = re.search(r"messages ([\d, –and-]+) have no post site", p)
    want = sorted(x for part in m.group(1).replace("and", ",").split(",") if part.strip() for x in ranges(part.strip()))
    cmp("never posted (.441024)", T["post_sites"]["never_posted"], want)
    # I. Event step (F15.1 .190189)
    p = para(".190189")
    cmp("events after turn (.190189)", C["events_after_turn"], num(p, r"After turn (\d+)", "8"))
    cmp("type draw (.190189)", C["event_types"], num(p, r"random below (\d+), plus 1", "8"))
    cmp("event slots (.190189)", C["event_slots"], num(p, r"keeps up to (\d+) events", "50"))
    cmp("slots run (.190189)", C["event_slots_run"], num(p, r"only runs the first (\d+)", "25"))
    cmp("create roll (.190189)", [C["create_roll"], C["create_roll_compare"]],
        [num(p, r"a draw below (\d+) \(\"CreateRnd\"\)", "100"), num(p, r"is compared with (\d+)", "100")])
    cmp("tutorial flag (.190189)", C["no_events_in_tutorial"], "0x499c20" if "never in the tutorial (0x499c20" in p else None)
    cmp("handler table (.190189)", T["random_event_handlers"]["address"], re.search(r"handlers (0x[0-9a-f]+)", p).group(1))
    p = next(l for l in lines if l.startswith("[.541747]") or "Scandal effects (Exe, 0x448560" in l)
    cmp("riot add (.541747)", C["scandal_riot_add"], num(p, r"random number below \(colonists \+ (\d+)\)\)", "3"))
    cmp("riot divisor (.541747)", 1 << C["scandal_riot_shift"], num(p, r"\) ÷ (\d+) colonists die", "4"))
    cmp("riot message (.541747)", 62, num(p, r"\(message (\d+) to the territory's owner[^\"]*\"The madness", "62"))
    cmp("scandal message (.541747)", 70, num(p, r"gets message (\d+)", "70"))
    cmp("post sites (.196190)", T["post_sites"]["count"], num(para(".196190"), r"All (\d+) places", "98"))
    types = [v[2] for v in T["random_event_handlers"]["values"][1:]]
    p0 = para(".59780")
    want = [w.strip() for w in re.sub(r" \([^()]*\)", "", re.search(r"drawn evenly from eight \([^()]*\): (.*?)\. The event", p0).group(1)).split(",")]
    want = [w.replace("new bonus square", "new resources").replace("natives join", "natives join") for w in want]
    cmp("event types (.59780)", sorted(types), sorted(want))
    # J. Plague (.190828)
    p = para(".190828")
    cmp("plague start (.190828)", C["plague_min_colonists"], num(p, r"more than (\d+) colonists", "50"))
    cmp("plague length (.190828)", [C["plague_length_add"], C["plague_length_add"] + C["plague_length_random"] - 1],
        [num(p, r"length of (\d+) or", "2"), num(p, r"length of \d+ or (\d+)", "3")])
    cmp("plague cure (.190828)", C["plague_cure_below"], num(p, r"fewer than (\d+) colonists it is cured", "50"))
    cmp("plague quarter (.190828)", 1 << C["plague_death_shift"], 4 if "a quarter of the colonists die" in p else None)
    # K. Crop plague, earthquake (.191532, .191838)
    cmp("crop half (.191532)", 1 << C["crop_food_shift"], 2 if "Half the food" in para(".191532") else None)
    p = para(".191838")
    cmp("quake chance (.191838)", C["quake_chance"] * 100 // C["quake_roll"], num(p, r"(\d+)% chance", "25"))
    cmp("quake damage (.191838)", C["quake_damage"], num(p, r"chance of (\d+) labor", "50"))
    cmp("quake step (.191838)", C["quake_word_step"], num(p, r"under (\d+)%", "20"))
    words_ = re.findall(r"\"([a-z ]+)\"", p.split("With no damage")[0])
    cmp("quake words (.191838)", [w.split(" amounts")[0] for w in T["earthquake_words"]["values"][1:]], words_)
    m = re.search(r"With no damage the word is \"([a-z]*)\"", p)
    cmp("quake word 0 (.191838)", T["earthquake_words"]["values"][0], m.group(1) if m else None)
    # L. Celebration (.192623)
    p = para(".192623")
    cmp("celebration morale (.192623)", C["celebration_min_morale"], num(p, r"morale of (\d+) or more", "90"))
    cmp("celebration credits (.192623)", C["celebration_credits"], num(p, r"larger of (\d+) credits", "50"))
    cmp("celebration divisor (.192623)", C["celebration_divisor"], num(p, r"colonists ÷ (\d+)", "10"))
    cmp("celebration set (.192623)", C["celebration_morale"], num(p, r"set to (\d+)", "100"))
    # M. Bonus kinds (.192842)
    p = para(".192842")
    order = [w.strip() for w in re.search(r"evenly from ([a-z, ]+?)\. ", p).group(1).replace(" and ", ", ").split(",")]
    cmp("bonus kinds order (.192842)", [v["resource"].lower() for v in T["bonus_kinds"]["values"]], order)
    pairs = dict((b, a) for a, b in re.findall(r"(food|energy|endurium|wood|iron) on ([a-z ]+?)(?:,| \()", p))
    for v in T["bonus_kinds"]["values"]:
        cmp("bonus %s square (.192842)" % v["resource"], v["square_type_name"].lower(),
            next((k for k, r in pairs.items() if r == v["resource"].lower()), None))
    cmp("bonus squares (.192842)", C["bonus_squares"], num(p, r"wrapping round the (\d+)", "36"))
    cmp("bonus messages (.192842)", [num(p, r"\(message (\d+)\)\. Faulty", "85"), num(p, r"completely \(message (\d+)\)", "79")], [85, 79])
    # N. Natives (.193495)
    p = para(".193495")
    cmp("natives morale (.193495)", C["natives_min_morale"], num(p, r"morale above (\d+)", "80"))
    cmp("natives random (.193495)", C["natives_random"], num(p, r"random number below (\d+)", "10"))
    # O. Scandals (.59302, .59443, .59588)
    p = para(".59302")
    for v in T["scandal_deals"]["values"]:
        cmp("scandal base %s (.59302)" % v["name"], v["base_chance"], num(p, v["name"] + r" (\d+)", v["name"]))
    cmp("scandal credit divisor (.59302)", C["scandal_credit_divisor"], num(p, r"deal log ÷ (\d+)", "20"))
    cmp("deal log entries (.59302)", C["deal_log_entries"], num(p, r"\((?:table 0x574c5c, )?(\d+) entries each", "25"))
    p = para(".59443")
    cmp("severity info/res (.59443)", [T["scandal_deals"]["values"][i]["severity"] for i in (0, 1)],
        [num(p, r"information and resources (\d+)", "1")] * 2)
    cmp("severity tech/units (.59443)", [T["scandal_deals"]["values"][i]["severity"] for i in (2, 3)],
        [num(p, r"technology and units (\d+)", "2")] * 2)
    cmp("severity cap (.59443)", C["scandal_max_severity"], num(p, r"caps the sum at (\d+)", "4"))
    for row in table(".59589"):
        s = int(row[0])
        v = T["scandal_severity"]["values"][s]
        a = v["morale_here"]
        cmp("severity %d here (.59588)" % s, "%d–%d" % (a, 2 * a - 1), row[1].replace("-", "–"))
        b = v["morale_elsewhere"]
        cmp("severity %d elsewhere (.59588)" % s, "none" if b == 0 else "%d–%d" % (b, 2 * b - 1), row[2].replace("-", "–"))
        cmp("severity %d riot (.59588)" % s, "%d%%" % v["riot_chance"], row[3])

    for b in bad:
        print("DIFF " + b)
    print("checked %d values against %s: %d difference(s)" % (n[0], os.path.normpath(spec_path), len(bad)))
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--asm", default=os.path.join(TOOLS, "code.asm"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "events.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    data = build(Exe(a.exe), load_names(a.names), a.asm)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    print("wrote %d tables to %s" % (len(data["tables"]), os.path.normpath(a.out)))
    if a.check and not check(data, a.spec):
        sys.exit(1)


if __name__ == "__main__":
    main()
