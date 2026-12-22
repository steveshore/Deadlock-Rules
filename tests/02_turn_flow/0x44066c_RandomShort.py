# Formula of 0x44066c RandomShort, from rewrite\pseudocode\02_turn_flow\0x44066c_RandomShort.md
# SecondGeneratorNextShort 0x4636e0 runs as its own formula file. The argument is never read.
ADDRESS = 0x44066c
KEEP = 24


def formula(m, unused):
    result = m.call(0x4636e0, site=0x44066f)                         # 0x44066f SecondGeneratorNextShort, 0 to 32,767
    return result                                                    # 0x440674-0x440675 ret 4


def cases(random, runs):
    for seed in (0, 1, 0xffffffff, 0xffffffffffffffff):
        for unused in (0, 0x47fe05, 0xffffffff):
            yield {'note': 'seed 0x%x, argument 0x%x (never read)' % (seed, unused),
                   'arguments': {'unused': unused}, 'second_seed': seed}
    yield {'note': 'stream of 20 draws', 'arguments': {'unused': 0x47fe05}, 'second_seed': 0x5eed, 'repeat': 20}
    for _ in range(runs):
        yield {'arguments': {'unused': random.getrandbits(32)}, 'second_seed': random.getrandbits(64)}
