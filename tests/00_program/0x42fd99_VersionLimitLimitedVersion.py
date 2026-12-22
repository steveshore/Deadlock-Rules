# Formula of 0x42fd99 VersionLimitLimitedVersion, from
# rewrite\pseudocode\00_program\0x42fd99_VersionLimitLimitedVersion.md
ADDRESS = 0x42fd99
KEEP = 30
LIMITED = {1: 2, 2: 2, 3: 3, 4: 2, 5: 4, 6: 0}      # jump table 0x42fdab, cases 1 to 6


def formula(m, key):
    key = u32(key)                                                   # 0x42fd9c
    if key > 6:                                                      # 0x42fd9f-0x42fda2 (unsigned)
        return 0                                                     # other_key 0x42fdee
    if key == 0:                                                     # 0x42fda4 case 0 goes to other_key
        return 0
    return LIMITED[key]                                              # 0x42fdc7-0x42fdec


def cases(random, runs):
    for key in (0, 1, 2, 3, 4, 5, 6, 7, 8, 0x7fffffff, 0x80000000, 0xffffffff):
        yield {'note': 'key %d' % key, 'arguments': {'key': key}}
    for _ in range(runs):
        yield {'arguments': {'key': random.choice([random.randrange(0, 10), random.getrandbits(32)])}}
