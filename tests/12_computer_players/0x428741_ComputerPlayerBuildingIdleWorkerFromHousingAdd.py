# Formula of 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd, from
# rewrite\pseudocode\12_computer_players\0x428741_ComputerPlayerBuildingIdleWorkerFromHousingAdd.md
# (written in session 180 lot C as a callee of 0x416c7c and 0x417800)
# Callees run as their formula files: WorkerLimitOfBuilding 0x4280c8, SendMoveOneWorkerBetweenBuildings 0x44597f
# (with MoveOneWorkerBetweenBuildingsApply 0x4284af, so the worker really moves).
# Stubbed on both sides (calls and arguments compared): SendCommand 0x446945 (answer 0) and
# TerritoryWorkersAssignAutomatically 0x4281d3 (no answer), as in 0x44597f's file.
ADDRESS = 0x428741
KEEP = 30
STUBS = {0x446945: 0, 0x4281d3: None}


def formula(m, territory, building):
    if building == 0:                                                        # 0x42874c-0x42874e
        return 0
    limit = m.call(0x4280c8, building, site=0x428751)                        # 0x428750-0x428751
    if limit <= m.i8(building + 0x18):                                       # 0x428756-0x42875c
        return 0
    for square in range(36):                                                 # 0x42875e, 0x42878e-0x428791
        housing = m.u32(u32(territory + 0x154 + square * 32))                # 0x428760-0x428765
        if housing != 0 and housing != building and m.i8(housing + 0x5) == 13 and m.u8(housing + 0x18) != 0:   # 0x42876c-0x428781
            return m.call(0x44597f, territory, housing, building, site=0x42878b)   # 0x428783-0x42878b
    return 0                                                                 # 0x428793


def case(random, owner, plant, buildings, none=False, plant_on_square=None):
    """plant: (type, flags, labor, workers); buildings: (square, type, family, workers)."""
    records, fields = {}, []
    for j, (square, kind, family, workers) in enumerate(buildings):
        records['b%d' % j] = {'size': 0x20, 'fields': [[0, 'u16', random.getrandbits(16)], [2, 'u8', 6], [4, 'i8', kind],
                                                       [5, 'i8', family], [0x18, 'u8', workers & 0xff]]}
        fields.append([0x154 + 32 * square, 'ptr', {'record': 'b%d' % j}])
    kind, flags, labor, workers = plant
    records['plant'] = {'size': 0x20, 'fields': [[0, 'u16', random.getrandbits(16)], [2, 'u8', flags], [4, 'i8', kind],
                                                 [5, 'i8', 3], [0x14, 'u16', labor], [0x18, 'i8', workers]]}
    if plant_on_square is not None:
        fields.append([0x154 + 32 * plant_on_square, 'ptr', {'record': 'plant'}])
    records['territory'] = {'size': 0x600, 'fields': fields + [[0x1a, 'i16', random.randrange(1, 60)], [0x20, 'i8', owner]]}
    return {'arguments': {'territory': {'record': 'territory'}, 'building': 0 if none else {'record': 'plant'}},
            'records': records}


def cases(random, runs):
    edges = [
        ((10, 6, 0, 0), [(3, 1, 13, 4)], {}, 'a housing with 4 at home: one worker moves'),
        ((10, 6, 0, 0), [(3, 1, 13, 0), (7, 2, 13, 2)], {}, 'the first housing has none at home: the second gives'),
        ((10, 6, 0, 0), [(3, 1, 13, 4)], {'none': True}, 'no building (0): 0'),
        ((10, 6, 0, 5), [(3, 1, 13, 4)], {}, 'the plant at its limit 5: 0'),
        ((10, 2, 0, 0), [(3, 1, 13, 4)], {}, 'switched off: limit 0'),
        ((10, 6, 0, 0), [(3, 4, 1, 4)], {}, 'only a farm: 0'),
        ((10, 6, 0, 0), [], {}, 'no buildings in the territory: 0'),
        ((10, 6, 0, 0), [(0, 1, 13, 255)], {}, 'housing on square 0 with 255 at home (unsigned)'),
        ((10, 6, 0, 0), [(35, 1, 13, 1)], {}, 'housing on square 35'),
        ((1, 6, 0, 0), [(2, 1, 13, 4)], {'plant_on_square': 1}, 'the building is itself housing on square 1: skipped'),
    ]
    for plant, buildings, extra, note in edges:
        c = case(random, random.randrange(7), plant, buildings, **extra)
        c['note'] = note
        yield c
    for _ in range(runs):
        squares = random.sample(range(36), random.randrange(0, 6))
        buildings = [(s, random.choice([1, 2, 3, 4, 10]), random.choice([13, 13, 1, 3]),
                      random.choice([0, 1, 4, 255, random.randrange(256)])) for s in squares]
        plant = (random.choice([10, 11, 12, 22, 4, random.randrange(35)]), random.choice([6, 6, 2, 4, random.randrange(256)]),
                 random.choice([0, 0, 0, 30]), random.choice([0, 1, 2, 4, 5, random.randrange(-128, 128)]))
        yield case(random, random.choice([0, 3, 6, -1]), plant, buildings, none=random.random() < 0.05)
