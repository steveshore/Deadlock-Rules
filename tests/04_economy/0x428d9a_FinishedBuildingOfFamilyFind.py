# Formula of 0x428d9a FinishedBuildingOfFamilyFind, from
# rewrite\pseudocode\04_economy\0x428d9a_FinishedBuildingOfFamilyFind.md
ADDRESS = 0x428d9a
KEEP = 30
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x20


def formula(m, territory, family, first_square):
    square = first_square                                            # 0x428da5
    if square >= 36:                                                 # 0x428da8-0x428dab
        return -1
    while True:
        building = m.u32(territory + square * 32 + 0x154)            # 0x428dad-0x428db2
        if building != 0 and m.i8(building + 5) == family and m.u16(building + 0x14) == 0:   # 0x428db9-0x428dca
            return square                                            # 0x428dcc-0x428dce
        square = square + 1                                          # 0x428dd0
        if not square < 36:                                          # 0x428dd1-0x428dd4
            break
    return -1                                                        # 0x428dd6


def case(random, family, first_square, buildings):
    """buildings: [(square, family, labor_left)]"""
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': []}}
    for k, (square, fam, labor) in enumerate(buildings):
        name = 'building%d' % k
        records[name] = {'size': BUILDING_SIZE, 'fields': [[5, 'i8', fam], [0x14, 'u16', labor]]}
        records['territory']['fields'].append([0x154 + square * 32, 'ptr', {'record': name}])
    return {'arguments': {'territory': {'record': 'territory'}, 'family': family, 'first_square': first_square},
            'records': records}


def cases(random, runs):
    edges = [
        ('no buildings', 9, 0, []),
        ('finished family 9 at square 0', 9, 0, [(0, 9, 0)]),
        ('finished family 9 at square 35', 9, 0, [(35, 9, 0)]),
        ('unfinished family 9', 9, 0, [(4, 9, 1)]),
        ('labor left 0x8000 (unsigned test)', 9, 0, [(4, 9, 0x8000)]),
        ('other family', 9, 0, [(4, 8, 0)]),
        ('first square past the building', 9, 5, [(4, 9, 0), (20, 9, 0)]),
        ('first square 35', 9, 35, [(35, 9, 0)]),
        ('first square 36', 9, 36, [(35, 9, 0)]),
        ('first square -1 (reads before square 0)', 9, -1, [(0, 9, 0)]),
        ('family -1', -1, 0, [(3, -1, 0)]),
        ('family 0x109 (low byte 9, compared whole)', 0x109, 0, [(3, 9, 0)]),
        ('two matches, the lower square', 13, 0, [(30, 13, 0), (7, 13, 0)]),
    ]
    for note, family, first, buildings in edges:
        c = case(random, family, first, buildings)
        c['note'] = note
        yield c
    for _ in range(runs):
        squares = random.sample(range(36), random.randrange(0, 6))
        buildings = [(s, random.choice([9, 13, 1, 2, random.randrange(-128, 128)]),
                      random.choice([0, 0, 1, random.getrandbits(16)])) for s in squares]
        yield case(random, random.choice([9, 13, 1, 2]), random.choice([0, 0, random.randrange(0, 37)]), buildings)
