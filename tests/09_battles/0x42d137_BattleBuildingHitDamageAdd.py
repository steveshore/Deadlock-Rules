# Formula of 0x42d137 BattleBuildingHitDamageAdd, from
# rewrite\pseudocode\09_battles\0x42d137_BattleBuildingHitDamageAdd.md
# Stubbed on both sides (calls and arguments logged and compared), answers None:
#   BattleExplosionMake 0x45254c, and through 0x42cf85 SoundEffectBattleUnitDeath 0x452b50 and
#   SpriteFreeWithAttachedSprites 0x421841 (sound and view routines). DebugLogMessageWrite 0x430287: answer 0.
# Real code on both sides: BattleUnitDamageAddAndDestroy 0x42cf85 (with 0x423d6c, 0x42b876, 0x428c4a and theirs)
# and BuildingOnSquareRemove 0x428c4a (with 0x428bea, 0x428b39, 0x45f34c).
ADDRESS = 0x42d137
KEEP = 16
STUBS = {0x45254c: None, 0x452b50: None, 0x421841: None, 0x430287: 0}
CURRENT_BATTLE = 0x4d10c4
REPLAY = 0x478f44
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
BUILDING_TABLE_FAMILY = 0x4979ab    # i8, building table byte 7 family (40-byte records)
BUILDING_TABLE_SIZE = 0x4979ad      # i8, building table byte 9 size
USED_HEAD = 0x4bf918
FREE_HEAD = 0x4bf914


def formula(m, entry, damage):
    damage = damage & 0xffff                                                 # 0x42d143
    m.set_u16(entry + 0x8, (m.u16(entry + 0x8) + damage) & 0xffff)           # 0x42d147
    if m.i16(entry + 0x8) < m.i16(entry + 0xe):                              # 0x42d14b-0x42d153
        return None
    family = m.i8(u32(BUILDING_TABLE_FAMILY + m.i16(entry + 0x4) * 40))      # 0x42d159-0x42d160
    if family == 3:                                                          # 0x42d168-0x42d16b
        blast_damage = 3                                                     # 0x42d16d
        unit = m.u32(m.u32(CURRENT_BATTLE) + 0x58)                           # 0x42d174-0x42d179
        while unit != 0:                                                     # 0x42d17c-0x42d17e, 0x42d1ca-0x42d1cc
            column, row = m.i8(unit + 0x19), m.i8(unit + 0x1a)
            first_column, first_row = m.u8(entry + 0x6), m.u8(entry + 0x7)
            if (column >= first_column - 1 and u32(column) <= u32(first_column + 3) and
                    row >= first_row - 1 and u32(row) <= u32(first_row + 3)):  # 0x42d180-0x42d1ba
                m.call(0x42cf85, unit, blast_damage, 0, site=0x42d1c2)       # BattleUnitDamageAddAndDestroy
            unit = m.u32(unit + 0x30)                                        # 0x42d1c7
    if m.u32(REPLAY) == 0:                                                   # 0x42d1ce-0x42d1d5
        if family == 13:                                                     # 0x42d1d7-0x42d1da
            return None
        m.call(0x428c4a, m.u32(m.u32(CURRENT_BATTLE) + 0x2), m.i8(m.u32(entry) + 0x7), site=0x42d1ef)   # 0x42d1e0-0x42d1ef
        return None                                                          # 0x42d1f4
    footprint = i32(m.i8(u32(BUILDING_TABLE_SIZE + m.i16(entry + 0x4) * 40)) * 3 - 1)   # 0x42d1f6-0x42d208
    first_column = m.u8(entry + 0x6)                                         # 0x42d209-0x42d20e
    first_row = m.u8(entry + 0x7)                                            # 0x42d211-0x42d213
    end_column = first_column + footprint                                    # 0x42d216-0x42d219
    end_row = first_row + footprint                                          # 0x42d21b-0x42d21d
    if m.i8(u32(BUILDING_TABLE_FAMILY + m.i16(entry + 0x4) * 40)) == 3:      # 0x42d220-0x42d232
        first_column -= 2                                                    # 0x42d234
        first_row -= 2                                                       # 0x42d238
        end_column += 2                                                      # 0x42d23b
        end_row += 2                                                         # 0x42d23e
    row = first_row                                                          # 0x42d242
    while row < end_row:                                                     # 0x42d244-0x42d247, 0x42d25f-0x42d262
        column = first_column                                                # 0x42d249
        while end_column > column:                                           # 0x42d24c-0x42d24e, 0x42d25a-0x42d25c
            m.call(0x45254c, column, row, 1, site=0x42d254)                  # BattleExplosionMake
            column += 1                                                      # 0x42d259
        row += 1                                                             # 0x42d25e
    return None                                                              # 0x42d264-0x42d26a


def case(random, building_type, damage_before, hit_points, damage, replay=0, top_left=None, units=None,
         square=None, anchored=True):
    """units: list of (unit type, column, row, damage, alive, side) in the battle list."""
    if top_left is None:
        top_left = (random.randrange(27), random.randrange(18))
    if square is None:
        square = random.randrange(36)
    if units is None:
        units = []
        for _ in range(random.randrange(0, 6)):
            units.append((random.randrange(1, 25), random.randrange(top_left[0] - 3, top_left[0] + 6),
                          random.randrange(top_left[1] - 3, top_left[1] + 6),
                          random.choice([0, random.randrange(0, 50)]), random.choice([1, 1, 0]), random.randrange(4)))
    records = {'battle': {'size': 0x68, 'fields': [[0x6, 'i16', random.randrange(4)]]},
               'pad': {'size': 0x100},
               'territory': {'size': 0x6ce, 'fields': [[0x142, 'u16', [random.getrandbits(16) for _ in range(36)], 32]]},
               'building': {'size': 0x114, 'fields': [[0x4, 'i8', building_type], [0x7, 'i8', square],
                                                      [0x0, 'u16', random.randrange(1, 300)]]},
               'free0': {'size': 0x114, 'fields': []},
               'entry': {'size': 0x14, 'fields': [[0x0, 'ptr', {'record': 'building'}], [0x4, 'i16', building_type],
                                                  [0x6, 'u8', top_left[0]], [0x7, 'u8', top_left[1]],
                                                  [0x8, 'u16', damage_before & 0xffff], [0xe, 'i16', hit_points]]}}
    records['battle']['fields'].append([0x2, 'ptr', {'record': 'territory'}])
    if anchored:
        records['territory']['fields'].append([0x154 + square * 32, 'ptr', {'record': 'building'}])
    names = ['unit%d' % k for k in range(len(units))]
    if names:
        records['battle']['fields'].append([0x58, 'ptr', {'record': names[0]}])
    globals_ = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}], [REPLAY, 'u32', replay],
                [ATTACKERS_ALIVE, 'u32', 10], [DEFENDERS_ALIVE, 'u32', 10],
                [USED_HEAD, 'ptr', {'record': 'building'}], [FREE_HEAD, 'ptr', {'record': 'free0'}]]
    for k, (unit_type, column, row, unit_damage, alive, side) in enumerate(units):
        fields = [[0x0, 'ptr', {'record': 'building'}], [0x4, 'u32', unit_type], [0x17, 'u8', alive],
                  [0x18, 'u8', side], [0x19, 'i8', column], [0x1a, 'i8', row], [0x1b, 'i8', column],
                  [0x1c, 'i8', row], [0x1e, 'u16', unit_damage & 0xffff]]
        if k + 1 < len(units):
            fields.append([0x30, 'ptr', {'record': names[k + 1]}])
        records[names[k]] = {'size': 0x38, 'fields': fields}
    return {'arguments': {'entry': {'record': 'entry'}, 'damage': damage}, 'globals': globals_, 'records': records}


def cases(random, runs):
    # building type 4 (farm, family 1, size 2); 10 (power plant, family 3, size 1); 1 (Housing, family 13)
    for before, hp, damage, note in ((0, 10, 9, 'damage below the hit points'), (0, 10, 10, 'damage reaches the hit points'),
                                     (5, 10, 0x10005, 'argument 0x10005 (low 16 bits 5)'), (0x7fff, 10, 1, 'damage wraps to -32768'),
                                     (0, 0, 0, 'hit points 0, damage 0: destroyed'), (0, -3, 0, 'negative hit points')):
        for replay in (0, 1):
            c = case(random, 4, before, hp, damage, replay=replay)
            c['note'] = 'farm: %s, replay %d' % (note, replay)
            yield c
    for replay in (0, 1):
        c = case(random, 1, 0, 5, 5, replay=replay)
        c['note'] = 'Housing destroyed, replay %d (not removed)' % replay
        yield c
    # power plant blast: units on the edges of the blast square
    for replay in (0, 1):
        units = [(1, c, r, 2, 1, 1) for c in (4, 5, 9, 10) for r in (4, 5, 9, 10)]
        c = case(random, 10, 0, 5, 9, replay=replay, top_left=(6, 6), units=units)
        c['note'] = 'power plant blast at (6, 6): units from 1 before to 3 after, replay %d' % replay
        yield c
    units = [(1, 0, 0, 2, 1, 1), (1, -1, 0, 2, 1, 1), (1, 0, -1, 2, 1, 1), (1, 3, 3, 2, 1, 1), (1, 4, 1, 2, 1, 1),
             (19, 1, 1, 50, 1, 2), (9, 2, 2, 0, 1, 0)]
    c = case(random, 11, 0, 5, 9, top_left=(0, 0), units=units)
    c['note'] = 'power plant blast at (0, 0): column and row -1 count (signed low bound)'
    yield c
    c = case(random, 22, 0, 5, 9, replay=1, top_left=(250, 1), units=[(1, -5, 1, 0, 1, 1)])
    c['note'] = 'power plant (type 22) at column 250 (unsigned top bound), replay'
    yield c
    c = case(random, 12, 0, 5, 9, anchored=False)
    c['note'] = 'power plant whose building is not anchored: 0x428c4a gives 0'
    yield c
    for _ in range(runs):
        building_type = random.choice([random.randrange(1, 35), 10, 11, 12, 22, 1])
        hp = random.choice([random.randrange(0, 40), sx16(random.getrandbits(16))])
        yield case(random, building_type, random.choice([0, random.randrange(0, 40)]), hp,
                   random.choice([random.randrange(0, 30), random.getrandbits(32)]), replay=random.choice([0, 0, 1]),
                   anchored=random.random() < 0.9)
