"""buildings.py - write rewrite/data/buildings.csv from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 1. Reads two tables straight from the exe:
  0x4979a4  building table, 40-byte records, buildings 0-34 (spec Appendix .119505)
  0x497f1c  building cost table, 44-byte records = 11 dwords (spec Appendix .138408)
and writes one CSV row per building, in exe order (column "index" = record number).
Codes stay numbers; a *_name column beside a code takes its name from names.tsv.

Usage (any Python 3.8+, no packages):
  python -I buildings.py [--exe PATH] [--names PATH] [--out PATH]
  python -I buildings.py --check [--spec PATH]   also compares with the rules spec
Defaults: exe = the GOG install, names.tsv and spec.txt = the Deadlock Tools folder
(two levels up from this script), out = ../data/buildings.csv.
--check reads the spec's Buildings table (.24794), building hit points (.134366)
and the Appendix notes (.119505) and prints every difference; exit code 1 if any.
The exe is opened read only; its SHA-256 must start c60867df.
"""
import argparse, csv, hashlib, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, "..", ".."))
DEF_EXE = r"C:\Program Files (x86)\GOG Galaxy\Games\Deadlock\DEADLOCK.exe"
EXE_SHA = "c60867df"

BLDG_TABLE, BLDG_SIZE = 0x4979A4, 40
COST_TABLE, COST_SIZE = 0x497F1C, 44
COUNT = 35

# Cost dword names (Appendix .138408 names 0, 2, 3, 4, 8, 9; the rest are always 0
# and take their resource names from names.tsv "res").
COST_COLS = ["credits", "food", "energy", "wood", "metal", "steel", "endurium",
             "triidium", "electronic_parts", "antimatter_pods", "art"]

HEADER_NOTE = """\
# buildings.csv - DEADLOCK.exe v1.31 (GOG, SHA-256 c60867df...), made by rewrite/tools/buildings.py
# One row per record of the building table 0x4979a4 (40 bytes) joined with the cost table 0x497f1c (44 bytes); index = record number (0 = no building).
# Building table bytes (spec Appendix .119505): 0-3 name_ptr (name = the string it points to); 4-5 sprite_group; 6 icon_frame; 7 family;
#   8 max_workers (housing: capacity in hundreds); 9 size (1 = one square, 2 = 2x2); 10-11 labor; 12 energy_upkeep (read as one byte by all its readers; 13 is 0);
#   14-15 bar0_rate; 16-17, 18-19, 20-21, 22-23 bar1_rate..bar4_rate; 24 bar0_code; 25-28 bar1_code..bar4_code;
#   29-36 build_unit1..build_unit8; 37 tech; 38-39 hit_points (the battle code reads byte 38 alone, 0x42c277, 0x42c29a, 0x42ce9c, 0x42cec5; byte 39 is 0 in every record). Words are signed 16-bit little-endian, bytes signed 8-bit.
# Cost table (spec Appendix .138408): 11 signed 32-bit dwords at +0, +4, ... +40 = cost_credits ... cost_art.
# Family codes (Formulas 31): 1 farms, 2 mines, 3 power plants and Art Complex, 4 factories, 5 labs, 6 Culture Center and Museum,
#   7 Shipyard and Hydroport, 8 Airport and Military Airbase, 9 City Center, 10 missile buildings, 11 Native Shrine, 12 Fuel Depot, 13 housing, 14 defenses.
# Bar codes and unit, tech names: rewrite/data/names.tsv (bar, unit, tech).
"""

# rewrite/data/names.tsv: the project's names.tsv (--names) as it is, after this line.
NAMES_HEADER = (
    "# names.tsv - DEADLOCK.exe v1.31 (GOG): the name of each code the data files give as a number, one per line: "
    "kind, code, name (tab-separated). Kinds: bldg building type 0-34, tech technology 0-35, unit unit type 0-24 "
    "(the names the exe's tables point to), res resource code 0-11, race race 0-7, minister minister slot 0-5, "
    "bar bar code (what the bar makes: the buildings whose bar 1-4 has the code). Made by dl.py names; copied "
    "unchanged by rewrite/tools/buildings.py.\n")
NAME_TABLES = [("bldg", BLDG_TABLE, BLDG_SIZE, 0, COUNT), ("tech", 0x498BE4, 40, 0x14, 36),
               ("unit", 0x498540, 24, 0, 25)]   # kind, table, record size, name pointer offset, count

FIELDS = [  # (column, offset, struct format)
    ("name_ptr", 0, "<I"), ("sprite_group", 4, "<h"), ("icon_frame", 6, "<b"),
    ("family", 7, "<b"), ("max_workers", 8, "<b"), ("size", 9, "<b"),
    ("labor", 10, "<h"), ("energy_upkeep", 12, "<h"),
    ("bar0_rate", 14, "<h"), ("bar1_rate", 16, "<h"), ("bar2_rate", 18, "<h"),
    ("bar3_rate", 20, "<h"), ("bar4_rate", 22, "<h"),
    ("bar0_code", 24, "<b"), ("bar1_code", 25, "<b"), ("bar2_code", 26, "<b"),
    ("bar3_code", 27, "<b"), ("bar4_code", 28, "<b"),
] + [("build_unit%d" % (i + 1), 29 + i, "<b") for i in range(8)] + [
    ("tech", 37, "<b"), ("hit_points", 38, "<h"),
]


class Exe:
    def __init__(self, path):
        with open(path, "rb") as f:
            self.data = f.read()
        sha = hashlib.sha256(self.data).hexdigest()
        if not sha.startswith(EXE_SHA):
            sys.exit("%s: SHA-256 %s..., expected %s..." % (path, sha[:8], EXE_SHA))
        d = self.data
        pe = struct.unpack_from("<I", d, 0x3C)[0]
        nsec = struct.unpack_from("<H", d, pe + 6)[0]
        optsize = struct.unpack_from("<H", d, pe + 20)[0]
        self.base = struct.unpack_from("<I", d, pe + 24 + 28)[0]
        self.secs = []
        s = pe + 24 + optsize
        for i in range(nsec):
            vsize, va, rsize, raw = struct.unpack_from("<IIII", d, s + 40 * i + 8)
            self.secs.append((self.base + va, max(vsize, rsize), raw, rsize))

    def off(self, addr, n=1):
        for va, size, raw, rsize in self.secs:
            if va <= addr and addr + n <= va + size:
                if addr + n > va + rsize:
                    raise ValueError("0x%x is in uninitialised data" % addr)
                return raw + addr - va
        raise ValueError("0x%x is not in the exe" % addr)

    def read(self, addr, n):
        o = self.off(addr, n)
        return self.data[o:o + n]

    def cstr(self, addr):
        o = self.off(addr)
        return self.data[o:self.data.index(b"\0", o)].decode("cp1252")


def load_names(path):
    names = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\r\n").split("\t")
            if len(p) >= 3 and p[1].lstrip("-").isdigit():
                names[(p[0], int(p[1]))] = p[2]
    return names


def write_names(source, path):
    """rewrite/data/names.tsv: NAMES_HEADER, then the lines of the project's names.tsv as they are."""
    lines = [l for l in open(source, encoding="utf-8").read().split("\n") if l and not l.startswith("#")]
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(NAMES_HEADER + "\n".join(lines) + "\n")
    return len(lines)


def check_names(exe, source, path):
    """--check of names.tsv: the copy equals the source, and the building, technology and unit names equal the
    names the exe's tables point to."""
    bad, n = [], 0
    copy = open(path, encoding="utf-8").read().split("\n")
    n += 2
    if copy[0] + "\n" != NAMES_HEADER:
        bad.append("names.tsv: the first line is not the header")
    if [l for l in copy if l and not l.startswith("#")] != [
            l for l in open(source, encoding="utf-8").read().split("\n") if l and not l.startswith("#")]:
        bad.append("names.tsv: the lines differ from %s" % source)
    names = load_names(path)
    for kind, table, size, at, count in NAME_TABLES:
        for code in range(count):
            n += 1
            pointer = struct.unpack("<I", exe.read(table + size * code + at, 4))[0]
            got = exe.cstr(pointer) if pointer else ""
            if names.get((kind, code)) != got:
                bad.append("names.tsv %s %d: %r, the exe's table 0x%x: %r" % (kind, code, names.get((kind, code)),
                                                                             table, got))
        n += 1
        if any(k == kind and c >= count for k, c in names):
            bad.append("names.tsv: %s codes beyond %d" % (kind, count - 1))
    print("names.tsv: checked %d values: %d differences" % (n, len(bad)))
    for b in bad:
        print("  " + b)
    return not bad


def read_buildings(exe, names):
    rows = []
    for i in range(COUNT):
        rec = exe.read(BLDG_TABLE + BLDG_SIZE * i, BLDG_SIZE)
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
    cols = ["index", "name", "name_ptr", "sprite_group", "icon_frame", "family",
            "max_workers", "size", "labor", "energy_upkeep", "tech", "tech_name", "hit_points"]
    cols += ["cost_" + k for k in COST_COLS]
    for b in range(5):
        cols += ["bar%d_rate" % b, "bar%d_code" % b, "bar%d_name" % b]
    for u in range(1, 9):
        cols += ["build_unit%d" % u, "build_unit%d_name" % u]
    return cols


def add_names(rows, names):
    for r in rows:
        r["tech_name"] = names.get(("tech", r["tech"]), "")
        for b in range(5):
            c = r["bar%d_code" % b]
            r["bar%d_name" % b] = names.get(("bar", c), "").split(":")[0] if c else ""
        for u in range(1, 9):
            c = r["build_unit%d" % u]
            r["build_unit%d_name" % u] = names.get(("unit", c), "") if c else ""


def write_csv(rows, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER_NOTE)
        w = csv.DictWriter(f, fieldnames=columns(), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


# ---------------------------------------------------------------- spec check
def norm(s):
    return re.sub(r"[^a-z]", "", s.lower().replace("cultural", "culture"))


RES_WORDS = {"energy": "energy", "wood": "wood", "metal": "metal",
             "electronic parts": "electronic_parts", "anti-matter pods": "antimatter_pods"}

# Appendix .119505 families, by building name as the spec words them.
FAMILY_NAMES = [
    (13, ["Housing", "Apartment Complex", "Luxury Housing"]),
    (1, ["Farm", "Hydroponic Farm", "Food Replicator"]),
    (2, ["Surface Mine", "Mantle Drill", "Sub-Space Magnet"]),
    (3, ["Nuclear Plant", "Fusion Plant", "Anti-Matter Plant", "Art Complex"]),
    (4, ["Factory", "Automated Factory", "Robotic Factory", "Replication Station"]),
    (5, ["University", "Tech Lab", "Collective Tech Lab"]),
    (6, ["Culture Center", "Museum"]),
    (7, ["Shipyard", "Hydroport"]),
    (8, ["Airport", "Military Airbase"]),
    (9, ["City Center"]),
    (10, ["Missile Base", "Anti-Colony Assault Silo"]),
    (11, ["Native Shrine"]),
    (12, ["Fuel Depot"]),
    (14, ["Laser Defense", "Energy Defense", "Anti-Matter Defense"]),
]


def lead_int(s):
    m = re.match(r"\s*([\d,]+)", s)
    return int(m.group(1).replace(",", "")) if m else None


def check(rows, names, spec_path):
    by = {norm(r["name"]): r for r in rows}
    tech_by = {norm(v): k[1] for k, v in names.items() if k[0] == "tech"}
    lines = open(spec_path, encoding="utf-8").read().splitlines()
    bad, seen, n_checked = [], set(), 0

    def cmp(what, got, want):
        nonlocal n_checked
        n_checked += 1
        if got != want:
            bad.append("%s: exe %r, spec %r" % (what, got, want))

    # 1. Buildings table .24794
    i = next(k for k, l in enumerate(lines) if l.startswith("[.24795] | Building |"))
    for l in lines[i + 1:]:
        if not l.startswith("[") or "|" not in l:
            break
        c = [x.strip() for x in l.split("|")[1:-1]]
        name, credits, labor, other, tech, size, workers, upkeep = c[:8]
        r = by.get(norm(name))
        if r is None:
            bad.append("spec building %r not in the exe" % name)
            continue
        seen.add(r["index"])
        w = r["name"]
        cmp(w + " credits", r["cost_credits"], lead_int(credits))
        cmp(w + " labor", r["labor"], lead_int(labor))
        want = {k: 0 for k in COST_COLS[1:]}
        if other != "—":
            for part in re.sub(r"\([^)]*\)", "", other).split(","):
                m = re.match(r"\s*(\d+)\s+(.+?)\s*$", part)
                want[RES_WORDS[m.group(2)]] = int(m.group(1))
        for k in COST_COLS[1:]:
            cmp(w + " cost_" + k, r["cost_" + k], want[k])
        cmp(w + " tech", r["tech"], 0 if tech == "—" else tech_by[norm(tech)])
        cmp(w + " size", {1: 1, 2: 4}.get(r["size"], r["size"]), int(size))
        if workers == "—":   # housing: byte 8 = capacity in hundreds ("Room for 500")
            m = re.search(r"Room for ([\d,]+)", c[8])
            cmp(w + " capacity", r["max_workers"] * 100, int(m.group(1).replace(",", "")))
        else:
            cmp(w + " max_workers", r["max_workers"], 0 if workers == "none" else int(workers))
        cmp(w + " energy_upkeep", r["energy_upkeep"], 0 if upkeep == "—" else lead_int(upkeep))
    for r in rows[1:]:
        if r["index"] not in seen and r["name"] != "Native Shrine":
            bad.append("exe building %r not in the spec Buildings table" % r["name"])

    # 2. Hit points .134366
    hp = next(l for l in lines if l.startswith("[.134366]"))
    for name, v in re.findall(r"([A-Z][A-Za-z' -]+?) (\d+)[;,.]", hp.split("):", 1)[1]):
        r = by.get(norm(name))
        if r is None:
            bad.append("hit points: spec building %r not in the exe" % name)
        else:
            cmp(r["name"] + " hit_points", r["hit_points"], int(v))

    # 3. Appendix .119505 / .138408 statements
    for r in rows:
        w = r["name"] or "record 0"
        cmp(w + " bar0_rate", r["bar0_rate"], 0 if r["index"] == 0 else 100)
        cmp(w + " bar0_code", r["bar0_code"], 0)
        for k in ("food", "steel", "endurium", "triidium", "art"):
            cmp(w + " cost_" + k + " (always 0)", r["cost_" + k], 0)
        cmp(w + " size in 1..2", r["size"] in (1, 2) or r["index"] == 0, True)
    for fam, members in FAMILY_NAMES:
        for name in members:
            r = by.get(norm(name))
            if r is None:
                bad.append("family list: %r not in the exe" % name)
            else:
                cmp(r["name"] + " family", r["family"], fam)

    print("checked %d values: %d differences" % (n_checked, len(bad)))
    for b in bad:
        print("  " + b)
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--names", default=os.path.join(TOOLS, "names.tsv"))
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "buildings.csv"))
    ap.add_argument("--names-out", default=os.path.join(HERE, "..", "data", "names.tsv"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    exe = Exe(a.exe)
    names = load_names(a.names)
    rows = read_buildings(exe, names)
    add_names(rows, names)
    write_csv(rows, a.out)
    print("wrote %d buildings to %s" % (len(rows), os.path.normpath(a.out)))
    if os.path.abspath(a.names) != os.path.abspath(a.names_out):
        print("wrote %d names to %s" % (write_names(a.names, a.names_out), os.path.normpath(a.names_out)))
    if a.check and not (check(rows, names, a.spec) & check_names(exe, a.names, a.names_out)):
        sys.exit(1)


if __name__ == "__main__":
    main()
