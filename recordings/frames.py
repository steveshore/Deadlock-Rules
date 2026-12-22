"""frames.py - rebuild pictures from the exact screen recordings (.frames files) in this folder. Needs Python 3.8+ and Pillow.

python frames.py FILE.frames list                          one line for each change: seconds, left, top, width, height
python frames.py FILE.frames at SECONDS OUT.png            the whole screen as it was at that time
python frames.py FILE.frames last OUT.png                  the whole screen at the end
python frames.py FILE.frames range START END FOLDER        every changed whole screen between two times, named by its time

File form (all numbers little-endian): the 6 bytes "DLREC1", width and height as signed 32-bit numbers, then one record for
each change: seconds from the start (64-bit floating point), left, top, width, height and data size (signed 32-bit numbers),
then the changed rectangle as raw deflate data (no zlib header): rows from the top, 3 bytes a pixel in the order blue, green,
red, no padding. The first record holds the whole screen. A time without a record means that nothing changed.
"""
import os, struct, sys, zlib
from PIL import Image


def read(path):
    with open(path, 'rb') as f:
        assert f.read(6) == b'DLREC1', 'not a recording'
        yield struct.unpack('<ii', f.read(8))
        while True:
            head = f.read(28)
            if len(head) < 28:
                return
            t, x, y, w, h, size = struct.unpack('<d5i', head)
            yield t, x, y, w, h, f.read(size)


def frames(path):
    """Yields (seconds, (left, top, width, height), whole screen). The picture is reused: copy it to keep it."""
    records = read(path)
    screen = Image.new('RGB', next(records))
    for t, x, y, w, h, data in records:
        screen.paste(Image.frombytes('RGB', (w, h), zlib.decompress(data, -15), 'raw', 'BGR'), (x, y))
        yield t, (x, y, w, h), screen


def main(a):
    if len(a) < 2 or a[1] not in ('list', 'at', 'last', 'range'):
        sys.exit(__doc__)
    kept, n = None, 0
    if a[1] == 'range':
        os.makedirs(a[4], exist_ok=True)
    for t, box, screen in frames(a[0]):
        if a[1] == 'list':
            print('%.4f' % t, *box)
        elif a[1] == 'at':
            if t > float(a[2]) and kept:
                break
            kept = screen.copy()
        elif a[1] == 'last':
            kept = screen
        elif t > float(a[3]):
            break
        elif t >= float(a[2]):
            screen.save(os.path.join(a[4], '%09.4f.png' % t))
        n += 1
    if a[1] in ('at', 'last'):
        kept.save(a[-1])
    print(n, 'changes read', file=sys.stderr)


if __name__ == '__main__':
    main(sys.argv[1:])
