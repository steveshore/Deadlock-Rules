# Formula of 0x42868d IdleWorkersInTerritory, from
# rewrite\pseudocode\06_buildings\0x42868d_IdleWorkersInTerritory.md
# (written in session 180 lot C as a callee of 0x416bb5 ComputerPlayerColonistMoveSourceFind)
ADDRESS = 0x42868d
KEEP = 30


def formula(m, territory):
    idle = 0                                                                 # 0x428695
    for square in range(36):                                                 # 0x428697, 0x4286c0-0x4286c3
        building = m.u32(u32(territory + 0x154 + square * 32))               # 0x428699-0x42869e
        if building != 0 and m.i8(building + 5) == 13 and m.u16(building + 0x14) == 0:   # 0x4286a5-0x4286b7
            idle = i32(idle + m.i8(building + 0x18))                         # 0x4286b9-0x4286bd
    return idle                                                              # 0x4286c5


def case(buildings):
    """buildings: (square, family, labor, workers)."""
    records, fields = {}, []
    for j, (square, family, labor, workers) in enumerate(buildings):
        records['building%d' % j] = {'size': 0x20, 'fields': [[5, 'i8', family], [0x14, 'u16', labor], [0x18, 'i8', workers]]}
        fields.append([0x154 + 32 * square, 'ptr', {'record': 'building%d' % j}])
    records['territory'] = {'size': 0x600, 'fields': fields}
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records}


def cases(random, runs):
    for buildings, note in (([], 'no buildings: 0'),
                            ([(0, 13, 0, 10), (35, 13, 0, 5)], 'finished housing on squares 0 and 35'),
                            ([(4, 13, 1, 10)], 'unfinished housing (labor left 1) not counted'),
                            ([(4, 13, 0x8000, 10)], 'labor left 0x8000 not counted'),
                            ([(4, 3, 0, 10)], 'a power plant not counted'),
                            ([(1, 13, 0, -128), (2, 13, 0, 127), (3, 13, 0, -1)], 'signed workers')):
        c = case(buildings)
        c['note'] = note
        yield c
    for _ in range(runs):
        squares = random.sample(range(36), random.randrange(0, 8))
        yield case([(s, random.choice([13, 13, 3, 1, random.randrange(-128, 128)]), random.choice([0, 0, 0, 1, 50, 0xffff]),
                     random.choice([0, 1, 20, 127, random.randrange(-128, 128)])) for s in squares])
