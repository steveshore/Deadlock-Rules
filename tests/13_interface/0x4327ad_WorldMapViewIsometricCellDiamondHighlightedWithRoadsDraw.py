# Formula of 0x4327ad WorldMapViewIsometricCellDiamondHighlightedWithRoadsDraw, from
# rewrite\pseudocode\13_interface\0x4327ad_WorldMapViewIsometricCellDiamondHighlightedWithRoadsDraw.md
# The callee 0x454d8d runs its own formula file (real code on the exe side). The cases draw one cell
# on a small surface: 16 bytes a row, 48 rows (record 'pixels'), its row offset table (record 'rows'),
# a clip box inside columns 0 to 15 (often a few columns wide) and rows 0 to 10 at the top, with the
# column top table entries of columns 0 to 15. The picture records ('colors', 'heights') hold the
# cell's 32 rows at a row length of 32 to 64 bytes. The road group (record 'frames', six 16-byte frame
# records with one width) points into one record 'road', frame k at offset 3200 + 5 k, so a wrong frame
# reads other bytes. Only the picture and road bytes of the pixels in the clip box columns (and one
# column either side) are set, about half of the road bytes 0; the rest are 0.
ADDRESS = 0x4327ad
KEEP = 24
CLIP_LEFT, CLIP_TOP, CLIP_RIGHT = 0x4d1e58, 0x4d1e5c, 0x4d1e60
COLUMN_TOP = 0x575468
SURFACE_ROWS = 0x4d2d70
SURFACE_PIXELS = 0x4d2d6c
SURFACE_STEP = 0x4d2d7c
PICTURE_ROW_LENGTH = 0x4dd888
ROAD_GROUP = 0x47950c        # ptr sprite group 013 frame list
COLUMN_DRAW = 0x454d8d       # ScreenHeightColumnDrawAboveColumnTop
STEP, ROWS = 16, 48
ROAD_BASE = 3200


def road_or_lightened(m, road, color, shades_added):
    """A pair or last pixel: the copies are 0x432896-0x4328c9, 0x4328e4-0x432917 and 0x43294b-0x43297e;
    the addresses below are the first's."""
    if m.u8(road) != 0:                                                          # 0x432896-0x432899
        return m.i8(road)                                                        # 0x43289b-0x43289e
    pixel = m.u8(color) & 0xf8                                                   # 0x4328a0-0x4328a2
    shade = i32((m.u8(color) & 7) + shades_added)                                # 0x4328a7-0x4328b6
    if shade >= 7:                                                               # 0x4328b9-0x4328c6
        shade = 7
    return pixel | shade                                                         # 0x4328c9


def formula(m, x, y, color_row, height_row, shades_added, links, style):
    x, y, color_row, height_row = i32(x), i32(y), u32(color_row), u32(height_row)
    shades_added, links, style = i32(shades_added), i32(links), i32(style)       # 0x4327b6
    road_group = m.u32(ROAD_GROUP)                                               # 0x4327b9
    piece_column_offset = i32((links & 3) << 5)                                  # 0x4327be-0x4327c3
    piece_row_offset = i32((links >> 2) << 5)                                    # 0x4327c6-0x4327cb
    variant = (links + x + y) & 1                                                # 0x4327ce-0x4327d6
    frame_index = i32(variant + style * 2)                                       # 0x4327d9-0x4327de
    frame = u32(road_group + (frame_index << 4))                                 # 0x4327e0-0x4327e3
    road_row = u32(m.u32(u32(frame + 8)) + piece_column_offset + i32(m.i16(u32(frame + 4)) * piece_row_offset))   # 0x4327e5-0x4327f1
    road_row = u32(road_row + 0xf80)                                             # 0x4327f4
    row = 0                                                                      # 0x4327fb-0x4327fd
    while True:
        height = height_row                                                      # 0x432800
        color = color_row                                                        # 0x432803
        road = road_row                                                          # 0x432806
        column_x = x                                                             # 0x432809-0x43280c
        column_y = y                                                             # 0x43280f-0x432812
        if row & 1 == 0:                                                         # 0x432815-0x432819
            if m.u8(road) != 0:                                                  # 0x43281b-0x43281e
                source = m.u8(road)                                              # 0x432820-0x432822
            else:
                source = m.u8(color)                                             # 0x432824
            pixel = sx8(source)                                                  # 0x432826
            ramp = pixel & 0xf8                                                  # 0x432829-0x43282b
            shade = i32((pixel & 7) + shades_added)                              # 0x432831-0x43283e
            if shade >= 7:                                                       # 0x432841-0x43284e
                shade = 7
            pixel = ramp | shade                                                 # 0x432851-0x432853
            road, color = u32(road + 1), u32(color + 1)                          # 0x432855-0x432856
            m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), pixel, site=0x43286d)   # 0x432857-0x43286d
            height, column_y, column_x = u32(height + 1), column_y + 1, column_x + 1
            pair_count = 0x1e                                                    # 0x432872-0x432879
        else:
            pair_count = 0x20                                                    # 0x43287b
        pair_count = pair_count >> 1                                             # 0x432882
        pair = 0                                                                 # 0x432885-0x432887
        while pair < pair_count:                                                 # 0x43288a-0x432890
            pixel = road_or_lightened(m, road, color, shades_added)              # 0x432896-0x4328c9
            road, color = u32(road + 1), u32(color + 1)                          # 0x4328cb-0x4328cc
            m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), pixel, site=0x4328df)   # 0x4328cd-0x4328df
            height, column_x = u32(height + 1), column_x + 1
            pixel = road_or_lightened(m, road, color, shades_added)              # 0x4328e4-0x432917
            road, color = u32(road + 1), u32(color + 1)                          # 0x432919-0x43291a
            m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), pixel, site=0x432931)   # 0x43291b-0x432931
            height, column_y, column_x = u32(height + 1), column_y + 1, column_x + 1
            pair = pair + 1                                                      # 0x432936-0x43293f
        if row & 1 == 0:                                                         # 0x432945-0x432949
            pixel = road_or_lightened(m, road, color, shades_added)              # 0x43294b-0x43297e
            m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), pixel, site=0x432990)   # 0x432980-0x432990
        else:
            y = y - 1                                                            # 0x432992
        x = x + 1                                                                # 0x432995
        height_row = u32(height_row - m.u32(PICTURE_ROW_LENGTH))                 # 0x432998-0x43299d
        color_row = u32(color_row - m.u32(PICTURE_ROW_LENGTH))                   # 0x4329a0-0x4329a5
        road_row = u32(road_row - 0x80)                                          # 0x4329a8
        row = row + 1                                                            # 0x4329af
        if not row < 32:                                                         # 0x4329b2-0x4329b6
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


def frame_of(x, y, links, style):
    """The frame index the routine picks (a case-building helper, not the formula)."""
    return ((links + x + y) & 1) + style * 2


def cell_case(random, x, y, left, top, right, tops, length, links, style, shades_added=2, width=128,
              roads=0.5, tall=0.1, note=None):
    frame_index = frame_of(x, y, links, style)
    road_start = ROAD_BASE + 5 * frame_index + (links & 3) * 32 + width * ((links >> 2) * 32) + 0xf80
    colors, heights, road = {}, {}, {}
    for r in range(32):
        for i in range(32):
            if left - 1 <= x + r + i <= right:
                offset = (31 - r) * length + i
                colors[offset] = random.randrange(256)
                heights[offset] = height_byte(random, tall)
                road[road_start - 0x80 * r + i] = random.randrange(1, 256) if random.random() < roads else 0
    road_size = ROAD_BASE + 25 + 96 + max(width, 0) * 96 + 0xf80 + 64
    frames = []
    for k in range(6):
        frames += [[16 * k + 4, 'i16', width], [16 * k + 8, 'ptr', {'record': 'road', 'offset': ROAD_BASE + 5 * k}]]
    records = {'pixels': {'size': STEP * ROWS},
               'rows': {'size': 4 * ROWS, 'fields': [[0, 'i32', [r * STEP for r in range(ROWS)], 4]]},
               'colors': {'size': 32 * length, 'fields': runs_of_bytes(colors)},
               'heights': {'size': 32 * length, 'fields': runs_of_bytes(heights)},
               'frames': {'size': 96, 'fields': frames},
               'road': {'size': road_size, 'fields': runs_of_bytes(road)}}
    globals_ = [[CLIP_LEFT, 'i32', left], [CLIP_TOP, 'i32', top], [CLIP_RIGHT, 'i32', right],
                [SURFACE_ROWS, 'ptr', {'record': 'rows'}], [SURFACE_PIXELS, 'ptr', {'record': 'pixels'}],
                [SURFACE_STEP, 'i32', STEP], [PICTURE_ROW_LENGTH, 'i32', length],
                [ROAD_GROUP, 'ptr', {'record': 'frames'}]]
    globals_ += [[COLUMN_TOP + 4 * k, 'i32', t] for k, t in enumerate(tops)]
    c = {'arguments': {'x': x, 'y': y, 'color_row': {'record': 'colors', 'offset': 31 * length},
                       'height_row': {'record': 'heights', 'offset': 31 * length},
                       'shades_added': shades_added, 'links': links, 'style': style},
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
    yield cell_case(random, 0, 20, 0, 0, 16, full, 32, 5, 0, note='left half, links 5 + x 0 + y 20 odd, road style 0: frame 1')
    yield cell_case(random, -41, 25, 0, 0, 16, full, 32, 5, 0, note='links + x + y odd (-11): frame 1')
    yield cell_case(random, -41, 26, 0, 0, 16, full, 32, 5, 1, note='links + x + y even, Hoverway: frame 2')
    yield cell_case(random, -41, 25, 0, 0, 16, full, 32, 4, 2, note='links + x + y even, Transporters: frame 4')
    yield cell_case(random, -41, 25, 0, 0, 16, full, 32, 15, 2, note='links 15 (piece column 3, row 3), odd sum: frame 5')
    yield cell_case(random, -30, 21, 0, 0, 16, full, 40, 15, 1, width=-32, note='negative frame width -32')
    yield cell_case(random, -30, 21, 0, 0, 16, full, 40, 9, 1, width=1, note='frame width 1: piece row offset times 1')
    yield cell_case(random, -30, 21, 0, 0, 16, full, 32, 0, 0, note='links 0 (never passed by the caller): piece 0')
    yield cell_case(random, -20, 22, 0, 0, 16, full, 32, 6, 0, roads=1.0,
                    note='every road byte set: pair pixels as they are, each even row first pixel lightened')
    yield cell_case(random, -20, 22, 0, 0, 16, full, 32, 6, 0, roads=0.0, note='every road byte 0: all pixels lightened')
    yield cell_case(random, 5, 20, 6, 0, 7, full, 32, 3, 1, note='clip box one column wide (6)')
    yield cell_case(random, 5, 20, 6, 0, 6, full, 32, 3, 1, note='empty clip box: nothing')
    yield cell_case(random, -62, 20, 0, 0, 16, full, 32, 3, 1, note='right corner pixel alone at column 0')
    yield cell_case(random, 0, 20, 0, 10, 16, full, 32, 7, 0, tall=0.8, note='tall columns cut at the clip top 10')
    yield cell_case(random, 0, 20, 0, 0, 16, [26 - k for k in range(STEP)], 32, 7, 0, note='column tops 26 down to 11')
    for shades, what in ((0, 'no shade added'), (7, '7 shades: every lightened shade 7'),
                         (-3, '-3 shades: a negative shade sets the high bits of the color byte'),
                         (0x7fffffff, 'shade sum wraps to negative')):
        yield cell_case(random, -10, 22, 0, 0, 16, full, 32, 6, 1, shades_added=shades, note=what)
    c = cell_case(random, -20, 22, 2, 3, 12, full, 64, 10, 2, tall=0.3)
    c['repeat'] = 2
    c['note'] = 'the same cell drawn twice: the second draw sees the column tops of the first'
    yield c
    for _ in range(runs):
        x, y, left, top, right, tops = random_layout(random)
        yield cell_case(random, x, y, left, top, right, tops, random.choice([32, 33, 40, 64]),
                        random.randrange(1, 16), random.randrange(3),
                        shades_added=random.choice([2, 2, 2, random.randrange(-10, 10)]),
                        width=random.choice([128, 128, 128, 64, 32, -32, 1]),
                        roads=random.choice([0.0, 0.3, 0.6, 1.0]), tall=random.choice([0.0, 0.1, 0.4]))
