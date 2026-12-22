# Formula of 0x42d2c0 BattleBuildingPickedByEnoughWarheads, from
# rewrite\pseudocode\09_battles\0x42d2c0_BattleBuildingPickedByEnoughWarheads.md
ADDRESS = 0x42d2c0
KEEP = 40
UNIT_SIZE = 0x38
BATTLE_SIZE = 0x68
BUILDING_SIZE = 0x14
CURRENT_BATTLE = 0x4d10c4
SHARE_LEVEL = 0x4bfdc8               # u32, warhead share level
UNIT_TABLE_CLASS = 0x49854b          # i8, unit table byte 11 class (24-byte records from 0x498540)
WARHEADS = (16, 17, 18)              # the unit types of class 9 in the exe's table


def formula(m, building):
    pickers = 0                                                              # 0x42d2c7
    battle = m.u32(CURRENT_BATTLE)                                           # 0x42d2c9
    unit = m.u32(battle + 0x58)                                              # 0x42d2ce
    while unit != 0:                                                         # 0x42d2d1-0x42d2d3, 0x42d30e-0x42d310
        if building == m.u32(unit + 0x2c) and m.u32(unit + 0x28) == 0:       # 0x42d2d5-0x42d2de
            type_row = u32(m.u32(unit + 4) * 3)                              # 0x42d2e0-0x42d2e3
            klass = m.i8(u32(0x49854b + type_row * 8))                       # 0x42d2e6
            if klass == 9:                                                   # 0x42d2ee-0x42d2f9
                if pickers == m.u32(SHARE_LEVEL):                            # 0x42d2fb-0x42d301
                    return 1                                                 # 0x42d303-0x42d308
                pickers = pickers + 1                                        # 0x42d30a
        unit = m.u32(unit + 0x30)                                            # 0x42d30b
    return 0                                                                 # 0x42d312


def case(random, share, units, asked='building'):
    """units: [(type, building aim, has a unit target)] in list order; building aim is a record name
    ('building' or 'other') or 0. asked: the record name passed as the argument, or 0."""
    records = {'battle': {'size': BATTLE_SIZE, 'fields': [[0x58, 'ptr', {'record': 'u0'} if units else 0]]},
               'building': {'size': BUILDING_SIZE, 'fields': [[0x4, 'i16', 1]]},
               'other': {'size': BUILDING_SIZE, 'fields': [[0x4, 'i16', 2]]}}
    for k, (unit_type, aim, has_unit_target) in enumerate(units):
        records['u%d' % k] = {'size': UNIT_SIZE, 'fields': [
            [0x4, 'u32', unit_type], [0x28, 'ptr', {'record': 'battle'} if has_unit_target else 0],
            [0x2c, 'ptr', {'record': aim} if aim else 0],
            [0x30, 'ptr', {'record': 'u%d' % (k + 1)} if k + 1 < len(units) else 0]]}
    return {'arguments': {'building': {'record': asked} if asked else 0}, 'records': records,
            'globals': [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}], [SHARE_LEVEL, 'u32', share]]}


def cases(random, runs):
    for share in (0, 1, 2, 3, 0xffffffff):
        for pickers in range(4):
            units = [(16, 'building', False)] * pickers + [(1, 'building', False), (17, 'other', False),
                                                           (18, 'building', True)]
            c = case(random, share, units)
            c['note'] = 'share level %d, %d warheads aim at the building with no unit target' % (share, pickers)
            yield c
    for unit_type in range(25):
        c = case(random, 0, [(unit_type, 'building', False)])
        c['note'] = 'one unit of type %d aims at the building, share level 0' % unit_type
        yield c
    c = case(random, 0, [])
    c['note'] = 'empty battle list'
    yield c
    c = case(random, 1, [(16, 0, False), (17, 0, False), (18, 'building', False)], asked=0)
    c['note'] = 'asked about building 0: warheads with no targets at all count'
    yield c
    c = case(random, 0, [(16, 'building', True), (17, 'building', True)])
    c['note'] = 'warheads aiming at the building but holding a unit target do not count'
    yield c
    for unit_type in (0xffffffff, 25):
        c = case(random, 0, [(unit_type, 'building', False)])
        c['note'] = 'unit type %d, which no caller passes' % i32(unit_type)
        yield c
    for _ in range(runs):
        n = random.randrange(0, 8)
        units = [(random.choice([random.randrange(25), random.choice(WARHEADS), random.choice(WARHEADS)]),
                  random.choice(['building', 'building', 'other', 0]), random.random() < 0.3) for _ in range(n)]
        yield case(random, random.choice([0, 0, 1, 2, 3, random.getrandbits(32)]), units,
                   random.choice(['building', 'building', 'other']))
