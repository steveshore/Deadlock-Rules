# Formula of 0x415138 PsychoPsusieMessageReaction, from
# rewrite\pseudocode\12_computer_players\0x415138_PsychoPsusieMessageReaction.md
# FirstGeneratorNext 0x440696 and DiplomacyMessageQueueAdd 0x42b204 run as their formula files.
# Stubbed on both sides (calls and arguments compared): the send routines 0x446924, 0x445617, 0x4455d8
# (answer 0) and the allocator 0x41f1a0 (a function stub handing out the fake-heap block 0x20200000;
# not reached here).
ADDRESS = 0x415138
KEEP = 40


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

QUIT_FLAG = 0x4dd918
REACTION_FLAGS = 0x4b53c8
PATROL_FLAGS = 0x4b53c0
PLAYER_RACE = 0x4ed50e
PLAYER_TYPE = 0x4ed50d
REACTION_TABLE = 0x470f1e
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8
WRITE_POSITION, READ_POSITION = 0x478eac, 0x478ea8

# the switch through the byte table 0x41519e and the jump table 0x4151f7: message -> (chance, kind)
CASES = {3: (5, 0), 8: (75, 2), 12: (75, 2), 14: (50, 3), 16: (50, 4), 21: (50, 5), 19: (50, 6),
         22: (10, 7), 31: (25, 8), 43: (10, 9), 44: (5, 10), 53: (50, 11), 54: (80, 12), 32: (20, 13),
         33: (30, 14), 37: (70, 15), 61: (5, 16), 63: (75, 17), 64: (50, 18), 84: (50, 19), 88: (50, 20)}


def formula(m, player, message, text_argument_1, text_argument_2, text_argument_3, text_argument_4,
            other_colony, territory):
    kind = -1                                                                # 0x415144
    chance = 0                                                               # 0x415147
    if m.u32(QUIT_FLAG) != 0:                                                # 0x415149-0x415150
        return None
    if m.u32(u32(REACTION_FLAGS + 4 * player)) != 0:                         # 0x415156-0x41515e
        return None
    if message == 14:                                                        # 0x415164-0x415167
        m.set_u8(u32(PATROL_FLAGS + player), 2)                              # 0x415169-0x415170
    elif message in (16, 21, 19):                                            # 0x415172-0x41517f
        m.set_u8(u32(PATROL_FLAGS + player), 1)                              # 0x415181
    if u32(message) <= 88:                                                   # 0x415188-0x41518b
        if message in CASES:                                                 # 0x415191-0x41535f
            chance, kind = CASES[message]
    if kind == -1:                                                           # 0x415364-0x415367
        return None
    roll = m.call(0x440696, site=0x415369)                                   # FirstGeneratorNext
    if u32(roll) % 100 >= chance:                                            # 0x41536e-0x415379
        return None
    race = m.i8(u32(PLAYER_RACE + 0x25e * player))                           # 0x41537b-0x415381
    entry = u32(REACTION_TABLE + race * 0xaaa + kind * 0x82)                 # 0x415389-0x415397
    if m.u8(u32(entry + 4)) == 0:                                            # 0x41539d-0x4153a1
        return None
    roll2 = m.call(0x440696, site=0x4153a3)                                  # FirstGeneratorNext
    clip_place = u32(roll2) % m.u8(u32(entry + 4))                           # 0x4153a8-0x4153b1
    clip = m.i16(u32(entry + 6 + 2 * clip_place))                            # 0x4153b3
    m.set_u32(u32(REACTION_FLAGS + 4 * player), 1)                           # 0x4153b8
    m.call(0x42b204, player, 0x7f, kind, clip, text_argument_2, text_argument_3, text_argument_4,
           site=0x4153d1)                                                    # DiplomacyMessageQueueAdd
    return None


def case(random, player, message, quit_flag=0, reaction_flag=0, race=None, clip_count=None, kind=None):
    c = {'arguments': {'player': player, 'message': message,
                       'text_argument_1': random.getrandbits(32), 'text_argument_2': random.getrandbits(32),
                       'text_argument_3': random.getrandbits(32), 'text_argument_4': random.getrandbits(32),
                       'other_colony': random.randrange(7), 'territory': random.randrange(200)},
         'globals': [[QUIT_FLAG, 'u32', quit_flag], [REACTION_FLAGS + 4 * player, 'u32', reaction_flag],
                     [PLAYER_RACE + 0x25e * player, 'i8', random.randrange(7) if race is None else race],
                     [PATROL_FLAGS + player, 'u8', random.randrange(3)],
                     [PLAYER_TYPE + 0x25e * player, 'i8', random.choice([3, 4, 5, 6, 1])],
                     [LOCAL_PLAYER, 'u32', random.randrange(7)], [HOST_PLAYER, 'u32', random.randrange(7)]],
         'first_seed': random.getrandbits(32)}
    if clip_count is not None:
        c['globals'].append([REACTION_TABLE + c['globals'][2][2] * 0xaaa + kind * 0x82 + 4, 'u8', clip_count])
    return c


def cases(random, runs):
    for message in sorted(CASES) + [0, 1, 2, 4, 15, 17, 18, 20, 38, 87, 89, 90, -1, -14, 0x7fffffff]:
        for _ in range(2):
            c = case(random, random.randrange(7), message)
            c['note'] = 'message %d' % message
            yield c
    c = case(random, 2, 14, quit_flag=1)
    c['note'] = 'quitting: nothing, the patrol flag kept'
    yield c
    c = case(random, 2, 14, reaction_flag=1)
    c['note'] = 'already reacted this turn: nothing, the patrol flag kept'
    yield c
    c = case(random, 2, 14, reaction_flag=0x100)
    c['note'] = 'reaction flag 0x100 (any bit): nothing'
    yield c
    for count in (0, 1, 255):
        for seed in range(6):
            c = case(random, 3, 54, race=seed % 7, clip_count=count, kind=12)
            c['note'] = 'message 54 (chance 80), clip count %d' % count
            yield c
    for race in (0, 6, -1):
        c = case(random, 1, 3, race=race)
        c['note'] = 'race %d' % race
        yield c
    for _ in range(runs):
        message = random.choice(sorted(CASES) * 3 + [random.randrange(-5, 100)])
        yield case(random, random.randrange(7), message, random.choice([0] * 9 + [1]),
                   random.choice([0] * 5 + [1]), random.randrange(7))
