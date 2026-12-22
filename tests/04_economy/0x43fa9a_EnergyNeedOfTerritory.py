# Formula of 0x43fa9a EnergyNeedOfTerritory, from rewrite\pseudocode\04_economy\0x43fa9a_EnergyNeedOfTerritory.md
ADDRESS = 0x43fa9a
KEEP = 30
ENERGY_UPKEEP = 0x4979b0                # i8, building table (0x4979a4 + 40 x type) + 0xc
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x20


def formula(m, territory):
    square = 0                                                       # 0x43faa1
    need = 0                                                         # 0x43faa3
    while True:
        if m.u32(territory + square * 32 + 0x154) != 0:              # 0x43faa5-0x43fab2
            building = m.u32(territory + square * 32 + 0x154)        # 0x43fab4-0x43fab9
            if m.u16(building + 0x14) == 0:                          # 0x43fac0-0x43fac5 finished
                if m.u8(m.u32(territory + square * 32 + 0x154) + 2) & 4 != 0:     # 0x43fac7-0x43fad7 switched on
                    need = i32(need + m.i8(ENERGY_UPKEEP + m.i8(building + 4) * 40))   # 0x43fad9-0x43faf4
        square = square + 1                                          # 0x43faf6
        if not square < 36:                                          # 0x43faf7-0x43fafa
            break
    return need                                                      # 0x43fafc


def case(buildings):
    """buildings: [(square, type, flags, labor_left)]"""
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': []}}
    for k, (square, type_, flags, labor) in enumerate(buildings):
        name = 'building%d' % k
        records[name] = {'size': BUILDING_SIZE, 'fields': [[2, 'u8', flags], [4, 'i8', type_], [0x14, 'u16', labor]]}
        records['territory']['fields'].append([0x154 + square * 32, 'ptr', {'record': name}])
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records}


def cases(random, runs):
    edges = [
        ('no buildings', []),
        ('one finished switched-on building of each type 1 to 34',
         [(t, t + 1, 4, 0) for t in range(34)]),
        ('switched off', [(3, 10, 0, 0)]),
        ('flag bits other than 4', [(3, 10, 0xfb, 0)]),
        ('not finished', [(3, 10, 4, 1)]),
        ('labor left 0x8000', [(3, 10, 4, 0x8000)]),
        ('type -1 (reads before the table)', [(0, -1, 4, 0)]),
        ('type 127', [(35, 127, 4, 0)]),
        ('square 35 only', [(35, 12, 4, 0)]),
    ]
    for note, buildings in edges:
        c = case(buildings)
        c['note'] = note
        yield c
    for _ in range(runs):
        squares = random.sample(range(36), random.randrange(0, 8))
        yield case([(s, random.choice([random.randrange(1, 35), random.randrange(-128, 128)]),
                     random.choice([4, 6, 0, random.getrandbits(8)]), random.choice([0, 0, 0, random.getrandbits(16)]))
                    for s in squares])
