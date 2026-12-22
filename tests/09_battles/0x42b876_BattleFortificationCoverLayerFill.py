# Formula of 0x42b876 BattleFortificationCoverLayerFill, from
# rewrite\pseudocode\09_battles\0x42b876_BattleFortificationCoverLayerFill.md
# The memory fill 0x45f34c and RangeSquaredOfBattleUnit 0x423f6e (with the race-value routines 0x424132,
# 0x42408a and 0x42402a) run as the exe's code and as their formula files. No stubs.
ADDRESS = 0x42b876
KEEP = 16
CURRENT_BATTLE = 0x4d10c4
COVER_LAYER = 0x4d12b2              # u8, 27 columns x 18 rows
UNIT_TABLE_CLASS = 0x49854b         # i8, unit table byte 11 class (24-byte records from 0x498540)
UNIT_TABLE_RANGE = 0x498557         # i8, unit table byte 23 range
BATTLE_UNIT_SIZE = 0x38
BATTLE_RECORD_SIZE = 0x68


def formula(m):
    m.call(0x45f34c, COVER_LAYER, 0, 0x1e6, site=0x42b88a)                   # memset 0x42b87e-0x42b88f
    battle = m.u32(CURRENT_BATTLE)                                           # 0x42b892
    unit = m.u32(battle + 0x58)                                              # 0x42b897-0x42b89a
    while unit != 0:                                                         # 0x42b89d-0x42b8a1, 0x42b975-0x42b979
        if m.u8(unit + 0x17) != 0:                                           # 0x42b8a7-0x42b8ae
            cls = m.i8(u32(UNIT_TABLE_CLASS + m.u32(unit + 0x4) * 24))       # 0x42b8b4-0x42b8bd
            if cls == 10:                                                    # 0x42b8c5-0x42b8c8
                range_squared = i32(m.call(0x423f6e, unit, site=0x42b8d1))   # 0x42b8ce-0x42b8d6
                first_column = i32(m.i8(unit + 0x19) - range_squared)        # 0x42b8d9-0x42b8e3
                end_column = i32(m.i8(unit + 0x19) + range_squared)          # 0x42b8e6-0x42b8f0
                row = i32(m.i8(unit + 0x1a) - range_squared)                 # 0x42b8f3-0x42b8fa
                end_row = i32(m.i8(unit + 0x1a) + range_squared)             # 0x42b8fd-0x42b907
                while row < end_row:                                         # 0x42b90a-0x42b90f, 0x42b967-0x42b96a
                    column = first_column                                    # 0x42b911
                    while column < end_column:                               # 0x42b914-0x42b917, 0x42b961-0x42b964
                        if u32(column) < 27 and u32(row) < 18:               # 0x42b919-0x42b921
                            dx = i32(m.i8(unit + 0x19) - column)             # 0x42b923-0x42b930
                            dy = i32(m.i8(unit + 0x1a) - row)                # 0x42b933-0x42b93a
                            if i32(i32(dx * dx) + i32(dy * dy)) < range_squared:   # 0x42b93d-0x42b94e
                                place = COVER_LAYER + row * 27 + column
                                m.set_u8(place, (m.u8(place) + 10) & 0xff)   # 0x42b950-0x42b95c
                        column = i32(column + 1)                             # 0x42b960
                    row = i32(row + 1)                                       # 0x42b966
        unit = m.u32(unit + 0x30)                                            # 0x42b96c-0x42b972
    return None                                                              # 0x42b97f-0x42b984


def case(random, units, ranges=None, junk=True):
    """units: list of (unit type, alive, column, row). ranges: {unit type: i8 range} set in the unit table."""
    records = {'battle': {'size': BATTLE_RECORD_SIZE, 'fields': []}}
    names = ['unit%d' % k for k in range(len(units))]
    if names:
        records['battle']['fields'].append([0x58, 'ptr', {'record': names[0]}])
    for k, (unit_type, alive, column, row) in enumerate(units):
        fields = [[0x4, 'u32', unit_type], [0x17, 'u8', alive], [0x19, 'i8', column], [0x1a, 'i8', row],
                  [0x9, 'u8', random.choice([0, 0, 2, 3])], [0x18, 'u8', random.randrange(7)],
                  [0x28, 'u32', 0]]
        if k + 1 < len(units):
            fields.append([0x30, 'ptr', {'record': names[k + 1]}])
        records[names[k]] = {'size': BATTLE_UNIT_SIZE, 'fields': fields}
    globals_ = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}]]
    for unit_type, value in (ranges or {}).items():
        globals_.append([UNIT_TABLE_RANGE + unit_type * 24, 'i8', value])
    if junk:
        for _ in range(6):
            globals_.append([COVER_LAYER + random.randrange(486), 'u8', random.getrandbits(8)])
    return {'arguments': {}, 'globals': globals_, 'records': records}


def cases(random, runs):
    c = case(random, [])
    c['note'] = 'no battle units: the layer is only cleared'
    yield c
    for fort in (19, 20, 21):
        c = case(random, [(fort, 1, 13, 9)])
        c['note'] = 'one fortification of type %d in the middle, the exe\'s range' % fort
        yield c
    c = case(random, [(19, 0, 13, 9)])
    c['note'] = 'a destroyed fortification: nothing added'
    yield c
    for column, row in ((0, 0), (26, 17), (-3, 5), (30, 20), (127, 127), (-128, -128)):
        c = case(random, [(20, 1, column, row)])
        c['note'] = 'a fortification at column %d, row %d (clipped to the field)' % (column, row)
        yield c
    for value in (0, 1, 2, 3, 5, -1, 10):
        c = case(random, [(21, 1, 8, 8)], ranges={21: value})
        c['note'] = 'unit table range %d (at least 2)' % value
        yield c
    c = case(random, [(19, 1, 10, 10)] * 26, ranges={19: 2})
    c['note'] = '26 fortifications on one cell: the cover byte wraps past 255'
    yield c
    c = case(random, [(1, 1, 5, 5), (12, 1, 6, 6), (16, 1, 7, 7), (19, 1, 4, 4), (20, 0, 9, 9), (21, 1, 20, 12)])
    c['note'] = 'mixed list: only living fortifications count'
    yield c
    for _ in range(runs):
        units = []
        for _ in range(random.randrange(0, 8)):
            unit_type = random.choice([19, 20, 21, 19, 20, 21, random.randrange(0, 25)])
            units.append((unit_type, random.choice([1, 1, 1, 0, 0xff]),
                          random.choice([random.randrange(-3, 30), random.randrange(27)]),
                          random.choice([random.randrange(-3, 21), random.randrange(18)])))
        ranges = {}
        if random.random() < 0.5:
            for t in (19, 20, 21):
                ranges[t] = random.randrange(-2, 9)
        yield case(random, units, ranges, junk=random.random() < 0.5)
