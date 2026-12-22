# Formula of 0x44597f SendMoveOneWorkerBetweenBuildings, from
# rewrite\pseudocode\06_buildings\0x44597f_SendMoveOneWorkerBetweenBuildings.md
# (written in session 180 lot C as a callee of 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd)
# Callee run as its formula file: MoveOneWorkerBetweenBuildingsApply 0x4284af (with WorkerLimitOfBuilding 0x4280c8).
# Stubbed on both sides (calls and arguments compared): SendCommand 0x446945 (answer 0; its logged arguments are the
# command sent) and TerritoryWorkersAssignAutomatically 0x4281d3 (no answer), as in 0x4284af's file.
ADDRESS = 0x44597f
KEEP = 30
STUBS = {0x446945: 0, 0x4281d3: None}


def formula(m, territory, from_building, to_building):
    moved = m.call(0x4284af, territory, from_building, to_building, site=0x445990)   # 0x44598b-0x445995
    if moved != 0:                                                           # 0x445997-0x445999
        m.call(0x446945, m.i8(territory + 0x20), 0x1d, m.i16(territory + 0x1a), m.u16(from_building),
               m.u16(to_building), site=0x4459b2)                            # 0x44599e-0x4459b2
    return moved                                                             # 0x4459b7


def case(owner, number, source_workers, workers, ids):
    return {'arguments': {'territory': {'record': 'territory'}, 'from_building': {'record': 'housing'},
                          'to_building': {'record': 'building'}},
            'records': {'territory': {'size': 0x40, 'fields': [[0x1a, 'i16', number], [0x20, 'i8', owner]]},
                        'housing': {'size': 0x20, 'fields': [[0, 'u16', ids[0]], [4, 'i8', 1], [5, 'i8', 13],
                                                             [0x18, 'u8', source_workers]]},
                        'building': {'size': 0x20, 'fields': [[0, 'u16', ids[1]], [2, 'u8', 6], [4, 'i8', 10], [5, 'i8', 3],
                                                              [0x18, 'i8', workers]]}}}


def cases(random, runs):
    for owner, number, source, workers, ids, note in (
            (2, 17, 5, 0, (3, 4), 'moved: command 29 sent'),
            (2, 17, 0, 0, (3, 4), 'not moved: nothing sent'),
            (2, 17, 5, 5, (3, 4), 'the plant full: nothing sent'),
            (-1, -1, 5, 0, (0xffff, 0x8000), 'owner -1, territory -1, identifiers 0xffff and 0x8000 (zero-extended)'),
            (127, 32767, 1, 4, (0, 1), 'owner 127, territory 32767')):
        c = case(owner, number, source, workers, ids)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case(random.choice([0, 3, 6, -1, random.randrange(-128, 128)]), random.choice([1, 50, -1, random.randrange(-32768, 32768)]),
                   random.choice([0, 1, 5, random.randrange(256)]), random.choice([0, 3, 5, random.randrange(-128, 128)]),
                   (random.getrandbits(16), random.getrandbits(16)))
