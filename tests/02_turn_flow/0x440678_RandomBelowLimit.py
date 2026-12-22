# Formula of 0x440678 RandomBelowLimit, from rewrite\pseudocode\02_turn_flow\0x440678_RandomBelowLimit.md
ADDRESS = 0x440678
KEEP = 30


def formula(m, limit, unused):
    if limit == 0:                                           # 0x44067f-0x440681
        return 0                                             # 0x44068f
    draw = m.call(0x4636fc, site=0x440683)                   # SecondGeneratorNext, 0..2147483647
    return remainder(draw, limit)                            # 0x440688-0x44068d (idiv)


def cases(random, runs):
    for limit in (0, 1, 2, 5, 36, 100, 0x7fffffff, -1, -2, -100, -0x80000000):
        yield {'note': 'limit %d' % limit, 'arguments': {'limit': limit, 'unused': 0x47f3a9},
               'second_seed': random.getrandbits(64)}
    for _ in range(runs):
        limit = random.choice([random.randrange(1, 101), random.randrange(1, 1 << 31), random.getrandbits(32)])
        yield {'arguments': {'limit': limit, 'unused': random.getrandbits(32)},
               'second_seed': random.getrandbits(64)}
