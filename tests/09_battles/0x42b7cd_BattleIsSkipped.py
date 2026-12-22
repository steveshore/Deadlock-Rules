# Formula of 0x42b7cd BattleIsSkipped, from
# rewrite\pseudocode\09_battles\0x42b7cd_BattleIsSkipped.md
ADDRESS = 0x42b7cd
KEEP = 40
UNIT_SIZE = 0x38
BATTLE_SIZE = 0x68
DEFENDERS_ALIVE = 0x4bfdd0
ATTACKERS_ALIVE = 0x4bfdcc
CURRENT_BATTLE = 0x4d10c4
UNIT_TABLE_CLASS = 0x49854b          # i8, unit table byte 11 class (24-byte records from 0x498540)
WARHEADS = (16, 17, 18)              # the unit types of class 9 in the exe's table


def formula(m):
    if m.u32(DEFENDERS_ALIVE) != 0:                                          # 0x42b7cd-0x42b7d4
        return 1 if m.u32(ATTACKERS_ALIVE) == 0 else 0                       # 0x42b822-0x42b82c
    if m.u32(ATTACKERS_ALIVE) == 0:                                          # 0x42b7d6-0x42b7dd
        return 1                                                             # 0x42b7df
    unit = m.u32(m.u32(CURRENT_BATTLE) + 0x58)                               # 0x42b7e5-0x42b7ea
    while unit != 0:                                                         # 0x42b7ed-0x42b7ef, 0x42b818-0x42b81a
        if m.u8(unit + 0x17) != 0 and m.i8(u32(UNIT_TABLE_CLASS + m.u32(unit + 0x4) * 24)) == 9:   # 0x42b7f1-0x42b810
            return 0                                                         # 0x42b812
        unit = m.u32(unit + 0x30)                                            # 0x42b815
    return 1                                                                 # 0x42b81c


def case(random, defenders, attackers, units):
    """units: [(type, alive)] in list order."""
    records = {'battle': {'size': BATTLE_SIZE, 'fields': [
        [0x58, 'ptr', {'record': 'u0'} if units else 0]]}}
    for k, (unit_type, alive) in enumerate(units):
        records['u%d' % k] = {'size': UNIT_SIZE, 'fields': [
            [0x4, 'u32', unit_type], [0x17, 'u8', alive],
            [0x30, 'ptr', {'record': 'u%d' % (k + 1)} if k + 1 < len(units) else 0]]}
    return {'records': records,
            'globals': [[DEFENDERS_ALIVE, 'u32', defenders], [ATTACKERS_ALIVE, 'u32', attackers],
                        [CURRENT_BATTLE, 'ptr', {'record': 'battle'}]]}


def cases(random, runs):
    some = [(1, 1), (16, 1), (5, 0)]
    for defenders in (0, 1, 0x80000000, 0xffffffff):
        for attackers in (0, 1, 0x80000000, 0xffffffff):
            c = case(random, defenders, attackers, some)
            c['note'] = 'defenders alive %d, attackers alive %d, a living warhead on the list' % (defenders, attackers)
            yield c
    for unit_type in range(25):
        c = case(random, 0, 3, [(unit_type, 1)])
        c['note'] = 'no defenders, one living unit of type %d' % unit_type
        yield c
    for units, note in (([], 'empty battle list'), ([(16, 0), (17, 0), (18, 0)], 'only dead warheads'),
                        ([(1, 1), (2, 0xff), (19, 1), (18, 0x80)], 'living warhead last (alive 0x80)'),
                        ([(1, 1)] * 6, 'six living infantry, no warhead'),
                        ([(0xffffffff, 1), (25, 1)], 'unit types -1 and 25, which no caller passes')):
        c = case(random, 0, 2, units)
        c['note'] = 'no defenders: ' + note
        yield c
    for _ in range(runs):
        n = random.randrange(0, 7)
        units = [(random.choice([random.randrange(25), random.choice(WARHEADS)]),
                  random.choice([0, 1, 0xff, random.randrange(256)])) for _ in range(n)]
        yield case(random, random.choice([0, 0, 1, random.randrange(20), random.getrandbits(32)]),
                   random.choice([0, 1, random.randrange(20), random.getrandbits(32)]), units)
