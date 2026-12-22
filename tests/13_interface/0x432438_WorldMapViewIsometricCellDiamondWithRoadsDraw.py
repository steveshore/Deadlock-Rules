# Formula of 0x432438 WorldMapViewIsometricCellDiamondWithRoadsDraw, from
# rewrite\pseudocode\13_interface\0x432438_WorldMapViewIsometricCellDiamondWithRoadsDraw.md
# The callee 0x454d8d runs its own formula file (real code on the exe side). The cases draw one cell
# on a small surface: 16 bytes a row, 48 rows (record 'pixels'), its row offset table (record 'rows'),
# a clip box inside columns 0 to 15 (often a few columns wide) and rows 0 to 10 at the top, with the
# column top table entries of columns 0 to 15. The picture records ('colors', 'heights') hold the
# cell's 32 rows at a row length of 32 to 64 bytes. The road group (record 'frames', six 16-byte frame
# records with one width) points into one record 'road', frame k at offset 3200 + 5 k, so a wrong frame
# reads other bytes. Only the picture and road bytes of the pixels in the clip box columns (and one
# column either side) are set, about half of the road bytes 0; the rest are 0.
ADDRESS = 0x432438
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


def formula(m, x, y, color_row, height_row, links, style):
    x, y, color_row, height_row = i32(x), i32(y), u32(color_row), u32(height_row)
    links, style = i32(links), i32(style)                                        # 0x432441
    road_group = m.u32(ROAD_GROUP)                                               # 0x432444
    piece_column_offset = i32((links & 3) << 5)                                  # 0x432449-0x43244e
    piece_row_offset = i32((links >> 2) << 5)                                    # 0x432451-0x432456
    variant = i32(x * y * links) & 1                                             # 0x432459-0x432465
    frame_index = i32(variant + style * 2)                                       # 0x432468-0x43246d
    frame = u32(road_group + (frame_index << 4))                                 # 0x43246f-0x432472
    road_row = u32(m.u32(u32(frame + 8)) + piece_column_offset + i32(m.i16(u32(frame + 4)) * piece_row_offset))   # 0x432474-0x432480
    road_row = u32(road_row + 0xf80)                                             # 0x432483
    row = 0                                                                      # 0x43248a-0x43248c
    while True:
        height = height_row                                                      # 0x43248f
        color = color_row                                                        # 0x432492
        road = road_row                                                          # 0x432495
        column_x = x                                                             # 0x432498-0x43249b
        column_y = y                                                             # 0x43249e-0x4324a1
        if row & 1 == 0:                                                         # 0x4324a4-0x4324a8
            if m.u8(road) != 0:                                                  # 0x4324aa-0x4324ad
                m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), m.i8(road), site=0x4324cd)    # 0x4324af-0x4324cd
            else:
                m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), m.i8(color), site=0x4324e8)   # 0x4324cf-0x4324e8
            height, column_y, column_x = u32(height + 1), column_y + 1, column_x + 1
            road, color = u32(road + 1), u32(color + 1)                          # 0x4324ed-0x4324ee
            pair_count = 0x1e                                                    # 0x4324ef-0x4324f6
        else:
            pair_count = 0x20                                                    # 0x4324f8
        pair_count = pair_count >> 1                                             # 0x4324ff
        pair = 0                                                                 # 0x432502-0x432504
        while pair < pair_count:                                                 # 0x432507-0x43250d
            if m.u8(road) != 0:                                                  # 0x432513-0x432516
                m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), m.i8(road), site=0x432532)    # 0x432518-0x432532
            else:
                m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), m.i8(color), site=0x432549)   # 0x432534-0x432549
            height, column_x = u32(height + 1), column_x + 1
            road, color = u32(road + 1), u32(color + 1)                          # 0x43254e-0x43254f
            if m.u8(road) != 0:                                                  # 0x432550-0x432553
                m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), m.i8(road), site=0x432573)    # 0x432555-0x432573
            else:
                m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), m.i8(color), site=0x43258e)   # 0x432575-0x43258e
            height, column_y, column_x = u32(height + 1), column_y + 1, column_x + 1
            road, color = u32(road + 1), u32(color + 1)                          # 0x432593-0x432594
            pair = pair + 1                                                      # 0x432595-0x43259e
        if row & 1 == 0:                                                         # 0x4325a4-0x4325a8
            if m.u8(road) != 0:                                                  # 0x4325aa-0x4325ad
                m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), m.i8(road), site=0x4325cd)    # 0x4325af-0x4325cd
            else:
                m.call(COLUMN_DRAW, column_x, column_y, m.i8(height), m.i8(color), site=0x4325ed)   # 0x4325cf-0x4325ed
        else:
            y = y - 1                                                            # 0x4325ef
        x = x + 1                                                                # 0x4325f2
        height_row = u32(height_row - m.u32(PICTURE_ROW_LENGTH))                 # 0x4325f5-0x4325fa
        color_row = u32(color_row - m.u32(PICTURE_ROW_LENGTH))                   # 0x4325fd-0x432602
        road_row = u32(road_row - 0x80)                                          # 0x432605
        row = row + 1                                                            # 0x43260c
        if not row < 32:                                                         # 0x43260f-0x432613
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
    return ((x * y * links) & 1) + style * 2


def cell_case(random, x, y, left, top, right, tops, length, links, style, width=128, roads=0.5,
              tall=0.1, note=None):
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
                       'links': links, 'style': style},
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
    yield cell_case(random, 0, 20, 0, 0, 16, full, 32, 5, 0, note='left half, links 5, road style 0, even x: frame 0')
    yield cell_case(random, -41, 25, 0, 0, 16, full, 32, 5, 0, note='x -41, y 25, links 5 all odd: frame 1')
    yield cell_case(random, -41, 25, 0, 0, 16, full, 32, 5, 1, note='all odd, Hoverway: frame 3')
    yield cell_case(random, -41, 24, 0, 0, 16, full, 32, 5, 2, note='y even, Transporters: frame 4')
    yield cell_case(random, -41, 25, 0, 0, 16, full, 32, 4, 2, note='links 4 even, Transporters: frame 4')
    yield cell_case(random, -41, 25, 0, 0, 16, full, 32, 15, 2, note='links 15 (piece column 3, row 3), all odd: frame 5')
    yield cell_case(random, -30, 21, 0, 0, 16, full, 40, 15, 1, width=-32, note='negative frame width -32')
    yield cell_case(random, -30, 21, 0, 0, 16, full, 40, 9, 1, width=1, note='frame width 1: piece row offset times 1')
    yield cell_case(random, -30, 21, 0, 0, 16, full, 32, 0, 0, note='links 0 (never passed by the caller): piece 0')
    yield cell_case(random, -20, 22, 0, 0, 16, full, 32, 6, 0, roads=1.0, note='every road byte set: all pixels from the road piece')
    yield cell_case(random, -20, 22, 0, 0, 16, full, 32, 6, 0, roads=0.0, note='every road byte 0: all pixels from the picture')
    yield cell_case(random, 5, 20, 6, 0, 7, full, 32, 3, 1, note='clip box one column wide (6)')
    yield cell_case(random, 5, 20, 6, 0, 6, full, 32, 3, 1, note='empty clip box: nothing')
    yield cell_case(random, -62, 20, 0, 0, 16, full, 32, 3, 1, note='right corner pixel alone at column 0')
    yield cell_case(random, 0, 20, 0, 10, 16, full, 32, 7, 0, tall=0.8, note='tall columns cut at the clip top 10')
    yield cell_case(random, 0, 20, 0, 0, 16, [26 - k for k in range(STEP)], 32, 7, 0, note='column tops 26 down to 11')
    c = cell_case(random, -20, 22, 2, 3, 12, full, 64, 10, 2, tall=0.3)
    c['repeat'] = 2
    c['note'] = 'the same cell drawn twice: the second draw sees the column tops of the first'
    yield c
    for _ in range(runs):
        x, y, left, top, right, tops = random_layout(random)
        yield cell_case(random, x, y, left, top, right, tops, random.choice([32, 33, 40, 64]),
                        random.randrange(1, 16), random.randrange(3),
                        width=random.choice([128, 128, 128, 64, 32, -32, 1]),
                        roads=random.choice([0.0, 0.3, 0.6, 1.0]), tall=random.choice([0.0, 0.1, 0.4]))
