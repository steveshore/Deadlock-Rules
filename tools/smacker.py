"""smacker.py - decode the game's Smacker videos (.SMK, signature SMK2) exactly, with the Python standard library only.

The 1,413 videos of Deadlock are Smacker files. DEADLOCK.exe does not hold the format: SMACKW32.DLL decodes it. This script
is a complete description of the format as running code (media/SMACKER_FORMAT.md says the same in words). It returns every
frame as the original's 8-bit palette indexes, the palette of every frame and the sound as raw samples.

Usage (any Python 3.8+, no packages):
  python -I smacker.py FILE.SMK                     print the header
  python -I smacker.py FILE.SMK --frames FOLDER     write each frame as an indexed PNG
  python -I smacker.py FILE.SMK --wav FILE.WAV      write the sound as a WAV file
  python -I smacker.py FILE.SMK --hash              print a SHA-256 of all frames' pixels and of all frames' palettes
From Python: Smacker(path).frames() yields (pixels, palette) per frame; palette is 768 bytes of 8-bit red, green, blue.
"""
import argparse, hashlib, os, struct, sys, wave, zlib

# How many blocks one block-type code covers: code bits 2-7 index this list.
RUNS = list(range(1, 60)) + [128, 256, 512, 1024, 2048]


class Bits:
    """Reads bits from the lowest bit of the first byte upward."""
    def __init__(self, data):
        self.position = 0
        self.data = data + b"\0" * 8

    def bit(self):
        p = self.position
        self.position = p + 1
        return self.data[p >> 3] >> (p & 7) & 1

    def get(self, n):
        p = self.position
        self.position = p + n
        return int.from_bytes(self.data[p >> 3:(p >> 3) + 5], "little") >> (p & 7) & ((1 << n) - 1)


def small_tree(b):
    """A tree of 8-bit values: bit 1 = a branch (the 0 side first, then the 1 side), bit 0 = a leaf and its 8 bits."""
    if b.bit():
        zero = small_tree(b)
        return (zero, small_tree(b))
    return b.get(8)


def read_small_tree(b):
    if not b.bit():
        return 0
    t = small_tree(b)
    b.bit()                        # one closing bit, always 0
    return t


def walk(tree, b):
    while type(tree) is tuple:
        tree = tree[b.bit()]
    return tree


class BigTree:
    """A tree of 16-bit values, with three leaves that always hold the last three different values read."""
    def __init__(self, b):
        self.leaves, self.recent = [], [None, None, None]
        if not b.bit():
            self.leaves, self.tree = [0], 0
        else:
            low, high = read_small_tree(b), read_small_tree(b)
            self.escapes = [b.get(16) for _ in range(3)]
            self.low, self.high = low, high
            self.tree = self.build(b)
            b.bit()
        for i in range(3):
            if self.recent[i] is None:
                self.recent[i] = len(self.leaves)
                self.leaves.append(0)

    def build(self, b):
        if b.bit():
            zero = self.build(b)
            return (zero, self.build(b))
        v = walk(self.low, b) | walk(self.high, b) << 8
        if v in self.escapes:
            self.recent[self.escapes.index(v)] = len(self.leaves)
            v = 0
        self.leaves.append(v)
        return len(self.leaves) - 1

    def reset(self):
        for i in self.recent:
            self.leaves[i] = 0

    def read(self, b):
        v = self.leaves[walk(self.tree, b)]
        a, m, z = self.recent
        if v != self.leaves[a]:
            self.leaves[z] = self.leaves[m]
            self.leaves[m] = self.leaves[a]
            self.leaves[a] = v
        return v


class Smacker:
    def __init__(self, path):
        d = self.data = open(path, "rb").read()
        self.signature = d[:4]
        if self.signature != b"SMK2":
            raise ValueError("%s: not an SMK2 file" % path)
        self.width, self.height, self.count, rate, self.flags = struct.unpack_from("<IIIiI", d, 4)
        # rate above 0: milliseconds a frame; below 0: hundredths of a millisecond a frame; 0: 10 frames a second
        self.frame_ms = rate if rate > 0 else -rate / 100 if rate < 0 else 100
        self.audio_sizes = struct.unpack_from("<7I", d, 24)
        self.tree_bytes = struct.unpack_from("<I", d, 52)[0]
        self.audio = []
        for r in struct.unpack_from("<7I", d, 72):
            self.audio.append(None if not r >> 30 & 1 else {
                "rate": r & 0xFFFFFF, "compressed": r >> 31 & 1, "bits": 16 if r >> 29 & 1 else 8, "channels": 2 if r >> 28 & 1 else 1})
        self.stored = self.count + (self.flags & 1)      # a ring frame (the step from the last frame back to the first) follows
        self.sizes = struct.unpack_from("<%dI" % self.stored, d, 104)
        p = 104 + 4 * self.stored
        self.types = d[p:p + self.stored]
        self.trees_at = p + self.stored
        self.frames_at = self.trees_at + self.tree_bytes

    def chunks(self, ring=False):
        """Per frame: its type byte and its bytes."""
        p = self.frames_at
        for i in range(self.stored if ring else self.count):
            n = self.sizes[i] & ~3
            yield self.types[i], self.data[p:p + n]
            p += n

    def parts(self, kind, chunk):
        """Split a frame's bytes into palette, sound per track and picture."""
        p, palette, sound = 0, None, [None] * 7
        if kind & 1:
            n = chunk[0] * 4
            palette, p = chunk[1:n], n
        for t in range(7):
            if kind >> (t + 1) & 1:
                n = struct.unpack_from("<I", chunk, p)[0]
                sound[t] = chunk[p + 4:p + n]
                p += n
        return palette, sound, chunk[p:]

    @staticmethod
    def new_palette(old, code):
        """Palettes as 256 x 3 values of 0 to 63."""
        new, at, p = bytearray(old), 0, 0
        while at < 256:
            c = code[p]
            p += 1
            if c & 0x80:                                   # keep the next (c & 127) + 1 colors
                at += (c & 0x7F) + 1
            elif c & 0x40:                                 # copy (c & 63) + 1 colors of the old palette from color s
                s, n = code[p], (c & 0x3F) + 1
                p += 1
                n = min(n, 256 - at, 256 - s)
                new[3 * at:3 * (at + n)] = old[3 * s:3 * (s + n)]
                at += n
            else:                                          # one color: red is this byte, green and blue follow
                new[3 * at:3 * at + 3] = bytes((c & 63, code[p] & 63, code[p + 1] & 63))
                p += 2
                at += 1
        return bytes(new)

    def frames(self, six_bit=False):
        b = Bits(self.data[self.trees_at:self.frames_at])
        mono_maps, mono_colors, full, types = (BigTree(b) for _ in range(4))
        W, H = self.width, self.height
        columns, blocks = W // 4, (W // 4) * (H // 4)
        pic, pal = bytearray(W * H), bytes(768)
        for kind, chunk in self.chunks():
            code, _, picture = self.parts(kind, chunk)
            if code is not None:
                pal = self.new_palette(pal, code)
            for t in (mono_maps, mono_colors, full, types):
                t.reset()
            b, at = Bits(picture), 0
            while at < blocks:
                c = types.read(b)
                for _ in range(RUNS[c >> 2 & 63]):
                    if at >= blocks:
                        break
                    o = (at // columns) * 4 * W + at % columns * 4
                    at += 1
                    what = c & 3
                    if what == 0:                          # two colors and a 16-bit map, lowest bit = top left
                        two, m = mono_colors.read(b), mono_maps.read(b)
                        pair = (two & 255, two >> 8)
                        for y in range(4):
                            pic[o:o + 4] = bytes((pair[m & 1], pair[m >> 1 & 1], pair[m >> 2 & 1], pair[m >> 3 & 1]))
                            m >>= 4
                            o += W
                    elif what == 1:                        # sixteen pixels; each row's right half comes first
                        for y in range(4):
                            right, left = full.read(b), full.read(b)
                            pic[o:o + 4] = bytes((left & 255, left >> 8, right & 255, right >> 8))
                            o += W
                    elif what == 3:                        # one color
                        four = bytes((c >> 8,)) * 4
                        for y in range(4):
                            pic[o:o + 4] = four
                            o += W
                    # what == 2: the block stays as it was
            # SMACKW32.DLL hands out the 0 to 63 values; the game multiplies each by 4 (0x45374c), so 252 is the brightest
            yield bytes(pic), pal if six_bit else bytes(v * 4 for v in pal)

    def sound(self, track=0):
        """The track's samples: 8-bit unsigned or 16-bit signed little-endian, channels interleaved."""
        a, out = self.audio[track], []
        if not a:
            return b""
        for kind, chunk in self.chunks():
            s = self.parts(kind, chunk)[1][track]
            if s is None:
                continue
            if not a["compressed"]:
                out.append(s)
                continue
            size, b = struct.unpack_from("<I", s)[0], Bits(s[4:])
            if not b.bit():
                continue
            stereo, wide = b.bit(), b.bit()
            trees = [read_small_tree(b) for _ in range(1 << (stereo + wide))]
            last = [0, 0]
            for c in range(stereo, -1, -1):                # the right channel's first sample comes first
                last[c] = (b.get(8) << 8 | b.get(8)) if wide else b.get(8)
            if wide:
                o = [last[c] for c in range(stereo + 1)]
                for i in range(stereo + 1, size // 2):
                    c = i & stereo
                    step = walk(trees[2 * c], b)
                    step |= walk(trees[2 * c + 1], b) << 8
                    last[c] = last[c] + step & 0xFFFF
                    o.append(last[c])
                out.append(struct.pack("<%dH" % len(o), *o))
            else:
                o = bytearray(last[:stereo + 1])
                for i in range(stereo + 1, size):
                    c = i & stereo
                    last[c] = last[c] + walk(trees[c], b) & 255
                    o.append(last[c])
                out.append(bytes(o))
        return b"".join(out)


def png(width, height, pixels, palette, transparent=False):
    """An indexed PNG file as bytes: each pixel keeps its palette index."""
    def part(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    rows = b"".join(b"\0" + pixels[y * width:(y + 1) * width] for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)) + part(b"PLTE", palette) +
            (part(b"tRNS", b"\0") if transparent else b"") + part(b"IDAT", zlib.compress(rows, 9)) + part(b"IEND", b""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--frames")
    ap.add_argument("--wav")
    ap.add_argument("--hash", action="store_true")
    a = ap.parse_args()
    s = Smacker(a.file)
    print("%s: %d x %d, %d frames, %g ms a frame, sound %s" % (a.file, s.width, s.height, s.count, s.frame_ms, [x for x in s.audio if x]))
    if a.frames:
        os.makedirs(a.frames, exist_ok=True)
        for i, (p, c) in enumerate(s.frames()):
            open(os.path.join(a.frames, "frame_%04d.png" % i), "wb").write(png(s.width, s.height, p, c))
    if a.wav and s.audio[0]:
        with wave.open(a.wav, "wb") as w:
            w.setnchannels(s.audio[0]["channels"])
            w.setsampwidth(s.audio[0]["bits"] // 8)
            w.setframerate(s.audio[0]["rate"])
            w.writeframes(s.sound())
    if a.hash:
        x, y = hashlib.sha256(), hashlib.sha256()
        for p, c in s.frames(True):
            x.update(p)
            y.update(c)
        print("pixels %s palettes %s sound %s" % (x.hexdigest(), y.hexdigest(), hashlib.sha256(s.sound()).hexdigest()))


if __name__ == "__main__":
    main()
