# Formula of 0x432622 WorldMapViewIsometricCellDiamondHighlightedDraw, from
# rewrite\pseudocode\13_interface\0x432622_WorldMapViewIsometricCellDiamondHighlightedDraw.md
# The callee 0x454d8d runs its own formula file (real code on the exe side). The cases draw one cell
# on a small surface: 16 bytes a row, 48 rows (record 'pixels'), its row offset table (record 'rows'),
# a clip box inside columns 0 to 15 (often a few columns wide) and rows 0 to 10 at the top, with the
# column top table entries of columns 0 to 15. The picture records ('colors', 'heights') hold the
# cell's 32 rows at a row length of 32 to 64 bytes; only the bytes of the pixels in the clip box
# columns (and one column either side) are set, the rest are 0.
ADDRESS = 0x432622
KEEP = 24
CLIP_LEFT, CLIP_TOP, CLIP_RIGHT = 0x4d1e58, 0x4d1e5c, 0x4d1e60
COLUMN_TOP = 0x575468
SURFACE_ROWS = 0x4d2d70
SURFACE_PIXELS = 0x4d2d6c
SURFACE_STEP = 0x4d2d7c
PICTURE_ROW_LENGTH = 0x4dd888
COLUMN_DRAW = 0x454d8d       # ScreenHeightColumnDrawAboveColumnTop
STEP, ROWS = 16, 48


def lightened(m, color, shades_added, first):
    """The pixel of one picture byte: the four copies are 0x432645-0x43266e (first, sum in [ebp-0x18]),
    0x4326ad-0x4326d6, 0x4326ed-0x432716 and 0x432746-0x43276f; the addresses below are the first's."""
    pixel = m.u8(color) & 0xf8                                                   # 0x432645-0x432647
    shade = i32((m.u8(color) & 7) + shades_added)                                # 0x43264c-0x43265b
    if shade >= 7:                                                               # 0x43265e-0x43266b
        shade = 7
    return pixel | shade                                                         # 0x43266e


def formula(m, x, y, color_row, height_row, shades_added):
    x, y, color_row, height_row, shades_added = i32(x), i32(y), u32(color_row), u32(height_row), i32(shades_added)
    row = 0                                                                      # 0x43262b-0x43262d
    while True:
        height = height_row                                                      # 0x432630
        color = color_row                                                        # 0x432633
        column_x = x                                                             # 0x432636
        column_y = y                                                             # 0x432639-0x43263c
        if row & 1 == 0:                                                         # 0x43263f-0x432643
            pixel = lightened(m, color, shades_added, True)                      # 0x432645-0x43266e
            color = u32(color + 1)                                               # 0x432670
            m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), pixel, site=0x432684)   # 0x432671-0x432684
            height, column_y, column_x = u32(height + 1), column_y + 1, column_x + 1
            pair_count = 0x1e                                                    # 0x432689-0x432690
        else:
            pair_count = 0x20                                                    # 0x432692
        pair_count = pair_count >> 1                                             # 0x432699
        pair = 0                                                                 # 0x43269c-0x43269e
        while pair < pair_count:                                                 # 0x4326a1-0x4326a7
            pixel = lightened(m, color, shades_added, False)                     # 0x4326ad-0x4326d6
            color = u32(color + 1)                                               # 0x4326d8
            m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), pixel, site=0x4326e8)   # 0x4326d9-0x4326e8
            height, column_x = u32(height + 1), column_x + 1
            pixel = lightened(m, color, shades_added, False)                     # 0x4326ed-0x432716
            color = u32(color + 1)                                               # 0x432718
            m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), pixel, site=0x43272c)   # 0x432719-0x43272c
            height, column_y, column_x = u32(height + 1), column_y + 1, column_x + 1
            pair = pair + 1                                                      # 0x432731-0x43273a
        if row & 1 == 0:                                                         # 0x432740-0x432744
            pixel = lightened(m, color, shades_added, False)                     # 0x432746-0x43276f
            m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), pixel, site=0x43277f)   # 0x432771-0x43277f
        else:
            y = y - 1                                                            # 0x432781
        x = x + 1                                                                # 0x432784
        height_row = u32(height_row - m.u32(PICTURE_ROW_LENGTH))                 # 0x432787-0x43278c
        color_row = u32(color_row - m.u32(PICTURE_ROW_LENGTH))                   # 0x43278f-0x432794
        row = row + 1                                                            # 0x432797
        if not row < 32:                                                         # 0x43279a-0x43279e
            break
    return None


# ---------------------------------------------------------------- cases

def runs_of_bytes(values):
    fields, start, data = [], None, bytearray()
    for offset in sorted(values):
        if start is not None and offset != start + len(data):
            fields.append([start, 'bytes', data.hex()])
            start, data = None, bytearray()
        if start is None:
            start = offset
        data.append(values[offset] & 0xff)
    if start is not None:
        fields.append([start, 'bytes', data.hex()])
    return fields


def height_byte(random, tall):
    k = random.random()
    if k < 0.08:
        return random.randrange(0x80, 0x100)
    if k < 0.12:
        return 0
    if k < 0.12 + tall:
        return random.randrange(20, 0x80)
    return random.randrange(0, 12)


def cell_case(random, x, y, left, top, right, tops, length, shades_added=2, tall=0.1, note=None):
    colors, heights = {}, {}
    for r in range(32):
        for i in range(32):
            if left - 1 <= x + r + i <= right:
                offset = (31 - r) * length + i
                colors[offset] = random.randrange(256)
                heights[offset] = height_byte(random, tall)
    records = {'pixels': {'size': STEP * ROWS},
               'rows': {'size': 4 * ROWS, 'fields': [[0, 'i32', [r * STEP for r in range(ROWS)], 4]]},
               'colors': {'size': 32 * length, 'fields': runs_of_bytes(colors)},
               'heights': {'size': 32 * length, 'fields': runs_of_bytes(heights)}}
    globals_ = [[CLIP_LEFT, 'i32', left], [CLIP_TOP, 'i32', top], [CLIP_RIGHT, 'i32', right],
                [SURFACE_ROWS, 'ptr', {'record': 'rows'}], [SURFACE_PIXELS, 'ptr', {'record': 'pixels'}],
                [SURFACE_STEP, 'i32', STEP], [PICTURE_ROW_LENGTH, 'i32', length]]
    globals_ += [[COLUMN_TOP + 4 * k, 'i32', t] for k, t in enumerate(tops)]
    c = {'arguments': {'x': x, 'y': y, 'color_row': {'record': 'colors', 'offset': 31 * length},
                       'height_row': {'record': 'heights', 'offset': 31 * length},
                       'shades_added': shades_added},
         'records': records, 'globals': globals_}
    if note:
        c['note'] = note
    return c


def random_layout(random):
    left = random.randrange(0, 12)
    right = random.choice([left + random.randrange(1, 5), random.randrange(left, STEP + 1)])
    right = min(right, STEP)
    top = random.randrange(0, 11)
    tops = [random.choice([ROWS, ROWS, ROWS, random.randrange(0, ROWS + 1)]) for _ in range(STEP)]
    x = random.randrange(left - 63, right + 1)
    y = random.randrange(0, 30)
    return x, y, left, top, right, tops


def cases(random, runs):
    full = [ROWS] * STEP
    yield cell_case(random, 0, 20, 0, 0, 16, full, 32, note='left corner at column 0: columns 0 to 15 of the left half, 2 shades')
    yield cell_case(random, -40, 25, 0, 0, 16, full, 32, note='left corner 40 left of the screen: the middle columns')
    yield cell_case(random, -60, 25, 0, 0, 16, full, 40, note='only the right corner columns 0 to 2 in view, row length 40')
    yield cell_case(random, 5, 20, 6, 0, 7, full, 32, note='clip box one column wide (6)')
    yield cell_case(random, 5, 20, 6, 0, 6, full, 32, note='empty clip box: nothing')
    yield cell_case(random, 16, 20, 0, 0, 16, full, 32, note='left corner at the clip right: nothing')
    yield cell_case(random, -62, 20, 0, 0, 16, full, 32, note='right corner pixel (picture row 0, last pixel) alone at column 0')
    yield cell_case(random, 0, 20, 0, 10, 16, full, 32, tall=0.8, note='tall columns cut at the clip top 10')
    yield cell_case(random, 0, 20, 0, 0, 16, [26 - k for k in range(STEP)], 32, note='column tops 26 down to 11')
    yield cell_case(random, 0, 29, 0, 0, 16, [0] * STEP, 32, note='every column top 0: nothing')
    for shades, what in ((0, 'no shade added'), (5, '5 shades'), (7, '7 shades: every shade 7'),
                         (-3, '-3 shades: a negative shade sets the high bits of the color byte'),
                         (-8, '-8 shades'), (0x7fffffff, 'shade sum wraps to negative'),
                         (-0x80000000, 'most negative shades')):
        yield cell_case(random, -10, 22, 0, 0, 16, full, 32, shades_added=shades, note=what)
    c = cell_case(random, -20, 22, 2, 3, 12, full, 64, tall=0.3)
    c['repeat'] = 2
    c['note'] = 'the same cell drawn twice: the second draw sees the column tops of the first'
    yield c
    for _ in range(runs):
        x, y, left, top, right, tops = random_layout(random)
        shades = random.choice([2, 2, 2, random.randrange(-10, 10)])
        yield cell_case(random, x, y, left, top, right, tops, random.choice([32, 33, 40, 64]),
                        shades_added=shades, tall=random.choice([0.0, 0.1, 0.4]))
