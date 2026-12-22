# Formula of 0x4117f7 WilliamTheCoolMinisterWeightsSet, from
# rewrite\pseudocode\12_computer_players\0x4117f7_WilliamTheCoolMinisterWeightsSet.md
# ComputerPlayerMinisterSlotsSet 0x412de5 runs as its formula file. Nothing is stubbed.
ADDRESS = 0x4117f7
KEEP = 20
CREDITS = 0x4ed518                      # i32, player records (0x25e bytes from 0x4ed50c) + 0xc
ENEMY_MASKS = 0x4b5330


def formula(m, player):
    if m.i32(u32(CREDITS + i32(player * 0x12f) * 2)) > 1000:                 # 0x4117fd-0x41180e
        m.call(0x412de5, player, 0x470910, 0, site=0x411818)                # rich list
    elif m.u32(u32(ENEMY_MASKS + player * 4)) != 0:                          # 0x41181f-0x411827
        m.call(0x412de5, player, 0x4708e0, 0, site=0x411831)                # war list
    else:
        m.call(0x412de5, player, 0x4708b0, 0, site=0x411840)                # William the Cool's own list
    return None


def case(player, credits, mask):
    return {'arguments': {'player': player}, 'globals': [[CREDITS + player * 0x25e, 'i32', credits],
                                                         [ENEMY_MASKS + player * 4, 'u32', mask]]}


def cases(random, runs):
    for credits in (1000, 1001, 0, -1, 0x7fffffff, -0x80000000):
        for mask in (0, 1, 0x80000000):
            c = case(3, credits, mask)
            c['note'] = 'credits %d, enemy mask 0x%x' % (credits, mask)
            yield c
    for player in (0, 6):
        c = case(player, 5, 0x10)
        c['note'] = 'player %d, at war' % player
        yield c
    for _ in range(runs):
        yield case(random.randrange(7), random.choice([random.randrange(-100, 3000), random.randrange(995, 1006),
                                                       random.getrandbits(32) - (1 << 31)]),
                   random.choice([0, 0, random.getrandbits(7), random.getrandbits(32)]))
