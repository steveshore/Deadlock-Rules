# Formula of 0x439469 WorldTerrainAndOceansRoll, from
# rewrite\pseudocode\01_setup_world\0x439469_WorldTerrainAndOceansRoll.md
# WorldBuildMessagePumpAndQuitCheck 0x438944 (the message pump; it reaches Windows) is stubbed on both sides and
# answers 0 (no quit): its calls (one per territory) are compared. The quit return is not exercised.
# The callees 0x438b0f, 0x439225 (with 0x45f34c), 0x4636fc and 0x4393e7 run as their own formula files.
ADDRESS = 0x439469
KEEP = 20
STUBS = {0x438944: 0}
SETTINGS = 0x47fb60                     # + 8 territory count, + 0xd Oceans, + 0xe to + 0x11 land percents
PLAYER_COUNT = 0x47fb48                 # u32
STILL_TO_MAKE, MADE = 0x4d2d18, 0x4d2d14
TERRITORIES = 0x4f241e                  # 0x6ce bytes each
TERRAIN = 0x4f243f                      # territory + 0x21
FLAGS = 0x4f243b                        # territory + 0x1d, bit 0x1 unused
BLOCK_COUNT = 0x4f249c                  # territory + 0x7e
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b
CELLS = 0x4ee59e
CELL_TERRITORY = 0x4ee5a0


def formula(m):
    settings = SETTINGS                                                          # 0x439472
    land_territories = 0                                                         # 0x439477-0x439479
    territory_number = 1                                                         # 0x43947c
    while territory_number <= m.i16(settings + 8):                               # 0x439500-0x439506
        if m.call(0x438944, site=0x439483) != 0:                                 # 0x439483-0x43948a
            return None
        m.call(0x438b0f, territory_number, site=0x439491)                        # WorldTerritoryBlockListBuild
        m.call(0x439225, territory_number, site=0x439497)                        # WorldTerritoryNeighborSetBuild
        terrain_draw = m.call(0x4636fc, site=0x43949c)
        roll = remainder(terrain_draw, 100)                                      # 0x4394a1-0x4394a7
        m.set_u8(u32(TERRAIN + territory_number * 0x6ce), 1)                     # 0x4394a9-0x4394af
        terrain = 1                                                              # 0x4394b7
        while True:
            roll = i32(roll - m.i8(settings + 0xd + terrain))                    # 0x4394bc-0x4394c1
            if roll <= 0:                                                        # 0x4394c3-0x4394c5
                m.set_u8(u32(TERRAIN + territory_number * 0x6ce), terrain)       # 0x4394c7-0x4394cd
                break                                                            # 0x4394d4
            terrain = terrain + 1                                                # 0x4394d6
            if not terrain < 5:                                                  # 0x4394d7-0x4394da
                break
        if (m.u8(u32(BLOCK_COUNT + territory_number * 0x6ce)) != 0
                and (m.u8(u32(FLAGS + territory_number * 0x6ce)) & 1) == 0):     # 0x4394dc-0x4394fa
            land_territories = land_territories + 1                              # 0x4394fc
        territory_number = territory_number + 1                                  # 0x4394ff
    target = quotient(i32(m.i8(settings + 0xd) * land_territories), 100)         # 0x43950c-0x43951b
    most = i32(land_territories - m.u32(PLAYER_COUNT) - 1)                       # 0x43951e-0x439528
    if target >= most:                                                           # 0x43952b-0x43953d
        target = most
    least = 0                                                                    # 0x439540-0x439542
    if target <= least:                                                          # 0x439545-0x439557
        target = least
    try_number = 0                                                               # 0x43955a
    while target > 0 and try_number < 20:                                        # 0x4395ae-0x4395b7
        size_limit = target                                                      # 0x43955e
        if size_limit != 0:                                                      # 0x439561-0x439563
            size_draw = m.call(0x4636fc, site=0x439565)
            size_part = remainder(size_draw, size_limit)                         # 0x43956a-0x43956d
        else:
            size_part = 0                                                        # 0x43956f
        m.set_u32(STILL_TO_MAKE, size_part + 1)                                  # 0x439571-0x439572
        m.set_u32(MADE, 0)                                                       # 0x439578-0x43957a
        count = m.i16(settings + 8)                                              # 0x43957f
        if count != 0:                                                           # 0x439583-0x439585
            start_draw = m.call(0x4636fc, site=0x439587)
            start = remainder(start_draw, count)                                 # 0x43958c-0x43958f
        else:
            start = 0                                                            # 0x439591
        m.call(0x4393e7, u32(TERRITORIES + start * 0x6ce), site=0x4395a0)        # WorldOceanFloodFromTerritory
        target = i32(target - m.u32(MADE))                                       # 0x4395a5-0x4395aa
        try_number = try_number + 1                                              # 0x4395ad
    return None


def blob_grid(random, width, height, count):
    """territories 1 to count as random seeds grown by a flood over the grid (count <= blocks)."""
    grid = [[-1] * width for _ in range(height)]
    front = []
    cells = [(x, y) for y in range(height) for x in range(width)]
    random.shuffle(cells)
    for t, (x, y) in zip(range(1, count + 1), cells):
        grid[y][x] = t
        front.append((x, y))
    while front:
        x, y = front.pop(random.randrange(len(front)))
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and grid[ny][nx] == -1:
                grid[ny][nx] = grid[y][x]
                front.append((nx, ny))
    return grid


def case(random, width, height, count, oceans, land, players, grid=None, unused=(), stale=None):
    """A width x height world split into territories 1 to count; land: the four land percents;
    unused: territories with flag bit 0x1 set; stale: {territory: block count byte} set before the run."""
    if grid is None:
        grid = blob_grid(random, width, height, count) if width > 0 and height > 0 and count > 0 else []
    g = [[WORLD_WIDTH, 'i8', width], [WORLD_HEIGHT, 'i8', height], [SETTINGS + 8, 'i16', count],
         [SETTINGS + 0xd, 'i8', oceans], [PLAYER_COUNT, 'u32', players]]
    g += [[SETTINGS + 0xe + k, 'i8', v] for k, v in enumerate(land)]
    for y, line in enumerate(grid):
        data = bytearray()
        for x, word in enumerate(line):
            data += bytes([0, 0]) + (word & 0xffff).to_bytes(2, 'little') + bytes(6)
        if data:
            g.append([CELLS + 400 * y, 'bytes', data.hex()])
    for t in unused:
        g.append([FLAGS + t * 0x6ce, 'u8', 1])
    for t, v in sorted((stale or {}).items()):
        g.append([BLOCK_COUNT + t * 0x6ce, 'u8', v])
    return {'arguments': {}, 'globals': g, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    standard = (40, 20, 10, 15)
    for count in (0, -1, 1, 2):
        c = case(random, 6, 6, count, 30, standard, 1)
        c['note'] = 'territory count %d' % count
        yield c
    for oceans in (0, 1, 50, 100, 127, -1, -50):
        c = case(random, 12, 12, 20, oceans, standard, 4)
        c['note'] = 'Oceans percent %d' % oceans
        yield c
    for players in (0, 5, 18, 19, 20, 100, 0xffffffff):
        c = case(random, 12, 12, 20, 60, standard, players)
        c['note'] = 'player count %d against 20 land territories (most = land - players - 1)' % players
        yield c
    for land in ((0, 0, 0, 0), (100, 0, 0, 0), (0, 0, 0, 100), (25, 25, 25, 25), (25, 25, 25, 24), (1, 1, 1, 1),
                 (-10, 50, 50, 50), (127, 127, 127, 127), (-128, -128, -128, -128), (99, 0, 0, 0)):
        c = case(random, 10, 10, 15, 30, land, 2)
        c['note'] = 'land percents %s (roll above all four: Plains)' % (land,)
        yield c
    c = case(random, 10, 10, 15, 50, standard, 2, unused=(1, 2, 3, 4, 5, 6, 7, 8))
    c['note'] = 'eight territories with the unused flag: not counted as land'
    yield c
    c = case(random, 4, 4, 20, 50, standard, 1)
    c['note'] = '20 territories over 16 blocks: four have no block'
    yield c
    c = case(random, 10, 10, 30, 100, standard, 0)
    c['note'] = 'Oceans 100 with no players: target land - 1'
    yield c
    for width, height, count in ((20, 20, 40), (30, 12, 60), (25, 25, 80)):
        c = case(random, width, height, count, random.randrange(10, 60), standard, random.randrange(1, 8))
        c['note'] = 'world %d x %d, %d territories' % (width, height, count)
        yield c
    for _ in range(runs):
        width, height = random.randrange(2, 21), random.randrange(2, 21)
        count = random.randrange(1, min(60, width * height) + 1)
        land = [random.randrange(0, 50) for _ in range(4)]
        unused = [t for t in range(1, count + 1) if random.random() < 0.05]
        yield case(random, width, height, count, random.choice([random.randrange(0, 101), 30, 50]), land,
                   random.randrange(0, 9), unused=unused)
