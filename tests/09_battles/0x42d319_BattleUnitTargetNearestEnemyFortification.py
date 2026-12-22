# Formula of 0x42d319 BattleUnitTargetNearestEnemyFortification, from
# rewrite\pseudocode\09_battles\0x42d319_BattleUnitTargetNearestEnemyFortification.md
# No stubs: BattleUnitPickedByEnoughWarheads 0x42d26d, RangeSquaredOfBattleUnit 0x423f6e and DefenseOfBattleUnit
# 0x423d6c (with the race-value routines) run as the exe's code and as their formula files.
ADDRESS = 0x42d319
KEEP = 20
CURRENT_BATTLE = 0x4d10c4
TARGET_DISTANCE = 0x4d1868
SHARE_LEVEL = 0x4bfdc8
UNIT_TABLE_CLASS = 0x49854b
UNIT_TABLE_RANGE = 0x498557
FORT_DEFENSE_ROW = 0x4b8814         # i16, race table row 38 defense of fortifications, word per race


def formula(m, chooser, in_range_only):
    chooser_class = m.i8(u32(UNIT_TABLE_CLASS + m.u32(chooser + 0x4) * 24))  # 0x42d325-0x42d32b
    chooser_is_warhead = 1 if chooser_class == 9 else 0                      # 0x42d333-0x42d33c
    best = 0                                                                 # 0x42d33f-0x42d341
    best_distance_squared = 0xffffffff                                       # 0x42d344
    best_defense_left = 0xffffffff                                           # 0x42d34b
    battle = m.u32(CURRENT_BATTLE)                                           # 0x42d352
    fort = m.u32(battle + 0x58)                                              # 0x42d357
    while fort != 0:                                                         # 0x42d35a-0x42d35c, 0x42d401-0x42d403
        cls = m.i8(u32(UNIT_TABLE_CLASS + m.u32(fort + 0x4) * 24))           # 0x42d362-0x42d368
        if cls == 10 and m.u8(fort + 0x17) != 0 and m.u8(fort + 0x18) != m.u8(chooser + 0x18):   # 0x42d370-0x42d385
            if chooser_is_warhead == 0 or m.call(0x42d26d, fort, site=0x42d38e) == 0:          # 0x42d387-0x42d395
                fort_row = m.i8(fort + 0x1a)                                 # 0x42d397-0x42d39b
                fort_column = m.i8(fort + 0x19)                              # 0x42d39e-0x42d3a2
                dx = i32(m.i8(chooser + 0x19) - fort_column)                 # 0x42d3a5-0x42d3ab
                dy = i32(m.i8(chooser + 0x1a) - fort_row)                    # 0x42d3ae-0x42d3b5
                distance_squared = i32(i32(dx * dx) + i32(dy * dy))          # 0x42d3b8-0x42d3c3
                if in_range_only == 0 or distance_squared <= i32(m.call(0x423f6e, chooser, site=0x42d3cc)):   # 0x42d3c5-0x42d3d3
                    if u32(distance_squared) < best_distance_squared:        # 0x42d3d5-0x42d3d8
                        best_distance_squared = u32(distance_squared)        # 0x42d3da
                        best = fort                                          # 0x42d3dd-0x42d3e0
                    elif u32(distance_squared) == best_distance_squared:     # 0x42d3e2-0x42d3e5
                        defense_left = u32(m.call(0x423d6c, fort, site=0x42d3e8) - m.i16(fort + 0x1e))   # 0x42d3e7-0x42d3f1
                        if defense_left < best_defense_left:                 # 0x42d3f3-0x42d3f6
                            best_defense_left = defense_left                 # 0x42d3f8
                            best = fort                                      # 0x42d3fb
        fort = m.u32(fort + 0x30)                                            # 0x42d3fe
    m.set_u32(chooser + 0x28, best)                                          # 0x42d409-0x42d40c
    m.set_u32(TARGET_DISTANCE, best_distance_squared)                        # 0x42d40f-0x42d412
    return best_distance_squared                                             # 0x42d417


def case(random, chooser, units, in_range_only, share=0, chooser_in_list=True, ranges=None, fort_defense=None):
    """chooser: (type, side, column, row). units: list of (type, alive, side, column, row, damage, target index or
    None ('chooser' for the chooser)). The chooser is put first in the list when chooser_in_list."""
    records = {'battle': {'size': 0x68, 'fields': []}}
    names = ['unit%d' % k for k in range(len(units))]
    order = (['chooser'] if chooser_in_list else []) + names
    if order:
        records['battle']['fields'].append([0x58, 'ptr', {'record': order[0]}])
    unit_type, side, column, row = chooser
    records['chooser'] = {'size': 0x38, 'fields': [[0x4, 'u32', unit_type], [0x18, 'u8', side], [0x19, 'i8', column],
                                                   [0x1a, 'i8', row], [0x17, 'u8', 1],
                                                   [0x9, 'u8', random.choice([0, 2, 18])]]}
    # the chooser's old unit target (read by the Mind Control and Mind Blast values of a type 15 chooser)
    if names and random.random() < 0.6:
        records['chooser']['fields'].append([0x28, 'ptr', {'record': random.choice(names)}])
    for k, (t, alive, s, c, r, damage, target) in enumerate(units):
        fields = [[0x4, 'u32', t], [0x17, 'u8', alive], [0x18, 'u8', s], [0x19, 'i8', c], [0x1a, 'i8', r],
                  [0x1e, 'u16', damage & 0xffff], [0x16, 'u8', random.choice([0, 0, 0, 1])]]
        if target == 'chooser':
            fields.append([0x28, 'ptr', {'record': 'chooser'}])
        elif target is not None:
            fields.append([0x28, 'ptr', {'record': names[target]}])
        records[names[k]] = {'size': 0x38, 'fields': fields}
    for k, name in enumerate(order):
        if k + 1 < len(order):
            records[name]['fields'].append([0x30, 'ptr', {'record': order[k + 1]}])
    globals_ = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}], [SHARE_LEVEL, 'u32', share],
                [TARGET_DISTANCE, 'u32', random.getrandbits(32)]]
    for t, value in (ranges or {}).items():
        globals_.append([UNIT_TABLE_RANGE + t * 24, 'i8', value])
    if fort_defense is not None:
        globals_.append([FORT_DEFENSE_ROW, 'i16', fort_defense])
    return {'arguments': {'chooser': {'record': 'chooser'}, 'in_range_only': in_range_only},
            'globals': globals_, 'records': records}


def random_units(random, count, fort_share=0.6):
    units = []
    for _ in range(count):
        t = random.choice([19, 20, 21]) if random.random() < fort_share else random.randrange(1, 25)
        units.append((t, random.choice([1, 1, 1, 0]), random.randrange(3), random.randrange(-2, 29),
                      random.randrange(-2, 20), random.choice([0, 0, random.randrange(0, 60), -5]), None))
    for k in range(count):
        if random.random() < 0.4:
            t, a, s, c, r, d, _ = units[k]
            units[k] = (t, a, s, c, r, d, random.choice(['chooser', random.randrange(count)]))
    return units


def cases(random, runs):
    c = case(random, (1, 0, 5, 5), [], 0)
    c['note'] = 'no battle units but the chooser: -1, target 0'
    yield c
    c = case(random, (1, 0, 5, 5), [], 0, chooser_in_list=False)
    c['note'] = 'empty battle list'
    yield c
    forts = [(19, 1, 1, 8, 5, 0, None), (20, 1, 1, 2, 5, 0, None), (21, 1, 1, 5, 8, 0, None), (19, 1, 1, 5, 2, 0, None)]
    c = case(random, (1, 0, 5, 5), forts, 0)
    c['note'] = 'four forts at equal distance 9: the tie goes to the least defense left'
    yield c
    forts2 = [(19, 1, 1, 8, 5, 3, None), (19, 1, 1, 2, 5, 3, None), (19, 1, 1, 5, 8, 0, None)]
    c = case(random, (1, 0, 5, 5), forts2, 0)
    c['note'] = 'equal distance and equal defense left: the second fort wins the first tie (left from -1)'
    yield c
    c = case(random, (1, 0, 5, 5), [(19, 1, 1, 8, 5, 100, None), (19, 1, 1, 2, 5, 0, None)], 0)
    c['note'] = 'equal distance, the first fort damaged past its defense (negative defense left, unsigned large)'
    yield c
    c = case(random, (1, 0, 5, 5), [(19, 1, 0, 6, 5, 0, None), (19, 0, 1, 6, 5, 0, None), (1, 1, 1, 6, 5, 0, None)], 0)
    c['note'] = 'own fort, destroyed fort and a non-fort: none chosen'
    yield c
    for distance_column, ranges in ((8, None), (9, None), (5, {1: 4}), (7, {1: 4}), (5, {1: -3})):
        c = case(random, (1, 0, 5, 5), [(20, 1, 1, distance_column, 5, 0, None)], 1, ranges=ranges)
        c['note'] = 'in range only: fort %d columns away, range table %s' % (distance_column - 5, ranges)
        yield c
    for share in (0, 1, 2):
        units = [(19, 1, 1, 9, 5, 0, None), (20, 1, 1, 6, 5, 0, None), (16, 1, 0, 0, 0, 0, 1), (17, 1, 0, 0, 0, 0, 1),
                 (1, 1, 0, 0, 0, 0, 1)]
        c = case(random, (16, 0, 5, 5), units, 0, share=share)
        c['note'] = 'warhead chooser: the near fort held by two warheads, share level %d' % share
        yield c
    c = case(random, (1, 0, 127, 127), [(19, 1, 1, -128, -128, 0, None), (19, 1, 1, 0, 0, 0, None)], 0)
    c['note'] = 'far apart columns and rows (127 against -128)'
    yield c
    c = case(random, (1, 0, 5, 5), [(19, 1, 1, 5, 5, 0, None)], 1)
    c['note'] = 'fort on the chooser\'s cell: distance 0'
    yield c
    for _ in range(runs):
        units = random_units(random, random.randrange(0, 9))
        chooser = (random.choice([random.randrange(1, 25), 16, 17, 18, 15]), random.randrange(3),
                   random.randrange(-1, 28), random.randrange(-1, 19))
        ranges = {chooser[0]: random.randrange(-1, 30)} if random.random() < 0.3 else None
        yield case(random, chooser, units, random.choice([0, 1, 0x100]), share=random.randrange(0, 3),
                   chooser_in_list=random.random() < 0.8, ranges=ranges,
                   fort_defense=random.choice([None, None, random.randrange(-10, 20)]))
