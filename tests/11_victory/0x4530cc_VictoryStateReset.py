# Formula of 0x4530cc VictoryStateReset, from
# rewrite\pseudocode\11_victory\0x4530cc_VictoryStateReset.md
# The count 0x453109 is stubbed (its own formula file covers it); the memory fill 0x45f34c runs as its formula file.
ADDRESS = 0x4530cc
KEEP = 10
STUBS = {0x453109: 0}


def formula(m):
    m.call(0x453109, site=0x4530cf)
    m.set_u32(0x57e850, 0)                                                   # game won flag
    m.set_u32(0x57e870, m.u32(0x47fb4c))                                     # City Center target from the option
    m.call(0x45f34c, 0x57e874, 0, 0xe, site=0x4530ee)
    m.call(0x45f34c, 0x57e882, 0, 0xe, site=0x4530ff)
    return None


def cases(random, runs):
    for option in [2, 3, 5, 7, 10, 0] + [random.getrandbits(32) for _ in range(runs // 20)]:
        yield {'globals': [['0x47fb4c', 'u32', option], ['0x57e850', 'u32', random.getrandbits(32)], ['0x57e870', 'u32', random.getrandbits(32)]]
               + [[hex(0x57e874 + 2 * k), 'u16', random.getrandbits(16)] for k in range(14)]}
