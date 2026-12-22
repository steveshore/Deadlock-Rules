# Formula of 0x4636cc SecondGeneratorSetSeed, from
# rewrite\pseudocode\00_program\0x4636cc_SecondGeneratorSetSeed.md
ADDRESS = 0x4636cc
KEEP = 20
SEED_LOWER = 0x4b3e44
SEED_UPPER = 0x4b3e48


def formula(m, seed):
    m.set_u32(SEED_LOWER, seed)                                      # 0x4636cf-0x4636d2
    m.set_u32(SEED_UPPER, 0)                                         # 0x4636d7-0x4636d9
    return None


def cases(random, runs):
    for seed in (0, 1, 0x7fffffff, 0x80000000, 0xffffffff):
        yield {'note': 'seed 0x%x over a seed with both halves set' % seed, 'arguments': {'seed': seed},
               'second_seed': 0xffffffffffffffff}
    for _ in range(runs):
        yield {'arguments': {'seed': random.getrandbits(32)}, 'second_seed': random.getrandbits(64)}
