# Formula of 0x438dbe WorldGrowthNeighborTerritory, from
# rewrite\pseudocode\01_setup_world\0x438dbe_WorldGrowthNeighborTerritory.md
ADDRESS = 0x438dbe
KEEP = 40
COLUMN_STEP, ROW_STEP = 0x47d4bc, 0x47d4cc     # i32 by direction (the exe's own values: 0 0 1 -1 / -1 1 0 0)
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b
CELL_TERRITORY = 0x4ee5a0                      # world cell + 2; block (x, y) at + 400 y + 10 x
BLOCK_COUNT = 0x4f249c                         # territory record + 0x7e; records 0x6ce bytes each


def formula(m, x, y, direction):
    neighbour_x = i32(m.i32(u32(COLUMN_STEP + direction * 4)) + x)                    # 0x438dc5-0x438dcc
    neighbour_y = i32(m.i32(u32(ROW_STEP + direction * 4)) + y)                       # 0x438dcf-0x438dd6
    if (neighbour_x < 0 or neighbour_x >= sx8(m.u8(WORLD_WIDTH))
            or neighbour_y < 0 or neighbour_y >= sx8(m.u8(WORLD_HEIGHT))):           # 0x438dd9-0x438df5
        return -1                                                                     # 0x438df7-0x438dfa
    neighbour = m.u16(u32(CELL_TERRITORY + neighbour_y * 400 + neighbour_x * 10))     # 0x438dfc-0x438e09
    if neighbour != 0xffff:                                                           # 0x438e0d-0x438e11
        if m.i8(u32(BLOCK_COUNT + i32(sx16(neighbour) * 0x6ce))) > 28:               # 0x438e13-0x438e27
            accept_draw = m.call(0x4636fc, site=0x438e29)                             # the one draw: 1 in 6
            if remainder(accept_draw, 6) != 0:                                        # 0x438e2e-0x438e38
                return -1                                                             # 0x438e3a-0x438e3d
        if m.i8(u32(BLOCK_COUNT + i32(sx16(neighbour) * 0x6ce))) == 48:              # 0x438e3f-0x438e53
            return -1                                                                 # 0x438e55-0x438e58
    return neighbour       # 0x438e5a: the lower 16 bits (the Returns cell is i16@ax)


def case(random, width, height, x, y, direction, word, count):
    globals_ = [[WORLD_WIDTH, 'i8', width], [WORLD_HEIGHT, 'i8', height]]
    steps = {0: (0, -1), 1: (0, 1), 2: (1, 0), 3: (-1, 0)}
    if direction in steps:
        nx, ny = x + steps[direction][0], y + steps[direction][1]
        if 0 <= nx < 128 and 0 <= ny < 128:
            globals_.append([CELL_TERRITORY + ny * 400 + nx * 10, 'u16', word])
    if word != 0xffff and 0x470000 <= BLOCK_COUNT + sx16(word) * 0x6ce < 0x580000:     # inside DATA
        globals_.append([BLOCK_COUNT + sx16(word) * 0x6ce, 'i8', count])
    return {'arguments': {'x': x, 'y': y, 'direction': direction}, 'globals': globals_,
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for count in (0, 28, 29, 30, 47, 48, 49, 127, -1, -128):
        for k in range(3 if count > 28 else 1):
            c = case(random, 25, 25, 10, 10, random.randrange(4), random.randrange(1, 40), count)
            c['note'] = 'neighbour territory with %d blocks' % count
            yield c
    for direction in range(4):
        c = case(random, 25, 25, 10, 10, direction, 0xffff, 0)
        c['note'] = 'direction %d, neighbour block free' % direction
        yield c
        c = case(random, 25, 25, 10, 10, direction, 0, 5)
        c['note'] = 'direction %d, neighbour block of territory 0' % direction
        yield c
    for x, y, direction in ((0, 5, 3), (24, 5, 2), (5, 0, 0), (5, 24, 1), (0, 0, 0), (0, 0, 3), (24, 24, 1), (24, 24, 2),
                            (1, 5, 3), (23, 5, 2), (5, 1, 0), (5, 23, 1), (-1, 5, 2), (25, 5, 3), (30, 30, 0)):
        c = case(random, 25, 25, x, y, direction, 7, 10)
        c['note'] = 'block (%d, %d) direction %d at the map edge' % (x, y, direction)
        yield c
    for width, height in ((0, 0), (-1, 25), (25, -1), (1, 1), (127, 127)):
        c = case(random, width, height, 0, 0, 1, 3, 10)
        c['note'] = 'world width %d height %d' % (width, height)
        yield c
    for direction in (4, -1, 5):
        c = case(random, 25, 25, 10, 10, direction, 0xffff, 0)
        c['note'] = 'direction %d outside 0 to 3: the step tables read on' % direction
        yield c
    for word in (0x7fff, 0x8000, 0xfffe, 300, -300 & 0xffff):
        c = case(random, 25, 25, 10, 10, 1, word, 40)
        c['note'] = 'neighbour territory word 0x%x' % word
        yield c
    for _ in range(runs):
        width, height = random.randrange(1, 41), random.randrange(1, 41)
        x, y = random.randrange(-1, width + 1), random.randrange(-1, height + 1)
        word = random.choice([0xffff, random.randrange(0, 41), random.randrange(0, 41)])
        count = random.choice([random.randrange(0, 49), random.randrange(25, 50), 48, 28, 29])
        yield case(random, width, height, x, y, random.randrange(4), word, count)
