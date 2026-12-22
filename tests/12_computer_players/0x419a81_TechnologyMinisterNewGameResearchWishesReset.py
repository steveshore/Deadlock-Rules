# Formula of 0x419a81 TechnologyMinisterNewGameResearchWishesReset, from
# rewrite\pseudocode\12_computer_players\0x419a81_TechnologyMinisterNewGameResearchWishesReset.md
# The memory fill 0x45f34c (memset) runs as its own formula file.
ADDRESS = 0x419a81
KEEP = 16
WISHES = 0x4b58f0                       # 7 players x 6 ministers, 32-bit technology numbers
START_WISHES = 0x476a58                 # 6 x 32-bit starting wish of each minister
TURN_COUNTERS = 0x4b5998                # 7 x 6 x 16-bit research turn counters


def formula(m):
    wishes = WISHES                                                  # 0x419a87
    start_wishes = START_WISHES                                      # 0x419a8c
    m.call(0x45f34c, TURN_COUNTERS, 0, 0x54, site=0x419a9a)          # 0x419a91-0x419a9f memset
    player = 0                                                       # 0x419aa2
    while True:
        minister = 0                                                 # 0x419aa4
        while True:
            m.set_u32(wishes + player * 24 + minister * 4, m.u32(start_wishes + minister * 4))   # 0x419aa6-0x419aaf
            minister = minister + 1                                  # 0x419ab2
            if not minister < 6:                                     # 0x419ab3-0x419ab6
                break
        player = player + 1                                          # 0x419ab8
        if not player < 7:                                           # 0x419ab9-0x419abc
            break
    return None


def cases(random, runs):
    yield {'note': 'the exe image (its own starting wishes)'}
    yield {'note': 'starting wishes changed, junk in the wishes and the counters',
           'globals': [[START_WISHES + 4 * k, 'u32', random.getrandbits(32)] for k in range(6)] +
                      [[WISHES + 4 * k, 'u32', 0xffffffff] for k in range(42)] +
                      [[TURN_COUNTERS + 2 * k, 'u16', 0xffff] for k in range(42)]}
    for _ in range(min(runs, 30)):
        g = [[START_WISHES + 4 * k, 'u32', random.choice([random.randrange(36), random.getrandbits(32)])]
             for k in random.sample(range(6), random.randrange(7))]
        g += [[WISHES + 4 * random.randrange(42), 'u32', random.getrandbits(32)] for _ in range(random.randrange(5))]
        g += [[TURN_COUNTERS + 2 * random.randrange(42), 'u16', random.getrandbits(16)] for _ in range(random.randrange(5))]
        yield {'globals': g}
