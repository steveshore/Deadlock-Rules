"""races.py - write rewrite/data/races.csv from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 4. Reads the race table straight from the exe:
  0x499184  race table, 54 rows of 16 bytes = 8 signed words: races 0-6 (ChCh-t, Cyth,
            Human, Maug, Re'Lu, Tarth, Uva Mosk), then the neutral value (spec Formulas 8
            .53375, .139729); copied at game start by 0x41f02c (esi = 0x499184, 0x36
            rows) into the working table 0x4b8600 (14 bytes a row, 7 players' races)
and writes one CSV row per table row (column "row" = row number). The field names and
the reader of each row in the working table are this script's own (from the spec and the
code; rows 0-17 are read by bar code, 0x429ea5 and 0x429ff7). Two derived columns give
what the "All have best" racial-abilities option copies (0x41f0cd).
Uses the exe reader of buildings.py (same folder).

Usage (any Python 3.8+, no packages):
  python -I races.py [--exe PATH] [--names PATH] [--out PATH]
  python -I races.py --check [--spec PATH]   also compares with the rules spec
Defaults as in buildings.py; out = ../data/races.csv.
--check reads the spec's race modifiers table (.53375), the notes on the other rows
(.139729, .54301), the "None" option's neutral values (.77462), F11.1's race rows,
F24.1's row 49 and the housing row (.50870), and prints every difference; exit code 1
if any.
"""
import argparse, csv, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, load_names, TOOLS, DEF_EXE  # noqa: E402

RACE_TABLE, ROW_SIZE, ROWS = 0x499184, 16, 54
RACE_COLS = ["chch_t", "cyth", "human", "maug", "relu", "tarth", "uva_mosk", "neutral"]
# Rows that "All have best" fills with the lowest value of the 7 races (starting from 100);
# every other row gets the highest (starting from 0). Compare list in 0x41f0cd.
BEST_LOWEST = {21, 22, 40, 42, 45, 47}

# (field, reader in the code of the working table 0x4b8600 + 14 x row; spec reference)
ROW_INFO = {
    0: ("rate %, bar code 0 (no bar uses it)", "0x429ea5, 0x429ff7 (by bar code)", "Formulas 8"),
    1: ("rate %, bar code 1 (no bar uses it)", "0x429ea5, 0x429ff7 (by bar code)", "Formulas 8"),
}
for _r, _bar in enumerate(["construction", "iron", "endurium", "research", "electronic parts",
                           "culture", "art", "steel", "triidium", "units (unit building)", "food",
                           "wood", "trade", "energy", "anti-matter pods", "upgrade"], 2):
    ROW_INFO[_r] = ("rate %%, bar code %d %s" % (_r, _bar), "0x429ea5, 0x429ff7 (by bar code)",
                    "Formulas 8")
ROW_INFO.update({
    18: ("housing and overpopulation limit %", "0x418c5a, 0x428149, 0x43f80d", "Formulas 8, .50870"),
    19: ("population growth %", "0x43f8d9", "Formulas 8"),
    20: ("tax income %", "0x43f621, 0x4414bb", "Formulas 8"),
    21: ("riot threshold (morale %; 0 = never riots)", "0x413f72 and 17 more", "Formulas 8"),
    22: ("half the riot threshold (never read)", "none", ".139729"),
    23: ("attack: infantry, Command Corps, Scouts, Colonizers", "0x423cc2", "F11.1"),
    24: ("defense: infantry, Command Corps, Scouts, Colonizers", "0x423e01", "F11.1"),
    25: ("Mind Blast (Command Corps; damage of a hit)", "0x42407a, 0x43bdae", "F11.1"),
    26: ("Mind Control (Command Corps; range squared, sub-grid steps)", "0x4240e3, 0x43bddd", "F11.1"),
    27: ("Berserk order (infantry; switch)", "0x424122, 0x45037a, 0x456380", "F11.1"),
    28: ("Juggernaut order (infantry; switch)", "0x424161, 0x4503a7, 0x4563b2", "F11.1"),
    29: ("attack: artillery", "0x423ce9", "F11.1"),
    30: ("defense: artillery", "0x423e28", "F11.1"),
    31: ("attack: aircraft", "0x423cf6", "F11.1"),
    32: ("defense: aircraft", "0x423e35", "F11.1"),
    33: ("attack: Sea Transports and warships", "0x423d03", "F11.1"),
    34: ("defense: Sea Transports and warships", "0x423e42", "F11.1"),
    35: ("attack: warheads", "0x423d2a", "F11.1"),
    36: ("defense: warheads", "0x423e69", "F11.1"),
    37: ("attack: fortifications", "0x423d37", "F11.1"),
    38: ("defense: fortifications", "0x423e76", "F11.1"),
    39: ("base hit chance", "0x424018", "F11.1"),
    40: ("battle move delay", "0x423ed6", "F11.1"),
    41: ("Subvert mission (Scouts; switch)", "0x455d62", ".139729"),
    42: ("spy caught base", "0x450f6e", ".54301, Formulas 13"),
    43: ("spy catching bonus", "0x450f88", ".54301, Formulas 13"),
    44: ("Steal Technology success %", "0x4518db", ".54301"),
    45: ("black-market scandal chance %", "0x4485b7", "Formulas 8"),
    46: ("see everything (switch)", "0x441ca4", ".139729, F23.6"),
    47: ("shipping price change per unit", "0x443f0b", "F22.1"),
    48: ("infantry Spy mission (switch)", "0x455c8a", ".139729"),
    49: ("two-level technology view (switch)", "0x44dd21", "F24.1"),
    50: ("Poison Land mission (Scouts; switch)", "0x455d41", ".139729"),
    51: ("Shaman Dance mission (Command Corps; success %)", "0x455dbd, 0x4517f1", ".139729"),
    52: ("Mechanical Sabotage mission (Scouts; switch)", "0x455d83", ".139729"),
    53: ("Steal Resources mission (Scouts; switch)", "0x455da4", ".139729"),
})

HEADER_NOTE = """\
# races.csv - DEADLOCK.exe v1.31 (GOG, SHA-256 c60867df...), made by rewrite/tools/races.py
# One row per row of the race table 0x499184 (16 bytes); row = row number. Bytes 2k-2k+1 = race k as a signed 16-bit little-endian word:
#   0 chch_t, 1 cyth, 2 human, 3 maug, 4 relu, 5 tarth, 6 uva_mosk, 7 neutral (race names: rewrite/data/names.tsv race).
# At game start 0x41f02c fills the working table 0x4b8600 (row r, player race k at 0x4b8600 + 14r + 2k; saved as block 5) by the
#   racial-abilities option 0x47fb88 (spec Formulas 29): 0 Standard = columns 0-6; 1 None = the neutral column for every race;
#   2 All have best = the all_best column for every race; 3-9 One race for all = column (option - 3) for every race.
# all_best: best_pick "lowest" = the lowest of the 7 races but at most 100 (rows 21, 22, 40, 42, 45, 47), "highest" = the highest but at least 0.
# field, reader and spec_ref are this script's labels: reader = code that reads the row in the working table (0x4b8600 + 14 x row);
#   rows 0-17 are read by bar code (0x429ea5, 0x429ff7), bar names as in rewrite/data/names.tsv bar. A computer-player handicap or advantage
#   (+-20) is added to rows 0-17 and 20 of the working table at a new game (0x441497), but the table is built again before the first
#   turn (0x44310d calls 0x41f02c), so it never acts in play (spec .77881, P4).
"""


def read_races(exe):
    rows = []
    for i in range(ROWS):
        vals = struct.unpack("<8h", exe.read(RACE_TABLE + ROW_SIZE * i, ROW_SIZE))
        field, reader, ref = ROW_INFO[i]
        r = {"row": i, "field": field}
        r.update(zip(RACE_COLS, vals))
        if i in BEST_LOWEST:
            r["best_pick"], r["all_best"] = "lowest", min([100] + list(vals[:7]))
        else:
            r["best_pick"], r["all_best"] = "highest", max([0] + list(vals[:7]))
        r["reader"], r["spec_ref"] = reader, ref
        rows.append(r)
    return rows


def columns():
    return ["row", "field"] + RACE_COLS + ["all_best", "best_pick", "reader", "spec_ref"]


def write_csv(rows, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER_NOTE)
        w = csv.DictWriter(f, fieldnames=columns(), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


# ---------------------------------------------------------------- spec check
# Formulas 8 table (.53375): spec row label -> table rows
F8_ROWS = {"Food": [12], "Wood, iron, endurium, energy": [13, 3, 4, 15], "Research": [5],
           "Electronic parts": [6], "Trade": [14], "Art objects": [8], "Unit building": [11],
           "Population growth": [19], "Housing and overpopulation limit": [18], "Tax income": [20],
           "Riot threshold (morale %)": [21], "Infantry attack / defense": [23, 24],
           "Artillery defense": [30], "Ship attack / defense": [33, 34],
           "Fortification attack / defense": [37, 38], "Black-market scandal chance": [45]}
# one-race rows (.139729, F11.1, F24.1): row -> {race column: value}, every other race 0
ONE_RACE = {25: {1: 3}, 26: {4: 9}, 27: {2: 100}, 28: {5: 1}, 40: {0: -1}, 41: {4: 1}, 46: {4: 1},
            48: {6: 1}, 49: {3: 1}, 50: {1: 1}, 51: {6: 50}, 52: {3: 1}, 53: {0: 1},
            43: {3: 10}, 47: {2: -1}}


def num(s):
    return int(s.replace("−", "-").replace("+", ""))


def check(rows, names, spec_path):
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    text = "\n".join(lines)
    bad, n = [], [0]

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    def table(head):
        i = next(k for k, l in enumerate(lines) if l.startswith(head))
        for l in lines[i + 1:]:
            if not l.startswith("[") or "|" not in l:
                break
            yield [x.strip() for x in l.split("|")[1:-1]]

    # 0. race order against names.tsv and the spec's table head
    for k, col in enumerate(RACE_COLS[:7]):
        cmp("column %d race (names.tsv)" % k, re.sub(r"[^a-z]", "", names[("race", k)].lower()),
            col.replace("_", ""))

    # 1. Formulas 8 table .53375
    i = next(k for k, l in enumerate(lines) if l.startswith("[.53376] | Modifier |"))
    races = [x.strip() for x in lines[i].split("|")[2:-1]]
    for k, nm in enumerate(races):
        cmp("Formulas 8 column %d" % k, nm, names[("race", k)])
    seen = set()
    for c in table("[.53376] | Modifier |"):
        label, cells = re.sub(r" \((?:0x[0-9a-f]+(?:, )?)+\)$", "", c[0]), c[1:]   # the row's code addresses are not part of its name
        rr = F8_ROWS.get(label)
        if rr is None:
            bad.append("Formulas 8 row %r has no table row in this script" % label)
            continue
        seen.add(label)
        for k, cell in enumerate(cells):
            if cell == "none":
                want = [0]
            elif " / " in cell:
                want = [num(x) for x in cell.split(" / ")]
            else:
                want = [num(cell)] * len(rr)
            for j, row in enumerate(rr):
                cmp("Formulas 8 %s, %s (row %d)" % (label, races[k], row), rows[row][RACE_COLS[k]],
                    want[j] if j < len(want) else want[0])
    for label in F8_ROWS:
        if label not in seen:
            bad.append("Formulas 8 row %r not in the spec" % label)

    # 2. one-race rows (.139729, F11.1, F24.1, .54301, F22.1)
    for row, want in ONE_RACE.items():
        for k in range(7):
            cmp("row %d %s (one race only)" % (row, RACE_COLS[k]), rows[row][RACE_COLS[k]], want.get(k, 0))
    m = re.search(r"One row, 22 \(([^)]*)\)", text)
    for part in m.group(1).split(";")[0].split(","):
        nm, v = part.strip().rsplit(" ", 1)
        k = [names[("race", j)] for j in range(8)].index(nm)
        cmp("row 22 %s (.139729)" % nm, rows[22][RACE_COLS[k]], int(v))
    # .54301: construction ChCh-t 120%; spy caught base 10, Tarth 30; steal technology 20% (all); hit chance 0
    for k in range(7):
        cmp("row 2 construction %s (.54301)" % RACE_COLS[k], rows[2][RACE_COLS[k]], 120 if k == 0 else 100)
        cmp("row 42 spy caught base %s (.54301)" % RACE_COLS[k], rows[42][RACE_COLS[k]], 30 if k == 5 else 10)
        cmp("row 44 steal technology %s (.54301)" % RACE_COLS[k], rows[44][RACE_COLS[k]], 20)
        cmp("row 39 hit chance %s (.54301, F11.1)" % RACE_COLS[k], rows[39][RACE_COLS[k]], 0)
    # rates by bar code: rows 7, 9, 10, 16, 17 and the unused 0, 1 are 100 for every race
    for row in (0, 1, 7, 9, 10, 16, 17):
        for col in RACE_COLS:
            cmp("row %d %s (100: no race modifier)" % (row, col), rows[row][col], 100)
    # 3. neutral column (.77462): 100% everywhere, riot 20, spy base 10, steal technology 20, no abilities
    for r in rows:
        want = (100 if r["row"] <= 20 or r["row"] == 45 else
                {21: 20, 22: 10, 42: 10, 44: 20}.get(r["row"], 0))
        cmp("row %d neutral (.77462)" % r["row"], r["neutral"], want)
    # 4. the "All have best" picks (.77597: lowest for the "bad" rows such as riot threshold and spy caught)
    cmp("All have best: riot threshold lowest", 21 in BEST_LOWEST, True)
    cmp("All have best: spy caught lowest", 42 in BEST_LOWEST, True)

    print("checked %d values: %d differences" % (n[0], len(bad)))
    for b in bad:
        print("  " + b)
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "races.csv"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    exe = Exe(a.exe)
    rows = read_races(exe)
    write_csv(rows, a.out)
    print("wrote %d race-table rows to %s" % (len(rows), os.path.normpath(a.out)))
    if a.check and not check(rows, load_names(a.names), a.spec):
        sys.exit(1)


if __name__ == "__main__":
    main()
