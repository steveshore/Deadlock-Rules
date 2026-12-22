# Formula of 0x4284af MoveOneWorkerBetweenBuildingsApply, from
# rewrite\pseudocode\06_buildings\0x4284af_MoveOneWorkerBetweenBuildingsApply.md
# (written in session 180 lot C as a callee of 0x44597f SendMoveOneWorkerBetweenBuildings)
# Callee run as its formula file: WorkerLimitOfBuilding 0x4280c8.
# Stubbed on both sides (call and argument compared): TerritoryWorkersAssignAutomatically 0x4281d3 (407 bytes,
# not of this lot; no answer, Returns none).
ADDRESS = 0x4284af
KEEP = 30
STUBS = {0x4281d3: None}


def formula(m, territory, from_building, to_building):
    if m.u8(from_building + 0x18) != 0:                                      # 0x4284ba-0x4284be
        if m.call(0x4280c8, to_building, site=0x4284c1) > m.i8(to_building + 0x18):   # 0x4284c0-0x4284cc
            m.set_u8(from_building + 0x18, (m.u8(from_building + 0x18) - 1) & 0xff)   # 0x4284ce
            m.set_u8(to_building + 0x18, (m.u8(to_building + 0x18) + 1) & 0xff)       # 0x4284d1
            return 1                                                         # 0x4284d4-0x4284d9
    m.call(0x4281d3, territory, site=0x4284de)                               # 0x4284db-0x4284de
    return 0                                                                 # 0x4284e3


def case(source_workers, kind, flags, labor, workers):
    return {'arguments': {'territory': {'record': 'territory'}, 'from_building': {'record': 'housing'},
                          'to_building': {'record': 'building'}},
            'records': {'territory': {'size': 0x40},
                        'housing': {'size': 0x20, 'fields': [[4, 'i8', 1], [5, 'i8', 13], [0x18, 'u8', source_workers]]},
                        'building': {'size': 0x20, 'fields': [[2, 'u8', flags], [4, 'i8', kind], [5, 'i8', 3],
                                                              [0x14, 'u16', labor], [0x18, 'i8', workers]]}}}


def cases(random, runs):
    for source, kind, flags, labor, workers, note in (
            (5, 10, 6, 0, 0, 'a worker moves into a power plant (limit 5)'),
            (0, 10, 6, 0, 0, 'no worker in the source: refused, automatic assignment'),
            (5, 10, 6, 0, 5, 'the plant at its limit: refused'),
            (5, 10, 6, 0, 4, 'one below the limit: moves'),
            (5, 10, 2, 0, 0, 'switched off: limit 0, refused'),
            (5, 10, 6, 30, 3, 'unfinished: limit 4, moves'),
            (5, 10, 6, 30, 4, 'unfinished at 4: refused'),
            (1, 10, 6, 0, -128, 'workers -128: moves, the byte wraps to -127'),
            (255, 10, 6, 0, 0, 'source 255: becomes 254'),
            (5, 0, 6, 0, 0, 'type 0: limit 0')):
        c = case(source, kind, flags, labor, workers)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case(random.choice([0, 1, 5, 255, random.randrange(256)]), random.choice([10, 11, 12, 22, 4, 13, random.randrange(35)]),
                   random.choice([6, 6, 2, 4, 0, random.randrange(256)]), random.choice([0, 0, 0, 30, 0xffff]),
                   random.choice([0, 1, 2, 4, 5, 10, random.randrange(-128, 128)]))
