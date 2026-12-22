# Formula of 0x455cde MissionAllowedForUnit, from rewrite\pseudocode\10_missions_events\0x455cde_MissionAllowedForUnit.md
# SpyMissionAllowedForUnit 0x455cc5 (with 0x455c5c) runs as its own formula file. The unit table (0x498550 move
# points, 24-byte records) is the exe's own.
ADDRESS = 0x455cde
KEEP = 40
UNIT_MOVES = 0x498550                   # u8, unit table byte 16 (24-byte records)
PLAYER_RACE = 0x4ed50e
ROW_50_POISON = 0x4b88bc
ROW_41_SUBVERT = 0x4b883e
ROW_52_SABOTAGE = 0x4b88d8
ROW_53_STEAL_RESOURCES = 0x4b88e6
ROW_51_SHAMAN = 0x4b88ca
UNCLOAKING_KNOWN_BY = 0x49910c          # i16, technology 33
RACE_SPY_ABILITY = 0x4b88a0
ADVANCED_CLOAKING_KNOWN_BY = 0x4990e4


def formula(m, unit, mission, race):
    full_moves = m.u8(u32(UNIT_MOVES + m.i8(unit + 6) * 24))         # 0x455cee-0x455cf5
    moved = 1 if full_moves != m.u8(unit + 0xa) else 0               # 0x455cfc-0x455d02
    local_moved = moved                                              # 0x455d05
    if m.i8(unit + 7) == 9:                                          # 0x455d08-0x455d0f
        if mission != 0:                                             # 0x455d11-0x455d17
            return 0
    if mission == 1:                                                 # 0x455d1c-0x455d1f
        if m.call(0x455cc5, unit, site=0x455d24) == 0:               # 0x455d21-0x455d29
            return 0
    if mission == 3:                                                 # 0x455d2f-0x455d32
        if m.i8(unit + 6) != 23:                                     # 0x455d34-0x455d3b
            return 0
        if m.u16(u32(ROW_50_POISON + race * 2)) == 0:                # 0x455d41-0x455d4a
            return 0
    if mission == 2:                                                 # 0x455d50-0x455d53
        if m.i8(unit + 6) != 23:                                     # 0x455d55-0x455d5c
            return 0
        if m.u16(u32(ROW_41_SUBVERT + race * 2)) == 0:               # 0x455d62-0x455d6b
            return 0
    if mission == 6:                                                 # 0x455d71-0x455d74
        if m.i8(unit + 6) != 23:                                     # 0x455d76-0x455d7d
            return 0
        if m.u16(u32(ROW_52_SABOTAGE + race * 2)) == 0:              # 0x455d83-0x455d8c
            return 0
    if mission == 5:                                                 # 0x455d92-0x455d95
        if m.i8(unit + 6) != 23:                                     # 0x455d97-0x455d9e
            return 0
        if m.u16(u32(ROW_53_STEAL_RESOURCES + race * 2)) == 0:       # 0x455da4-0x455dad
            return 0
    if mission == 7:                                                 # 0x455daf-0x455db2
        if m.i8(unit + 6) != 15:                                     # 0x455db4-0x455dbb
            return 0
        if m.u16(u32(ROW_51_SHAMAN + race * 2)) == 0:                # 0x455dbd-0x455dc6
            return 0
    if mission == 10:                                                # 0x455dc8-0x455dcb
        if m.u16(unit + 0x2c) == 0:                                  # 0x455dcd-0x455dd2
            return 0
        if local_moved != 0:                                         # 0x455dd4-0x455dd8
            return 0
    if mission == 4:                                                 # 0x455dda-0x455ddd
        if m.i8(unit + 6) != 23:                                     # 0x455ddf-0x455de6
            return 0
    if mission == 8:                                                 # 0x455de8-0x455deb
        if m.i8(unit + 6) != 24:                                     # 0x455ded-0x455df4
            return 0
    if mission == 12:                                                # 0x455df6-0x455df9
        if local_moved != 0:                                         # 0x455dfb-0x455dff
            return 0
    if mission != 11:                                                # 0x455e01-0x455e04
        return 1
    if m.i8(unit + 6) != 15:                                         # 0x455e06-0x455e0d
        return 0
    known = u32(1 << (m.u8(unit + 8) & 31)) & u32(m.i16(UNCLOAKING_KNOWN_BY))     # 0x455e0f-0x455e19
    if known != 0:                                                   # 0x455e20-0x455e22
        return 1
    return 0                                                         # 0x455e24-0x455e26


ROWS = (ROW_50_POISON, ROW_41_SUBVERT, ROW_52_SABOTAGE, ROW_53_STEAL_RESOURCES, ROW_51_SHAMAN, RACE_SPY_ABILITY)


def case(random, mission, race, unit_type, unit_class=None, moves_left=None, damage=0, owner=2, rows=None,
         uncloaking=0, cloaking=0, owner_race=None):
    """rows: {row address: value} for this race (default: every ability row 1)."""
    fields = [[6, 'i8', unit_type], [8, 'i8', owner], [0x2c, 'u16', damage]]
    if unit_class is not None:
        fields.append([7, 'i8', unit_class])
    if moves_left is not None:
        fields.append([0xa, 'u8', moves_left])
    g = [[UNCLOAKING_KNOWN_BY, 'i16', uncloaking], [ADVANCED_CLOAKING_KNOWN_BY, 'i16', cloaking]]
    if 0 <= race < 7:
        for row in ROWS:
            g.append([row + race * 2, 'u16', (rows or {}).get(row, 1)])
    if 0 <= owner < 7:
        g.append([PLAYER_RACE + owner * 0x25e, 'i8', race if owner_race is None else owner_race])
    return {'arguments': {'unit': {'record': 'unit'}, 'mission': mission, 'race': race},
            'records': {'unit': {'size': 0x5c, 'fields': fields}}, 'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    for mission in range(0, 15):
        for unit_type in (0, 11, 15, 23, 24):
            yield noted(case(random, mission, 3, unit_type, moves_left=random.choice([0, 1, 2])),
                        'mission %d, unit type %d, every ability row set' % (mission, unit_type))
            yield noted(case(random, mission, 3, unit_type, rows={r: 0 for r in ROWS}),
                        'mission %d, unit type %d, no ability row set' % (mission, unit_type))
    for mission in (0, 1, 9, 13):
        yield noted(case(random, mission, 3, 23, unit_class=9), 'class 9 warhead, mission %d' % mission)
    for damage in (0, 1, 0xffff):
        for moved in (False, True):
            for mission in (10, 12):
                c = case(random, mission, 3, 15, damage=damage, moves_left=2 if moved else 3)
                c['globals'].append([UNIT_MOVES + 15 * 24, 'u8', 3])
                yield noted(c, 'mission %d, damage %d, full moves 3, moves left %d' % (mission, damage, 2 if moved else 3))
    for owner in (0, 2, 6, 31, 32, -1):
        for uncloaking in (0, 0x7f, 0b100, -1):
            yield noted(case(random, 11, 3, 15, owner=owner, uncloaking=uncloaking),
                        'Uncloak, owner %d, Uncloaking known-by 0x%x' % (owner, uncloaking & 0xffff))
    for _ in range(runs):
        rows = {r: random.choice([0, 1, random.getrandbits(16)]) for r in ROWS}
        yield case(random, random.choice([random.randrange(0, 15), random.randrange(-3, 40)]), random.randrange(7),
                   random.choice([15, 23, 24, 11, random.randrange(36)]),
                   unit_class=random.choice([None, None, 9, random.randrange(12)]),
                   moves_left=random.choice([None, random.randrange(0, 8)]),
                   damage=random.choice([0, 0, random.getrandbits(16)]), owner=random.randrange(7), rows=rows,
                   uncloaking=sx16(random.getrandbits(16)) if random.random() < 0.5 else 0,
                   cloaking=sx16(random.getrandbits(16)) if random.random() < 0.5 else 0,
                   owner_race=random.choice([None, random.randrange(7)]))
