"""data_section.py - write rewrite/data/data_section.json from DEADLOCK.exe v1.31 (GOG).

The initial values of the exe's DATA section, the memory a test vector does not name
(rewrite/tests/README.md, memory_rule "memory a vector does not name holds the exe's initial value"):
the bytes 0x470000 up to 0x4b4400 as the exe file stores them (file offset 0x56400, 0x44400 bytes);
the rest of the section, 0x4b4400 up to 0x580000, is 0 when the program starts and is not listed.
The header, the rest of CODE and the other sections are not in the file; code_constants holds the two numbers
among the code that a formula reads. rewrite/tools/emulator.py reads it when
DEADLOCK.exe is not there (replay of a vector file against its formula file).

Usage (any Python 3.8+, no packages):
  python -I data_section.py [--exe PATH] [--out PATH]
  python -I data_section.py --check [--spec PATH]   also reads the file back and compares it with the exe,
                                                     and the section's place with the rules spec (.117274)
Defaults as in buildings.py; out = ../data/data_section.json. Exit code 1 on any difference.
"""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # -I leaves the script folder off the path
from buildings import Exe, TOOLS, DEF_EXE  # noqa: E402

SECTION_ADDRESS = 0x470000        # the DATA section (spec .117274: data at 0x470000, file offset 0x56400)
BYTES_PER_LINE = 32
CODE_CONSTANTS = [               # numbers that lie between the routines in CODE and are read by a formula of rewrite/tests
    (0x42C014, 10, "80-bit float 0.01, read at 0x42be45 (0x42bcbc)"),
    (0x42C020, 4, "32-bit float 0.5, read at 0x42be4d (0x42bcbc)"),
]


def section_of(exe):
    """(address, end, file offset, bytes stored in the file) of the section that starts at 0x470000."""
    for va, size, raw, rsize in exe.secs:
        if va == SECTION_ADDRESS:
            return va, va + size, raw, rsize
    raise SystemExit("no section starts at 0x%x" % SECTION_ADDRESS)


def build(exe):
    va, end, raw, rsize = section_of(exe)
    data = exe.data[raw:raw + rsize]
    lines = ["0x%x %s" % (va + k, data[k:k + BYTES_PER_LINE].hex()) for k in range(0, len(data), BYTES_PER_LINE)]
    return {
        "file": "data_section.json",
        "source": "DEADLOCK.exe v1.31 (GOG), SHA-256 %s" % hashlib.sha256(exe.data).hexdigest(),
        "made_by": "rewrite/tools/data_section.py",
        "notes": [
            "The initial values of the DATA section: the memory a test vector of rewrite/tests does not name "
            "(memory_rule: \"memory a vector does not name holds the exe's initial value\").",
            "The bytes 0x%x up to 0x%x are those the exe file stores at file offset 0x%x (0x%x bytes); the rest of "
            "the section, 0x%x up to 0x%x, is 0 when the program starts and is not listed."
            % (va, va + rsize, raw, rsize, va + rsize, end),
            "lines: one per %d bytes, in address order: the address of the first byte, a space, the bytes in hex, "
            "lowest address first (the last line holds what is left)." % BYTES_PER_LINE,
            "code_constants: the only bytes outside the DATA section that a formula of rewrite/tests reads (two numbers "
            "that the program keeps among its code).",
            "Not here: the header, the rest of CODE (0x410000) and the sections after DATA (.idata 0x580000, .edata, .reloc, "
            ".rsrc). rewrite/tools/emulator.py reads this file when DEADLOCK.exe is not there: replay then runs each "
            "vector through the formula file beside it on these bytes.",
        ],
        "data_section": {
            "title": "The DATA section's initial bytes",
            "name": "DATA", "address": "0x%x" % va, "end": "0x%x" % end, "file_offset": "0x%x" % raw,
            "initial_bytes_end": "0x%x" % (va + rsize),
            "spec": "how the program is organised .117274 (data at 0x470000, file offset 0x56400)",
            "exe_sha256": hashlib.sha256(exe.data).hexdigest(),
            "initial_bytes_sha256": hashlib.sha256(data).hexdigest(),
            "bytes_per_line": BYTES_PER_LINE,
            "lines": lines,
        },
        "code_constants": [{"address": "0x%x" % a, "bytes": exe.read(a, n).hex(), "what": what}
                           for a, n, what in CODE_CONSTANTS],
    }


def read_back(path):
    """The section's initial bytes as the written file holds them (address, bytes)."""
    d = json.load(open(path, encoding="utf-8"))["data_section"]
    start = int(d["address"], 16)
    out = bytearray()
    for line in d["lines"]:
        address, hex_bytes = line.split()
        if int(address, 16) != start + len(out):
            raise SystemExit("%s: line %s is out of order" % (path, address))
        out += bytes.fromhex(hex_bytes)
    return d, start, bytes(out)


def check(exe, path, spec_path):
    bad, n = [], [0]

    def cmp(what, got, want):
        n[0] += 1
        if got != want:
            bad.append("%s: %r, expected %r" % (what, got, want))

    va, end, raw, rsize = section_of(exe)
    d, start, data = read_back(path)
    cmp("file: first address", start, va)
    cmp("file: bytes against the exe", data == exe.data[raw:raw + rsize], True)
    cmp("file: byte count", len(data), rsize)
    cmp("file: end of the initial bytes", int(d["initial_bytes_end"], 16), va + len(data))
    cmp("file: end of the section", int(d["end"], 16), end)
    cmp("file: SHA-256 of the initial bytes", d["initial_bytes_sha256"], hashlib.sha256(data).hexdigest())
    cmp("file: SHA-256 of the exe", d["exe_sha256"], hashlib.sha256(exe.data).hexdigest())
    for c in json.load(open(path, encoding="utf-8"))["code_constants"]:
        cmp("file: code constant %s" % c["address"], c["bytes"], exe.read(int(c["address"], 16), len(c["bytes"]) // 2).hex())
    p = next((l for l in open(spec_path, encoding="utf-8") if l.startswith("[.117274]")), "")
    m = re.search(r"data at 0x([0-9a-f]+) \(file offset 0x([0-9a-f]+)\)", p)
    if not m:
        bad.append("spec .117274: no 'data at 0x... (file offset 0x...)'")
    else:
        cmp("spec .117274 data address", va, int(m.group(1), 16))
        cmp("spec .117274 data file offset", raw, int(m.group(2), 16))
    print("checked %d values: %d differences" % (n[0], len(bad)))
    for b in bad:
        print("  " + b)
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data", "data_section.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    exe = Exe(a.exe)
    data = build(exe)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2) + "\n")
    print("wrote %d lines (%s up to %s) to %s" % (len(data["data_section"]["lines"]), data["data_section"]["address"],
                                                 data["data_section"]["initial_bytes_end"], os.path.normpath(a.out)))
    if a.check and not check(exe, a.out, a.spec):
        sys.exit(1)


if __name__ == "__main__":
    main()
