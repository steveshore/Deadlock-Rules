# Formula of 0x42b830 BattleFieldBuildingBlockMark, from
# rewrite\pseudocode\13_interface\0x42b830_BattleFieldBuildingBlockMark.md
# (written as a callee of 0x42c024 BattleBuildingOrFortificationAddFromBuilding, lot A of session 180)
ADDRESS = 0x42b830
KEEP = 30
FIELD = 0x4d10cc                # u8, battle field cells (27 x 18)


def formula(m, column, row, size):
    first_column = column                                                    # 0x42b839
    cells = FIELD                                                            # 0x42b83c
    extent = i32(size * 3 - 1)                                               # 0x42b841-0x42b845
    first_row = row
    row = first_row                                                          # 0x42b847
    while row < i32(first_row + extent):                                     # 0x42b84a, 0x42b866-0x42b86d
        column = first_column                                                # 0x42b84c
        while column < i32(extent + first_column):                           # 0x42b84e, 0x42b85e-0x42b863
            cell = u32(cells + row * 27 + column)
            m.set_u8(cell, m.u8(cell) | 3)                                   # 0x42b850-0x42b859
            column = column + 1                                              # 0x42b85d
        row = row + 1                                                        # 0x42b865
    return None                                                              # 0x42b86f-0x42b873


def case(random, column, row, size, cells=()):
    return {'arguments': {'column': column, 'row': row, 'size': size},
            'globals': [[FIELD + r * 27 + c, 'u8', b] for (c, r, b) in cells]}


def cases(random, runs):
    for size in (1, 2):
        for column, row in ((1, 1), (16, 16), (13, 13), (4, -2), (0, 0), (24, 15)):
            c = case(random, column, row, size, [(column, row, 0x40), (column + 1, row + 1, 0x04)] if row >= 0 else [])
            c['note'] = 'size %d at column %d, row %d' % (size, column, row)
            yield c
    for size in (0, -1, -5):
        c = case(random, 5, 5, size)
        c['note'] = 'size %d: no cell marked' % size
        yield c
    c = case(random, 2, 2, 3)
    c['note'] = 'size 3: 8 x 8 block'
    yield c
    for _ in range(runs):
        size = random.choice([1, 2, 1, 2, random.randrange(-1, 4)])
        column = random.randrange(0, 27 - max(0, 3 * size - 2))
        row = random.randrange(-3, 18 - max(0, 3 * size - 2))
        cells = [(random.randrange(27), random.randrange(18), random.randrange(256)) for _ in range(random.randrange(5))]
        yield case(random, column, row, size, cells)
