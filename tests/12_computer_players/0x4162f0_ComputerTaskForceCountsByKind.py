# Formula of 0x4162f0 ComputerTaskForceCountsByKind, from
# rewrite\pseudocode\12_computer_players\0x4162f0_ComputerTaskForceCountsByKind.md
# The C runtime memset 0x45f34c runs as the exe's code and as its formula file.
ADDRESS = 0x4162f0
KEEP = 30

TASK_FORCES = 0x4b6904                  # 7 players x 8 records of 0x84 bytes
COUNTS = 0x4b5680                       # u32 per kind 0 to 14


def formula(m, player):
    task_forces = TASK_FORCES                                                # 0x4162f9
    counts = COUNTS                                                          # 0x4162fe
    m.call(0x45f34c, counts, 0, 0x3c, site=0x416308)                         # 0x416303-0x41630d
    index = 0                                                                # 0x416310
    while True:
        record = u32(task_forces + player * 0x420 + index * 0x84)
        if m.u32(record) == 9:                                               # 0x416312-0x416326
            m.set_u32(counts + 0xc, u32(m.u32(counts + 0xc) + 1))            # 0x416328
        kind = m.u32(record)                                                 # 0x41632b-0x41633b
        place = u32(counts + kind * 4)
        m.set_u32(place, u32(m.u32(place) + 1))                              # 0x41633e
        index = index + 1                                                    # 0x416341
        if not index < 8:                                                    # 0x416342-0x416345
            break
    return None


# ---------------------------------------------------------------- cases

def case(random, player, kinds, junk=True):
    g = [[TASK_FORCES + player * 0x420 + 0x84 * k, 'u32', kind] for k, kind in enumerate(kinds)]
    if junk:
        g += [[COUNTS + 4 * k, 'u32', random.getrandbits(32)] for k in range(15)]
    return {'arguments': {'player': player}, 'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(random, 0, [0] * 8), 'player 0, eight free records: kind 0 counts 8')
    yield noted(case(random, 6, [9] * 8), 'player 6, eight Ghosts: kind 9 and kind 3 count 8 each')
    yield noted(case(random, 3, [3, 9, 3, 9, 4, 5, 14, 0]), 'Attack and Ghosts mixed: kind 3 counts 4')
    yield noted(case(random, 3, [14, 13, 12, 11, 10, 1, 2, 6]), 'eight different kinds')
    yield noted(case(random, 3, [15, 0, 0, 0, 0, 0, 0, 0]), 'kind 15: the count just past the table (0x4b56bc) is raised')
    yield noted(case(random, 3, [0xffffffff, 0, 0, 0, 0, 0, 0, 0]), 'kind 0xffffffff: the word before the table is raised')
    for _ in range(runs):
        yield case(random, random.randrange(7), [random.choice([0, 0, 3, 9, random.randrange(15)]) for _ in range(8)],
                   junk=random.random() < 0.5)
