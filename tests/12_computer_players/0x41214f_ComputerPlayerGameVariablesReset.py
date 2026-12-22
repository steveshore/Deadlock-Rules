# Formula of 0x41214f ComputerPlayerGameVariablesReset, from
# rewrite\pseudocode\12_computer_players\0x41214f_ComputerPlayerGameVariablesReset.md
# The memory fill 0x45f34c, ComputerPlayerPersonalitySetup 0x4120a4 and ComputerPlayerMinistersNewGameStepsRun
# 0x412dc2 (with its six minister steps) run as their own formula files. As in 0x4120a4's file, the five
# personality setup routines it calls through player + 0x46 are stubbed (answer 0; calls and arguments compared).
# Player types above 7 are not among the cases (0x4120a4's table has no bound).
ADDRESS = 0x41214f
KEEP = 16
STUBS = {0x4115ba: 0, 0x4117b0: 0, 0x411c9d: 0, 0x411ea8: 0, 0x411ce8: 0}
PLAYER_TYPE = 0x4ed50d                  # i8, player records (0x25e bytes from 0x4ed50c) + 1
CLEARED = [(0x4b6904, 0x1ce0), (0x4b5330, 0x1c), (0x4b526c, 0xc4), (0x4b5250, 0x1c), (0x4b5234, 0x1c),
           (0x4b534c, 0x1c), (0x4b85e4, 0x1c)]


def formula(m):
    m.call(0x45f34c, 0x4b6904, 0, 0x1ce0, site=0x41215f)             # 0x412153-0x412164 task-force records
    m.call(0x45f34c, 0x4b5330, 0, 0x1c, site=0x412170)               # 0x412167-0x412175 enemy masks
    m.call(0x45f34c, 0x4b526c, 0, 0xc4, site=0x412184)               # 0x412178-0x412189 diplomacy values
    m.call(0x45f34c, 0x4b5250, 0, 0x1c, site=0x412195)               # 0x41218c-0x41219a aggression values
    m.call(0x45f34c, 0x4b5234, 0, 0x1c, site=0x4121a6)               # 0x41219d-0x4121ab defense levels
    m.call(0x45f34c, 0x4b534c, 0, 0x1c, site=0x4121b7)               # 0x4121ae-0x4121bc extra worker masks
    m.call(0x45f34c, 0x4b85e4, 0, 0x1c, site=0x4121c8)               # 0x4121bf-0x4121cd Ghosts flags
    player = 0                                                       # 0x4121d0
    while True:
        if m.i8(u32(PLAYER_TYPE + i32(player * 0x12f * 2))) >= 3:    # 0x4121d2-0x4121e3
            m.call(0x4120a4, player, site=0x4121e6)                  # 0x4121e5-0x4121e6
        player = player + 1                                          # 0x4121eb
        if not player < 7:                                           # 0x4121ec-0x4121ef
            break
    m.call(0x412dc2, site=0x4121f1)                                  # 0x4121f1
    return None


def case(random, types, junk=0):
    g = [[PLAYER_TYPE + p * 0x25e, 'i8', t] for p, t in enumerate(types)]
    for _ in range(junk):
        base, size = random.choice(CLEARED)
        g.append([base + random.randrange(size // 4) * 4, 'u32', random.getrandbits(32)])
    return {'globals': g, 'first_seed': random.getrandbits(32), 'second_seed': random.getrandbits(64)}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(random, []), 'the exe image (every player type 0)')
    yield noted(case(random, [1, 2, 2, 2, 2, 2, 2], 30), 'one human, six of type 2 (below 3), junk in the cleared tables')
    yield noted(case(random, [1, 3, 4, 5, 6, 7, 3]), 'computers of types 3 to 7')
    yield noted(case(random, [7] * 7, 10), 'every player of type 7')
    yield noted(case(random, [-1, -128, 0, 2, 3, -3, 127 & 0]), 'negative types (below 3)')
    for _ in range(min(runs, 30)):
        yield case(random, [random.choice([0, 1, 2, random.randrange(3, 8), random.randrange(-128, 3)]) for _ in range(7)],
                   random.randrange(0, 20))
