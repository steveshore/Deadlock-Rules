# Formula of 0x4636e0 SecondGeneratorNextShort, from
# rewrite\pseudocode\02_turn_flow\0x4636e0_SecondGeneratorNextShort.md
# Only the lower half of the second generator's seed (0x4b3e44) is used; the upper half is neither read nor written.
ADDRESS = 0x4636e0
KEEP = 24
SEED_LOWER = 0x4b3e44


def formula(m):
    lower = m.u32(SEED_LOWER)                                        # 0x4636e0
    lower = u32(lower * 22695477 + 1)                                # 0x4636e0-0x4636ea (lower 32 bits kept)
    m.set_u32(SEED_LOWER, lower)                                     # 0x4636eb
    return (lower >> 16) & 0x7fff                                    # 0x4636f0-0x4636f3


def cases(random, runs):
    for seed in (0, 1, 0xffffffff, 0x7fffffff, 0x80000000, 0xffffffff00000000, 0x123456789abcdef0):
        yield {'note': 'stream of 20 draws from seed 0x%x' % seed, 'second_seed': seed, 'repeat': 20}
    for _ in range(runs):
        yield {'second_seed': random.getrandbits(64)}
