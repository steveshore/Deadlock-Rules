# Formula of 0x455c5c SpyMissionAllowedForPlayerAndUnitType, from
# rewrite\pseudocode\10_missions_events\0x455c5c_SpyMissionAllowedForPlayerAndUnitType.md
# The unit table classes (0x49854b) are the exe's own.
ADDRESS = 0x455c5c
KEEP = 40
PLAYER_RACE = 0x4ed50e                  # i8, player records of 0x25e bytes
UNIT_CLASS = 0x49854b                   # i8, unit table byte 11, 24-byte records
RACE_SPY_ABILITY = 0x4b88a0             # u16 per race, race table row 48
ADVANCED_CLOAKING_KNOWN_BY = 0x4990e4   # i16, technology 32


def formula(m, player, unit_type):
    record_words = i32(player * 0x12f)                               # 0x455c67
    race = m.i8(u32(PLAYER_RACE + record_words * 2))                 # 0x455c6d
    unit_class = m.i8(u32(UNIT_CLASS + unit_type * 24))              # 0x455c75-0x455c78
    if unit_type == 23:                                              # 0x455c80-0x455c83
        return 1
    if unit_type == 11:                                              # 0x455c85-0x455c88
        return 1
    if m.u16(u32(RACE_SPY_ABILITY + race * 2)) != 0:                 # 0x455c8a-0x455c93
        if unit_class == 1:                                          # 0x455c95-0x455c98
            return 1
    known = u32(1 << (player & 31)) & u32(m.i16(ADVANCED_CLOAKING_KNOWN_BY))   # 0x455c9a-0x455ca3
    if known == 0:                                                   # 0x455caa-0x455cac
        return 0
    if unit_type == 12:                                              # 0x455cae-0x455cb1
        return 1
    unit_class = unit_class - 1                                      # 0x455cb3-0x455cb4
    if unit_class != 0:
        return 0
    return 1                                                         # 0x455cb6-0x455cbb


def case(player, unit_type, race, ability, known_by):
    return {'arguments': {'player': player, 'unit_type': unit_type},
            'globals': [[PLAYER_RACE + player * 0x25e, 'i8', race], [RACE_SPY_ABILITY + race * 2, 'u16', ability],
                        [ADVANCED_CLOAKING_KNOWN_BY, 'i16', known_by]]}


def cases(random, runs):
    for unit_type in range(25):
        for ability, known in ((0, 0), (1, 0), (0, 1), (1, 1)):
            c = case(3, unit_type, 2, ability, (1 << 3) if known else (0x7f & ~(1 << 3)))
            c['note'] = 'unit type %d, Spy ability %d, Advanced Cloaking %s' % (
                unit_type, ability, 'known' if known else 'not known')
            yield c
    c = case(0, 12, 0, 0, -0x8000)
    c['note'] = 'player 0, bit 15 only (sign-extended: bits 15 to 31 set)'
    yield c
    c = case(6, 1, 6, 0x8000, 0x40)
    c['note'] = 'Spy ability 0x8000 (any non-zero word counts), player 6 knows'
    yield c
    for _ in range(runs):
        yield case(random.randrange(7), random.randrange(25), random.randrange(7),
                   random.choice([0, 0, 1, random.getrandbits(16)]), sx16(random.getrandbits(16)))
