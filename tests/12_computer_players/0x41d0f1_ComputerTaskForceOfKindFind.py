# Formula of 0x41d0f1 ComputerTaskForceOfKindFind, from
# rewrite\pseudocode\12_computer_players\0x41d0f1_ComputerTaskForceOfKindFind.md
ADDRESS = 0x41d0f1
KEEP = 30
TASK_FORCES = 0x4b6904          # 7 players x 8 records of 0x84 bytes


def formula(m, player, kind):
    kind = u32(kind)                                                         # 0x41d0f7
    task_forces = TASK_FORCES                                                # 0x41d0fd
    index = 0                                                                # 0x41d102
    while True:
        index_words = u32((index << 5) + index)                              # 0x41d104-0x41d109
        player_records = u32(task_forces + player * 0x84 * 8)                # 0x41d10b-0x41d111
        if kind == m.u32(u32(player_records + index_words * 4)):             # 0x41d114-0x41d117
            return u32(task_forces + player * 0x420 + index * 0x84)          # 0x41d119-0x41d12b
        index = index + 1                                                    # 0x41d12d
        if not index < 8:                                                    # 0x41d12e-0x41d131
            break
    return 0                                                                 # 0x41d133


def case(random, player, kind, kinds, table_player=None):
    """kinds: the kind of each of the 8 records of table_player (the player by default)."""
    owner = player if table_player is None else table_player
    globals_ = [[TASK_FORCES + owner * 0x420 + index * 0x84, 'u32', k] for index, k in enumerate(kinds)]
    return {'arguments': {'player': player, 'kind': kind}, 'globals': globals_}


def cases(random, runs):
    for player in range(7):
        c = case(random, player, 3, [0] * 8)
        c['note'] = 'player %d, no record of kind 3' % player
        yield c
        c = case(random, player, 14, [0] * 7 + [14])
        c['note'] = 'player %d, kind 14 only in the last record (index 7)' % player
        yield c
    c = case(random, 2, 9, [9, 9, 3, 0, 9, 0, 0, 0])
    c['note'] = 'several of the kind: the first (index 0)'
    yield c
    c = case(random, 2, 0, [3, 3, 0, 3, 3, 3, 3, 3])
    c['note'] = 'kind 0 None asked: the first free record'
    yield c
    c = case(random, 4, 0x100000003, [3] * 8)
    c['note'] = 'kind with high bits: only the lower 32 bits count'
    yield c
    c = case(random, 4, 0xffffffff, [0xffffffff] + [0] * 7)
    c['note'] = 'kind 0xffffffff'
    yield c
    c = case(random, -1, 3, [0, 0, 3, 0, 0, 0, 0, 0], table_player=-1)
    c['note'] = 'player -1: the bytes before the table'
    yield c
    c = case(random, 7, 3, [0, 0, 0, 0, 0, 3, 0, 0], table_player=7)
    c['note'] = 'player 7: the bytes after the table'
    yield c
    c = case(random, 0x10000000, 3, [0] * 8, table_player=0)
    c['note'] = 'player 0x10000000: x 0x420 keeps the lower 32 bits, 0, so player 0 records'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        kinds = [random.choice([0, 0, 3, 9, 14, random.randrange(15)]) for _ in range(8)]
        yield case(random, player, random.choice([3, 9, 14, random.randrange(15)]), kinds)
