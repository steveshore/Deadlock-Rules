# Formula of 0x42d26d BattleUnitPickedByEnoughWarheads, from
# rewrite\pseudocode\09_battles\0x42d26d_BattleUnitPickedByEnoughWarheads.md
ADDRESS = 0x42d26d
KEEP = 40
UNIT_SIZE = 0x38
BATTLE_SIZE = 0x68
CURRENT_BATTLE = 0x4d10c4
SHARE_LEVEL = 0x4bfdc8               # u32, warhead share level
UNIT_TABLE_CLASS = 0x49854b          # i8, unit table byte 11 class (24-byte records from 0x498540)
WARHEADS = (16, 17, 18)              # the unit types of class 9 in the exe's table


def formula(m, target):
    pickers = 0                                                              # 0x42d274
    battle = m.u32(CURRENT_BATTLE)                                           # 0x42d276
    unit = m.u32(battle + 0x58)                                              # 0x42d27b
    while unit != 0:                                                         # 0x42d27e-0x42d280, 0x42d2b5-0x42d2b7
        if target == m.u32(unit + 0x28):                                     # 0x42d282-0x42d285
            type_row = u32(m.u32(unit + 4) * 3)                              # 0x42d287-0x42d28a
            klass = m.i8(u32(0x49854b + type_row * 8))                       # 0x42d28d
            if klass == 9:                                                   # 0x42d295-0x42d2a0
                if pickers == m.u32(SHARE_LEVEL):                            # 0x42d2a2-0x42d2a8
                    return 1                                                 # 0x42d2aa-0x42d2af
                pickers = pickers + 1                                        # 0x42d2b1
        unit = m.u32(unit + 0x30)                                            # 0x42d2b2
    return 0                                                                 # 0x42d2b9


def case(random, share, units, asked='target'):
    """units: [(type, aim)] in list order; aim is a record name ('target' or 'u<k>'), or 0.
    asked: the record name passed as the argument, or 0."""
    records = {'battle': {'size': BATTLE_SIZE, 'fields': [[0x58, 'ptr', {'record': 'u0'} if units else 0]]},
               'target': {'size': UNIT_SIZE, 'fields': [[0x4, 'u32', 1]]}}
    for k, (unit_type, aim) in enumerate(units):
        records['u%d' % k] = {'size': UNIT_SIZE, 'fields': [
            [0x4, 'u32', unit_type], [0x28, 'ptr', {'record': aim} if aim else 0],
            [0x30, 'ptr', {'record': 'u%d' % (k + 1)} if k + 1 < len(units) else 0]]}
    return {'arguments': {'target': {'record': asked} if asked else 0}, 'records': records,
            'globals': [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}], [SHARE_LEVEL, 'u32', share]]}


def cases(random, runs):
    for share in (0, 1, 2, 3, 0xffffffff):
        for pickers in range(4):
            units = [(16, 'target')] * pickers + [(1, 'target'), (17, 0)]
            c = case(random, share, units)
            c['note'] = 'share level %d, %d warheads aim at the unit' % (share, pickers)
            yield c
    for unit_type in range(25):
        c = case(random, 0, [(unit_type, 'target')])
        c['note'] = 'one unit of type %d aims at the unit, share level 0' % unit_type
        yield c
    c = case(random, 0, [])
    c['note'] = 'empty battle list'
    yield c
    c = case(random, 1, [(16, 0), (17, 0), (18, 'target')], asked=0)
    c['note'] = 'asked about unit 0: warheads with no unit target count'
    yield c
    c = case(random, 0, [(16, 'u1'), (1, 'u0')], asked='u0')
    c['note'] = 'asked about a unit on the list that a warhead aims at'
    yield c
    for unit_type in (0xffffffff, 25):
        c = case(random, 0, [(unit_type, 'target')])
        c['note'] = 'unit type %d, which no caller passes' % i32(unit_type)
        yield c
    for _ in range(runs):
        n = random.randrange(0, 8)
        units = [(random.choice([random.randrange(25), random.choice(WARHEADS), random.choice(WARHEADS)]),
                  random.choice(['target', 'target', 0] + ['u%d' % random.randrange(n)])) for _ in range(n)]
        asked = random.choice(['target', 'target', 'target'] + (['u%d' % random.randrange(n)] if n else []))
        yield case(random, random.choice([0, 0, 1, 2, 3, random.getrandbits(32)]), units, asked)
