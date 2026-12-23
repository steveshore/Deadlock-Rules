"""units.py - write rewrite/data/units.csv from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 2. Reads two tables straight from the exe:
  0x498540  unit table, 24-byte records, units 0-24 (spec Appendix .119788)
  0x498798  unit cost table, 44-byte records = 11 dwords, same layout as the
            building cost table (spec Appendix .138632, .138408); read by
            0x429547 as 0x498798 + 44*type, so it follows the unit table directly
and writes one CSV row per unit, in exe order (column "index" = record number).
Codes stay numbers; a *_name column beside a code takes its name from names.tsv.
Uses the exe reader of buildings.py (same folder).

Usage (any Python 3.8+, no packages):
  python -I units.py [--exe PATH] [--names PATH] [--out PATH]
  python -I units.py --check [--spec PATH]   also compares with the rules spec
Defaults as in buildings.py; out = ../data/units.csv.
--check reads the spec's Military units table (.32662), the battle timing table
(.135900), rules U1 (stack limits) and U2 (ground movers), the Appendix notes
(.119788, .138632) and the building table's unit lists, and prints every
difference; exit code 1 if any.
"""
import argparse, csv, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # -I leaves the script folder off the path
from buildings import (Exe, load_names, read_buildings, COST_COLS, TOOLS,  # noqa: E402
                       DEF_EXE, norm, lead_int)

UNIT_TABLE, UNIT_SIZE = 0x498540, 24
COST_TABLE, COST_SIZE = 0x498798, 44   # 0x4987c4 in spec rev <= 828 is unit 1's record
COUNT = 25

HEADER_NOTE = """\
# units.csv - DEADLOCK.exe v1.31 (GOG, SHA-256 c60867df...), made by rewrite/tools/units.py
# One row per record of the unit table 0x498540 (24 bytes) joined with the unit cost table 0x498798 (44 bytes); index = record number (0 = no unit).
# Unit table bytes (spec Appendix .119788): 0-3 name_ptr (name = the string it points to); 4-5 battle_group (+ race added unless class 9 or 10);
#   6-7 shot_group; 8-9 icon_group (world icon; 0x430b2b-0x430b5b adds the race for every class but 9, warheads); 10 icon_frame; 11 class; 12-13 labor; 14 upkeep (credits);
#   15 tech; 16 moves (move points); 17 move_type; 18 stack_limit (a limit per unit type that no code reads; the limits in force are per group of units, 0x498520 and 0x498530, spec U1); 19 attack; 20 defense (hit points);
#   21 move_delay; 22 fire_delay (battle ticks, lower is faster); 23 range_sq (range squared, in battle sub-grid steps, 3 per square).
#   Words are signed 16-bit little-endian, bytes signed 8-bit.
# Cost table (spec Appendix .138632, layout .138408): 11 signed 32-bit dwords at +0, +4, ... +40 = cost_credits ... cost_art.
# Class codes: 1 infantry, 2 artillery, 3 aircraft, 4 Sea Transport, 5 warship, 6 Command Corps, 7 Scout, 8 Colonizer, 9 warhead, 10 fortification.
# Move types: 1 ground, 2 sea, 3 air. Tech names: rewrite/data/names.tsv (tech).
"""

FIELDS = [
    ("name_ptr", 0, "<I"), ("battle_group", 4, "<h"), ("shot_group", 6, "<h"),
    ("icon_group", 8, "<h"), ("icon_frame", 10, "<b"), ("class", 11, "<b"),
    ("labor", 12, "<h"), ("upkeep", 14, "<b"), ("tech", 15, "<b"),
    ("moves", 16, "<b"), ("move_type", 17, "<b"), ("stack_limit", 18, "<b"),
    ("attack", 19, "<b"), ("defense", 20, "<b"), ("move_delay", 21, "<b"),
    ("fire_delay", 22, "<b"), ("range_sq", 23, "<b"),
]


def read_units(exe):
    rows = []
    for i in range(COUNT):
        rec = exe.read(UNIT_TABLE + UNIT_SIZE * i, UNIT_SIZE)
        cost = struct.unpack("<11i", exe.read(COST_TABLE + COST_SIZE * i, COST_SIZE))
        r = {"index": i}
        for col, o, fmt in FIELDS:
            r[col] = struct.unpack_from(fmt, rec, o)[0]
        r["name"] = exe.cstr(r["name_ptr"]) if r["name_ptr"] else ""
        r["name_ptr"] = "0x%x" % r["name_ptr"]
        for k, v in zip(COST_COLS, cost):
            r["cost_" + k] = v
        rows.append(r)
    return rows


def columns():
    return (["index", "name", "name_ptr", "class", "move_type", "battle_group", "shot_group",
             "icon_group", "icon_frame", "labor", "upkeep", "tech", "tech_name", "moves",
             "stack_limit", "attack", "defense", "move_delay", "fire_delay", "range_sq"]
            + ["cost_" + k for k in COST_COLS])


def write_csv(rows, names, path):
    for r in rows:
        r["tech_name"] = names.get(("tech", r["tech"]), "")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER_NOTE)
        w = csv.DictWriter(f, fieldnames=columns(), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


# ---------------------------------------------------------------- spec check
RES_WORDS = {"wood": "wood", "metal": "metal", "electronic part": "electronic_parts",
             "electronic parts": "electronic_parts", "anti-matter pods": "antimatter_pods"}
TYPE = {"Ground": (1, None), "Ground (infantry)": (1, 1), "Ground (artillery)": (1, 2),
        "Ocean": (2, None), "Air": (3, 3), "Air (warhead)": (3, 9)}
MOVE_DELAY = {"ultra fast": 0, "very fast": 1, "fast": 3, "slow": 4, "very slow": 5, "ultra slow": 6}
FIRE_DELAY = {"50": 2, "10": 3, "2": 4, "1": 5, "0.75": 6}     # .135537
STACK = {1: 4, 7: 4, 6: 4, 9: 4, 2: 2, 8: 2, 3: 3, 4: 3, 5: 3}  # U1 by class
GROUND_CLASSES = {1, 2, 6, 7, 8}                                # U2: move type 1


def tech_of(spec_name, tech_by):
    n = norm(spec_name)
    if n in tech_by:
        return tech_by[n]
    # the spec shortens some names: "Disruptor Beam" (Disruptor Beams),
    # "Surface-Air Missiles" (Surface to Air Missiles)
    hits = [v for k, v in tech_by.items() if k.startswith(n) or k.replace("to", "") == n]
    return hits[0] if len(hits) == 1 else None


def check(rows, names, bldgs, spec_path):
    by = {norm(r["name"]): r for r in rows}
    tech_by = {norm(v): k[1] for k, v in names.items() if k[0] == "tech"}
    bldg_by = {norm(b["name"]): b for b in bldgs}
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    bad, seen, n = [], set(), [0]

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

    def unit(name):
        r = by.get(norm(name))
        if r is None:
            bad.append("spec unit %r not in the exe" % name)
        return r

    # 1. Military units table .32662
    for c in table("[.32663] | Unit |"):
        (name, built, credits, labor, other, tech, typ, moves, upkeep,
         attack, defense, speed, shots, rng) = c
        r = unit(name)
        if r is None:
            continue
        seen.add(r["index"])
        w = r["name"]
        cmp(w + " credits", r["cost_credits"], 0 if credits == "—" else lead_int(credits))
        cmp(w + " labor", r["labor"], 0 if labor == "—" else lead_int(labor))
        want = {k: 0 for k in COST_COLS[1:]}
        if other != "—":
            for part in re.sub(r"\([^)]*\)", "", other).split(","):
                m = re.match(r"\s*(\d+)\s+(.+?)\s*$", part)
                if m.group(2) == "colonists":      # not in the cost table (F27.6)
                    continue
                want[RES_WORDS[m.group(2)]] = int(m.group(1))
        for k in COST_COLS[1:]:
            cmp(w + " cost_" + k, r["cost_" + k], want[k])
        t = 0 if tech == "—" else tech_of(tech, tech_by)
        if t is None:
            bad.append("%s: spec tech %r not in names.tsv" % (w, tech))
        else:
            cmp(w + " tech", r["tech"], t)
        mt, cl = TYPE[typ]
        cmp(w + " move_type", r["move_type"], mt)
        if cl is not None:
            cmp(w + " class", r["class"], cl)
        if moves != "—":
            cmp(w + " moves", r["moves"], int(moves))
        cmp(w + " upkeep", r["upkeep"], 0 if upkeep == "—" else int(upkeep))
        cmp(w + " attack", r["attack"], int(attack))
        cmp(w + " defense", r["defense"], int(defense))
        cmp(w + " move_delay", r["move_delay"], MOVE_DELAY[speed.lower()])
        if shots != "—":
            cmp(w + " fire_delay", r["fire_delay"], FIRE_DELAY[shots])
        if rng != "—":
            cmp(w + " range_sq", r["range_sq"], round(float(rng) * 3) ** 2)
        if built != "(colonists)":
            b = bldg_by.get(norm(built))
            units = [b["build_unit%d" % k] for k in range(1, 9)] if b else []
            cmp(w + " built at " + built, r["index"] in units, True)
    for r in rows[1:]:
        if r["index"] not in seen and r["class"] != 10:
            bad.append("exe unit %r not in the spec Military units table" % r["name"])

    # 2. Battle timing table .135900
    for name, md, fd, steps in table("[.135901] | Unit |"):
        group = ([r for r in rows if r["class"] == 9] if name.startswith("Warheads")
                 else [unit(name)])
        for r in group:
            if r is None:
                continue
            if md != "does not move":
                cmp(r["name"] + " move_delay (timing)", r["move_delay"], int(md))
            if fd != "—":
                cmp(r["name"] + " fire_delay (timing)", r["fire_delay"], int(fd))
            if steps != "—":
                cmp(r["name"] + " range_sq (timing)", r["range_sq"], int(steps) ** 2)

    # 3. U1 stack limits, U2 ground movers, Appendix class list, unit 0
    for r in rows[1:]:
        if r["class"] in STACK:
            cmp(r["name"] + " stack_limit (U1)", r["stack_limit"], STACK[r["class"]])
        if r["class"] != 10:   # fortifications never move
            cmp(r["name"] + " move_type 1 = ground class (U2)",
                r["move_type"] == 1, r["class"] in GROUND_CLASSES)
        cmp(r["name"] + " class in 1..10", 1 <= r["class"] <= 10, True)
    cmp("Sea Transport class 4", by[norm("Sea Transport")]["class"], 4)
    for k in ("food", "steel", "endurium", "triidium", "art"):
        for r in rows:
            cmp((r["name"] or "record 0") + " cost_" + k + " (always 0)", r["cost_" + k], 0)

    print("checked %d values: %d differences" % (n[0], len(bad)))
    for b in bad:
        print("  " + b)
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "units.csv"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    exe = Exe(a.exe)
    names = load_names(a.names)
    rows = read_units(exe)
    write_csv(rows, names, a.out)
    print("wrote %d units to %s" % (len(rows), os.path.normpath(a.out)))
    if a.check and not check(rows, names, read_buildings(exe, names), a.spec):
        sys.exit(1)


if __name__ == "__main__":
    main()
