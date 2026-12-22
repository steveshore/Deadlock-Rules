# Formula of 0x4350f5 FlagBitsOfAllTerritoriesClear, from
# rewrite\pseudocode\03_territories\0x4350f5_FlagBitsOfAllTerritoriesClear.md
ADDRESS = 0x4350f5
KEEP = 12
TERRITORIES = 0x4f241e
TERRITORIES_END = 0x521e3e


def formula(m, mask):
    keep = u32(~mask)                                                        # 0x4350f8-0x4350fb
    territory = TERRITORIES                                                  # 0x4350fd
    while True:
        m.set_u32(territory + 0x1c, m.u32(territory + 0x1c) & keep)          # 0x435104
        territory = territory + 0x6ce                                        # 0x435107
        if not territory < TERRITORIES_END:                                  # 0x43510c-0x435111
            break


def case(random, mask, flags):
    return {'arguments': {'mask': mask},
            'globals': [[TERRITORIES + n * 0x6ce + 0x1c, 'u32', f] for n, f in flags.items()]}


def cases(random, runs):
    c = case(random, 0, {0: 0xffffffff, 111: 0x1234})
    c['note'] = 'mask 0: nothing cleared'
    yield c
    c = case(random, 0xffffffff, {0: 0xffffffff, 111: 0xffffffff})
    c['note'] = 'mask all: territories 0 and 111 cleared'
    yield c
    for _ in range(runs):
        yield case(random, random.choice([0xe00, 0x1000 << random.randrange(7), random.getrandbits(32)]),
                   {n: random.getrandbits(32) for n in random.sample(range(112), random.randrange(1, 8))})
