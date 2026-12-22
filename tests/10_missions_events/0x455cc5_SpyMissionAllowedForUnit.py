# Formula of 0x455cc5 SpyMissionAllowedForUnit, from
# rewrite\pseudocode\10_missions_events\0x455cc5_SpyMissionAllowedForUnit.md
# SpyMissionAllowedForPlayerAndUnitType 0x455c5c runs as its own formula file.
ADDRESS = 0x455cc5
KEEP = 40
PLAYER_RACE = 0x4ed50e
RACE_SPY_ABILITY = 0x4b88a0             # u16 per race, race table row 48
ADVANCED_CLOAKING_KNOWN_BY = 0x4990e4   # i16, technology 32


def formula(m, unit):
    unit_type = m.i8(unit + 6)                                       # 0x455ccb
    owner = m.i8(unit + 8)                                           # 0x455cd0
    return m.call(0x455c5c, owner, unit_type, site=0x455cd5)         # 0x455ccf, 0x455cd4-0x455cd5


def case(unit_type, owner, race, ability, cloaking):
    g = [[RACE_SPY_ABILITY + race * 2, 'u16', ability], [ADVANCED_CLOAKING_KNOWN_BY, 'i16', cloaking]]
    if 0 <= owner < 7:
        g.append([PLAYER_RACE + owner * 0x25e, 'i8', race])
    return {'arguments': {'unit': {'record': 'unit'}},
            'records': {'unit': {'size': 0x5c, 'fields': [[6, 'i8', unit_type], [8, 'i8', owner]]}},
            'globals': g}


def cases(random, runs):
    for unit_type in (0, 1, 11, 15, 22, 23, 24, 35):
        for ability in (0, 1):
            for cloaking in (0, 0b100, 0x7f):
                c = case(unit_type, 2, 3, ability, cloaking)
                c['note'] = 'type %d, race spy ability %d, Advanced Cloaking known-by 0x%x' % (unit_type, ability, cloaking)
                yield c
    for _ in range(runs):
        yield case(random.randrange(36), random.randrange(7), random.randrange(7), random.choice([0, 1, random.getrandbits(16)]),
                   random.choice([0, random.getrandbits(7), sx16(random.getrandbits(16))]))
