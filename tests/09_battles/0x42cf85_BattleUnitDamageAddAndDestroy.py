# Formula of 0x42cf85 BattleUnitDamageAddAndDestroy, from
# rewrite\pseudocode\09_battles\0x42cf85_BattleUnitDamageAddAndDestroy.md
# Stubbed on both sides (calls and arguments logged and compared), answers None (no caller reads them):
#   SoundEffectBattleUnitDeath 0x452b50, SpriteFreeWithAttachedSprites 0x421841, BattleExplosionMake
#   0x45254c (sound and view routines; their first-generator draws are not part of this test).
#   DebugLogMessageWrite 0x430287 (reached through 0x428b39): answer 0.
# Real code on both sides: DefenseOfBattleUnit 0x423d6c (with 0x4240f3, 0x424132), the cover layer
# 0x42b876 (with 0x45f34c, 0x423f6e), BuildingOnSquareRemove 0x428c4a (with 0x428bea, 0x428b39).
ADDRESS = 0x42cf85
KEEP = 16
STUBS = {0x452b50: None, 0x421841: None, 0x45254c: None, 0x430287: 0}
CURRENT_BATTLE = 0x4d10c4
REPLAY = 0x478f44
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
FIELD = 0x4d10cc
UNIT_TABLE_MOVE = 0x498551          # i8, unit table byte 17 movement type
UNIT_TABLE_CLASS = 0x49854b         # i8, unit table byte 11 class
BUILDING_TABLE_SIZE = 0x4979ad      # i8, building table byte 9 size (40-byte records)
USED_HEAD = 0x4bf918
FREE_HEAD = 0x4bf914


def formula(m, unit, amount, no_explosion_sprite):
    if m.u8(unit + 0x17) == 0:                                               # 0x42cf94-0x42cf98
        return None
    if m.u16(unit + 0xa) != 0x56ce or amount == 0x2a:                        # 0x42cf9e-0x42cfa9
        m.set_u16(unit + 0x1e, (m.u16(unit + 0x1e) + (amount & 0xffff)) & 0xffff)   # 0x42cfab
    if i32(m.call(0x423d6c, unit, site=0x42cfb0)) > m.i16(unit + 0x1e):      # 0x42cfaf-0x42cfbb
        return None
    if m.u8(unit + 0x18) == m.i16(m.u32(CURRENT_BATTLE) + 0x6):              # 0x42cfc1-0x42cfda
        m.set_u32(DEFENDERS_ALIVE, m.u32(DEFENDERS_ALIVE) - 1)               # 0x42cfdc-0x42cfe2
    else:
        m.set_u32(ATTACKERS_ALIVE, m.u32(ATTACKERS_ALIVE) - 1)               # 0x42cfe4
    m.set_u8(unit + 0x17, 0)                                                 # 0x42cfea
    if m.i8(u32(UNIT_TABLE_MOVE + m.u32(unit + 0x4) * 24)) != 3:             # 0x42cfee-0x42cfff
        previous_column = m.i8(unit + 0x1b)                                  # 0x42d005-0x42d009, 0x42d017
        place = u32(FIELD + m.i8(unit + 0x1c) * 27 + previous_column)
        m.set_u8(place, m.u8(place) & 0xfe)                                  # 0x42d001-0x42d01a
        if m.i8(u32(UNIT_TABLE_MOVE + m.u32(unit + 0x4) * 24)) == 2:         # 0x42d01e-0x42d02f
            column = m.i8(unit + 0x19)                                       # 0x42d035-0x42d039, 0x42d047
            place = u32(FIELD + m.i8(unit + 0x1a) * 27 + column)
            m.set_u8(place, m.u8(place) & 0xfe)                              # 0x42d031-0x42d04a
    cls = m.i8(u32(UNIT_TABLE_CLASS + m.u32(unit + 0x4) * 24))               # 0x42d04e-0x42d054
    if m.u32(REPLAY) != 0:                                                   # 0x42d05c-0x42d063
        if cls == 9 and amount != 0x7f:                                      # 0x42d069-0x42d071
            saved_type = m.u32(unit + 0x4)                                   # 0x42d073
            m.set_u32(unit + 0x4, 9)                                         # 0x42d076
            m.call(0x452b50, unit, no_explosion_sprite, site=0x42d081)       # SoundEffectBattleUnitDeath
            m.set_u32(unit + 0x4, saved_type)                                # 0x42d086
        else:
            m.call(0x452b50, unit, no_explosion_sprite, site=0x42d08f)       # 0x42d089-0x42d08f
        move = m.i8(u32(UNIT_TABLE_MOVE + m.u32(unit + 0x4) * 24))
        if move == 3 or m.i8(u32(UNIT_TABLE_MOVE + m.u32(unit + 0x4) * 24)) == 2:   # 0x42d094-0x42d0b8
            m.call(0x421841, m.u32(unit + 0x24), site=0x42d0bd)              # SpriteFreeWithAttachedSprites
        if cls != 0xa:                                                       # 0x42d0c2-0x42d0c5
            return None
        m.call(0x42b876, site=0x42d0c7)                                      # BattleFortificationCoverLayerFill
        span = i32(m.i8(u32(BUILDING_TABLE_SIZE + m.u32(unit + 0x4) * 40)) * 3 - 1)   # 0x42d0cc-0x42d0de
        row = m.i8(unit + 0x1a)                                              # 0x42d0e1-0x42d0e5
        while row < i32(m.i8(unit + 0x1a) + span):                           # 0x42d103-0x42d10c
            column = m.i8(unit + 0x19)                                       # 0x42d0e7-0x42d0eb
            while column < i32(m.i8(unit + 0x19) + span):                    # 0x42d0f7-0x42d100
                m.call(0x45254c, column, row, 1, site=0x42d0f1)              # BattleExplosionMake
                column = i32(column + 1)                                     # 0x42d0f6
            row = i32(row + 1)                                               # 0x42d102
        return None                                                          # 0x42d10e
    if cls == 0xa:                                                           # 0x42d110-0x42d113
        m.call(0x42b876, site=0x42d115)                                      # BattleFortificationCoverLayerFill
        battle = m.u32(CURRENT_BATTLE)
        m.call(0x428c4a, m.u32(battle + 0x2), m.i8(m.u32(unit) + 0x7), site=0x42d129)   # 0x42d11a-0x42d129
    return None                                                              # 0x42d12e-0x42d134


def case(random, unit_type, amount, damage, experience=0, alive=1, side=1, defender=1, replay=0,
         explosion=0, others=2, square=None, anchored=True, building_type=None, cell=None, place=None):
    """The unit under test is 'unit', in the battle list with `others` other units (forts among them).
    square: the fort's building square slot (building + 7). cell: (column, row, previous column, previous row)."""
    records = {'battle': {'size': 0x68, 'fields': [[0x6, 'i16', defender]]}}
    names = ['other%d' % k for k in range(others)]
    names.insert(random.randrange(others + 1) if place is None else place, 'unit')
    records['battle']['fields'].append([0x58, 'ptr', {'record': names[0]}])
    for k, name in enumerate(names):
        if name == 'unit':
            continue
        fields = [[0x4, 'u32', random.choice([19, 20, 21, random.randrange(1, 25)])],
                  [0x17, 'u8', random.choice([0, 1, 1])], [0x19, 'i8', random.randrange(27)],
                  [0x1a, 'i8', random.randrange(18)]]
        records[name] = {'size': 0x38, 'fields': fields}
    if cell is None:
        cell = (random.randrange(27), random.randrange(18), random.randrange(27), random.randrange(18))
    column, row, previous_column, previous_row = cell
    unit = [[0x4, 'u32', unit_type], [0xa, 'u16', experience], [0x17, 'u8', alive], [0x18, 'u8', side],
            [0x19, 'i8', column], [0x1a, 'i8', row], [0x1b, 'i8', previous_column], [0x1c, 'i8', previous_row],
            [0x1e, 'u16', damage & 0xffff], [0x24, 'u32', random.getrandbits(32)],
            [0x9, 'u8', random.choice([0, 0, 1, 2])], [0x16, 'u8', random.choice([0, 0, 0, 0xff])]]
    records['unit'] = {'size': 0x38, 'fields': unit}
    for k, name in enumerate(names):
        if k + 1 < len(names):
            records[name]['fields'].append([0x30, 'ptr', {'record': names[k + 1]}])
    globals_ = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}], [REPLAY, 'u32', replay],
                [ATTACKERS_ALIVE, 'u32', random.randrange(0, 20)], [DEFENDERS_ALIVE, 'u32', random.randrange(0, 20)]]
    for c, r in ((column, row), (previous_column, previous_row)):
        globals_.append([u32(FIELD + r * 27 + c), 'u8', random.getrandbits(8)])
    # the fort's building in the battle's territory
    if square is None:
        square = random.randrange(36)
    records['pad'] = {'size': 0x100}
    territory = [[0x142, 'u16', [random.getrandbits(16) for _ in range(36)], 32]]
    records['territory'] = {'size': 0x6ce, 'fields': territory}
    records['battle']['fields'].append([0x2, 'ptr', {'record': 'territory'}])
    if building_type is None:
        building_type = random.randrange(1, 35)
    records['building'] = {'size': 0x114, 'fields': [[0x4, 'i8', building_type], [0x7, 'i8', square],
                                                     [0x0, 'u16', random.randrange(1, 300)]]}
    records['free0'] = {'size': 0x114, 'fields': []}
    unit.append([0x0, 'ptr', {'record': 'building'}])
    if anchored:
        territory.append([0x154 + square * 32, 'ptr', {'record': 'building'}])
    globals_ += [[USED_HEAD, 'ptr', {'record': 'building'}], [FREE_HEAD, 'ptr', {'record': 'free0'}]]
    return {'arguments': {'unit': {'record': 'unit'}, 'amount': amount, 'no_explosion_sprite': explosion},
            'globals': globals_, 'records': records}


def cases(random, runs):
    # the vector file keeps the first noted cases: the kinds of destroyed units come first
    edges = list(edge_cases(random))
    first = [c for c in edges if 'destroyed, replay' in c['note'] or 'on a replay' in c['note']]
    for c in first + [c for c in edges if c not in first]:
        yield c
    for c in random_cases(random, runs):
        yield c


def edge_cases(random):
    # damage against the defense (unit type 1: defense 5 with the exe's tables and race 0)
    for damage, amount, note in ((0, 4, 'damage 4, below the defense 5'), (0, 5, 'damage reaches the defense 5'),
                                 (4, 1, 'damage 4 + 1 reaches 5'), (-10, 3, 'negative damage'),
                                 (0x7ffe, 3, 'damage wraps to negative 16-bit'), (0, 0x10005, 'amount 0x10005 (low 16 bits 5)'),
                                 (10, -6, 'negative amount'), (0, 0, 'amount 0, damage 0')):
        c = case(random, 1, amount, damage)
        c['note'] = 'ground unit: ' + note
        yield c
    c = case(random, 1, 50, 0, alive=0)
    c['note'] = 'already destroyed: nothing changes'
    yield c
    for amount in (42, 41, 127):
        c = case(random, 1, amount, 0, experience=0x56ce)
        c['note'] = 'experience 22222, amount %d' % amount
        yield c
    c = case(random, 1, 3, 30, experience=0x56ce)
    c['note'] = 'experience 22222 already past its defense: destroyed although nothing is added'
    yield c
    for side, defender in ((1, 1), (1, 2), (0xff, -1), (3, 0x103)):
        c = case(random, 2, 99, 0, side=side, defender=defender)
        c['note'] = 'side %d, defending player %d' % (side, defender)
        yield c
    for unit_type, name in ((9, 'aircraft'), (12, 'Sea Transport'), (14, 'warship'), (16, 'warhead'), (6, 'ground')):
        for replay in (0, 1):
            c = case(random, unit_type, 200, 0, replay=replay)
            c['note'] = '%s destroyed, replay %d' % (name, replay)
            yield c
    for amount in (127, 126):
        c = case(random, 17, amount, 0, replay=1, explosion=1)
        c['note'] = 'warhead on a replay, amount %d (127: its own detonation keeps its type)' % amount
        yield c
    for fort in (19, 20, 21):
        for replay in (0, 1):
            c = case(random, fort, 500, 0, replay=replay, others=3)
            c['note'] = 'fortification type %d destroyed, replay %d' % (fort, replay)
            yield c
    c = case(random, 20, 500, 0, replay=0, anchored=False)
    c['note'] = 'fortification whose building is not anchored on its square'
    yield c
    c = case(random, 19, 500, 0, replay=0, square=-1)
    c['note'] = 'fortification with square slot -1'
    yield c
    c = case(random, 1, 100, 0, cell=(0, 0, -1, 0))
    c['note'] = 'previous column -1: the byte before the field'
    yield c
    c = case(random, 13, 100, 0, cell=(26, 17, 26, 17))
    c['note'] = 'ship at the last cell, previous cell the same'
    yield c


def random_cases(random, runs):
    for _ in range(runs):
        unit_type = random.choice([random.randrange(1, 25), 19, 20, 21, 16, 12])
        yield case(random, unit_type, random.choice([random.randrange(0, 60), 42, 127, 2, 3, i32(random.getrandbits(32))]),
                   random.choice([0, random.randrange(-5, 80), sx16(random.getrandbits(16))]),
                   experience=random.choice([0, random.randrange(0, 3000), 0x56ce]),
                   alive=random.choice([1, 1, 1, 0, 0x80]), side=random.randrange(7),
                   defender=random.choice([random.randrange(7), -1]), replay=random.choice([0, 0, 1]),
                   explosion=random.choice([0, 0, 1]), others=random.randrange(0, 5),
                   anchored=random.random() < 0.9)
