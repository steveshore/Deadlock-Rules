# Formula of 0x440696 FirstGeneratorNext, from rewrite\pseudocode\02_turn_flow\0x440696_FirstGeneratorNext.md
# (spec Formulas 30). Helpers u32, i32, sx8, sx16, quotient, remainder, ANY are given by the harness.
ADDRESS = 0x440696
KEEP = 24
FIRST_GENERATOR_SEED = 0x4dd924


def formula(m):
    seed = u32(m.u32(FIRST_GENERATOR_SEED) * 1103515245 + 12345)     # 0x440696-0x4406a0
    m.set_u32(FIRST_GENERATOR_SEED, seed)                            # 0x4406a5
    return (m.u32(FIRST_GENERATOR_SEED) >> 16) & 0x7fff              # 0x4406aa-0x4406b2


def cases(random, runs):
    # streams: the routine called 20 times in a row from one seed (test kind T2)
    for seed in (0, 1, 0x7fffffff, 0x80000000, 0xffffffff, 12345, 0x41C64E6D):
        yield {'note': 'stream of 20 draws from seed 0x%x' % seed, 'first_seed': seed, 'repeat': 20}
    for k in range(32):
        yield {'note': 'one bit set: bit %d' % k, 'first_seed': 1 << k}
    for _ in range(runs):
        yield {'first_seed': random.getrandbits(32)}
