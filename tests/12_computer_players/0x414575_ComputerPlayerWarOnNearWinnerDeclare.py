# Formula of 0x414575 ComputerPlayerWarOnNearWinnerDeclare, from
# rewrite\pseudocode\12_computer_players\0x414575_ComputerPlayerWarOnNearWinnerDeclare.md
# DiplomacyMessageQueueAdd 0x42b204 and ComputerPlayerWarDeclare 0x41447d run as their formula files (and
# through them 0x41444c, 0x4143c0, 0x41cf43, 0x440696).
# Stubbed on both sides (calls and arguments compared), as in 0x42b204's file: the send routines 0x446924,
# 0x445617, 0x4455d8 (answer 0) and the allocator 0x41f1a0 (the fake-heap block 0x20200000 up to 64 bytes).
ADDRESS = 0x414575
KEEP = 30


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

CITY_CENTERS = 0x57e854                 # i32 x 7 finished City Centers per player
VICTORY_TARGET = 0x57e870               # i32 City Center victory target
PLAYER_TYPE = 0x4ed50d                  # i8, player records + 1, 0x25e bytes each
ENEMY_MASKS = 0x4b5330
COMPUTER_FLAGS = 0x47fb5c
WRITE_POSITION, READ_POSITION = 0x478eac, 0x478ea8
RING_FIRST = 0x4bf91c
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8


def formula(m, player):
    city_centers = CITY_CENTERS                                              # 0x41457e
    leader = 0                                                               # 0x414583
    while True:
        if m.i32(u32(city_centers + leader * 4)) > m.i32(u32(city_centers + player * 4)):     # 0x414585-0x41458b
            if m.i32(u32(city_centers + leader * 4)) >= i32(m.i32(VICTORY_TARGET) - 2):       # 0x41458d-0x41459b
                other = 0                                                    # 0x41459d
                while True:
                    if m.i8(u32(PLAYER_TYPE + i32(other * 0x25e))) != 0:     # 0x41459f-0x4145ad
                        if m.i8(u32(PLAYER_TYPE + i32(other * 0x25e))) < 3 and leader != other:   # 0x4145af-0x4145c4
                            m.call(0x42b204, player, u32(1 << (other & 31)), -1, 3, leader, 0, 0,
                                   site=0x4145da)                            # DiplomacyMessageQueueAdd
                    other = other + 1                                        # 0x4145df
                    if not other < 7:                                        # 0x4145e0-0x4145e3
                        break
                m.call(0x41447d, player, leader, site=0x4145e7)             # ComputerPlayerWarDeclare
                return 1                                                     # 0x4145ec-0x4145f1
        leader = leader + 1                                                  # 0x4145f3
        if not leader < 7:                                                   # 0x4145f4-0x4145f7
            break
    return 0                                                                 # 0x4145f9


def case(random, player, centers, target, types, masks=None, flags=0, local=0, host=0, write_entry=3, read_entry=20):
    g = [[CITY_CENTERS + 4 * p, 'i32', n] for p, n in enumerate(centers)]
    g += [[VICTORY_TARGET, 'i32', target], [COMPUTER_FLAGS, 'u8', flags],
          [WRITE_POSITION, 'u32', RING_FIRST + 0x1c * write_entry], [READ_POSITION, 'u32', RING_FIRST + 0x1c * read_entry],
          [LOCAL_PLAYER, 'u32', local], [HOST_PLAYER, 'u32', host]]
    g += [[PLAYER_TYPE + 0x25e * p, 'i8', t] for p, t in enumerate(types)]
    g += [[ENEMY_MASKS + 4 * p, 'u32', mask] for p, mask in enumerate(masks or [0] * 7)]
    return {'arguments': {'player': player}, 'globals': g, 'first_seed': random.getrandbits(32)}


def cases(random, runs):
    types = [1, 3, 2, 4, 0, 5, 6]
    c = case(random, 3, [0] * 7, 5, types)
    c['note'] = 'nobody has more City Centers: 0'
    yield c
    c = case(random, 3, [0, 2, 0, 1, 0, 0, 0], 5, types)
    c['note'] = 'player 1 ahead with 2, target 5: below target - 2, 0'
    yield c
    c = case(random, 3, [0, 3, 0, 1, 0, 0, 0], 5, types)
    c['note'] = 'player 1 ahead with 3 = target - 2: notices to the humans 0 and 2, war on 1'
    yield c
    c = case(random, 3, [0, 3, 0, 1, 0, 0, 0], 5, types, masks=[0, 0, 0, 2, 0, 0, 0])
    c['note'] = 'already at war with the leader: notices sent, the declaration refused, still 1'
    yield c
    c = case(random, 3, [0, 3, 0, 3, 0, 4, 0], 5, types)
    c['note'] = 'two leaders: the first (1) is taken'
    yield c
    c = case(random, 3, [0, 0, 4, 1, 0, 0, 0], 5, [1, 1, 2, 3, -1, 0, 2])
    c['note'] = 'leader 2 is human: no notice to itself; type -1 counts as human'
    yield c
    c = case(random, 3, [0, 0, 0, 1, 0, 0, 0], -0x7fffffff, types)
    c['note'] = 'target -2147483647: target - 2 wraps to a large number, 0'
    yield c
    c = case(random, 0, [-5, -1, -5, -5, -5, -5, -5], 1, types)
    c['note'] = 'negative counts: -1 is ahead of -5 and at least target - 2 = -1'
    yield c
    c = case(random, 6, [0, 0, 0, 0, 0, 0, 9], 5, types)
    c['note'] = 'player 6 is the leader itself: 0'
    yield c
    c = case(random, 3, [0, 3, 0, 1, 0, 0, 0], 5, types, flags=0x40)
    c['note'] = 'computers allied against humans: the declaration on a computer leader is refused'
    yield c
    c = case(random, 3, [3, 0, 0, 1, 0, 0, 0], 5, types, local=3, host=3)
    c['note'] = 'sender is the local player: the notices are sent on'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        target = random.choice([5, 3, 10, random.randrange(-3, 12)])
        centers = [random.choice([0, 0, 1, 2, target - 2, target - 3, target, random.randrange(-2, 12)]) for _ in range(7)]
        types = [random.choice([0, 1, 2, 3, 4, 5, 6, -1]) for _ in range(7)]
        masks = [random.choice([0, 0, random.getrandbits(7)]) for _ in range(7)]
        yield case(random, player, centers, target, types, masks, random.choice([0, 0x40, random.getrandbits(8)]),
                   random.randrange(7), random.randrange(7), random.randrange(42), random.randrange(42))
