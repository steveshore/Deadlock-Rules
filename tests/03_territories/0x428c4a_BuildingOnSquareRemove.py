# Formula of 0x428c4a BuildingOnSquareRemove, from
# rewrite\pseudocode\03_territories\0x428c4a_BuildingOnSquareRemove.md
# Stubbed on both sides: DebugLogMessageWrite 0x430287 (the usual boundary stub, reached through 0x428b39), answer 0.
# BuildingFootprintClear 0x428bea, BuildingRecordFree 0x428b39 and the memory fill 0x45f34c run as the exe's
# code and as their formula files.
ADDRESS = 0x428c4a
KEEP = 24
STUBS = {0x430287: 0}
BUILDING_SIZE_TABLE = 0x4979ad      # i8, building table byte 9 (40-byte records from 0x4979a4)
USED_HEAD = 0x4bf918
FREE_HEAD = 0x4bf914
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x114


def formula(m, territory, square):
    building = m.u32(u32(territory + 0x154 + square * 32))                  # 0x428c56-0x428c5b
    if building != 0:                                                        # 0x428c62-0x428c64
        column = remainder(square, 6)                                        # 0x428c66-0x428c70
        row = quotient(square, 6)                                            # 0x428c72-0x428c7a
        size = sx8(m.i8(BUILDING_SIZE_TABLE + sx8(m.i8(building + 4)) * 40)) # 0x428c7c-0x428c83
        m.call(0x428bea, territory, column, row, size, site=0x428c8f)        # BuildingFootprintClear
        m.call(0x428b39, building, site=0x428c95)                            # BuildingRecordFree
        removed = 1                                                          # 0x428c9a-0x428c9f
    else:
        removed = 0                                                          # 0x428ca1
    return removed                                                           # 0x428ca3-0x428ca7


def case(random, square, building_type, anchored=True, in_use=True, others=1):
    territory = [[0x142, 'u16', [random.getrandbits(16) for _ in range(42)], 32],
                 [0x154, 'u32', [random.choice([0, random.getrandbits(32)]) for _ in range(42)], 32]]
    records = {'pad': {'size': 0x100}, 'territory': {'size': TERRITORY_SIZE, 'fields': territory}}
    used = ['other%d' % k for k in range(others)]
    if in_use:
        used.insert(random.randrange(len(used) + 1), 'building')
    for k, name in enumerate(used):
        fields = []
        if k + 1 < len(used):
            fields.append([0x10c, 'ptr', {'record': used[k + 1]}])
        if k > 0:
            fields.append([0x110, 'ptr', {'record': used[k - 1]}])
        records[name] = {'size': BUILDING_SIZE, 'fields': fields}
    if not in_use:
        records['building'] = {'size': BUILDING_SIZE, 'fields': []}
    records['building']['fields'] += [[0x4, 'i8', building_type], [0x0, 'u16', random.randrange(1, 500)],
                                      [0x7, 'i8', square], [0x40, 'u32', random.getrandbits(32)]]
    records['free0'] = {'size': BUILDING_SIZE, 'fields': []}
    # the anchor pointer of the square (also set when square is outside 0 to 35, as the routine reads it)
    territory.append([0x154 + square * 32, 'ptr', {'record': 'building'}] if anchored else [0x154 + square * 32, 'u32', 0])
    return {'arguments': {'territory': {'record': 'territory'}, 'square': square},
            'globals': [[USED_HEAD, 'ptr', {'record': used[0]} if used else 0],
                        [FREE_HEAD, 'ptr', {'record': 'free0'}]],
            'records': records}


def cases(random, runs):
    for square in (0, 5, 6, 7, 29, 30, 35):
        for building_type in (1, 4):          # size 1 (Housing), size 2 (farm)
            c = case(random, square, building_type)
            c['note'] = 'square %d, building type %d (size %d)' % (square, building_type, (1, 2)[building_type == 4])
            yield c
    c = case(random, 14, 3, anchored=False)
    c['note'] = 'no building anchored on the square: 0'
    yield c
    c = case(random, 14, 3, in_use=False)
    c['note'] = 'building anchored but not in the list in use: footprint cleared, DEBUG.TXT line, 1'
    yield c
    c = case(random, 20, 7, others=0)
    c['note'] = 'the only building in use'
    yield c
    for square in (-1, -6, -7):
        c = case(random, square, 4)
        c['note'] = 'negative square %d: signed remainder and quotient' % square
        yield c
    for square in (36, 41):
        c = case(random, square, 1)
        c['note'] = 'square %d past the grid (no caller passes it)' % square
        yield c
    c = case(random, 10, 0)
    c['note'] = 'building type 0 (size 0): only the anchor pointer is cleared'
    yield c
    for _ in range(runs):
        yield case(random, random.randrange(36), random.randrange(0, 35), anchored=random.random() < 0.85,
                   in_use=random.random() < 0.9, others=random.randrange(0, 4))
