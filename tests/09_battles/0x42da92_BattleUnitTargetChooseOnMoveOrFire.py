# Formula of 0x42da92 BattleUnitTargetChooseOnMoveOrFire, from
# rewrite\pseudocode\09_battles\0x42da92_BattleUnitTargetChooseOnMoveOrFire.md
# Stubbed on both sides (calls and arguments logged and compared), answers None: the sound and view routines
# BattleExplosionMake 0x45254c, SpriteStateSetAndScriptRestart 0x4218ad, SoundEffectBattleUnitDeath 0x452b50,
# SpriteFreeWithAttachedSprites 0x421841, SoundEffectBattleJuggernautBuildingHit 0x452a38 and
# SoundEffectJuggernautLoopStart 0x45287b (reached through 0x42d7ae, 0x42d619 and 0x42cf85).
# DebugLogMessageWrite 0x430287: answer 0.
# Real code on both sides: 0x42d7ae, 0x424132, 0x42d619, 0x42d423, 0x423f6e, 0x423d6c, 0x423c2d and all their
# callees (0x42cefa, 0x42cf85, 0x42d137, 0x42d26d, 0x42d2c0, 0x42d319, 0x42d5e0, 0x42b876, 0x428c4a, 0x428bea,
# 0x428b39, 0x45f34c, the race values).
# 0x42d423, 0x42d7ae and 0x42d619 keep the stack locals that 0x42cefa writes at scratch places at the bottom of
# the machine's stack; IGNORE_WRITES leaves the stack out of the comparison (the exe's stack bytes are never
# compared).
ADDRESS = 0x42da92
KEEP = 16
STUBS = {0x45254c: None, 0x4218ad: None, 0x452b50: None, 0x421841: None, 0x452a38: None, 0x45287b: None,
         0x430287: 0}
IGNORE_WRITES = [(0x0FE00000, 0x100000)]
CURRENT_BATTLE = 0x4d10c4
REPLAY = 0x478f44
SHARE_LEVEL = 0x4bfdc8
TARGET_DISTANCE = 0x4d1868
BATTLE_SEED = 0x4d1864
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
UNIT_TABLE_CLASS = 0x49854b
UNIT_TABLE_RANGE = 0x498557
USED_HEAD = 0x4bf918
FREE_HEAD = 0x4bf914
PLAYER_RACE = 0x4ed50e              # i8, player records + 2 race (0x25e-byte records)
JUGGERNAUT_ROW = 0x4b8788           # i16, race table row 28 Juggernaut switch, word per race


def formula(m, unit, in_range_only):
    is_warhead = 1 if m.i8(u32(UNIT_TABLE_CLASS + m.u32(unit + 0x4) * 24)) == 9 else 0   # 0x42da9e-0x42dab2
    if is_warhead != 0:                                                      # 0x42dab5-0x42dab7
        m.call(0x42d7ae, unit, site=0x42daba)                                # 0x42dab9-0x42daba
        return None                                                          # 0x42dabf
    if m.call(0x424132, unit, site=0x42dac5) != 0:                           # 0x42dac4-0x42dacc
        m.call(0x42d619, unit, in_range_only, site=0x42dad2)                 # 0x42dace-0x42dad2
        return None                                                          # 0x42dad7
    best_target = 0                                                          # 0x42dadc-0x42dade
    best_distance = 0xffffffff                                               # 0x42dae1
    best_experience = 0                                                      # 0x42dae8-0x42daea
    best_score = 0                                                           # 0x42daed-0x42daef
    last_draw = 0                                                            # 0x42daf2-0x42daf4
    side = m.u8(unit + 0x18)                                                 # 0x42daf7-0x42daf9
    battle = m.u32(CURRENT_BATTLE)                                           # 0x42dafc
    is_defender = 1 if side == m.i16(battle + 0x6) else 0                    # 0x42db02-0x42db0b
    if is_defender != 0 or m.u8(unit + 0x9) == 3:                            # 0x42db0e-0x42db16
        m.set_u32(unit + 0x2c, 0)                                            # 0x42db18-0x42db1a
    else:
        m.set_u32(unit + 0x28, 0)                                            # 0x42db1f-0x42db21
        best_distance = u32(m.call(0x42d423, unit, in_range_only, site=0x42db28))   # 0x42db24-0x42db2d
        if m.u8(unit + 0x9) == 0x12 and m.u32(unit + 0x28) != 0:             # 0x42db30-0x42db3a
            m.set_u32(TARGET_DISTANCE, best_distance)                        # 0x42db3c-0x42db3f
            return None                                                      # 0x42db44
        if m.u8(unit + 0x9) >= 4 and m.u32(unit + 0x2c) != 0:                # 0x42db49-0x42db53
            m.set_u32(unit + 0x28, 0)                                        # 0x42db55-0x42db57
            m.set_u32(TARGET_DISTANCE, best_distance)                        # 0x42db5a-0x42db5d
            return None                                                      # 0x42db62
    candidate = m.u32(m.u32(CURRENT_BATTLE) + 0x58)                          # 0x42db67-0x42db6c
    if candidate != 0:                                                       # 0x42db6f-0x42db71
        while True:
            score = 0                                                        # 0x42db77
            if m.u8(candidate + 0x17) != 0 and m.u8(candidate + 0x18) != m.u8(unit + 0x18):   # 0x42db79-0x42db89
                m.set_u32(unit + 0x28, candidate)                            # 0x42db8f
                candidate_row = m.i8(candidate + 0x1a)                       # 0x42db92-0x42db96
                candidate_column = m.i8(candidate + 0x19)                    # 0x42db99-0x42db9d
                column_difference = i32(m.i8(unit + 0x19) - candidate_column)   # 0x42dba0-0x42dba9
                row_difference = i32(m.i8(unit + 0x1a) - candidate_row)      # 0x42dbac-0x42dbb3
                distance = u32(i32(column_difference * column_difference) + i32(row_difference * row_difference))   # 0x42dbb6-0x42dbc5
                if in_range_only == 0 or i32(m.call(0x423f6e, unit, site=0x42dbcf)) >= i32(distance):   # 0x42dbc8-0x42dbd7
                    if i32(distance) <= 2:                                   # 0x42dbdd-0x42dbe1
                        score = u32(score + 0x100)                           # 0x42dbe3
                    if m.u32(candidate + 0x28) == unit:                      # 0x42dbe9-0x42dbec
                        score = u32(score + 0x80)                            # 0x42dbee
                    if distance <= best_distance:                            # 0x42dbf4-0x42dbfa
                        score = u32(score + 0x40)                            # 0x42dbfc
                        if distance < best_distance:                         # 0x42dbff-0x42dc05
                            best_distance = distance                         # 0x42dc07-0x42dc0a
                            best_score = best_score & 0xffffffbf             # 0x42dc0d
                    defense_left = i32(m.call(0x423d6c, candidate, site=0x42dc12) - m.i16(candidate + 0x1e))   # 0x42dc11-0x42dc1d
                    if defense_left <= i32(m.call(0x423c2d, unit, site=0x42dc1f)):   # 0x42dc1e-0x42dc27
                        score = u32(score + 0x20)                            # 0x42dc29
                    if m.u32(candidate + 0x2c) != 0:                         # 0x42dc2c-0x42dc30
                        score = u32(score + 0x10)                            # 0x42dc32
                    if m.i16(candidate + 0x1e) > 0:                          # 0x42dc35-0x42dc3a
                        score = u32(score + 8)                               # 0x42dc3c
                    if m.u32(candidate + 0x4) == 6:                          # 0x42dc3f-0x42dc43
                        score = u32(score + 4)                               # 0x42dc45
                    if u32(m.i16(candidate + 0xa)) >= best_experience:       # 0x42dc48-0x42dc4f
                        score = u32(score + 2)                               # 0x42dc51
                        if u32(m.i16(candidate + 0xa)) > best_experience:    # 0x42dc54-0x42dc5b
                            best_experience = u32(m.i16(candidate + 0xa))    # 0x42dc5d-0x42dc61
                            best_score = best_score & 0xfffffffd             # 0x42dc64
                    if score == best_score and distance < best_distance:     # 0x42dc68-0x42dc73
                        m.set_u32(BATTLE_SEED, u32(m.u32(BATTLE_SEED) * 0x41c64e6d + 0x3039))   # 0x42dc75-0x42dc84
                        draw = (m.u32(BATTLE_SEED) >> 16) % 0xffffffff       # 0x42dc89-0x42dc98
                        while draw == last_draw:                             # 0x42dc9a-0x42dc9d, 0x42dcc4-0x42dcc7
                            m.set_u32(BATTLE_SEED, u32(m.u32(BATTLE_SEED) * 0x41c64e6d + 0x3039))   # 0x42dc9f-0x42dcae
                            draw = (m.u32(BATTLE_SEED) >> 16) % 0xffffffff   # 0x42dcb3-0x42dcc2
                        if draw > last_draw:                                 # 0x42dcc9-0x42dccc
                            score = u32(score + 1)                           # 0x42dcce
                        last_draw = draw                                     # 0x42dccf
                    if score > best_score:                                   # 0x42dcd2-0x42dcd5
                        best_target = candidate                              # 0x42dcd7
                        best_score = score                                   # 0x42dcda
                        best_distance = distance                             # 0x42dcdd-0x42dce0
                        best_experience = u32(m.i16(candidate + 0xa))        # 0x42dce3-0x42dce7
            candidate = m.u32(candidate + 0x30)                              # 0x42dcea
            if candidate == 0:                                               # 0x42dced-0x42dcef
                break
    m.set_u32(unit + 0x28, best_target)                                      # 0x42dcf5-0x42dcf8
    m.set_u32(TARGET_DISTANCE, best_distance)                                # 0x42dcfb-0x42dcfe
    return None                                                              # 0x42dd03-0x42dd09


def case(random, chooser, units, buildings, in_range_only, defender=1, replay=0, place=0, juggernaut=None,
         building_target=None, ranges=None):
    """chooser: (type, order, side, column, row, experience). units: list of (type, alive, side, column, row,
    damage, experience, unit target ('chooser', index or None), building target index or None, order).
    juggernaut: None, else the race-table Juggernaut value for race 1 (every player is set to race 1)."""
    square = random.randrange(36)
    records = {'battle': {'size': 0x68, 'fields': [[0x6, 'i16', defender]]},
               'pad': {'size': 0x100},
               'territory': {'size': 0x6ce, 'fields': [[0x154 + square * 32, 'ptr', {'record': 'brec'}]]},
               'brec': {'size': 0x114, 'fields': [[0x4, 'i8', random.randrange(1, 35)], [0x7, 'i8', square]]},
               'free0': {'size': 0x114, 'fields': []},
               'sprite': {'size': 0x40, 'fields': [[0x2c, 'u16', random.choice([0, 1])]]}}
    records['battle']['fields'].append([0x2, 'ptr', {'record': 'territory'}])
    unames = ['unit%d' % k for k in range(len(units))]
    order = list(unames)
    order.insert(min(place, len(order)), 'chooser')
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
    t, corder, side, column, row, experience = chooser
    cfields = [[0x0, 'ptr', {'record': 'brec'}], [0x4, 'u32', t], [0x9, 'u8', corder], [0xa, 'u16', experience],
               [0x17, 'u8', 1], [0x18, 'u8', side], [0x19, 'i8', column], [0x1a, 'i8', row], [0x1b, 'i8', column],
               [0x1c, 'i8', row], [0x24, 'ptr', {'record': 'sprite'}]]
    if unames and random.random() < 0.5:
        cfields.append([0x28, 'ptr', {'record': random.choice(unames)}])
    if building_target is not None and bnames:
        cfields.append([0x2c, 'ptr', {'record': bnames[building_target % len(bnames)]}])
    records['chooser'] = {'size': 0x38, 'fields': cfields}
    for k, (ut, alive, s, c, r, damage, exp, utarget, btarget, uorder) in enumerate(units):
        fields = [[0x0, 'ptr', {'record': 'brec'}], [0x4, 'u32', ut], [0x9, 'u8', uorder], [0xa, 'u16', exp & 0xffff],
                  [0x17, 'u8', alive], [0x18, 'u8', s], [0x19, 'i8', c], [0x1a, 'i8', r], [0x1b, 'i8', c],
                  [0x1c, 'i8', r], [0x1e, 'u16', damage & 0xffff]]
        if utarget == 'chooser':
            fields.append([0x28, 'ptr', {'record': 'chooser'}])
        elif utarget is not None:
            fields.append([0x28, 'ptr', {'record': unames[utarget]}])
        if btarget is not None and bnames:
            fields.append([0x2c, 'ptr', {'record': bnames[btarget % len(bnames)]}])
        records[unames[k]] = {'size': 0x38, 'fields': fields}
    for k, name in enumerate(order):
        if k + 1 < len(order):
            records[name]['fields'].append([0x30, 'ptr', {'record': order[k + 1]}])
    globals_ = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}], [REPLAY, 'u32', replay],
                [SHARE_LEVEL, 'u32', random.randrange(3)], [TARGET_DISTANCE, 'u32', random.getrandbits(32)],
                [BATTLE_SEED, 'u32', random.getrandbits(32)],
                [ATTACKERS_ALIVE, 'u32', 10], [DEFENDERS_ALIVE, 'u32', 10],
                [USED_HEAD, 'ptr', {'record': 'brec'}], [FREE_HEAD, 'ptr', {'record': 'free0'}]]
    if juggernaut is not None:
        globals_ += [[PLAYER_RACE + p * 0x25e, 'i8', 1] for p in range(4)]
        globals_.append([JUGGERNAUT_ROW + 2, 'i16', juggernaut])
    for ut, value in (ranges or {}).items():
        globals_.append([UNIT_TABLE_RANGE + ut * 24, 'i8', value])
    return {'arguments': {'unit': {'record': 'chooser'}, 'in_range_only': in_range_only},
            'globals': globals_, 'records': records}


def U(t, s, c, r, damage=0, exp=0, target=None, btarget=None, alive=1, order=0):
    return (t, alive, s, c, r, damage, exp, target, btarget, order)


def random_units(random, count, buildings):
    out = []
    for _ in range(count):
        out.append(U(random.choice([random.randrange(1, 25), 6, 1, 2, 19, 16]), random.randrange(3),
                     random.randrange(0, 27), random.randrange(0, 18),
                     damage=random.choice([0, 0, random.randrange(-3, 40)]),
                     exp=random.choice([0, random.randrange(0, 3000), 0x56ce, 0x8000 + random.randrange(100)]),
                     target=random.choice([None, None, 'chooser', random.randrange(count)]),
                     btarget=random.choice([None, None, random.randrange(max(1, buildings))]),
                     alive=random.choice([1, 1, 1, 0]), order=random.choice([0, 0, 2, 3, 4])))
    return out


def cases(random, runs):
    farm = [(4, 2, 2, 0, 10)]
    enemies = [U(1, 1, 10, 5), U(2, 1, 6, 6, damage=3), U(6, 1, 12, 9, exp=50), U(3, 1, 7, 5, target='chooser')]
    # defender (side 1 = defending player 1): no building target, unit search only
    for in_range in (0, 1):
        c = case(random, (1, 0, 1, 7, 6, 0), [U(1, 0, 6, 6), U(2, 0, 9, 9, damage=2), U(6, 0, 20, 10, exp=5)],
                 farm, in_range, defender=1)
        c['note'] = 'defender, in range only %d: the scored unit search' % in_range
        yield c
    c = case(random, (1, 3, 0, 7, 6, 0), enemies, farm, 0)
    c['note'] = 'attacker on Attack Units Only: no building search'
    yield c
    c = case(random, (1, 0, 0, 7, 6, 0), enemies, farm, 0)
    c['note'] = 'attacker on order 0: building distance, then the unit search from it'
    yield c
    c = case(random, (1, 4, 0, 7, 6, 0), enemies, farm, 0)
    c['note'] = 'attacker on Attack Buildings with a building: ends the choice'
    yield c
    c = case(random, (1, 4, 0, 7, 6, 0), enemies, [], 0)
    c['note'] = 'attacker on Attack Buildings without buildings: the unit search'
    yield c
    c = case(random, (1, 0x12, 0, 7, 6, 0), enemies + [U(19, 1, 15, 6)], farm, 0)
    c['note'] = 'Attack Forts with an enemy fort: ends with the fort\'s distance'
    yield c
    c = case(random, (1, 0x12, 0, 7, 6, 0), enemies, farm, 0)
    c['note'] = 'Attack Forts without a fort: the building found ends the choice'
    yield c
    c = case(random, (1, 0, 1, 7, 6, 0), [U(1, 0, 7, 7, exp=-1 & 0xffff), U(1, 0, 7, 5, exp=10)], [], 0, defender=1)
    c['note'] = 'experience -1 read signed, compared unsigned'
    yield c
    c = case(random, (1, 0, 1, 7, 6, 0), [U(1, 1, 7, 7)], [], 0, defender=1)
    c['note'] = 'defender with no enemies: no target, distance -1'
    yield c
    c = case(random, (1, 0, 1, 7, 6, 0), [], [], 0, defender=1)
    c['note'] = 'the chooser alone'
    yield c
    # warhead and Juggernaut hand-offs
    c = case(random, (16, 0, 0, 127, 5, 0), enemies, farm, 0)
    c['note'] = 'a warhead: the warhead choice 0x42d7ae'
    yield c
    for jugger, note in ((1, 'Juggernaut applies'), (0, 'Juggernaut switch 0 for the race')):
        c = case(random, (1, 2, 0, 7, 6, 0), enemies, farm, 1, juggernaut=jugger)
        c['note'] = 'infantry on order 2: %s' % note
        yield c
    c = case(random, (1, 2, 0, 7, 6, 0), enemies, [], 0, juggernaut=1)
    c['note'] = 'Juggernaut with no buildings: back here as order 4'
    yield c
    for _ in range(runs):
        buildings = []
        for _ in range(random.randrange(0, 4)):
            buildings.append((random.choice([random.randrange(1, 35), 4, 10, 31]), random.randrange(0, 26),
                              random.randrange(0, 17), random.choice([0, random.randrange(0, 30)]),
                              random.choice([random.randrange(0, 40), 10])))
        count = random.randrange(0, 7)
        units = random_units(random, count, len(buildings))
        t = random.choice([random.randrange(1, 25), 1, 2, 16, 15])
        chooser = (t, random.choice([0, 2, 3, 4, 5, 6, 0x12, random.randrange(256)]), random.randrange(3),
                   random.choice([random.randrange(0, 27), 127]) if t == 16 else random.randrange(0, 27),
                   random.randrange(0, 18), random.choice([0, 0x56ce, random.randrange(3000)]))
        ranges = {t: random.randrange(-1, 40)} if random.random() < 0.3 else None
        yield case(random, chooser, units, buildings, random.choice([0, 1]), defender=random.choice([0, 1, 2, -1]),
                   replay=random.choice([0, 1]), place=random.randrange(count + 1),
                   juggernaut=random.choice([None, None, 1, 0]),
                   building_target=random.choice([None, None, 0, 1]), ranges=ranges)
