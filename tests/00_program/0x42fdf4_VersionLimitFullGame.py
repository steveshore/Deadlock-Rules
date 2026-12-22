# Formula of 0x42fdf4 VersionLimitFullGame, from
# rewrite\pseudocode\00_program\0x42fdf4_VersionLimitFullGame.md
ADDRESS = 0x42fdf4
KEEP = 40
LIMITS_POINTER = 0x479338                       # u32, the exe's initial value is 0x42fd99
FULL = {1: 7, 2: 5, 3: 10, 4: 5, 5: 6, 6: 1}     # jump table 0x42fe15, cases 1 to 6


def formula(m, key):
    key = u32(key)                                                   # 0x42fdf7
    if m.u32(LIMITS_POINTER) == 0x42fdf4 and 1 <= key <= 6:          # 0x42fdfa-0x42fe0e (key > 6 unsigned and case 0 go to limited)
        return FULL[key]                                             # 0x42fe31-0x42fe59
    return m.call(0x42fd99, key, site=0x42fe5c)                      # limited: VersionLimitLimitedVersion(key)


def cases(random, runs):
    for pointer in (0x42fdf4, 0x42fd99, 0):
        for key in (0, 1, 2, 3, 4, 5, 6, 7, 0x80000000, 0xffffffff):
            yield {'note': 'pointer 0x%x, key %d' % (pointer, key), 'arguments': {'key': key},
                   'globals': [[LIMITS_POINTER, 'u32', pointer]]}
    for _ in range(runs):
        pointer = random.choice([0x42fdf4, 0x42fdf4, 0x42fd99, random.getrandbits(32)])
        yield {'arguments': {'key': random.choice([random.randrange(0, 10), random.getrandbits(32)])},
               'globals': [[LIMITS_POINTER, 'u32', pointer]]}
