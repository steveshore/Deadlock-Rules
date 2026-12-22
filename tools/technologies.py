"""technologies.py - write rewrite/data/technologies.csv from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 3. Reads the technology table straight from the exe:
  0x498be4  technology table, 40-byte records, technologies 0-35 (spec Technologies
            .29692, Formulas 24, Appendix .526746); read as 0x498be4 + 40*t by the
            learn routine 0x44de3b and the new-game reset 0x44dfdc (0x24 records)
and writes one CSV row per technology, in exe order (column "index" = record number).
Codes stay numbers; a *_name column beside a code takes its name from names.tsv.
Uses the exe reader of buildings.py (same folder).

Usage (any Python 3.8+, no packages):
  python -I technologies.py [--exe PATH] [--names PATH] [--out PATH]
  python -I technologies.py --check [--spec PATH]   also compares with the rules spec
Defaults as in buildings.py; out = ../data/technologies.csv.
--check reads the spec's Technologies table (.29692), the costs by level (.73745),
the automatic-choice order (F24.2 .212611), the painting list (.268103), the five
exe spellings (.137385), and the tech of every building and unit in the exe, and
prints every difference; exit code 1 if any.
"""
import argparse, csv, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # no __pycache__ beside the scripts
sys.path.insert(0, HERE)         # -I leaves the script folder off the path
from buildings import Exe, load_names, read_buildings, TOOLS, DEF_EXE, norm, lead_int  # noqa: E402
from units import read_units  # noqa: E402

TECH_TABLE, TECH_SIZE = 0x498BE4, 40
COUNT = 36   # record 0 "Nothing" + technologies 1-35
# Paintings (spec .268103; Research dialog 0x45aa34, Skirineen offers 0x427324): technology t uses
# index i = t - 1; i < 18: frame FRAMES[i] of group 020, entry 0x48437c + 16*frame;
# otherwise entry 0x48484c + 16*i (the list of 17 at 0x48496c). Entries are 16 bytes.
FRAMES, FRAMES_N = 0x4AF170, 18
G020_ENTRY, LIST_ENTRY = 0x48437C, 0x48484C

HEADER_NOTE = """\
# technologies.csv - DEADLOCK.exe v1.31 (GOG, SHA-256 c60867df...), made by rewrite/tools/technologies.py
# One row per record of the technology table 0x498be4 (40 bytes); index = record number = technology number (0 = Nothing, no technology).
# Record bytes (spec Formulas 24, Appendix .526746): 0-1 known_mask (bit p = player p knows it); 2-3 visible_mask (bit p = player p can research it);
#   4-5 list_index (Research dialog list position, -1 when not listed; 0x45ade8); 6-19 progress_p0..progress_p6 (research points per player);
#   20-23 name_ptr (name = the string it points to); 24-27 text_ptr (every record points to "Huh?" at 0x4977a4; no reader found);
#   28-29 level; 30-31 cost (research points); 32-39 leads_to1..leads_to4 (technology numbers, 0 = none).
#   Words are signed 16-bit little-endian. Bytes 0-19 are game state: the exe holds 0 in every record; a new game resets
#   them (0x44dfdc, F24.1) and the save file stores them (block 6) except bytes 4-5, the list position (0x437763);
#   bytes 20-39 are fixed data, not saved.
# A technology's parents are the records whose leads_to lists it ("A or B": either parent opens it). Time Dilation has none:
#   it opens when all 34 others are known (0x44def2).
# Paintings (spec .268103): painting_frame = frame of sprite group 020 for technologies 1-18, from the byte table 0x4af170 indexed by t - 1
#   (it swaps the order: Starflare Bombs is frame 12, technologies 13-15 frames 13-15); painting_entry = address of the 16-byte painting entry
#   (0x48437c + 16 x frame for 1-18, 0x48484c + 16 x (t - 1) for 19-35, the list at 0x48496c). Record 0 has none.
"""

FIELDS = [  # (column, offset, struct format)
    ("known_mask", 0, "<h"), ("visible_mask", 2, "<h"), ("list_index", 4, "<h"),
] + [("progress_p%d" % p, 6 + 2 * p, "<h") for p in range(7)] + [
    ("name_ptr", 20, "<I"), ("text_ptr", 24, "<I"), ("level", 28, "<h"), ("cost", 30, "<h"),
] + [("leads_to%d" % (k + 1), 32 + 2 * k, "<h") for k in range(4)]


def read_techs(exe):
    rows = []
    for i in range(COUNT):
        rec = exe.read(TECH_TABLE + TECH_SIZE * i, TECH_SIZE)
        r = {"index": i}
        for col, o, fmt in FIELDS:
            r[col] = struct.unpack_from(fmt, rec, o)[0]
        for k in ("name", "text"):
            p = r[k + "_ptr"]
            r[k] = exe.cstr(p) if p else ""
            r[k + "_ptr"] = "0x%x" % p
        i = r["index"] - 1
        if i < 0:
            r["painting_frame"], r["painting_entry"] = "", ""
        elif i < FRAMES_N:
            f = exe.read(FRAMES + i, 1)[0]
            r["painting_frame"], r["painting_entry"] = f, "0x%x" % (G020_ENTRY + 16 * f)
        else:
            r["painting_frame"], r["painting_entry"] = "", "0x%x" % (LIST_ENTRY + 16 * i)
        rows.append(r)
    return rows


def columns():
    cols = ["index", "name", "name_ptr", "level", "cost"]
    for k in range(1, 5):
        cols += ["leads_to%d" % k, "leads_to%d_name" % k]
    cols += ["painting_frame", "painting_entry", "text_ptr", "text", "known_mask", "visible_mask", "list_index"]
    cols += ["progress_p%d" % p for p in range(7)]
    return cols


def write_csv(rows, names, path):
    for r in rows:
        for k in range(1, 5):
            c = r["leads_to%d" % k]
            r["leads_to%d_name" % k] = names.get(("tech", c), "") if c else ""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER_NOTE)
        w = csv.DictWriter(f, fieldnames=columns(), lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


# ---------------------------------------------------------------- spec check
# .137385: the exe spells five names differently from the manuals (and the spec's tables)
SPELLING = {"Surface-Air Missiles": "Surface to Air Missiles", "Starflare Bomb": "Starflare Bombs",
            "Anti-Matter Rifle": "Anti-Matter Rifles", "Disruptor Beam": "Disruptor Beams",
            "Anti-Matter Beam": "Anti-Matter Beams",
            "Orbital Surveillance System": "Orbital Surveillance"}
LEVEL_COST = {1: 50, 2: 100, 3: 250, 4: 500, 5: 1000, 6: 2000, 7: 5000, 8: 5000}   # .73745


def check(rows, names, bldgs, units, spec_path):
    by = {norm(r["name"]): r for r in rows}
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    text = "\n".join(lines)
    bad, n = [], [0]

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    def tech(spec_name):
        r = by.get(norm(SPELLING.get(spec_name, spec_name)))
        if r is None:
            bad.append("spec technology %r not in the exe" % spec_name)
        return r

    def table(head):
        i = next(k for k, l in enumerate(lines) if l.startswith(head))
        for l in lines[i + 1:]:
            if not l.startswith("[") or "|" not in l:
                break
            yield [x.strip() for x in l.split("|")[1:-1]]

    parents = {r["index"]: set() for r in rows}
    for r in rows:
        for k in range(1, 5):
            c = r["leads_to%d" % k]
            if c:
                parents[c].add(r["index"])

    # 0. the exe's own names against names.tsv; record 0; fixed fields
    for r in rows:
        cmp("record %d name (names.tsv)" % r["index"], r["name"], names.get(("tech", r["index"])))
        for col in ["known_mask", "visible_mask", "list_index"] + ["progress_p%d" % p for p in range(7)]:
            cmp("%s %s (0 in the exe)" % (r["name"], col), r[col], 0)
        cmp(r["name"] + " text", r["text"], "Huh?")
    cmp("Nothing level", rows[0]["level"], 0)
    cmp("Nothing cost", rows[0]["cost"], 0)

    # 1. Technologies table .29692: level, cost, requires
    seen = set()
    unlocks = {}
    for lvl, name, cost, req, unl in table("[.29693] | Level |"):
        r = tech(name)
        if r is None:
            continue
        seen.add(r["index"])
        unlocks[r["index"]] = unl
        w = r["name"]
        cmp(w + " level", r["level"], int(lvl))
        cmp(w + " cost", r["cost"], lead_int(cost))
        if req == "—" or req.startswith("All 34 other"):
            want = set()
        else:
            req = re.sub(r"\([^)]*\)", "", req)
            want = {t["index"] for t in map(tech, re.split(r"\s+or\s+", req.strip())) if t}
        cmp(w + " parents (records whose leads_to name it)", parents[r["index"]], want)
    for r in rows[1:]:
        if r["index"] not in seen:
            bad.append("exe technology %r not in the spec Technologies table" % r["name"])
    cmp("technologies in the spec table", len(seen), 35)

    # 2. costs by level .73745
    for r in rows[1:]:
        cmp(r["name"] + " cost for level %d (.73745)" % r["level"], r["cost"], LEVEL_COST.get(r["level"]))

    # 3. table order: F24.2 automatic choice list and the painting list .268103
    m = re.search(r"\[\.212611\].*?own order \(([^)]*)\)", text)
    order = [x.strip().rstrip(".") for x in m.group(1).split(",")]
    cmp("F24.2 order: count", len(order), 35)
    for i, nm in enumerate(order[:35], 1):
        cmp("F24.2 order position %d" % i, norm(nm), norm(rows[i]["name"]))
    m = re.search(r"\[\.268103\].*?0x4af170: (.*?)\. Technologies 19", text)
    parts = m.group(1).split(",")
    cmp("painting list 1-18: count", len(parts), 18)
    for part in parts:
        nm, frame = part.strip().rsplit(" ", 1)
        r = tech(nm)
        if r:
            cmp("painting list: %s frame" % nm, r["painting_frame"], int(frame))
    m = re.search(r"\[\.268103\].*?In order: (.*?) \(SPRITELG", text)
    for i, nm in enumerate(m.group(1).split(","), 19):
        r = tech(nm.strip())
        if r:
            cmp("painting list: %s is technology %d" % (nm.strip(), i), r["index"], i)
            cmp("painting list: %s entry" % nm.strip(), r["painting_entry"],
                "0x%x" % (0x48496C + 16 * (i - 19)))

    # 4. every building and unit that needs a technology is named in its Unlocks cell
    for kind, recs in (("building", bldgs), ("unit", units)):
        for b in recs:
            t = b["tech"]
            if not t:
                continue
            cell = norm(unlocks.get(t, ""))
            nm = norm(b["name"])
            ok = nm in cell or nm.rstrip("s") in cell
            cmp("%s %s (tech %d %s) named in the Unlocks cell" % (kind, b["name"], t, rows[t]["name"]),
                ok, True)

    print("checked %d values: %d differences" % (n[0], len(bad)))
    for b in bad:
        print("  " + b)
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "technologies.csv"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    exe = Exe(a.exe)
    names = load_names(a.names)
    rows = read_techs(exe)
    write_csv(rows, names, a.out)
    print("wrote %d technologies to %s" % (len(rows), os.path.normpath(a.out)))
    if a.check and not check(rows, names, read_buildings(exe, names), read_units(exe), a.spec):
        sys.exit(1)


if __name__ == "__main__":
    main()
