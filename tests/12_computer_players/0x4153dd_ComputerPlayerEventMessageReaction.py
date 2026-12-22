# Formula of 0x4153dd ComputerPlayerEventMessageReaction, from
# rewrite\pseudocode\12_computer_players\0x4153dd_ComputerPlayerEventMessageReaction.md
# FirstGeneratorNext 0x440696, ComputerPlayerWarDeclare 0x41447d, DiplomacyMessageQueueAdd 0x42b204,
# ComputerPlayerEnemyDrop 0x4143c0 and PsychoPsusieMessageReaction 0x415138 run as their formula files
# (and through them 0x41444c and 0x41cf43).
# Stubbed on both sides (calls and arguments compared): the send routines 0x446924, 0x445617, 0x4455d8
# (answer 0) and the allocator 0x41f1a0 (a function stub handing out the fake-heap block 0x20200000;
# not reached here, kind -2 is never queued).
ADDRESS = 0x4153dd
KEEP = 40


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

REACTION_FLAGS = 0x4b53c8
ENEMY_MASKS = 0x4b5330
PLAYER_TYPE = 0x4ed50d
PLAYER_RACE = 0x4ed50e
DIPLOMACY_ODDS = 0x4b526c
COMPUTER_FLAGS = 0x47fb5c
QUIT_FLAG = 0x4dd918
TASK_FORCES = 0x4b6904
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8
WRITE_POSITION, READ_POSITION = 0x478eac, 0x478ea8
RING_FIRST = 0x4bf91c
UNIT_SIZE = 0x38

ATTACKED = (14, 16, 19, 21, 32, 33, 38)       # the switch through tables 0x41540a and 0x415423
TERRITORY_CHANGE = (31, 34)


def formula(m, player, message, text_argument_1, text_argument_2, text_argument_3, text_argument_4,
            other_colony, territory):
    case_number = u32(message - 14)                                          # 0x4153ef-0x4153f1
    if case_number <= 0x18:                                                  # 0x4153f4-0x4153f7
        if message in ATTACKED:                                              # 0x4153fd-0x415403
            other_bit = u32(1 << (other_colony & 31))                        # 0x415433-0x41543c
            while True:          # one pass; break leaves the case
                if m.u32(u32(REACTION_FLAGS + 4 * player)) != 0:             # 0x41543f-0x415447
                    break
                if m.u32(u32(ENEMY_MASKS + 4 * player)) != 0:                # 0x41544d-0x415455
                    roll = m.call(0x440696, site=0x415457)                   # FirstGeneratorNext
                    if roll & 7 != 0:                                        # 0x41545c-0x41545e
                        break
                if m.u32(u32(ENEMY_MASKS + 4 * player)) & other_bit == 0:    # 0x415464-0x41546e
                    if m.call(0x41447d, player, other_colony, site=0x415476) != 0:   # 0x415474-0x41547d
                        colony = 0                                           # 0x41547f-0x415481
                        while True:
                            if colony != other_colony:                       # 0x415484-0x415487
                                colony_type = m.i8(u32(PLAYER_TYPE + 0x25e * colony))   # 0x415489-0x4154ac
                                if colony_type != 0 and colony_type < 3:
                                    if m.u32(u32(ENEMY_MASKS + 4 * player)) & u32(1 << (colony & 31)) == 0:  # 0x4154ae-0x4154bf
                                        m.set_u32(u32(REACTION_FLAGS + 4 * player), 1)            # 0x4154c1
                                        m.call(0x42b204, player, u32(1 << (colony & 31)), -1, 2, other_colony,
                                               0, 0, site=0x4154e1)          # notice 2
                            colony += 1                                      # 0x4154e6
                            if not colony < 7:                               # 0x4154e9-0x4154ed
                                break
                    m.set_u32(u32(DIPLOMACY_ODDS + 28 * player + 4 * other_colony), 0xffffffff)   # 0x4154ef-0x4154fd
                    break                                                    # 0x415504
                if message == 32:                                            # 0x415506-0x415509
                    m.set_u32(u32(REACTION_FLAGS + 4 * player), 1)           # 0x41550b
                    m.call(0x42b204, player, other_bit, -1, 5, territory, 0, 0, site=0x41552c)   # notice 5
                    break                                                    # 0x415531
                m.set_u32(u32(REACTION_FLAGS + 4 * player), 1)               # 0x415533
                m.call(0x42b204, player, other_bit, -1, 6, territory, 0, 0, site=0x415554)       # notice 6
                break                                                        # 0x415559
        elif message in TERRITORY_CHANGE:
            roll = m.call(0x440696, site=0x41555b)                           # FirstGeneratorNext
            if roll & 3 == 0:                                                # 0x415560-0x415562
                if m.u32(u32(REACTION_FLAGS + 4 * player)) == 0:             # 0x415564-0x41556c
                    m.set_u32(u32(REACTION_FLAGS + 4 * player), 1)           # 0x41556e
                    m.call(0x4143c0, player, other_colony, site=0x41557b)   # ComputerPlayerEnemyDrop
    m.call(0x415138, player, message, text_argument_1, text_argument_2, text_argument_3, text_argument_4,
           other_colony, territory, site=0x415592)                           # PsychoPsusieMessageReaction
    return None


def case(random, player, message, other, masks=None, types=None, reaction_flag=0, flags=0, quit_flag=0,
         task_force_enemies=None):
    c = {'arguments': {'player': player, 'message': message,
                       'text_argument_1': random.getrandbits(32), 'text_argument_2': random.getrandbits(32),
                       'text_argument_3': random.getrandbits(32), 'text_argument_4': random.getrandbits(32),
                       'other_colony': other, 'territory': random.randrange(-1, 300)},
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
        g.append([REACTION_FLAGS + 4 * p, 'u32', reaction_flag if p == player else random.randrange(2)])
        for q in range(7):
            g.append([DIPLOMACY_ODDS + 28 * p + 4 * q, 'i32', random.choice([-1, 0, 1])])
    g.append([COMPUTER_FLAGS, 'u8', flags])
    g.append([QUIT_FLAG, 'u32', quit_flag])
    local = random.randrange(7)
    g.append([LOCAL_PLAYER, 'u32', local])
    g.append([HOST_PLAYER, 'u32', random.choice([local, random.randrange(7)])])
    write_entry = random.randrange(42)
    g.append([WRITE_POSITION, 'u32', RING_FIRST + 0x1c * write_entry])
    g.append([READ_POSITION, 'u32', RING_FIRST + 0x1c * random.choice([write_entry, random.randrange(42)])])
    for slot, e in enumerate(task_force_enemies or [random.choice([None, random.randrange(7)]) for _ in range(8)]):
        if e is None:
            continue
        base = TASK_FORCES + 0x420 * player + 0x84 * slot
        g.append([base, 'u32', random.choice([3, 6, 12])])
        g.append([base + 0x8, 'i16', e])
        if random.random() < 0.5:
            name = 'unit%d' % slot
            c['records'][name] = {'size': UNIT_SIZE, 'fields': [[0x36, 'u16', random.randrange(1, 9)]]}
            g.append([base + 0x44 + 4 * random.randrange(16), 'ptr', {'record': name}])
    return c


def cases(random, runs):
    humans = [1, 2, 3, 4, 1, 0, -1]
    for message in ATTACKED + TERRITORY_CHANGE + (13, 15, 17, 18, 20, 22, 30, 35, 36, 37, 39, 3, 54, 88, 0, -1):
        for masks, why in (([0] * 7, 'no enemies'), ([1 << 5] * 7, 's already an enemy'),
                           ([1 << 2] * 7, 'another enemy')):
            c = case(random, 3, message, 5, masks, humans)
            c['note'] = 'message %d, %s' % (message, why)
            yield c
    for message in (14, 32, 33, 31):
        c = case(random, 3, message, 5, [0] * 7, humans, reaction_flag=1)
        c['note'] = 'message %d, reaction flag already set' % message
        yield c
    c = case(random, 3, 14, 5, [0] * 7, humans, flags=0x40)
    c['note'] = 'computers allied, s human: war declared'
    yield c
    c = case(random, 3, 14, 2, [0] * 7, humans, flags=0x40)
    c['note'] = 's a computer (type 3) with computers allied: declaration refused, odds still -1'
    yield c
    c = case(random, 3, 16, 5, [0] * 7, [1, 1, 1, 3, 1, 1, 1])
    c['note'] = 'every other colony human: notice 2 to each not at war'
    yield c
    c = case(random, 3, 16, 5, [0] * 7, [-1, -2, 0, 3, 2, 1, -128])
    c['note'] = 'negative player types get notice 2, type 0 does not'
    yield c
    c = case(random, 3, 16, 3, [0] * 7, [1, 1, 1, 3, 1, 1, 1])
    c['note'] = 's the player itself'
    yield c
    c = case(random, 3, 33, 37, [0] * 7, humans)
    c['note'] = 's 37: bit 5 (shift mod 32)'
    yield c
    c = case(random, 3, 32, 37, [1 << 5] * 7, humans)
    c['note'] = 's 37, bit 5 an enemy: notice 5 with the mask 1 << 5'
    yield c
    c = case(random, 1, 14, 4, [0] * 7, humans, quit_flag=1)
    c['note'] = 'quitting: Psusie reaction does nothing'
    yield c
    for _ in range(runs):
        message = random.choice(ATTACKED * 2 + TERRITORY_CHANGE * 3 + (random.randrange(0, 90),))
        player = random.randrange(7)
        yield case(random, player, message, random.choice([random.randrange(7)] * 5 + [player]),
                   reaction_flag=random.choice([0, 0, 0, 1]), flags=random.choice([0, 0x40]),
                   quit_flag=random.choice([0] * 9 + [1]))
