# Formula of 0x438ca2 WorldTerritorySeedRectanglePlace, from
# rewrite\pseudocode\01_setup_world\0x438ca2_WorldTerritorySeedRectanglePlace.md
ADDRESS = 0x438ca2
KEEP = 30
TERRITORY_COUNT = 0x47fb68              # u16
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b   # i8 each, in cells
CELL_TERRITORY = 0x4ee5a0               # world cell + 2 territory number; block (x, y) at + 400 y + 10 x; 0xffff free
BLOCK_COUNT = 0x4f249c                  # territory record + 0x7e, records 0x6ce bytes each


def formula(m, territory):
    tries = 0                                                                # 0x438cab-0x438cad
    while True:                                                              # try:
        tries_before = tries                                                 # 0x438cb0-0x438cb3
        tries = tries + 1
        if tries_before > 120:                                               # 0x438cb6-0x438cb9
            m.set_u16(TERRITORY_COUNT, m.u16(TERRITORY_COUNT) - 1)           # 0x438cbb
            return None                                                      # 0x438cc2
        shape_draw = m.call(0x4636fc, site=0x438cc7)                         # draw 1: the shape
        shape_remainder = remainder(shape_draw, 2)                           # 0x438ccc-0x438cd7
        if shape_remainder != 0:                                             # 0x438cd8-0x438cda
            width, height = 4, 3                                             # 0x438cdc-0x438ce8
        else:
            width, height = 4, 4                                             # 0x438cea, 0x438cef
        span_x = i32(sx8(m.u8(WORLD_WIDTH)) - (width - 1))                   # 0x438cf6-0x438d00
        if span_x != 0:                                                      # 0x438d02-0x438d04
            column_draw = m.call(0x4636fc, site=0x438d06)                    # draw 2: the left column
            left = remainder(column_draw, span_x)                            # 0x438d0b-0x438d0e
        else:
            left = 0                                                         # 0x438d10
        span_y = i32(sx8(m.u8(WORLD_HEIGHT)) - (height - 1))                 # 0x438d12-0x438d1f
        if span_y != 0:                                                      # 0x438d21-0x438d23
            row_draw = m.call(0x4636fc, site=0x438d25)                       # draw 3: the top row
            top = remainder(row_draw, span_y)                                # 0x438d2a-0x438d2d
        else:
            top = 0                                                          # 0x438d2f
        taken = False
        row = 0                                                              # 0x438d31-0x438d34
        while row < height and not taken:                                    # 0x438d36-0x438d39, 0x438d67-0x438d6a
            column = 0                                                       # 0x438d3b
            while width > column:                                            # 0x438d3d-0x438d3f, 0x438d62-0x438d64
                if m.u16(u32(CELL_TERRITORY + (top + row) * 400 + (column + left) * 10)) != 0xffff:   # 0x438d41-0x438d5b
                    taken = True                                             # go to try
                    break
                column = column + 1                                          # 0x438d61
            row = row + 1                                                    # 0x438d66
        if taken:
            continue
        row = 0                                                              # 0x438d6c
        while row < height:                                                  # 0x438d6e-0x438d71, 0x438d9e-0x438da1
            column = 0                                                       # 0x438d73
            while width > column:                                            # 0x438d75-0x438d77, 0x438d99-0x438d9b
                m.set_u16(u32(CELL_TERRITORY + (top + row) * 400 + (column + left) * 10), territory)   # 0x438d79-0x438d95
                column = column + 1                                          # 0x438d98
            row = row + 1                                                    # 0x438d9d
        m.set_u8(u32(BLOCK_COUNT + i32(territory * 0x6ce)), width * height)   # 0x438da3-0x438dae
        return None                                                          # 0x438db5-0x438dbb


def case(random, width, height, free, territory=None, count=None, grid=None, cover=None):
    """free: chance of a free block. The territory words are set for the blocks (0 to cover - 1) x (0 to cover - 1);
    other blocks keep the exe's initial 0 (taken by territory 0)."""
    cover_x, cover_y = cover or (max(0, width), max(0, height))
    globals_ = [[WORLD_WIDTH, 'i8', width], [WORLD_HEIGHT, 'i8', height],
                [TERRITORY_COUNT, 'u16', count if count is not None else random.randrange(1, 40)]]
    for y in range(cover_y):
        data = bytearray()
        for x in range(cover_x):
            if grid is not None:
                word = grid[y][x]
            else:
                word = 0xffff if random.random() < free else random.randrange(0, 40)
            data += word.to_bytes(2, 'little') + (bytes(8) if x < cover_x - 1 else b'')
        if data:
            globals_.append([CELL_TERRITORY + 400 * y, 'bytes', data.hex()])
    if territory is None:
        territory = random.randrange(1, 40)
    return {'arguments': {'territory': territory}, 'globals': globals_, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = case(random, 25, 25, 1.0, territory=1, count=20)
    c['note'] = 'the default 25 x 25 world, every block free'
    yield c
    for seed_try in range(4):
        c = case(random, 3, 2, 1.0, cover=(4, 4))
        c['note'] = 'width 3 (no column draw), height 2 (no row draw for a 4 x 3 shape), the rest free'
        yield c
        c = case(random, 3, 3, 1.0, cover=(4, 4))
        c['note'] = 'width 3, height 3 (no row draw for a 4 x 4 shape)'
        yield c
    for count in (0, 1, 30):
        c = case(random, 10, 10, 0.0, count=count)
        c['note'] = 'no block free: 121 tries fail, territory count %d lowered by 1' % count
        yield c
    grid = [[0] * 12 for _ in range(12)]
    for y in range(4, 8):
        for x in range(5, 9):
            grid[y][x] = 0xffff
    for k in range(3):
        c = case(random, 12, 12, 0.0, grid=grid)
        c['note'] = 'one 4 x 4 hole of free blocks in a taken 12 x 12 world'
        yield c
    for width, height in ((2, 6), (1, 6), (0, 6), (-1, 6), (6, 1), (6, 0), (6, -2), (-5, -5), (40, 40), (41, 40)):
        c = case(random, width, height, 1.0, cover=(min(41, max(0, width) + 8), min(41, max(0, height) + 8)))
        c['note'] = 'world width %d, height %d, the blocks around free' % (width, height)
        yield c
    for territory in (0, -1, -300, 300):
        c = case(random, 8, 8, 1.0, territory=territory)
        c['note'] = 'territory number %d' % territory
        yield c
    for _ in range(runs):
        width, height = random.randrange(3, 11), random.randrange(2, 11)
        free = random.choice([1.0, 0.95, 0.85, 0.7, 0.4])
        yield case(random, width, height, free)
