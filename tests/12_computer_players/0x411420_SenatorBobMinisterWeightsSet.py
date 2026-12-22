# Formula of 0x411420 SenatorBobMinisterWeightsSet, from
# rewrite\pseudocode\12_computer_players\0x411420_SenatorBobMinisterWeightsSet.md
# ComputerPlayerMinisterSlotsSet 0x412de5 runs as its formula file. Nothing is stubbed.
ADDRESS = 0x411420
KEEP = 20
CREDITS = 0x4ed518                      # i32, player records (0x25e bytes from 0x4ed50c) + 0xc


def formula(m, player):
    if m.i32(u32(CREDITS + i32(player * 0x12f) * 2)) > 1000:                 # 0x411426-0x411437
        m.call(0x412de5, player, 0x4707e4, 0, site=0x411441)                # rich list
    else:
        m.call(0x412de5, player, 0x4707b4, 0, site=0x411450)                # Senator Bob's own list
    return None


def case(player, credits):
    return {'arguments': {'player': player}, 'globals': [[CREDITS + player * 0x25e, 'i32', credits]]}


def cases(random, runs):
    for credits in (1000, 1001, 0, -1, 0x7fffffff, -0x80000000):
        c = case(3, credits)
        c['note'] = 'credits %d' % credits
        yield c
    for player in (0, 6):
        c = case(player, 5000)
        c['note'] = 'player %d, rich' % player
        yield c
    for _ in range(runs):
        yield case(random.randrange(7), random.choice([random.randrange(-100, 3000), random.randrange(995, 1006),
                                                       random.getrandbits(32) - (1 << 31)]))
