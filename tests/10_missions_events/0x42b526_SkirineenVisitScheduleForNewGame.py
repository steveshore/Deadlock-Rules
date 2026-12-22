# Formula of 0x42b526 SkirineenVisitScheduleForNewGame, from
# rewrite\pseudocode\10_missions_events\0x42b526_SkirineenVisitScheduleForNewGame.md
# SkirineenVisitCheckAndSchedule 0x42b445 runs as its own formula file (mode 1: one draw, no Windows call).
ADDRESS = 0x42b526
KEEP = 30
TURN = 0x4ed500
NEXT_VISIT = 0x478eb4


def formula(m):
    m.call(0x42b445, 1, site=0x42b52b)                               # 0x42b529-0x42b52b
    return None                                                      # 0x42b530-0x42b531


def cases(random, runs):
    for turn in (0, 1, 21, 22, 23, -1, 0x7fffffff, -0x80000000):
        yield {'note': 'turn %d' % turn, 'globals': [[TURN, 'i32', turn], [NEXT_VISIT, 'i32', 5]],
               'first_seed': random.getrandbits(32)}
    for _ in range(runs):
        yield {'globals': [[TURN, 'i32', random.choice([random.randrange(300), i32(random.getrandbits(32))])],
                           [NEXT_VISIT, 'i32', i32(random.getrandbits(32))]],
               'first_seed': random.getrandbits(32)}
