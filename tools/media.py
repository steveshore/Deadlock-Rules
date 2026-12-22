"""media.py - build the media folder of the reference package from the original game files.

Every picture is written as an indexed PNG: each pixel keeps the palette index the game uses, so planet colors, shading and
palette changes can be reproduced. The palette stored in the PNG is the one the screen shows the picture with. Sounds and
videos are copied unchanged; music gets a WAV header. Four CSV files list everything.

Usage (any Python 3.8+, no packages):
  python -I media.py --out FOLDER [--game FOLDER] [--mp4 ZIP]     build (--mp4: the zip with converted MP4 videos)
  python -I media.py --out FOLDER [--game FOLDER] --check         compare a built folder with the game files
Needs the game folder (DEADLOCK.exe, SPRITELG.DAT, WAV, MUSIC and the video folders) and ../data of this package.
"""
import argparse, csv, glob, io, json, os, re, struct, sys, wave, zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from smacker import Smacker, png
DATA = os.path.join(HERE, "..", "data")
GAME = r"C:\Program Files (x86)\GOG Galaxy\Games\Deadlock"
VIDEO_FOLDERS = "CH CY HU MA RE TA UV SK NA MISC".split()
TEXTS = ["MANUAL.PDF", "GUIDE.PDF", "TECHTREE.PDF", "README.TXT", "HELPME.TXT", "PATCHME.TXT", "MODEM.TXT"]
# Entries 0-9 and 246-255 are the 20 static Windows system colors; the exe reads them from Windows (0x439957).
LOW = [(0, 0, 0), (128, 0, 0), (0, 128, 0), (128, 128, 0), (0, 0, 128), (128, 0, 128), (0, 128, 128), (192, 192, 192), (192, 220, 192), (166, 202, 240)]
HIGH = [(255, 251, 240), (160, 160, 164), (128, 128, 128), (255, 0, 0), (0, 255, 0), (255, 255, 0), (0, 0, 255), (255, 0, 255), (0, 255, 255), (255, 255, 255)]
PLANETS = ["earth_like", "tropical", "martian", "icy", "dry"]
# Frame lists shown with another palette than the one in play: list -> palette name
LIST_PALETTE = {0x48432C: "version_still", 0x484CEC: "trademark_still", 0x484F9C: "game_end_still", 0x484C6C: "menu_with_advisor", 0x484F6C: "world_building"}
LIST_PALETTE.update({a: "menu" for a in (0x484A8C, 0x484AEC, 0x484B4C, 0x484BAC, 0x484C0C)})
LIST_PALETTE.update({0x484D3C + 0x50 * r: "race_still_%d" % r for r in range(7)})


def load(name):
    return json.load(open(os.path.join(DATA, name), encoding="utf-8"))


def palettes():
    t = {}
    rows = csv.DictReader(x for x in open(os.path.join(DATA, "palette.csv"), encoding="utf-8") if not x.startswith("#"))
    for r in rows:
        t.setdefault(r["table"], []).append((int(r["red"]), int(r["green"]), int(r["blue"])))

    def whole(*parts):
        p = [(0, 0, 0)] * 256
        for first, colors in parts:
            p[first:first + len(colors)] = colors
        p[:10], p[246:] = LOW, HIGH
        assert len(p) == 256
        return p
    out = {"game_" + n: whole((10, t["game_low"]), (16, t["planet_%d" % i]), (80, t["advisor_still"]), (144, t["game_high"]))
           for i, n in enumerate(PLANETS)}
    out["menu"] = whole((10, t["menu"]))
    out["menu_with_advisor"] = whole((10, t["menu"]), (80, t["advisor_still"]))
    out["world_building"] = whole((10, t["menu"]), (16, t["world_building"]))
    for k in t:
        if k in ("version_still", "trademark_still", "game_end_still") or k.startswith("race_still"):
            out[k] = whole((10, t[k]))
    return out


def slug(s):
    s = s.replace("'", "").replace("ChCh-t", "ChCht")
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def flat(p):
    return bytes(c for t in p for c in t)


def table(rows):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerows(rows)
    return f.getvalue().encode("utf-8")


def resources(exe):
    """Every resource of the exe: {(type, name, language): bytes}."""
    u = struct.unpack_from
    pe = u("<I", exe, 60)[0]
    n, opt = u("<H", exe, pe + 6)[0], u("<H", exe, pe + 20)[0]
    secs = [u("<IIII", exe, pe + 24 + opt + 40 * i + 8) for i in range(n)]

    def at(rva):
        return next(rva - v + raw for size, v, rs, raw in secs if v <= rva < v + max(size, rs))
    root, out = at(u("<I", exe, pe + 24 + 112)[0]), {}

    def walk(o, path):
        named, ids = u("<HH", exe, root + o + 12)
        for i in range(named + ids):
            key, v = u("<II", exe, root + o + 16 + 8 * i)
            if v >> 31:
                walk(v & 0x7FFFFFFF, path + (key,))
            else:
                a, size = u("<II", exe, root + v)
                out[path + (key,)] = exe[at(a):at(a) + size]
    walk(0, ())
    return out


def bitmap_png(dib):
    head, w, h, _, bits, packing = struct.unpack_from("<IiiHHI", dib)
    used = struct.unpack_from("<I", dib, 32)[0] or 1 << bits
    if packing or bits not in (1, 4, 8):
        raise ValueError("bitmap with %d bits, packing %d" % (bits, packing))
    pal = b"".join(bytes((dib[p + 2], dib[p + 1], dib[p])) for p in range(head, head + 4 * used, 4)).ljust(768, b"\0")
    step, start, px = (w * bits + 31) // 32 * 4, head + 4 * used, bytearray()
    for y in range(h - 1, -1, -1):
        row = dib[start + y * step:start + (y + 1) * step]
        for x in range(w):
            px.append(row[x * bits // 8] >> (8 - bits - x * bits % 8) & (1 << bits) - 1)
    return w, h, bytes(px), pal


def plan(game, mp4):
    """Yield (path, bytes) for every file of the media folder."""
    sprites = open(os.path.join(game, "SPRITELG.DAT"), "rb").read()
    exe = open(os.path.join(game, "DEADLOCK.exe"), "rb").read()
    g, pals = load("sprite_groups.json"), palettes()
    num = lambda v: int(v, 16) if isinstance(v, str) else v
    yield "palettes.json", ("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(v, separators=(",", ":"))) for k, v in pals.items()) + "\n}\n").encode()
    rows = [["file", "kind", "number", "name", "frame", "width", "height", "hot_spot_x", "hot_spot_y", "frame_delay", "palette", "index_0_transparent", "sprite_file_offset"]]
    for x in g["groups"]:
        d = "pictures/groups/%03d_%s" % (x["group"], slug(x["name"]))
        for i, (hx, hy, w, h, o) in enumerate(x["frame_records"]):
            o = num(o)
            f = "%s/frame_%03d.png" % (d, i)
            rows.append([f, "group", x["group"], x["name"], i, w, h, hx, hy, x["frame_delay"], "game_earth_like", 1, "0x%x" % o])
            yield f, png(w, h, sprites[o:o + w * h], flat(pals["game_earth_like"]), True)
    for x in g["lists_without_group_entry"]["lists"]:
        a = int(x["frame_list"], 16)
        d, pn = "pictures/lists/%s_%s" % (x["frame_list"], slug(x["name"])), LIST_PALETTE.get(a, "game_earth_like")
        parts = []
        for i, (hx, hy, w, h, o) in enumerate(x["frame_records"]):
            o = num(o)
            f = "%s/frame_%03d.png" % (d, i)
            rows.append([f, "list", x["frame_list"], x["name"], i, w, h, hx, hy, "", pn, "", "0x%x" % o])
            parts.append((w, h, sprites[o:o + w * h]))
            yield f, png(w, h, parts[-1][2], flat(pals[pn]))
        if a in LIST_PALETTE and ("strips" in x["use"]):      # strips shown side by side as one picture
            w, h = sum(p[0] for p in parts), parts[0][1]
            px = b"".join(b"".join(p[2][y * p[0]:(y + 1) * p[0]] for p in parts) for y in range(h))
            f = d + "/whole.png"
            rows.append([f, "list, strips joined", x["frame_list"], x["name"], "all", w, h, "", "", "", pn, "", ""])
            yield f, png(w, h, px, flat(pals[pn]))
    for x in g["sprite_file"]["unnamed_stretches"]:
        o, w, h = num(x["file_offset"]), x["width"], x["height"]
        f = "pictures/fonts/font_sheet_%d_pixel_cells.png" % (w // 16)
        rows.append([f, "font sheet", "", x["what"], "", w, h, "", "", "", "game_earth_like", 1, "0x%x" % o])
        yield f, png(w, h, sprites[o:o + w * h], flat(pals["game_earth_like"]), True)
    res = resources(exe)
    icons = {k[1]: v for k, v in res.items() if k[0] == 3}
    for (kind, name, _), v in sorted(res.items()):
        if kind == 2:
            w, h, px, pal = bitmap_png(v)
            f = "pictures/program_resources/bitmap_%d.png" % name
            rows.append([f, "bitmap resource", name, {2: "Background tile of panels and dialogs", 55: "Pattern brush", 21000: "Planet picture; no code or dialog names it"}[name], "", w, h, "", "", "", "its own", 0, ""])
            yield f, png(w, h, px, pal)
        elif kind == 14:
            count = struct.unpack_from("<H", v, 4)[0]
            head, body, at = b"\0\0\1\0" + struct.pack("<H", count), b"", 6 + 16 * count
            for i in range(count):
                e, ident = v[6 + 14 * i:18 + 14 * i], struct.unpack_from("<H", v, 18 + 14 * i)[0]
                head += e + struct.pack("<I", at + len(body))
                body += icons[ident]
            size = struct.unpack_from("<BB", v, 6)
            label = name if name < 1 << 31 else "named_%x" % (name & 0xFFFF)
            f = "pictures/program_resources/icon_%s.ico" % label
            rows.append([f, "icon resource", label, "Icon of every window of the game (0x4408e1)" if name == 3 else "Icon; no code or dialog names it", "", size[0] or 256, size[1] or 256, "", "", "", "its own", "", ""])
            yield f, head + body
    yield "pictures.csv", table(rows)

    a = load("audio_video.json")["tables"]
    use = {}
    for n, f, *_ in a["sound_files"]["values"]:
        use.setdefault(f.upper(), []).append("sound %d" % n)
    for v in a["sound_files"]["variants"]:
        for f in v["names"]:
            use.setdefault(f.upper(), []).append("variant of sound %d" % v["sound"])
        if "rare" in v:
            for f in v["rare"]["names"]:
                use.setdefault(f.upper(), []).append("rare variant of sound %d" % v["sound"])
    for n, f, _, what in a["music_files"]["values"]:
        use[f.upper()] = ["music %d: %s" % (n, what)]
    rows = [["file", "original", "game_use", "samples_a_second", "bits", "channels", "seconds"]]
    for d, o in (("sounds", "WAV"), ("music", "MUSIC")):
        for f in sorted(os.listdir(os.path.join(game, o))):
            b = open(os.path.join(game, o, f), "rb").read()
            if d == "music":                                  # headerless samples; titles stereo at 22,050, others mono at 11,025
                title, s = f.upper().startswith("TITLE"), io.BytesIO()
                with wave.open(s, "wb") as w:
                    w.setnchannels(2 if title else 1)
                    w.setsampwidth(1)
                    w.setframerate(22050 if title else 11025)
                    w.writeframes(b)
                b = s.getvalue()
            name = "%s/%s.wav" % (d, os.path.splitext(f)[0].lower().strip("_"))
            with wave.open(io.BytesIO(b)) as w:
                info = [w.getframerate(), 8 * w.getsampwidth(), w.getnchannels(), "%.2f" % (w.getnframes() / w.getframerate())]
            rows.append([name, o + "\\" + f, "; ".join(use.get((o + "\\" + f).upper(), ["none: the game never plays it"]))] + info)
            yield name, b
    yield "sounds_music.csv", table(rows)

    text = {x["number"]: x["text"] for x in load("strings.json")["tables"]["string_resources"]["records"]}
    where, clips, r = {}, {}, a["clip_ranges"]
    races = load_races()
    for s, per in enumerate(r["races"]["values"]):
        for race, (lo, hi) in enumerate(per):
            for c in range(lo, hi + 1):
                where.setdefault(c, []).append("%s situation %d" % (races[race], s))
    for who, key in (("Skirineen", "skirineen"), ("Oolan", "oolan")):
        for s, (lo, hi) in enumerate(r[key]["values"]):
            for c in range(lo, hi + 1):
                where.setdefault(c, []).append("%s situation %d" % (who, s))
    for c, f, _, t in a["video_clips"]["values"]:
        clips.setdefault(f.upper(), []).append((c, t))
    z = zipfile.ZipFile(mp4) if mp4 else None
    converted = {os.path.splitext(n)[0].upper(): n for n in z.namelist() if n.endswith(".mp4")} if z else {}
    rows = [["file", "mp4", "width", "height", "frames", "milliseconds_a_frame", "sound", "clip_numbers", "speaker_and_situation", "transcript"]]
    for d in VIDEO_FOLDERS:
        for p in sorted(glob.glob(os.path.join(game, d, "*.SMK"))):
            stem = os.path.splitext(os.path.basename(p))[0].upper()
            s = Smacker(p)
            c = clips.get(d + "\\" + stem, [])
            if not c and stem[-1:] in "HL":
                c = clips.get(d + "\\" + stem[:-1], [])
            au = next((x for x in s.audio if x), None)
            m = "videos_mp4/%s/%s.mp4" % (d, stem) if z else ""
            rows.append(["videos/%s/%s.SMK" % (d, stem), m, s.width, s.height, s.count, "%g" % s.frame_ms,
                         "%d samples a second, %d bits, %d channel(s)" % (au["rate"], au["bits"], au["channels"]) if au else "none",
                         " ".join(str(x) for x, _ in c), "; ".join(w for x, _ in c for w in where.get(x, [])),
                         " | ".join(dict.fromkeys(text[t] for _, t in c if t))])
            yield "videos/%s/%s.SMK" % (d, stem), s.data
            if z:
                yield m, z.read(converted["VIDEOS/%s/%s" % (d, stem)])
    yield "videos.csv", table(rows)
    for f in TEXTS:
        yield "manuals/" + f, open(os.path.join(game, f), "rb").read()
    yield "original/SPRITELG.DAT", sprites


def load_races():
    out = {}
    for line in open(os.path.join(DATA, "names.tsv"), encoding="utf-8"):
        p = line.rstrip("\r\n").split("\t")
        if p[0] == "race":
            out[int(p[1])] = p[2]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--game", default=GAME)
    ap.add_argument("--mp4")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    count, size, bad, seen = {}, 0, 0, set()
    for path, data in plan(a.game, a.mp4):
        full = os.path.join(a.out, path)
        if path in seen:
            sys.exit("two files named " + path)
        seen.add(path)
        k = path.split("/")[0]
        count[k] = count.get(k, 0) + 1
        size += len(data)
        if a.check:
            if not a.mp4 and path == "videos.csv":            # its mp4 column needs the zip
                continue
            if not os.path.exists(full) or open(full, "rb").read() != data:
                bad += 1
                print("DIFF", path)
        else:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as f:
                f.write(data)
    print("%s %d files, %.1f MB: %s" % ("checked" if a.check else "wrote", sum(count.values()), size / 1e6, count))
    if a.check:
        print("%d differences" % bad)
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
