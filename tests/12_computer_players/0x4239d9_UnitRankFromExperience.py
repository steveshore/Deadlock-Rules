# Formula of 0x4239d9 UnitRankFromExperience, from
# rewrite\pseudocode\08_units_movement\0x4239d9_UnitRankFromExperience.md
ADDRESS = 0x4239d9
KEEP = 20


def formula(m, experience):
    if experience < 100:                 # 0x4239df-0x4239e2
        return 0
    if experience <= 400:                # 0x4239e8-0x4239ed
        return 1
    return 2                             # 0x4239f6


def cases(random, runs):
    for value in (-0x80000000, -32768, -1, 0, 99, 100, 101, 399, 400, 401, 598, 32767, 0x7fffffff):
        yield {'note': 'experience %d' % value, 'arguments': {'experience': value}}
    for _ in range(runs):
        yield {'arguments': {'experience': random.choice([random.randrange(-50, 700), i32(random.getrandbits(32))])}}
