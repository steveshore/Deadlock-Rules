# Formula of 0x438ed2 WorldTerritoriesGrowOverFreeBlocks, from
# rewrite\pseudocode\01_setup_world\0x438ed2_WorldTerritoriesGrowOverFreeBlocks.md
# WorldBuildMessagePumpAndQuitCheck 0x438944 (the message pump; it reaches Windows) is stubbed on both sides and
# answers 0 (no quit): its calls are compared, which checks the count of quit checks (once per try, per sweep and
# per leftover row). The quit return itself is not exercised, since a stub cannot see the case.
# The callees 0x4636fc, 0x438dbe and 0x438e61 run as their own formula files.
ADDRESS = 0x438ed2
KEEP = 24
STUBS = {0x438944: 0}
TERRITORY_COUNT = 0x47fb68              # i16
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b
CELL_TERRITORY = 0x4ee5a0               # world cell + 2; block (x, y) at + 400 y + 10 x; 0xffff free
BLOCK_COUNT = 0x4f249c                  # territory record + 0x7e, records 0x6ce bytes each


def cell(x, y):
    return u32(CELL_TERRITORY + y * 400 + x * 10)


def count_place(territory):
    return u32(BLOCK_COUNT + sx16(territory & 0xffff) * 0x6ce)


def formula(m):
    # pass 1: random growth
    pass_number = 0                                                              # 0x438edb-0x438edd
    no_free_block_met = 0                                                        # 0x438ee0-0x438ee2
    while i32(m.i8(WORLD_WIDTH) * m.i8(WORLD_HEIGHT)) > pass_number and no_free_block_met == 0:   # 0x438fae-0x438fc7
        if m.call(0x438944, site=0x438eea) != 0:                                 # 0x438eea-0x438ef1
            return None
        width = m.i8(WORLD_WIDTH)                                                # 0x438ef7
        if width != 0:                                                           # 0x438efe-0x438f00
            x_draw = m.call(0x4636fc, site=0x438f02)
            x = remainder(x_draw, width)                                         # 0x438f07-0x438f0c
        else:
            x = 0                                                                # 0x438f0e
        height = m.i8(WORLD_HEIGHT)                                              # 0x438f10
        if height != 0:                                                          # 0x438f17-0x438f19
            y_draw = m.call(0x4636fc, site=0x438f1b)
            y = remainder(y_draw, height)                                        # 0x438f20-0x438f23
        else:
            y = 0                                                                # 0x438f25
        if m.u16(cell(x, y)) == 0xffff:                                          # 0x438f2a-0x438f3d
            no_free_block_met = 0                                                # 0x438f3f-0x438f41
            direction_draw = m.call(0x4636fc, site=0x438f44)
            start_direction = remainder(direction_draw, 4)                       # 0x438f49-0x438f55
            turn = 0                                                             # 0x438f58
            while True:
                direction = remainder(start_direction + turn, 4)                 # 0x438f5a-0x438f6a
                territory = sx16(m.call(0x438dbe, x, y, direction, site=0x438f70) & 0xffff)   # 0x438f6b-0x438f75
                if territory != -1:                                              # 0x438f77-0x438f7b
                    break
                turn = turn + 1                                                  # 0x438f7d
                if not turn < 4:                                                 # 0x438f7e-0x438f81
                    break
            if territory != -1:                                                  # 0x438f83-0x438f87
                m.set_u16(cell(x, y), territory)                                 # 0x438f89-0x438f97
                m.set_u8(count_place(territory), m.u8(count_place(territory)) + 1)   # 0x438f9b-0x438fa4
        pass_number = pass_number + 1                                            # 0x438fab
    # pass 2: sweeps
    pass_number = 0                                                              # 0x438fcd-0x438fcf
    no_free_block_met = 0                                                        # 0x438fd2-0x438fd4
    while pass_number < 20 and no_free_block_met == 0:                           # 0x4390a8-0x4390b2
        if m.call(0x438944, site=0x438fdc) != 0:                                 # 0x438fdc-0x438fe3
            return None
        no_free_block_met = 1                                                    # 0x438fe9
        row = 0                                                                  # 0x438ff0-0x438ff2
        while row < m.i8(WORLD_HEIGHT):                                          # 0x439095-0x43909f
            column = 0                                                           # 0x438ffa
            while column < m.i8(WORLD_WIDTH):                                    # 0x439083-0x43908c
                if m.u16(cell(column, row)) == 0xffff:                           # 0x439001-0x439014
                    no_free_block_met = 0                                        # 0x439016-0x439018
                    sweep_direction_draw = m.call(0x4636fc, site=0x43901b)
                    start_direction = remainder(sweep_direction_draw, 4)         # 0x439020-0x43902c
                    turn = 0                                                     # 0x43902f
                    while True:
                        direction = remainder(start_direction + turn, 4)         # 0x439031-0x439041
                        territory = sx16(m.call(0x438e61, column, row, direction, site=0x439047) & 0xffff)  # 0x439042-0x43904c
                        if territory != -1:                                      # 0x43904e-0x439052
                            break
                        turn = turn + 1                                          # 0x439054
                        if not turn < 4:                                         # 0x439055-0x439058
                            break
                    if territory != -1:                                          # 0x43905a-0x43905e
                        m.set_u16(cell(column, row), territory)                  # 0x439060-0x43906e
                        m.set_u8(count_place(territory), m.u8(count_place(territory)) + 1)   # 0x439072-0x43907b
                column = column + 1                                              # 0x439082
            row = row + 1                                                        # 0x439092
        pass_number = pass_number + 1                                            # 0x4390a5
    if no_free_block_met != 0:                                                   # 0x4390b8-0x4390bc
        return None
    # pass 3: leftovers
    m.set_u8(count_place(m.u16(TERRITORY_COUNT)), 0)                             # 0x4390c2-0x4390cf
    row = 0                                                                      # 0x4390d7-0x4390d9
    while row < m.i8(WORLD_HEIGHT):                                              # 0x43917d-0x439187
        if m.call(0x438944, site=0x4390e1) != 0:                                 # 0x4390e1-0x4390e8
            return None
        column = 0                                                               # 0x4390ee
        while column < m.i8(WORLD_WIDTH):                                        # 0x43916b-0x439174
            if m.u16(cell(column, row)) == 0xffff:                               # 0x4390f2-0x439105
                if m.i8(count_place(m.u16(TERRITORY_COUNT))) == 48:              # 0x439107-0x43911f
                    m.set_u16(TERRITORY_COUNT, m.u16(TERRITORY_COUNT) + 1)       # 0x439121
                    m.set_u8(count_place(m.u16(TERRITORY_COUNT)), 0)             # 0x439128-0x439135
                m.set_u16(cell(column, row), m.u16(TERRITORY_COUNT))             # 0x43913d-0x439152
                place = count_place(m.u16(TERRITORY_COUNT))
                m.set_u8(place, m.u8(place) + 1)                                 # 0x439156-0x439163
            column = column + 1                                                  # 0x43916a
        row = row + 1                                                            # 0x43917a
    return None


def case(random, width, height, grid, territory_count, counts):
    """grid[y][x]: the territory word of each block of the width x height world (0xffff free);
    counts: {territory: block count}."""
    g = [[WORLD_WIDTH, 'i8', width], [WORLD_HEIGHT, 'i8', height], [TERRITORY_COUNT, 'u16', territory_count]]
    for y, line in enumerate(grid):
        data = bytearray()
        for x, word in enumerate(line):
            data += (word & 0xffff).to_bytes(2, 'little') + (bytes(8) if x < len(line) - 1 else b'')
        if data:
            g.append([CELL_TERRITORY + 400 * y, 'bytes', data.hex()])
    for territory, count in sorted(counts.items()):
        g.append([BLOCK_COUNT + territory * 0x6ce, 'i8', count])
    return {'arguments': {}, 'globals': g, 'second_seed': random.getrandbits(64)}


def seeded(random, width, height, seeds, size=2, free=1.0):
    """A world of free blocks with `seeds` territories (1 to seeds) as size x size squares placed at random;
    their counts are the blocks placed. free: the chance that a block not in a seed is free (else territory 0)."""
    grid = [[0xffff if random.random() < free else 0 for _ in range(width)] for _ in range(height)]
    counts = {}
    for t in range(1, seeds + 1):
        if width < 1 or height < 1:
            break
        left, top = random.randrange(max(1, width - size + 1)), random.randrange(max(1, height - size + 1))
        for y in range(top, min(height, top + size)):
            for x in range(left, min(width, left + size)):
                grid[y][x] = t
    for line in grid:
        for word in line:
            if word != 0xffff:
                counts[word] = counts.get(word, 0) + 1
    for t in range(0, seeds + 1):
        counts.setdefault(t, 0)
    return grid, counts


def cases(random, runs):
    for width, height in ((0, 0), (0, 5), (5, 0), (-1, 5), (5, -1), (-1, -1), (-2, -3)):
        c = case(random, width, height, [], 3, {})
        c['note'] = 'world %d x %d: no tries, one sweep' % (width, height)
        yield c
    c = case(random, 1, 1, [[0xffff]], 2, {2: 0})
    c['note'] = 'one free block and no territory: 20 sweeps, then the leftover pass gives it to the last territory'
    yield c
    c = case(random, 8, 8, [[0xffff] * 8 for _ in range(8)], 1, {1: 5})
    c['note'] = 'all 64 blocks free, no territory: the leftover pass makes territory 2 after 48 blocks'
    yield c
    c = case(random, 10, 10, [[0xffff] * 10 for _ in range(10)], 4, {4: 48})
    c['note'] = 'all free, the last territory already at 48 is reset to 0 first'
    yield c
    c = case(random, 14, 14, [[0xffff] * 14 for _ in range(14)], 0, {0: 0})
    c['note'] = 'all 196 free, territory count 0: territories 0 to 4 made, 48 each'
    yield c
    grid = [[1] * 7 for _ in range(7)]
    grid[3][3] = 0xffff
    c = case(random, 7, 7, grid, 1, {1: 48})
    c['note'] = 'one free block inside a territory of 48: never joins, leftover pass'
    yield c
    grid = [[1] * 7 for _ in range(7)]
    grid[3][3] = 0xffff
    c = case(random, 7, 7, grid, 1, {1: 28})
    c['note'] = 'one free block inside a territory of 28: joins in pass 1 or 2'
    yield c
    grid = [[1] * 7 for _ in range(7)]
    grid[3][3] = 0xffff
    c = case(random, 7, 7, grid, 1, {1: 29})
    c['note'] = 'one free block inside a territory of 29: the 1 in 6 draw in pass 1'
    yield c
    grid = [[1] * 6 for _ in range(6)]
    c = case(random, 6, 6, grid, 1, {1: 36})
    c['note'] = 'no free block: pass 1 draws only, one sweep'
    yield c
    for count in (46, 47, 48):
        grid = [[0xffff] * 9 for _ in range(9)]
        grid[4][4] = 1
        c = case(random, 9, 9, grid, 1, {1: count})
        c['note'] = 'a single seed with %d blocks counted' % count
        yield c
    for width, height, seeds in ((5, 5, 1), (12, 12, 4), (16, 10, 6), (20, 20, 8), (25, 25, 12), (40, 3, 3), (3, 40, 3)):
        grid, counts = seeded(random, width, height, seeds)
        c = case(random, width, height, grid, seeds, counts)
        c['note'] = 'world %d x %d with %d seed squares' % (width, height, seeds)
        yield c
    for _ in range(runs):
        width, height = random.randrange(1, 21), random.randrange(1, 21)
        seeds = random.randrange(0, max(1, width * height // 16) + 1)
        grid, counts = seeded(random, width, height, seeds, size=random.choice([1, 2, 3]),
                              free=random.choice([1.0, 1.0, 0.9]))
        if random.random() < 0.2:
            for t in counts:
                counts[t] = random.choice([counts[t], 47, 48, 29])
        yield case(random, width, height, grid, max(seeds, random.choice([seeds, 0, 1])), counts)
