# Formula of 0x435171 WorldMapViewTopDownOriginSet, from the draft pseudocode
# rewrite\pseudocode\13_interface\0x435171_WorldMapViewTopDownOriginSet.md (Status drafted: the arguments are
# named 1 and 2 by the harness, from the draft Arguments cell)
ADDRESS = 0x435171
KEEP = 30
ORIGIN_COLUMN, ORIGIN_ROW = 0x478018, 0x47801c        # u32 top-down view scroll position
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b        # i8, in cells
VISIBLE_COLUMNS, VISIBLE_ROWS = 0x4bf67c, 0x4bf680    # u32


def formula(m, column, row):
    column, row = i32(column), i32(row)
    m.set_u32(ORIGIN_COLUMN, column if column > 0 else 0)                       # 0x435177-0x43518e: the larger of 0 and argument 1
    m.set_u32(ORIGIN_ROW, row if row > 0 else 0)                                # 0x435193-0x4351aa: the larger of 0 and argument 2
    if i32(m.u32(ORIGIN_COLUMN) + m.u32(VISIBLE_COLUMNS)) > m.i8(WORLD_WIDTH):  # 0x4351af-0x4351c3
        m.set_u32(ORIGIN_COLUMN, m.i8(WORLD_WIDTH) - m.u32(VISIBLE_COLUMNS))    # 0x4351c5-0x4351d2
    if i32(m.u32(ORIGIN_ROW) + m.u32(VISIBLE_ROWS)) > m.i8(WORLD_HEIGHT):       # 0x4351d7-0x4351eb
        m.set_u32(ORIGIN_ROW, m.i8(WORLD_HEIGHT) - m.u32(VISIBLE_ROWS))         # 0x4351ed-0x4351fa
    return None


def case(random, column, row, width, height, columns, rows):
    return {'arguments': {'1': column, '2': row},
            'globals': [[WORLD_WIDTH, 'i8', width], [WORLD_HEIGHT, 'i8', height],
                        [VISIBLE_COLUMNS, 'u32', columns], [VISIBLE_ROWS, 'u32', rows]]}


def cases(random, runs):
    for column, row in ((0, 0), (-1, -1), (-100, 5), (5, -100), (15, 15), (16, 16), (17, 17), (30, 30), (39, 39),
                        (0x7fffffff, 0x7fffffff), (-0x80000000, -0x80000000)):
        c = case(random, column, row, 40, 40, 24, 24)
        c['note'] = 'origin (%d, %d) in a 40 x 40 world showing 24 x 24' % (column, row)
        yield c
    for width, columns in ((10, 24), (24, 24), (25, 24), (0, 5), (-1, 5), (127, 0), (-128, 3)):
        c = case(random, 3, 3, width, width, columns, columns)
        c['note'] = 'world %d cells, %d visible: the clamp can go below 0' % (width, columns)
        yield c
    c = case(random, 5, 5, 40, 40, 0xfffffff0, 0x80000000)
    c['note'] = 'visible counts with the top bit set (signed sums)'
    yield c
    for _ in range(runs):
        yield case(random, random.randrange(-10, 50), random.randrange(-10, 50), random.randrange(-2, 50),
                   random.randrange(-2, 50), random.randrange(0, 45), random.randrange(0, 45))
