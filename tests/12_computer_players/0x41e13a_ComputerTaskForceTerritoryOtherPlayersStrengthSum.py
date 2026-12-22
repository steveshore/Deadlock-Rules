# Formula of 0x41e13a ComputerTaskForceTerritoryOtherPlayersStrengthSum, from
# rewrite\pseudocode\12_computer_players\0x41e13a_ComputerTaskForceTerritoryOtherPlayersStrengthSum.md
ADDRESS = 0x41e13a
KEEP = 20


def formula(m, territory):
    if territory == 0:                                                       # 0x41e140-0x41e142
        return 0                                                             # 0x41e154
    strength = m.i32(territory + 0x640)                                      # 0x41e144
    strength = i32(strength + m.i32(territory + 0x644))                      # 0x41e14a (wraps)
    return strength                                                          # 0x41e150-0x41e152


def case(a, b, zero=False):
    return {'arguments': {'territory': 0 if zero else {'record': 'territory'}},
            'records': {'territory': {'size': 0x6ce, 'fields': [[0x640, 'i32', a], [0x644, 'i32', b]]}}}


def cases(random, runs):
    c = case(5, 6, zero=True)
    c['note'] = 'territory 0: 0'
    yield c
    c = case(0x7fffffff, 1)
    c['note'] = 'the sum wraps'
    yield c
    c = case(-5, 3)
    c['note'] = 'negative'
    yield c
    for _ in range(runs):
        yield case(random.choice([0, random.randrange(1000), i32(random.getrandbits(32))]),
                   random.choice([0, random.randrange(1000), i32(random.getrandbits(32))]))
