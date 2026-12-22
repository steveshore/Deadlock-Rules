# Formula of 0x428bea BuildingFootprintClear, from
# rewrite\pseudocode\03_territories\0x428bea_BuildingFootprintClear.md
# (written in session 175 lot L as a callee of 0x42a312)
ADDRESS = 0x428bea
KEEP = 30
TERRITORY_SIZE = 0x6ce


def formula(m, territory, column, row, size):
    row_now = row                                                        # 0x428bf6
    while row_now > i32(row - size):                                     # 0x428bf9, 0x428c21-0x428c28
        x = column                                                       # 0x428bfb-0x428bfd
        while x < i32(size + column):                                    # 0x428c19-0x428c1e
            place = u32(territory + 0x142 + i32((row_now * 6 + x) * 32))
            m.set_u16(place, m.u16(place) & 0xfff)                       # 0x428bff-0x428c0e
            x = i32(x + 1)                                               # 0x428c18
        row_now = i32(row_now - 1)                                       # 0x428c20
    m.set_u32(u32(territory + 0x154 + i32((row * 6 + column) * 32)), 0)  # 0x428c2a-0x428c3c
    return None


def case(random, column, row, size):
    return {'arguments': {'territory': {'record': 'territory'}, 'column': column, 'row': row, 'size': size},
            'records': {'pad': {'size': 0x100}, 'territory': {'size': TERRITORY_SIZE, 'fields': [
                [0x142, 'u16', [random.getrandbits(16) for _ in range(36)], 32],
                [0x154, 'u32', [random.getrandbits(32) for _ in range(36)], 32]]}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for size in (0, 1, 2, 3):
        for column, row in ((0, 0), (0, 1), (4, 5), (5, 5), (2, 3)):
            c = case(random, column, row, size)
            c['note'] = 'column %d, row %d, size %d' % (column, row, size)
            yield c
    for _ in range(runs):
        yield case(random, random.randrange(6), random.randrange(1, 6), random.choice([1, 2, 2]))
