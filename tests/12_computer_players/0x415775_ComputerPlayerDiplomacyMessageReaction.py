# Formula of 0x415775 ComputerPlayerDiplomacyMessageReaction, from
# rewrite\pseudocode\12_computer_players\0x415775_ComputerPlayerDiplomacyMessageReaction.md
# FirstGeneratorNext 0x440696, ComputerPlayerReplyMessageTypeFirstGeneratorRoll 0x415727,
# VideoDiplomacyClipPickLeastPlayed 0x42aa11, DiplomacyMessageQueueAdd 0x42b204, ComputerPlayerWarDeclare
# 0x41447d and ComputerPlayerEnemyDrop 0x4143c0 run as their formula files (and through them 0x41444c, 0x41cf43).
# Stubbed on both sides (calls and arguments compared): the send routines 0x446924, 0x445617, 0x4455d8
# (answer 0) and the allocator 0x41f1a0 (a function stub handing out the fake-heap block 0x20200000;
# not reached here, kind -2 is never queued).
ADDRESS = 0x415775
KEEP = 40


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

QUIT_FLAG = 0x4dd918
DIPLOMACY_ODDS = 0x4b526c
ENEMY_MASKS = 0x4b5330
PLAYER_TYPE = 0x4ed50d
PLAYER_RACE = 0x4ed50e
COMPUTER_FLAGS = 0x47fb5c
TASK_FORCES = 0x4b6904
CLIP_TABLE = 0x4a7724
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8
WRITE_POSITION, READ_POSITION = 0x478eac, 0x478ea8
RING_FIRST = 0x4bf91c
UNIT_SIZE = 0x38


def odds_address(player, sender):
    return u32(DIPLOMACY_ODDS + (player * 8 - player) * 4 + sender * 4)


def lower(m, player, sender):
    lowered = i32(m.i32(odds_address(player, sender)) - 1)
    lowest = -1
    new_value = lowered if lowest <= lowered else lowest
    m.set_u32(odds_address(player, sender), new_value)


def raise_(m, player, sender):
    raised = i32(m.i32(odds_address(player, sender)) + 1)
    highest = 1
    new_value = highest if highest < raised else raised
    m.set_u32(odds_address(player, sender), new_value)


def formula(m, player, sender, situation, clip):
    reply_chance = 0                                                         # 0x415784-0x415786
    reply_type = -1                                                          # 0x415789
    if m.u32(QUIT_FLAG) == 0:                                                # 0x41578c-0x415793
        if situation == 35:                                                  # 0x41579c-0x41579f insult
            reply_chance = 50                                                # 0x4157b7
            draw = m.call(0x440696, site=0x4157be)
            if draw & 1 == 0:                                                # 0x4157c3-0x4157c5
                lower(m, player, sender)                                     # 0x4157c7-0x415803
            reply_type = m.call(0x415727, player, sender, 0x475a54, site=0x41580d)
        elif situation == 36:                                                # 0x4157a1-0x4157a2 threaten
            reply_chance = 50                                                # 0x415819
            draw = m.call(0x440696, site=0x415820)
            if draw & 1 == 0:                                                # 0x415825-0x415827
                lower(m, player, sender)                                     # 0x415829-0x415865
            reply_type = m.call(0x415727, player, sender, 0x4759c4, site=0x41586f)
        elif situation == 37:                                                # 0x4157a4-0x4157a5 brag
            reply_chance = 50                                                # 0x41587b
            draw = m.call(0x440696, site=0x415882)
            if draw & 3 == 0:                                                # 0x415887-0x415889
                lower(m, player, sender)                                     # 0x41588b-0x4158ca
            else:
                second_draw = m.call(0x440696, site=0x4158cc)
                if second_draw & 3 == 0:                                     # 0x4158d1-0x4158d3
                    raise_(m, player, sender)                                # 0x4158d5-0x415911
            reply_type = m.call(0x415727, player, sender, 0x4759f4, site=0x41591b)
        elif situation == 38:                                                # 0x4157ab-0x4157b2 complain
            reply_chance = 50                                                # 0x415927
            draw = m.call(0x440696, site=0x41592e)
            if draw & 1 == 0:                                                # 0x415933-0x415935
                raise_(m, player, sender)                                    # 0x415937-0x415976
            else:
                second_draw = m.call(0x440696, site=0x415978)
                if second_draw & 3 == 0:                                     # 0x41597d-0x41597f
                    lower(m, player, sender)                                 # 0x415981-0x4159bd
            reply_type = m.call(0x415727, player, sender, 0x475a24, site=0x4159c7)
        if reply_type != -1:                                                 # 0x4159ce-0x4159d1
            reply_draw = m.call(0x440696, site=0x4159d3)
            if u32(reply_draw) % 100 < u32(reply_chance):                    # 0x4159d8-0x4159e4
                picked = m.call(0x42aa11, player, reply_type, site=0x4159e8)
                m.call(0x42b204, player, u32(1 << (sender & 31)), reply_type, picked, 0, 0, 0, site=0x415a00)
        if m.i32(odds_address(player, sender)) == -1:                        # 0x415a05-0x415a17
            if m.u32(u32(ENEMY_MASKS + player * 4)) & u32(1 << (sender & 31)) == 0:   # 0x415a19-0x415a29
                war_draw = m.call(0x440696, site=0x415a2b)
                if war_draw & 3 == 0:                                        # 0x415a30-0x415a32
                    m.call(0x41447d, player, sender, site=0x415a36)          # ComputerPlayerWarDeclare
        if m.i32(odds_address(player, sender)) == 1:                         # 0x415a3b-0x415a4d
            if m.u32(u32(ENEMY_MASKS + player * 4)) & u32(1 << (sender & 31)) != 0:   # 0x415a4f-0x415a5f
                peace_draw = m.call(0x440696, site=0x415a61)
                if peace_draw & 7 == 0:                                      # 0x415a66-0x415a68
                    m.call(0x4143c0, player, sender, site=0x415a6c)          # ComputerPlayerEnemyDrop
    return None


def case(random, player, sender, situation, value=None, masks=None, quit_flag=0, flags=0, types=None):
    c = {'arguments': {'player': player, 'sender': sender, 'situation': situation, 'clip': random.getrandbits(32)},
         'globals': [], 'records': {}, 'first_seed': random.getrandbits(32)}
    g = c['globals']
    if masks is None:
        masks = [random.choice([0, 0, random.getrandbits(7), 1 << random.randrange(7)]) for _ in range(7)]
    if types is None:
        types = [random.choice([0, 1, 2, 3, 4, 5, 6, -1]) for _ in range(7)]
    for p in range(7):
        g.append([ENEMY_MASKS + 4 * p, 'u32', masks[p]])
        g.append([PLAYER_TYPE + 0x25e * p, 'i8', types[p]])
        g.append([PLAYER_RACE + 0x25e * p, 'i8', random.randrange(7)])
        for q in range(7):
            g.append([DIPLOMACY_ODDS + 28 * p + 4 * q, 'i32', random.choice([-1, 0, 1])])
    if value is not None:
        g.append([DIPLOMACY_ODDS + 28 * player + 4 * sender, 'i32', value])
    g.append([QUIT_FLAG, 'u32', quit_flag])
    g.append([COMPUTER_FLAGS, 'u8', flags])
    local = random.randrange(7)
    g.append([LOCAL_PLAYER, 'u32', local])
    g.append([HOST_PLAYER, 'u32', random.choice([local, random.randrange(7)])])
    write_entry = random.randrange(42)
    g.append([WRITE_POSITION, 'u32', RING_FIRST + 0x1c * write_entry])
    g.append([READ_POSITION, 'u32', RING_FIRST + 0x1c * random.choice([write_entry, write_entry, random.randrange(42)])])
    for slot in range(8):
        if random.random() < 0.4:
            base = TASK_FORCES + 0x420 * player + 0x84 * slot
            g.append([base, 'u32', random.choice([3, 6, 12])])
            g.append([base + 0x8, 'i16', random.choice([sender, random.randrange(7)])])
            if random.random() < 0.5:
                name = 'unit%d' % slot
                c['records'][name] = {'size': UNIT_SIZE, 'fields': [[0x36, 'u16', random.randrange(1, 9)]]}
                g.append([base + 0x44 + 4 * random.randrange(16), 'ptr', {'record': name}])
    for k in range(4):           # a few clip play counts
        g.append([CLIP_TABLE + 8 * random.randrange(0, 200), 'i16', random.randrange(0, 5)])
    return c


def cases(random, runs):
    for situation in (35, 36, 37, 38, 34, 39, 0, -1):
        for value in (-1, 0, 1):
            for enemy in (False, True):
                masks = [0] * 7
                if enemy:
                    masks[2] = 1 << 5
                for _ in range(2):
                    c = case(random, 2, 5, situation, value, masks)
                    c['note'] = 'situation %d, value %d, sender %s' % (situation, value,
                                                                     'an enemy' if enemy else 'not an enemy')
                    yield c
    c = case(random, 2, 5, 35, -1, quit_flag=1)
    c['note'] = 'quitting: nothing'
    yield c
    for value in (-2, 2, -0x80000000, 0x7fffffff):
        c = case(random, 1, 4, 37, value)
        c['note'] = 'value %d outside -1 to 1 (brag)' % value
        yield c
        c = case(random, 1, 4, 38, value)
        c['note'] = 'value %d outside -1 to 1 (complain)' % value
        yield c
    c = case(random, 3, 3, 36, -1, [0] * 7)
    c['note'] = 'sender the player itself'
    yield c
    c = case(random, 3, 0, 35, -1, [0] * 7, flags=0x40, types=[4, 1, 1, 5, 1, 1, 1])
    c['note'] = 'computers allied, sender a computer: the war declaration refused'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        yield case(random, player, random.choice([random.randrange(7)] * 6 + [player]),
                   random.choice([35, 36, 37, 38] * 4 + [random.randrange(30, 45)]),
                   quit_flag=random.choice([0] * 19 + [1]), flags=random.choice([0, 0x40]))
