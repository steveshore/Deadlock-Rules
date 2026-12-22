# Formula of 0x42d619 JuggernautBuildingTargetChooseAndHit, from
# rewrite\pseudocode\09_battles\0x42d619_JuggernautBuildingTargetChooseAndHit.md
# Stubbed on both sides (calls and arguments logged and compared), answers None: the sound and view routines
# SoundEffectBattleJuggernautBuildingHit 0x452a38, SoundEffectJuggernautLoopStart 0x45287b,
# BattleExplosionMake 0x45254c, SpriteStateSetAndScriptRestart 0x4218ad, SoundEffectBattleUnitDeath 0x452b50
# and SpriteFreeWithAttachedSprites 0x421841. DebugLogMessageWrite 0x430287: answer 0.
# Real code on both sides: 0x42cefa, 0x423c2d, 0x42d137, 0x42cf85, the routine itself, 0x42d5e0, 0x42da92 and all
# their callees.
# The stack locals 0x42cefa writes through its out pointers ([ebp-0x4] and [ebp-0x8] for the building target,
# [ebp-0x18] and [ebp-0x1c] in the search) are kept at scratch places at the bottom of the machine's stack;
# IGNORE_WRITES leaves the stack out of the comparison (the exe's stack bytes are never compared).
ADDRESS = 0x42d619
KEEP = 16
STUBS = {0x452a38: None, 0x45287b: None, 0x45254c: None, 0x4218ad: None, 0x452b50: None, 0x421841: None,
         0x430287: 0}
NEAREST_COLUMN = 0x0FE00030
NEAREST_ROW = 0x0FE00034
SEARCH_COLUMN = 0x0FE00038
SEARCH_ROW = 0x0FE0003C
IGNORE_WRITES = [(0x0FE00000, 0x100000)]
CURRENT_BATTLE = 0x4d10c4
REPLAY = 0x478f44
SHARE_LEVEL = 0x4bfdc8
TARGET_DISTANCE = 0x4d1868
BATTLE_SEED = 0x4d1864
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
BUILDING_TABLE_FAMILY = 0x4979ab
USED_HEAD = 0x4bf918
FREE_HEAD = 0x4bf914
PLAYER_RACE = 0x4ed50e              # i8, player records + 2 race (0x25e-byte records)
JUGGERNAUT_ROW = 0x4b8788           # i16, race table row 28 Juggernaut switch, word per race


def formula(m, unit, firing):
    m.set_u32(unit + 0x28, 0)                                                # 0x42d624-0x42d626
    m.set_u32(TARGET_DISTANCE, 0x270f)                                       # 0x42d629
    if m.u32(unit + 0x2c) != 0:                                              # 0x42d633-0x42d637
        m.call(0x42cefa, m.u32(unit + 0x2c), m.i8(unit + 0x19), m.i8(unit + 0x1a), NEAREST_COLUMN, NEAREST_ROW,
               site=0x42d652)                                                # 0x42d63d-0x42d652
        nearest_row_copy = m.i32(NEAREST_ROW)                                # 0x42d657-0x42d660
        nearest_column_copy = m.i32(NEAREST_COLUMN)
        dx = i32(m.i8(unit + 0x19) - nearest_column_copy)                    # 0x42d663-0x42d669
        dy = i32(m.i8(unit + 0x1a) - nearest_row_copy)                       # 0x42d66c-0x42d670
        distance_squared = i32(i32(dx * dx) + i32(dy * dy))                  # 0x42d673-0x42d67c
        if distance_squared <= 2:                                            # 0x42d67e-0x42d681
            m.set_u32(TARGET_DISTANCE, 0)                                    # 0x42d683-0x42d685
            if firing != 0:                                                  # 0x42d68a-0x42d68e
                attack = m.call(0x423c2d, unit, site=0x42d691)               # 0x42d690-0x42d691
                m.call(0x42d137, m.u32(unit + 0x2c), attack, site=0x42d69a)  # 0x42d692-0x42d69a
                m.call(0x42cf85, unit, 2, 0, site=0x42d6a4)                  # 0x42d69f-0x42d6a4
                if m.u32(REPLAY) != 0:                                       # 0x42d6a9-0x42d6b0
                    m.call(0x452a38, unit, site=0x42d6b7)                    # 0x42d6b6-0x42d6b7
                return None                                                  # 0x42d6bc
            target = m.u32(unit + 0x2c)
            if m.i16(target + 0x8) < m.i16(target + 0xe):                    # 0x42d6c1-0x42d6cf
                return None
            m.set_u32(unit + 0x2c, 0)                                        # 0x42d6d5-0x42d6d7
            m.call(0x42d619, unit, firing, site=0x42d6de)                    # 0x42d6da-0x42d6de
            return None                                                      # 0x42d6e3
        if m.u32(REPLAY) != 0:                                               # 0x42d6e8-0x42d6ef
            m.call(0x45287b, unit, site=0x42d6f6)                            # 0x42d6f5-0x42d6f6
        return None                                                          # 0x42d6fb
    best_distance_squared = 0xffffffff                                       # 0x42d700
    building = m.u32(m.u32(CURRENT_BATTLE) + 0x60)                           # 0x42d707-0x42d70c
    while building != 0:                                                     # 0x42d70f-0x42d711, 0x42d78b-0x42d78d
        if i32(m.i8(u32(BUILDING_TABLE_FAMILY + m.i16(building + 0x4) * 40)) - 1) != 0:   # 0x42d713-0x42d723
            if m.i16(building + 0x8) < m.i16(building + 0xe):                # 0x42d725-0x42d72d
                if m.call(0x42d5e0, building, site=0x42d730) == 0:           # 0x42d72f-0x42d737
                    m.call(0x42cefa, building, m.i8(unit + 0x19), m.i8(unit + 0x1a), SEARCH_COLUMN, SEARCH_ROW,
                           site=0x42d74c)                                    # 0x42d739-0x42d74c
                    row_copy = m.i32(SEARCH_ROW)                             # 0x42d751-0x42d75a
                    column_copy = m.i32(SEARCH_COLUMN)
                    dx = i32(m.i8(unit + 0x19) - column_copy)                # 0x42d75d-0x42d763
                    dy = i32(m.i8(unit + 0x1a) - row_copy)                   # 0x42d766-0x42d76d
                    distance_squared = u32(i32(dx * dx) + i32(dy * dy))      # 0x42d770-0x42d77b
                    if distance_squared < best_distance_squared:             # 0x42d77d-0x42d780
                        m.set_u32(unit + 0x2c, building)                     # 0x42d782
                        best_distance_squared = distance_squared             # 0x42d785
        building = m.u32(building + 0x10)                                    # 0x42d788
    if m.u32(unit + 0x2c) == 0:                                              # 0x42d78f-0x42d793
        m.set_u8(unit + 0x9, 4)                                              # 0x42d795
        m.call(0x42da92, unit, firing, site=0x42d79d)                        # 0x42d799-0x42d79d
        m.set_u8(unit + 0x9, 2)                                              # 0x42d7a2
    return None                                                              # 0x42d7a6-0x42d7ab


def case(random, jugger, units, buildings, firing, building_target=None, replay=0, defender=1, place=0,
         juggernaut_value=1):
    """jugger: (type, side, column, row, damage). units: list of (type, alive, side, column, row, damage, order,
    building target index or None). buildings: list of (type, column, row, damage, hit points)."""
    square = random.randrange(36)
    records = {'battle': {'size': 0x68, 'fields': [[0x6, 'i16', defender]]},
               'pad': {'size': 0x100},
               'territory': {'size': 0x6ce, 'fields': [[0x154 + square * 32, 'ptr', {'record': 'brec'}]]},
               'brec': {'size': 0x114, 'fields': [[0x4, 'i8', random.randrange(1, 35)], [0x7, 'i8', square]]},
               'free0': {'size': 0x114, 'fields': []}}
    records['battle']['fields'].append([0x2, 'ptr', {'record': 'territory'}])
    unames = ['unit%d' % k for k in range(len(units))]
    order = list(unames)
    order.insert(min(place, len(order)), 'jugger')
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
    t, side, column, row, damage = jugger
    jfields = [[0x0, 'ptr', {'record': 'brec'}], [0x4, 'u32', t], [0x9, 'u8', 2], [0x17, 'u8', 1],
               [0x18, 'u8', side], [0x19, 'i8', column], [0x1a, 'i8', row], [0x1b, 'i8', column], [0x1c, 'i8', row],
               [0x1e, 'u16', damage & 0xffff], [0x24, 'u32', random.getrandbits(32)]]
    if unames and random.random() < 0.5:
        jfields.append([0x28, 'ptr', {'record': random.choice(unames)}])
    if building_target is not None:
        jfields.append([0x2c, 'ptr', {'record': bnames[building_target]}])
    records['jugger'] = {'size': 0x38, 'fields': jfields}
    for k, (ut, alive, s, c, r, udamage, uorder, btarget) in enumerate(units):
        fields = [[0x0, 'ptr', {'record': 'brec'}], [0x4, 'u32', ut], [0x9, 'u8', uorder], [0x17, 'u8', alive],
                  [0x18, 'u8', s], [0x19, 'i8', c], [0x1a, 'i8', r], [0x1b, 'i8', c], [0x1c, 'i8', r],
                  [0x1e, 'u16', udamage & 0xffff]]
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
    globals_ += [[PLAYER_RACE + p * 0x25e, 'i8', 1] for p in range(4)]
    globals_.append([JUGGERNAUT_ROW + 2, 'i16', juggernaut_value])
    return {'arguments': {'unit': {'record': 'jugger'}, 'firing': firing}, 'globals': globals_, 'records': records}


def cases(random, runs):
    # buildings: 4 farm (family 1, size 2: cells 2 x 3 - 1 = 5 each way), 10 power plant (family 3, size 1),
    # 14 (family 3? no: see the exe's table) and 1 Housing (family 13)
    plant = (10, 10, 5, 0, 10)
    housing = (1, 3, 3, 0, 10)
    farm = (4, 15, 10, 0, 10)
    enemies = [(1, 1, 1, 12, 6, 0, 0, None), (2, 1, 1, 6, 9, 0, 0, None)]
    for firing in (0, 1):
        for replay in (0, 1):
            c = case(random, (1, 0, 9, 5, 0), enemies, [plant, housing], firing, building_target=0, replay=replay)
            c['note'] = 'adjacent to its building (distance 1), firing %d, replay %d' % (firing, replay)
            yield c
    c = case(random, (1, 0, 9, 4, 0), enemies, [plant, housing], 0, building_target=0)
    c['note'] = 'diagonal to its building (distance 2): adjacent'
    yield c
    for replay in (0, 1):
        c = case(random, (1, 0, 8, 5, 0), enemies, [plant, housing], 1, building_target=0, replay=replay)
        c['note'] = 'two columns from its building (distance 4): not adjacent, replay %d' % replay
        yield c
    c = case(random, (1, 0, 9, 5, 0), enemies, [(10, 10, 5, 10, 10), housing], 0, building_target=0)
    c['note'] = 'moving, adjacent to a destroyed building: it chooses again (Housing)'
    yield c
    c = case(random, (1, 0, 9, 5, 0), enemies, [(10, 10, 5, 10, 10)], 0, building_target=0)
    c['note'] = 'moving, adjacent to the only building, destroyed: order 4 choice through 0x42da92'
    yield c
    c = case(random, (1, 0, 9, 5, 0), enemies, [(10, 10, 5, 20, 10)], 1, building_target=0)
    c['note'] = 'firing at a destroyed building: still hits it'
    yield c
    c = case(random, (1, 0, 9, 5, 3), enemies, [(10, 10, 5, 0, 10)], 1, building_target=0)
    c['note'] = 'firing with damage 3: the 2 self damage can destroy it'
    yield c
    # no building target: the search
    c = case(random, (1, 0, 0, 0, 0), enemies, [plant, housing, farm], 0)
    c['note'] = 'search: the nearest standing building that is not a farm'
    yield c
    c = case(random, (1, 0, 0, 0, 0), enemies, [farm, (4, 2, 2, 0, 10)], 0)
    c['note'] = 'search: only farms: order 4 choice'
    yield c
    c = case(random, (1, 0, 5, 5, 0), enemies, [(10, 8, 5, 0, 10), (10, 2, 5, 0, 10)], 0)
    c['note'] = 'search: two at equal distance, the first wins'
    yield c
    other = [(1, 1, 0, 20, 10, 0, 2, 0), (1, 1, 1, 12, 6, 0, 0, None)]
    c = case(random, (1, 0, 5, 5, 0), other, [(10, 8, 5, 0, 10), (10, 2, 9, 0, 10)], 0)
    c['note'] = 'search: the nearer building already picked by another Juggernaut'
    yield c
    c = case(random, (1, 0, 5, 5, 0), enemies, [], 1)
    c['note'] = 'search: no buildings at all, firing: order 4 choice'
    yield c
    for _ in range(runs):
        buildings = []
        for _ in range(random.randrange(0, 5)):
            buildings.append((random.choice([random.randrange(1, 35), 4, 10, 1]), random.randrange(0, 26),
                              random.randrange(0, 17), random.choice([0, 0, random.randrange(0, 30)]),
                              random.choice([random.randrange(0, 40), 10])))
        units = []
        for _ in range(random.randrange(0, 5)):
            units.append((random.choice([random.randrange(1, 25), 1, 2]), random.choice([1, 1, 0]), random.randrange(3),
                          random.randrange(0, 27), random.randrange(0, 18), random.choice([0, random.randrange(0, 20)]),
                          random.choice([0, 2, 2, 4]), random.choice([None, random.randrange(4)])))
        building_target = random.randrange(len(buildings)) if buildings and random.random() < 0.6 else None
        jugger = (random.choice([1, 2, 3, 4, 22]), random.randrange(3), random.randrange(0, 27), random.randrange(0, 18),
                  random.choice([0, random.randrange(0, 10)]))
        if building_target is not None and random.random() < 0.6:
            bt, c, r, _, _ = buildings[building_target]
            jugger = (jugger[0], jugger[1], c + random.randrange(-1, 3), r + random.randrange(-1, 3), jugger[4])
        yield case(random, jugger, units, buildings, random.choice([0, 1]), building_target=building_target,
                   replay=random.choice([0, 1]), defender=random.choice([0, 1, 2]), place=random.randrange(len(units) + 1),
                   juggernaut_value=random.choice([1, 1, 0]))
