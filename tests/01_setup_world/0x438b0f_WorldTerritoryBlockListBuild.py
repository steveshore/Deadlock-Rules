# Formula of 0x438b0f WorldTerritoryBlockListBuild, from
# rewrite\pseudocode\01_setup_world\0x438b0f_WorldTerritoryBlockListBuild.md
ADDRESS = 0x438b0f
KEEP = 24
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b
CELLS = 0x4ee59e                        # world cells, 10 bytes each, 400 a row
CELL_TERRITORY = 0x4ee5a0               # world cell + 2
TERRITORIES = 0x4f241e                  # 0x6ce bytes each


def formula(m, territory):
    count = 0                                                                    # 0x438b15
    record = u32(TERRITORIES + territory * 0x6ce)                                # 0x438b17-0x438b1e
    y = 0                                                                        # 0x438b24
    while y < m.i8(WORLD_HEIGHT):                                                # 0x438b7f-0x438b88
        x = 0                                                                    # 0x438b28
        while x < m.i8(WORLD_WIDTH):                                             # 0x438b73-0x438b7c
            if m.i16(u32(CELL_TERRITORY + y * 400 + x * 10)) == territory:      # 0x438b2c-0x438b40
                cell = u32(CELLS + y * 400 + x * 10)                             # 0x438b42-0x438b51
                m.set_u32(u32(record + 0x80 + count * 4), cell)                  # 0x438b57
                m.set_u8(m.u32(u32(record + 0x80 + count * 4)), x)               # 0x438b5e-0x438b65
                m.set_u8(u32(m.u32(u32(record + 0x80 + count * 4)) + 1), y)      # 0x438b67-0x438b6e
                count = count + 1                                                # 0x438b71
            x = x + 1                                                            # 0x438b72
        y = y + 1                                                                # 0x438b7e
    m.set_u8(u32(record + 0x7e), count)                                          # 0x438b8a
    return None


def grid_globals(grid):
    g = []
    for y, line in enumerate(grid):
        data = bytearray()
        for x, word in enumerate(line):
            data += (word & 0xffff).to_bytes(2, 'little') + (bytes(8) if x < len(line) - 1 else b'')
        if data:
            g.append([CELL_TERRITORY + 400 * y, 'bytes', data.hex()])
    return g


def case(random, width, height, grid, territory):
    g = [[WORLD_WIDTH, 'i8', width], [WORLD_HEIGHT, 'i8', height]] + grid_globals(grid)
    return {'arguments': {'territory': territory}, 'globals': g}


def random_grid(random, width, height, numbers):
    return [[random.choice(numbers) for _ in range(width)] for _ in range(height)]


def cases(random, runs):
    for width, height in ((0, 0), (0, 5), (5, 0), (-1, 5), (1, 1)):
        c = case(random, width, height, [[3]] if width == height == 1 else [], 3)
        c['note'] = 'world %d x %d' % (width, height)
        yield c
    c = case(random, 6, 6, random_grid(random, 6, 6, [1, 2, 0xffff]), 3)
    c['note'] = 'territory with no block: count 0'
    yield c
    c = case(random, 6, 6, random_grid(random, 6, 6, [1, 2, 0xffff]), -1)
    c['note'] = 'territory -1 matches the free blocks (0xffff read signed)'
    yield c
    c = case(random, 6, 6, random_grid(random, 6, 6, [0, 1]), 0)
    c['note'] = 'territory 0 (record 0)'
    yield c
    c = case(random, 20, 13, [[5] * 20 for _ in range(13)], 5)
    c['note'] = '260 blocks: the count byte keeps the lower 8 bits (4)'
    yield c
    c = case(random, 16, 16, [[7] * 16 for _ in range(16)], 7)
    c['note'] = '256 blocks: the count byte is 0'
    yield c
    c = case(random, 40, 3, random_grid(random, 40, 3, [4, 9]), 4)
    c['note'] = 'a world 40 wide'
    yield c
    for _ in range(runs):
        width, height = random.randrange(1, 21), random.randrange(1, 21)
        numbers = list(range(0, random.randrange(1, 12))) + [0xffff]
        yield case(random, width, height, random_grid(random, width, height, numbers), random.choice(numbers[:-1]))
