# Formula of 0x432064 WorldMapViewIsometricCellDiamondDraw, from
# rewrite\pseudocode\13_interface\0x432064_WorldMapViewIsometricCellDiamondDraw.md
# The cases draw one cell on a small surface: 16 bytes a row, 48 rows (record 'pixels'), its row
# offset table (record 'rows'), a clip box inside columns 0 to 15 (often a few columns wide) and rows
# 0 to 10 at the top, with the column top table entries of columns 0 to 15. The picture records
# ('colors', 'heights') hold the cell's 32 rows at a row length of 32 to 64 bytes; only the bytes of the
# pixels that fall in the clip box columns (and one column either side) are set, the rest are 0.
ADDRESS = 0x432064
KEEP = 24
CLIP_LEFT, CLIP_TOP, CLIP_RIGHT = 0x4d1e58, 0x4d1e5c, 0x4d1e60
COLUMN_TOP = 0x575468       # i32 per screen column
SURFACE_ROWS = 0x4d2d70     # ptr row offset table
SURFACE_PIXELS = 0x4d2d6c   # ptr pixel buffer
SURFACE_STEP = 0x4d2d7c     # i32 row step in bytes
PICTURE_ROW_LENGTH = 0x4dd888
STEP, ROWS = 16, 48


def column(m, pixel_x, pixel_y, height_pointer, color_pointer):
    """One pixel's height column; the four copies in the code are the lone first pixel
    (0x432092-0x432131), the pair's first (0x432156-0x4321f5) and second (0x4321fc-0x43229b) pixel and
    the lone last pixel (0x4322b8-0x43232e). The addresses below are the first copy's."""
    if pixel_x >= m.i32(CLIP_LEFT) and pixel_x < m.i32(CLIP_RIGHT):              # 0x432092-0x4320a4
        rows_left = m.i8(height_pointer)                                         # 0x4320aa
        top_row = i32(pixel_y - rows_left)                                       # 0x4320ad-0x4320b1
        column_top = m.i32(u32(COLUMN_TOP + pixel_x * 4))
        if pixel_y >= column_top:                                                # 0x4320b4-0x4320bb
            rows_left = i32(rows_left - i32(pixel_y - column_top + 1))           # 0x4320bd-0x4320c7
        if top_row < m.i32(CLIP_TOP):                                            # 0x4320c9-0x4320d2
            rows_left = i32(rows_left - i32(m.i32(CLIP_TOP) - top_row))          # 0x4320d4-0x4320dd
            top_row = m.i32(CLIP_TOP)                                            # 0x4320df-0x4320e5
        if rows_left >= 0:                                                       # 0x4320e8-0x4320ea
            m.set_u32(u32(COLUMN_TOP + pixel_x * 4), top_row)                    # 0x4320ec-0x4320ef
            destination = u32(m.u32(u32(m.u32(SURFACE_ROWS) + top_row * 4)) + m.u32(SURFACE_PIXELS) + pixel_x)  # 0x4320f6-0x43210a
            color = m.u8(color_pointer)                                          # 0x43210d-0x432112
            while rows_left >= 0:                                                # 0x432115, 0x43212a-0x432131
                rows_left = rows_left - 1                                        # 0x43212c
                m.set_u8(destination, color)                                     # 0x432117-0x43211f
                destination = u32(destination + m.i32(SURFACE_STEP))             # 0x432121-0x432127


def formula(m, x, y, color_row, height_row):
    x, y, color_row, height_row = i32(x), i32(y), u32(color_row), u32(height_row)
    row = 0                                                                      # 0x43206d-0x43206f
    while True:
        height_pointer = height_row                                              # 0x432072
        color_pointer = color_row                                                # 0x432075-0x432078
        pixel_x = x                                                              # 0x43207b
        pixel_y = y                                                              # 0x43207e
        if row & 1 == 0:                                                         # 0x432081-0x432085
            pair_count = 0x1e                                                    # 0x43208b
            column(m, pixel_x, pixel_y, height_pointer, color_pointer)           # 0x432092-0x432131
            pixel_x, pixel_y = pixel_x + 1, pixel_y + 1                          # 0x432133-0x432139
            height_pointer, color_pointer = u32(height_pointer + 1), u32(color_pointer + 1)
        else:
            pair_count = 0x20                                                    # 0x43213b
        pair = 0                                                                 # 0x432142-0x432144
        pair_count = pair_count >> 1                                             # 0x432147
        while pair < pair_count:                                                 # 0x43214a-0x432150, 0x4322a6-0x4322ac
            column(m, pixel_x, pixel_y, height_pointer, color_pointer)           # 0x432156-0x4321f5
            pixel_x = pixel_x + 1                                                # 0x4321f7-0x4321f9
            height_pointer, color_pointer = u32(height_pointer + 1), u32(color_pointer + 1)
            column(m, pixel_x, pixel_y, height_pointer, color_pointer)           # 0x4321fc-0x43229b
            pixel_x, pixel_y = pixel_x + 1, pixel_y + 1                          # 0x43229d-0x4322a0
            height_pointer, color_pointer = u32(height_pointer + 1), u32(color_pointer + 1)
            pair = pair + 1                                                      # 0x4322a3
        if row & 1 == 0:                                                         # 0x4322b2-0x4322b6
            column(m, pixel_x, pixel_y, height_pointer, color_pointer)           # 0x4322b8-0x43232e
        else:
            y = y - 1                                                            # 0x432330
        x = x + 1                                                                # 0x432333
        height_row = u32(height_row - m.i32(PICTURE_ROW_LENGTH))                 # 0x432336-0x43233b
        color_row = u32(color_row - m.i32(PICTURE_ROW_LENGTH))                   # 0x43233e-0x432343
        row = row + 1                                                            # 0x432346
        if not row < 0x20:                                                       # 0x432349-0x43234d
            break
    return None


# ---------------------------------------------------------------- cases

def runs_of_bytes(values):
    """{offset: byte} -> 'bytes' fields joined over neighbours."""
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
        return random.randrange(0x80, 0x100)          # read signed: draws nothing
    if k < 0.12:
        return 0
    if k < 0.12 + tall:
        return random.randrange(20, 0x80)
    return random.randrange(0, 12)


def cell_case(random, x, y, left, top, right, tops, length, tall=0.1, note=None):
    """Surface, clip box, column tops and the cell's picture bytes in the clip columns."""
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
                       'height_row': {'record': 'heights', 'offset': 31 * length}},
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
    yield cell_case(random, 0, 20, 0, 0, 16, full, 32, note='left corner at column 0: columns 0 to 15 of the left half')
    yield cell_case(random, -40, 25, 0, 0, 16, full, 32, note='left corner 40 left of the screen: the middle columns')
    yield cell_case(random, -60, 25, 0, 0, 16, full, 40, note='only the right corner columns 0 to 2 in view, row length 40')
    yield cell_case(random, 5, 20, 6, 0, 7, full, 32, note='clip box one column wide (6), even and odd picture rows reach it')
    yield cell_case(random, 5, 20, 6, 0, 6, full, 32, note='empty clip box: nothing')
    yield cell_case(random, 16, 20, 0, 0, 16, full, 32, note='left corner at the clip right: nothing')
    yield cell_case(random, -62, 20, 0, 0, 16, full, 32, note='right corner pixel (picture row 0, last pixel) alone at column 0')
    yield cell_case(random, 0, 20, 0, 10, 16, full, 32, tall=0.8, note='tall columns cut at the clip top 10')
    yield cell_case(random, 0, 5, 0, 10, 16, full, 32, note='diamond above the clip top: only the lowest feet show')
    tops = [26 - k for k in range(STEP)]
    yield cell_case(random, 0, 20, 0, 0, 16, tops, 32, note='column tops 26 down to 11: columns cut above them')
    yield cell_case(random, 0, 29, 0, 0, 16, [0] * STEP, 32, note='every column top 0: nothing')
    c = cell_case(random, -20, 22, 2, 3, 12, full, 64, tall=0.3)
    c['repeat'] = 2
    c['note'] = 'the same cell drawn twice: the second draw sees the column tops of the first'
    yield c
    for _ in range(runs):
        x, y, left, top, right, tops = random_layout(random)
        yield cell_case(random, x, y, left, top, right, tops, random.choice([32, 33, 40, 64]),
                        tall=random.choice([0.0, 0.1, 0.4]))
