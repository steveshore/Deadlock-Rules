# Formula of 0x42d7ae BattleWarheadTargetChoiceAndDetonation, from
# rewrite\pseudocode\09_battles\0x42d7ae_BattleWarheadTargetChoiceAndDetonation.md
# Stubbed on both sides (calls and arguments logged and compared), answers None: BattleExplosionMake
# 0x45254c, SpriteStateSetAndScriptRestart 0x4218ad, and through 0x42cf85 SoundEffectBattleUnitDeath 0x452b50 and
# SpriteFreeWithAttachedSprites 0x421841 (sound and view routines). DebugLogMessageWrite 0x430287: answer 0.
# Real code on both sides: 0x42cefa, 0x42cf85, 0x423c2d, 0x42d137, 0x42d423, 0x42d26d, 0x423d6c and their callees
# (0x42d319, 0x42d2c0, 0x423f6e, 0x42b876, 0x428c4a, 0x428bea, 0x428b39, 0x45f34c, the race values).
# The stack locals target_column [ebp-0x4] and target_row [ebp-0x8], written by 0x42cefa through its out pointers,
# are kept at scratch places at the bottom of the machine's stack; IGNORE_WRITES leaves the stack out of the
# comparison (the exe's stack bytes are never compared). 0x42d423 keeps its own locals there too.
ADDRESS = 0x42d7ae
KEEP = 14
STUBS = {0x45254c: None, 0x4218ad: None, 0x452b50: None, 0x421841: None, 0x430287: 0}
TARGET_COLUMN = 0x0FE00020
TARGET_ROW = 0x0FE00024
IGNORE_WRITES = [(0x0FE00000, 0x100000)]
CURRENT_BATTLE = 0x4d10c4
REPLAY = 0x478f44
SHARE_LEVEL = 0x4bfdc8
TARGET_DISTANCE = 0x4d1868
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
UNIT_TABLE_CLASS = 0x49854b
UNIT_TABLE_MOVE = 0x498551
USED_HEAD = 0x4bf918
FREE_HEAD = 0x4bf914


def formula(m, warhead):
    if m.u32(warhead + 0x28) != 0 or m.u32(warhead + 0x2c) != 0 or m.i8(warhead + 0x19) != 127:   # 0x42d7ba-0x42d7cd
        if m.u32(warhead + 0x28) != 0:                                       # 0x42d7d3-0x42d7d7
            target_column = m.i8(m.u32(warhead + 0x28) + 0x19)               # 0x42d7d9-0x42d7e0
            target_row = m.i8(m.u32(warhead + 0x28) + 0x1a)                  # 0x42d7e3-0x42d7ed
        elif m.u32(warhead + 0x2c) != 0:                                     # 0x42d7ef-0x42d7f3
            m.call(0x42cefa, m.u32(warhead + 0x2c), m.i8(warhead + 0x19), m.i8(warhead + 0x1a),
                   TARGET_COLUMN, TARGET_ROW, site=0x42d80a)                 # 0x42d7f5-0x42d80f
            target_column = m.i32(TARGET_COLUMN)
            target_row = m.i32(TARGET_ROW)
        else:
            target_column = 9                                                # 0x42d811
            target_row = m.i8(warhead + 0x1a)                                # 0x42d818-0x42d81c
        if m.i8(warhead + 0x19) == 127:                                      # 0x42d81f-0x42d826
            m.set_u8(warhead + 0x19, 32)                                     # 0x42d828
            m.set_u8(warhead + 0x1a, target_row & 0xff)                      # 0x42d82c-0x42d82f
        if m.i8(warhead + 0x19) <= target_column:                            # 0x42d832-0x42d839
            m.call(0x42cf85, warhead, 127, 0, site=0x42d844)                 # 0x42d83f-0x42d844
            attack = i32(m.call(0x423c2d, warhead, site=0x42d84a))           # 0x42d849-0x42d84f
            if m.u32(warhead + 0x28) != 0:                                   # 0x42d852-0x42d856
                m.call(0x42cf85, m.u32(warhead + 0x28), attack, 0, site=0x42d860)   # 0x42d858-0x42d865
            elif m.u32(warhead + 0x2c) != 0:                                 # 0x42d867-0x42d86b
                m.call(0x42d137, m.u32(warhead + 0x2c), attack, site=0x42d873)      # 0x42d86d-0x42d873
            splash = quotient(attack, 2)                                     # 0x42d878-0x42d883
            unit = m.u32(m.u32(CURRENT_BATTLE) + 0x58)                       # 0x42d886-0x42d88b
            while unit != 0:                                                 # 0x42d88e-0x42d890, 0x42d8f2-0x42d8f4
                if m.u16(warhead + 0xa) == 0x56ce:                           # 0x42d892-0x42d898
                    m.call(0x42cf85, unit, 42, 0, site=0x42d89f)             # 0x42d89a-0x42d8a4
                elif unit != warhead and unit != m.u32(warhead + 0x28):      # 0x42d8a6-0x42d8ad
                    if i32(abs(i32(m.i8(unit + 0x19) - target_column)) - 1) <= 0:       # 0x42d8af-0x42d8be
                        if i32(abs(i32(m.i8(unit + 0x1a) - target_row)) - 1) <= 0:      # 0x42d8c0-0x42d8cf
                            if m.i8(u32(UNIT_TABLE_MOVE + m.u32(unit + 0x4) * 24)) != 3:   # 0x42d8d1-0x42d8e2
                                m.call(0x42cf85, unit, splash, 0, site=0x42d8ea)    # 0x42d8e4-0x42d8ea
                unit = m.u32(unit + 0x30)                                    # 0x42d8ef
            if m.u32(REPLAY) != 0:                                           # 0x42d8f6-0x42d8fd
                row = i32(target_row - 1)                                    # 0x42d903-0x42d906
                while row <= i32(target_row + 1):                            # 0x42d907, 0x42d92f-0x42d935
                    column = i32(target_column - 1)                          # 0x42d909-0x42d90c
                    while column <= i32(target_column + 1):                  # 0x42d90d, 0x42d926-0x42d92c
                        kind = 0                                             # 0x42d90f
                        if row == target_row:                                # 0x42d911-0x42d916
                            kind += 1
                        if column == target_column:                          # 0x42d917-0x42d91c
                            kind += 1
                        m.call(0x45254c, column, row, kind, site=0x42d920)   # 0x42d91d-0x42d920
                        column = i32(column + 1)                             # 0x42d925
                    row = i32(row + 1)                                       # 0x42d92e
            return None                                                      # 0x42d937
        if m.u32(REPLAY) != 0:                                               # 0x42d93c-0x42d943
            near_row = target_row                                            # 0x42d945-0x42d948
            near_column = target_column                                      # 0x42d94b-0x42d94e
            flier = warhead                                                  # 0x42d951
            column_difference = i32(m.i8(flier + 0x19) - near_column)        # 0x42d953-0x42d957
            row_difference = i32(m.i8(flier + 0x1a) - near_row)              # 0x42d95a-0x42d95e
            distance_squared = i32(i32(column_difference * column_difference) + i32(row_difference * row_difference))   # 0x42d961-0x42d96a
            if (distance_squared <= 16 and m.u32(warhead + 0x24) != 0 and
                    m.u16(m.u32(warhead + 0x24) + 0x2c) == 0):               # 0x42d96c-0x42d97f
                m.call(0x4218ad, m.u32(warhead + 0x24), 1, 1, site=0x42d988) # 0x42d981-0x42d988
        m.set_u32(TARGET_DISTANCE, 9999)                                     # 0x42d98d
        return None                                                          # 0x42d997
    if m.u16(warhead + 0xa) == 0x56ce:                                       # 0x42d99c-0x42d9a2
        m.set_u32(TARGET_DISTANCE, 9999)                                     # 0x42d9a4
        m.set_u8(warhead + 0x19, 32)                                         # 0x42d9ae
        return None                                                          # 0x42d9b2
    warhead_count = 0                                                        # 0x42d9b7-0x42d9b9
    counted = m.u32(m.u32(CURRENT_BATTLE) + 0x58)                            # 0x42d9bc-0x42d9c1
    while counted != 0:                                                      # 0x42d9c4-0x42d9c6, 0x42d9e9-0x42d9eb
        if m.i8(u32(UNIT_TABLE_CLASS + m.u32(counted + 0x4) * 24)) == 9:     # 0x42d9c8-0x42d9e1
            warhead_count += 1                                               # 0x42d9e3
        counted = m.u32(counted + 0x30)                                      # 0x42d9e6
    m.set_u32(SHARE_LEVEL, 0)                                                # 0x42d9ed-0x42d9f4
    while m.u32(SHARE_LEVEL) < warhead_count:                                # 0x42da6d-0x42da75
        if m.u8(warhead + 0x9) != 3:                                         # 0x42d9f6-0x42d9fa
            if u32(m.call(0x42d423, warhead, 0, site=0x42d9ff)) != 0xffffffff:   # 0x42d9fc-0x42da05
                m.set_u32(TARGET_DISTANCE, 9999)                             # 0x42da07
                return None                                                  # 0x42da11
        best_defense_left = 0                                                # 0x42da13
        candidate = m.u32(m.u32(CURRENT_BATTLE) + 0x58)                      # 0x42da15-0x42da1a
        while candidate != 0:                                                # 0x42da1d-0x42da1f, 0x42da51-0x42da53
            if m.u8(candidate + 0x17) != 0 and m.u8(candidate + 0x18) != m.u8(warhead + 0x18):   # 0x42da21-0x42da2d
                if m.call(0x42d26d, candidate, site=0x42da30) == 0:          # 0x42da2f-0x42da37
                    defense_left = i32(m.call(0x423d6c, candidate, site=0x42da3a) - m.i16(candidate + 0x1e))   # 0x42da39-0x42da43
                    if best_defense_left < defense_left:                     # 0x42da45-0x42da47
                        m.set_u32(warhead + 0x28, candidate)                 # 0x42da49
                        best_defense_left = defense_left                     # 0x42da4c
            candidate = m.u32(candidate + 0x30)                              # 0x42da4e
        if m.u32(warhead + 0x28) != 0:                                       # 0x42da55-0x42da59
            m.set_u32(TARGET_DISTANCE, 9999)                                 # 0x42da5b
            return None                                                      # 0x42da65
        m.set_u32(SHARE_LEVEL, m.u32(SHARE_LEVEL) + 1)                       # 0x42da67
    m.set_u8(warhead + 0x19, 32)                                             # 0x42da7b
    m.set_u32(TARGET_DISTANCE, 9999)                                         # 0x42da7f
    return None


def case(random, warhead, units, buildings, replay=0, place=0, target=None, building_target=None, square=None):
    """warhead: (type, order, experience, side, column, row, sprite state or None). units: list of (type, alive,
    side, column, row, damage, unit target index or None, building target index or None). target: index of the
    warhead's unit target in units; building_target: index in buildings. place: the warhead's place in the list."""
    if square is None:
        square = random.randrange(36)
    records = {'battle': {'size': 0x68, 'fields': [[0x6, 'i16', random.randrange(3)]]},
               'pad': {'size': 0x100},
               'territory': {'size': 0x6ce, 'fields': [[0x154 + square * 32, 'ptr', {'record': 'brec'}]]},
               'brec': {'size': 0x114, 'fields': [[0x4, 'i8', random.randrange(1, 35)], [0x7, 'i8', square]]},
               'free0': {'size': 0x114, 'fields': []},
               'sprite': {'size': 0x40, 'fields': []}}
    records['battle']['fields'].append([0x2, 'ptr', {'record': 'territory'}])
    unames = ['unit%d' % k for k in range(len(units))]
    order = list(unames)
    order.insert(min(place, len(order)), 'warhead')
    records['battle']['fields'].append([0x58, 'ptr', {'record': order[0]}])
    bnames = ['building%d' % k for k in range(len(buildings))]
    if bnames:
        records['battle']['fields'].append([0x60, 'ptr', {'record': bnames[0]}])
    for k, (bt, c, r, damage, hp) in enumerate(buildings):
        fields = [[0x0, 'ptr', {'record': 'brec'}], [0x4, 'i16', bt], [0x6, 'u8', c], [0x7, 'u8', r],
                  [0x8, 'u16', damage & 0xffff], [0xe, 'i16', hp]]
        if k + 1 < len(buildings):
            fields.append([0x10, 'ptr', {'record': bnames[k + 1]}])
        records[bnames[k]] = {'size': 0x14, 'fields': fields}
    wt, worder, experience, side, column, row, state = warhead
    wfields = [[0x4, 'u32', wt], [0x9, 'u8', worder], [0xa, 'u16', experience], [0x17, 'u8', 1], [0x18, 'u8', side],
               [0x19, 'i8', column], [0x1a, 'i8', row], [0x1b, 'i8', column], [0x1c, 'i8', row],
               [0x1e, 'u16', random.choice([0, 0, 3])]]
    if state is not None:
        wfields.append([0x24, 'ptr', {'record': 'sprite'}])
        records['sprite']['fields'].append([0x2c, 'u16', state])
    if target is not None:
        wfields.append([0x28, 'ptr', {'record': unames[target]}])
    if building_target is not None:
        wfields.append([0x2c, 'ptr', {'record': bnames[building_target]}])
    records['warhead'] = {'size': 0x38, 'fields': wfields}
    for k, (ut, alive, s, c, r, damage, utarget, btarget) in enumerate(units):
        fields = [[0x0, 'ptr', {'record': 'brec'}], [0x4, 'u32', ut], [0x17, 'u8', alive], [0x18, 'u8', s],
                  [0x19, 'i8', c], [0x1a, 'i8', r], [0x1b, 'i8', c], [0x1c, 'i8', r], [0x1e, 'u16', damage & 0xffff]]
        if utarget == 'warhead':
            fields.append([0x28, 'ptr', {'record': 'warhead'}])
        elif utarget is not None:
            fields.append([0x28, 'ptr', {'record': unames[utarget]}])
        if btarget is not None and bnames:
            fields.append([0x2c, 'ptr', {'record': bnames[btarget % len(bnames)]}])
        records[unames[k]] = {'size': 0x38, 'fields': fields}
    for k, name in enumerate(order):
        if k + 1 < len(order):
            records[name]['fields'].append([0x30, 'ptr', {'record': order[k + 1]}])
    globals_ = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}], [REPLAY, 'u32', replay],
                [SHARE_LEVEL, 'u32', random.randrange(5)], [TARGET_DISTANCE, 'u32', random.getrandbits(32)],
                [ATTACKERS_ALIVE, 'u32', 10], [DEFENDERS_ALIVE, 'u32', 10],
                [USED_HEAD, 'ptr', {'record': 'brec'}], [FREE_HEAD, 'ptr', {'record': 'free0'}]]
    return {'arguments': {'warhead': {'record': 'warhead'}}, 'globals': globals_, 'records': records}


def cases(random, runs):
    enemy = [(1, 1, 1, 10, 5, 0, None, None), (2, 1, 1, 11, 6, 0, None, None), (9, 1, 1, 10, 6, 0, None, None),
             (3, 1, 0, 9, 4, 0, None, None)]
    farm = [(4, 8, 4, 0, 10)]
    # detonation at a unit target
    for replay in (0, 1):
        c = case(random, (16, 0, 0, 0, 10, 5, None), enemy, farm, replay=replay, target=0)
        c['note'] = 'warhead on its unit target\'s column: detonation, splash to non-air units within 1, replay %d' % replay
        yield c
    c = case(random, (17, 0, 0x56ce, 0, 9, 5, None), enemy, farm, target=0)
    c['note'] = 'experience 22222 detonation: 42 to every unit'
    yield c
    for replay in (0, 1):
        c = case(random, (18, 0, 0, 0, 8, 4, None), enemy, farm, replay=replay, building_target=0)
        c['note'] = 'warhead at its building target (farm footprint): detonation, replay %d' % replay
        yield c
    c = case(random, (16, 0, 0, 0, 9, 7, None), enemy, farm)
    c['note'] = 'no target, on the field at column 9: detonation at column 9 of its row'
    yield c
    # still flying
    for state, row in ((0, 5), (0, 9), (1, 5), (None, 5)):
        c = case(random, (16, 0, 0, 0, 14, row, state), enemy, farm, replay=1, target=0)
        c['note'] = 'flying on a replay, sprite state %s, distance %d squared' % (state, 16 + (row - 5) ** 2)
        yield c
    c = case(random, (16, 0, 0, 0, 127, 0, 0), enemy, farm, replay=1, target=1)
    c['note'] = 'unit target but still at column 127: enters at column 32 on the target row'
    yield c
    c = case(random, (16, 0, 0, 0, 127, 0, 0), enemy, farm, replay=0, building_target=0)
    c['note'] = 'building target but still at column 127: enters at 32 on the footprint row'
    yield c
    # choosing
    c = case(random, (16, 0, 0x56ce, 0, 127, 3, None), enemy, farm)
    c['note'] = 'choice with experience 22222: no target, enters at column 32'
    yield c
    c = case(random, (16, 0, 0, 0, 127, 3, None), enemy, farm)
    c['note'] = 'choice: a building first'
    yield c
    c = case(random, (16, 3, 0, 0, 127, 3, None), enemy, farm)
    c['note'] = 'choice on Attack Units Only: the unit with the most defense left'
    yield c
    c = case(random, (16, 0, 0, 0, 127, 3, None), enemy, [])
    c['note'] = 'choice with no buildings: the unit with the most defense left'
    yield c
    taken = [(1, 1, 1, 10, 5, 0, None, None), (16, 1, 0, 0, 0, 0, 0, None), (17, 1, 0, 0, 0, 0, 0, None),
             (18, 1, 0, 0, 0, 0, 0, None)]
    c = case(random, (16, 3, 0, 0, 127, 3, None), taken, [])
    c['note'] = 'choice: the only enemy is held by three warheads; the share level rises to 3'
    yield c
    c = case(random, (16, 3, 0, 0, 127, 3, None), [(1, 1, 0, 1, 1, 0, None, None)], [])
    c['note'] = 'choice: nothing to target, enters at column 32 with no target'
    yield c
    c = case(random, (16, 3, 0, 0, 127, 3, None), [(1, 1, 1, 1, 1, 200, None, None)], [])
    c['note'] = 'choice: the only enemy has no defense left (not above 0)'
    yield c
    for _ in range(runs):
        count = random.randrange(0, 7)
        units = []
        for _ in range(count):
            units.append((random.choice([random.randrange(1, 25), 16, 17, 19, 9, 12]), random.choice([1, 1, 1, 0]),
                          random.randrange(3), random.randrange(0, 27), random.randrange(0, 18),
                          random.choice([0, 0, random.randrange(0, 40)]),
                          random.choice([None, None, 'warhead', random.randrange(count)]),
                          random.choice([None, None, random.randrange(4)])))
        buildings = []
        for _ in range(random.randrange(0, 4)):
            buildings.append((random.choice([random.randrange(1, 35), 4, 10, 31]), random.randrange(0, 26),
                              random.randrange(0, 17), random.choice([0, random.randrange(0, 30)]),
                              random.choice([random.randrange(0, 40), 10])))
        mode = random.choice(['choose', 'choose', 'unit', 'building', 'none'])
        target = random.randrange(count) if mode == 'unit' and count else None
        building_target = random.randrange(len(buildings)) if mode == 'building' and buildings else None
        column = 127 if mode == 'choose' or random.random() < 0.2 else random.randrange(0, 33)
        warhead = (random.choice([16, 17, 18]), random.choice([0, 3, 4, 5, 0x12]),
                   random.choice([0, 0, 0, 0x56ce, random.randrange(3000)]), random.randrange(3), column,
                   random.randrange(0, 18), random.choice([None, 0, 0, 1]))
        yield case(random, warhead, units, buildings, replay=random.choice([0, 1]), place=random.randrange(count + 1),
                   target=target, building_target=building_target)
