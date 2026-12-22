# Formula of 0x4636fc SecondGeneratorNext, from rewrite\pseudocode\02_turn_flow\0x4636fc_SecondGeneratorNext.md
ADDRESS = 0x4636fc
KEEP = 24
SEED_LOWER, SEED_UPPER = 0x4b3e44, 0x4b3e48


def formula(m):
    upper = m.u32(SEED_UPPER)                                # 0x4636fe
    lower = m.u32(SEED_LOWER)                                # 0x463704
    middle = upper                                           # 0x46370a-0x46370c
    if upper != 0:
        middle = u32(upper * 0x4e35)                         # 0x463711-0x46371a
    middle = u32(middle + u32(0x15a4 * lower))               # 0x46371c-0x46371f
    product = lower * 0x4e35                                 # 0x463721-0x463722 (64 bits)
    new_upper = u32((product >> 32) + middle)                # 0x463724
    new_lower = u32((product & 0xffffffff) + 1)              # 0x463726
    carry = 1 if (product & 0xffffffff) == 0xffffffff else 0
    new_upper = u32(new_upper + carry)                       # 0x463729
    m.set_u32(SEED_LOWER, new_lower)                         # 0x46372c, 0x463730
    m.set_u32(SEED_UPPER, new_upper)                         # 0x46372e, 0x463736
    return new_upper & 0x7fffffff                            # 0x46373c-0x46373e


def cases(random, runs):
    for seed in (0, 1, 0xffffffff, 0x100000000, 0xffffffffffffffff, 0x8000000000000000):
        yield {'note': 'stream of 20 draws from seed 0x%x' % seed, 'second_seed': seed, 'repeat': 20}
    # the carry out of the lower half: lower x 0x4E35 ends in 0xFFFFFFFF
    lower = (0xffffffff * pow(0x4e35, -1, 1 << 32)) & 0xffffffff
    for upper in (0, 1, 0xffffffff):
        yield {'note': 'carry from the lower half, upper half 0x%x' % upper, 'second_seed': upper << 32 | lower}
    for _ in range(runs):
        yield {'second_seed': random.getrandbits(64)}
        yield {'second_seed': random.getrandbits(32)}        # upper half 0: the skipped multiply
