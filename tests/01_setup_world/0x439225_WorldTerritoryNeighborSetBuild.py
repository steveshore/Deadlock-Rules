# Formula of 0x439225 WorldTerritoryNeighborSetBuild, from
# rewrite\pseudocode\01_setup_world\0x439225_WorldTerritoryNeighborSetBuild.md
# The C runtime memset 0x45f34c runs as its own formula file.
ADDRESS = 0x439225
KEEP = 24
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b
CELLS = 0x4ee59e                        # world cells, 10 bytes each, 400 a row
CELL_TERRITORY = 0x4ee5a0               # world cell + 2
TERRITORIES = 0x4f241e                  # 0x6ce bytes each


def set_bit(m, territory, other):
    place = u32(territory + 0x5c0 + (other >> 4) * 2)
    m.set_u16(place, m.u16(place) | ((1 << (other & 15)) & 0xffff))


def formula(m, territory_number):
    territory = u32(TERRITORIES + territory_number * 0x6ce)                      # 0x43922e-0x43923b
    m.call(0x45f34c, territory + 0x5c0, 0, 14, site=0x439250)                    # memset of the 7 words
    cell_index = 0                                                               # 0x439253-0x439255
    while cell_index < m.i8(u32(territory + 0x7e)):                              # 0x439369-0x439373
        x = m.i8(m.u32(u32(territory + 0x80 + cell_index * 4)))                  # 0x43925d-0x43926a
        y = m.i8(u32(m.u32(u32(territory + 0x80 + cell_index * 4)) + 1))         # 0x43926d-0x43927a
        if x != 0:                                                               # 0x43927e-0x439280
            other = m.i16(u32(0x4ee596 + y * 400 + x * 10))                      # 0x439282-0x43928f
            if other != territory_number:                                        # 0x439293-0x439296
                set_bit(m, territory, other)                                     # 0x439298-0x4392ac
        if y != 0:                                                               # 0x4392b4-0x4392b6
            other = m.i16(u32(0x4ee410 + y * 400 + x * 10))                      # 0x4392b8-0x4392c5
            if other != territory_number:                                        # 0x4392c9-0x4392cc
                set_bit(m, territory, other)                                     # 0x4392ce-0x4392e2
        if y < m.i8(WORLD_HEIGHT) - 1:                                           # 0x4392ea-0x4392f4
            other = m.i16(u32(0x4ee730 + y * 400 + x * 10))                      # 0x4392f6-0x439303
            if other != territory_number:                                        # 0x439307-0x43930a
                set_bit(m, territory, other)                                     # 0x43930c-0x439320
        if x < m.i8(WORLD_WIDTH) - 1:                                            # 0x439328-0x439332
            other = m.i16(u32(0x4ee5aa + y * 400 + x * 10))                      # 0x439334-0x439341
            if other != territory_number:                                        # 0x439345-0x439348
                set_bit(m, territory, other)                                     # 0x43934a-0x43935e
        cell_index = cell_index + 1                                              # 0x439366
    return None


def case(random, width, height, grid, territory, cell_list=None, count=None, old_bits=None):
    """grid[y][x]: territory words; the territory's list is its cells in row order (or cell_list of (x, y));
    each world cell's bytes + 0 and + 1 hold its column and row."""
    g = [[WORLD_WIDTH, 'i8', width], [WORLD_HEIGHT, 'i8', height]]
    for y, line in enumerate(grid):
        data = bytearray()
        for x, word in enumerate(line):
            data += bytes([x & 0xff, y & 0xff]) + (word & 0xffff).to_bytes(2, 'little') + bytes(6)
        if data:
            g.append([CELLS + 400 * y, 'bytes', data.hex()])
    if cell_list is None:
        cell_list = [(x, y) for y, line in enumerate(grid) for x, word in enumerate(line) if sx16(word & 0xffff) == territory]
        cell_list = cell_list[:127]      # the count is an i8; a longer list would also run into the neighbour set
    record = TERRITORIES + territory * 0x6ce
    g.append([record + 0x7e, 'i8', len(cell_list) if count is None else count])
    if cell_list:
        g.append([record + 0x80, 'bytes',
                  b''.join((CELLS + y * 400 + x * 10).to_bytes(4, 'little') for x, y in cell_list).hex()])
    g.append([record + 0x5c0, 'bytes', (old_bits if old_bits is not None else bytes(14)).hex()])
    return {'arguments': {'territory_number': territory}, 'globals': g}


def blob_grid(random, width, height, count):
    """territories 0 to count - 1 as random seeds grown by a flood over the grid."""
    grid = [[-1] * width for _ in range(height)]
    front = []
    for t in range(count):
        x, y = random.randrange(width), random.randrange(height)
        if grid[y][x] == -1:
            grid[y][x] = t
            front.append((x, y))
    while front:
        x, y = front.pop(random.randrange(len(front)))
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and grid[ny][nx] == -1:
                grid[ny][nx] = grid[y][x]
                front.append((nx, ny))
    return [[w & 0xffff for w in line] for line in grid]


def cases(random, runs):
    grid = blob_grid(random, 10, 10, 8)
    c = case(random, 10, 10, grid, grid[5][5], old_bits=bytes([0xff]) * 14)
    c['note'] = 'old neighbour bits all set: cleared first'
    yield c
    c = case(random, 10, 10, grid, grid[0][0])
    c['note'] = 'a territory at the top left corner'
    yield c
    c = case(random, 10, 10, grid, grid[9][9])
    c['note'] = 'a territory at the bottom right corner'
    yield c
    c = case(random, 10, 10, grid, 1, cell_list=[], count=0)
    c['note'] = 'no cells: only the clear'
    yield c
    c = case(random, 10, 10, grid, grid[4][4], count=-3)
    c['note'] = 'cell count read signed: -3 lists nothing'
    yield c
    g2 = [[(x + y * 7) % 112 for x in range(12)] for y in range(12)]
    g2[6][6] = 50
    c = case(random, 12, 12, g2, 50)
    c['note'] = 'neighbours spread over the 7 words (numbers 0 to 111)'
    yield c
    g3 = [[3] * 5 for _ in range(5)]
    g3[2][2] = 0xffff
    g3[0][4] = 0x8000
    c = case(random, 5, 5, g3, 3)
    c['note'] = 'a free neighbour (-1) and -32768: bits written before the set (word -1 and -2048)'
    yield c
    c = case(random, 1, 1, [[4]], 4)
    c['note'] = 'a world of one block'
    yield c
    g4 = [[2] * 6 for _ in range(4)]
    c = case(random, 6, 4, g4, 2)
    c['note'] = 'the only territory: no neighbours'
    yield c
    for _ in range(runs):
        width, height = random.randrange(2, 21), random.randrange(2, 21)
        count = random.randrange(1, min(40, width * height) + 1)
        grid = blob_grid(random, width, height, count)
        if random.random() < 0.1:
            grid[random.randrange(height)][random.randrange(width)] = 0xffff
        territory = grid[random.randrange(height)][random.randrange(width)]
        if territory == 0xffff:
            territory = 0
        yield case(random, width, height, grid, territory)
