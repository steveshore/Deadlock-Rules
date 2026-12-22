# Formula of 0x412dc2 ComputerPlayerMinistersNewGameStepsRun, from
# rewrite\pseudocode\12_computer_players\0x412dc2_ComputerPlayerMinistersNewGameStepsRun.md
# The six minister steps run as their own formula files.
ADDRESS = 0x412dc2
KEEP = 8


def formula(m):
    m.call(0x417ef9, site=0x412dc5)                                  # 0x412dc5 DefenseMinisterNewGameStepEmpty
    m.call(0x41b773, site=0x412dca)                                  # 0x412dca WarMinisterNewGameStepUnreadBlockClear
    m.call(0x41885c, site=0x412dcf)                                  # 0x412dcf GovernmentMinisterNewGameStepEmpty
    m.call(0x418054, site=0x412dd4)                                  # 0x412dd4 CommerceMinisterNewGameStepEmpty
    m.call(0x41956d, site=0x412dd9)                                  # 0x412dd9 LaborMinisterNewGameStepEmpty
    m.call(0x419a81, site=0x412dde)                                  # 0x412dde TechnologyMinisterNewGameResearchWishesReset
    return None                                                      # 0x412de3-0x412de4


def cases(random, runs):
    yield {'note': 'the exe image'}
    yield {'note': 'junk in the cleared block, the wishes, the counters and the starting wishes',
           'globals': [[0x4b5fa0 + 4 * k, 'u32', 0xffffffff] for k in range(42)] +
                      [[0x4b58f0 + 4 * k, 'u32', random.getrandbits(32)] for k in range(42)] +
                      [[0x4b5998 + 2 * k, 'u16', random.getrandbits(16)] for k in range(42)] +
                      [[0x476a58 + 4 * k, 'u32', random.getrandbits(32)] for k in range(6)]}
    for _ in range(min(runs, 20)):
        g = [[random.choice([0x4b5fa0, 0x4b58f0, 0x4b5998]) + 4 * random.randrange(20), 'u32', random.getrandbits(32)]
             for _ in range(random.randrange(10))]
        yield {'globals': g}
