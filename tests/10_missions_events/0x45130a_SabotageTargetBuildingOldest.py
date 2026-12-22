# Formula of 0x45130a SabotageTargetBuildingOldest, from
# rewrite\pseudocode\10_missions_events\0x45130a_SabotageTargetBuildingOldest.md
ADDRESS = 0x45130a
KEEP = 30
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x20


def formula(m, territory):
    target = 0                                                       # 0x451313-0x451315
    lowest = 0x7fffffff                                              # 0x451318
    square = 0                                                       # 0x45131d
    while True:
        building = m.u32(territory + 0x154 + square * 32)            # 0x45131f-0x451324
        if building != 0:                                            # 0x45132b-0x45132d
            family = m.u8(building + 0x5)                            # 0x45132f
            if ((family - 2) & 0xff) < 3 or ((family - 10) & 0xff) == 0:    # 0x451332-0x45133f
                if m.u16(building + 0x0) < lowest and m.u16(building + 0x14) == 0:   # 0x451341-0x45134d
                    target = building                                # 0x45134f
                    lowest = m.u16(building + 0x0)                   # 0x451352
        square = square + 1                                          # 0x451355
        if not square < 36:                                          # 0x451355-0x451359
            break
    return target                                                    # 0x45135b


def case(buildings):
    """buildings: [(square, number, family, labor left)]"""
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': []}}
    for k, (square, number, family, labor) in enumerate(buildings):
        records['b%d' % k] = {'size': BUILDING_SIZE, 'fields': [[0, 'u16', number], [5, 'u8', family],
                                                                 [0x14, 'u16', labor]]}
        records['territory']['fields'].append([0x154 + square * 32, 'ptr', {'record': 'b%d' % k}])
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records}


def cases(random, runs):
    edges = [
        ('no buildings', []),
        ('a finished mine', [(3, 40, 2, 0)]),
        ('a finished power plant', [(3, 40, 3, 0)]),
        ('a finished factory', [(3, 40, 4, 0)]),
        ('a finished missile building', [(3, 40, 10, 0)]),
        ('families 0, 1, 5 to 9, 11 to 14, 255: none', [(k, 1, f, 0) for k, f in enumerate((0, 1, 5, 6, 7, 8, 9, 11, 12, 13, 14, 255))]),
        ('an unfinished mine', [(3, 40, 2, 1)]),
        ('labor left 0x8000', [(3, 40, 2, 0x8000)]),
        ('lowest number wins', [(1, 90, 2, 0), (20, 12, 4, 0), (35, 50, 10, 0)]),
        ('equal numbers: the lower square', [(30, 12, 2, 0), (8, 12, 3, 0)]),
        ('number 0xffff', [(5, 0xffff, 2, 0)]),
        ('lower number unfinished', [(5, 3, 2, 9), (6, 9, 2, 0)]),
    ]
    for note, buildings in edges:
        c = case(buildings)
        c['note'] = note
        yield c
    for _ in range(runs):
        squares = random.sample(range(36), random.randrange(0, 7))
        yield case([(s, random.choice([random.randrange(0, 1000), random.getrandbits(16)]),
                     random.choice([2, 3, 4, 10, 1, 9, 13, random.getrandbits(8)]),
                     random.choice([0, 0, 0, random.getrandbits(16)])) for s in squares])
