# Formula of 0x41447d ComputerPlayerWarDeclare, from
# rewrite\pseudocode\12_computer_players\0x41447d_ComputerPlayerWarDeclare.md
# ComputerPlayerEnemyDropAll 0x41444c, FirstGeneratorNext 0x440696 and DiplomacyMessageQueueAdd 0x42b204 run
# as their formula files (and through them 0x4143c0 and 0x41cf43).
# Stubbed on both sides (calls and arguments compared): the send routines 0x446924, 0x445617, 0x4455d8
# (answer 0) and the allocator 0x41f1a0 (a function stub handing out the fake-heap block 0x20200000;
# not reached here, kind -2 is never queued).
ADDRESS = 0x41447d
KEEP = 40


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

ENEMY_MASKS = 0x4b5330
COMPUTER_FLAGS = 0x47fb5c
PLAYER_TYPE = 0x4ed50d
DIPLOMACY_ODDS = 0x4b526c
TASK_FORCES = 0x4b6904
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8
UNIT_SIZE = 0x38


def formula(m, player, enemy):
    bit = u32(1 << (enemy & 31))
    if bit & m.u32(u32(ENEMY_MASKS + player * 4)) != 0:                     # 0x414488-0x414498
        return 0                                                             # 0x414523
    if m.u8(COMPUTER_FLAGS) & 0x40 != 0:                                     # 0x41449e-0x4144a5
        enemy_type = m.i8(u32(PLAYER_TYPE + enemy * 0x25e))                  # 0x4144a7-0x4144ad
        if enemy_type >= 3:                                                  # 0x4144b5-0x4144b8
            return 0
    m.call(0x41444c, player, site=0x4144bb)                                 # ComputerPlayerEnemyDropAll
    m.set_u32(u32(ENEMY_MASKS + player * 4), m.u32(u32(ENEMY_MASKS + player * 4)) | bit)   # 0x4144c0-0x4144c9
    roll = m.call(0x440696, site=0x4144d0)                                   # FirstGeneratorNext
    if roll & 1 == 0:                                                        # 0x4144d5-0x4144d7
        m.call(0x42b204, player, bit, -1, 0, enemy, 0, 0, site=0x4144ed)    # DiplomacyMessageQueueAdd: notice 0
    m.set_u32(u32(DIPLOMACY_ODDS + player * 28 + enemy * 4), 0xffffffff)     # 0x4144f2-0x414500
    m.set_u32(u32(DIPLOMACY_ODDS + enemy * 28 + player * 4), 0xffffffff)     # 0x414507-0x414515
    return 1                                                                 # 0x41451c


def case(random, player, enemy, masks, flags, types, task_force_enemies=None, local=None, host=None):
    c = {'arguments': {'player': player, 'enemy': enemy}, 'globals': [], 'records': {},
         'first_seed': random.getrandbits(32)}
    c['globals'].append([COMPUTER_FLAGS, 'u8', flags])
    for p, mask in enumerate(masks):
        c['globals'].append([ENEMY_MASKS + 4 * p, 'u32', mask])
    for p, t in enumerate(types):
        c['globals'].append([PLAYER_TYPE + 0x25e * p, 'i8', t])
    for p in range(7):
        for q in range(7):
            c['globals'].append([DIPLOMACY_ODDS + 28 * p + 4 * q, 'i32', random.choice([-1, 0, 1])])
    for slot, e in enumerate(task_force_enemies or []):
        if e is None:
            continue
        base = TASK_FORCES + 0x420 * player + 0x84 * slot
        c['globals'].append([base, 'u32', random.choice([3, 6, 12])])
        c['globals'].append([base + 0x8, 'i16', e])
        if random.random() < 0.5:
            name = 'unit%d' % slot
            c['records'][name] = {'size': UNIT_SIZE, 'fields': [[0x36, 'u16', random.randrange(1, 9)]]}
            c['globals'].append([base + 0x44 + 4 * random.randrange(16), 'ptr', {'record': name}])
    if local is not None:
        c['globals'].append([LOCAL_PLAYER, 'u32', local])
    if host is not None:
        c['globals'].append([HOST_PLAYER, 'u32', host])
    return c


def cases(random, runs):
    types = [1, 3, 4, 2, 5, 6, 3]
    for seed_bit in (0, 1):
        for flags in (0, 0x40, 0xbf, 0xff):
            for enemy in (0, 1, 3):
                masks = [0] * 7
                c = case(random, 4, enemy, masks, flags, types, local=4, host=4)
                c['first_seed'] = seed_bit         # the draw's low bit follows from the seed
                c['note'] = 'flags 0x%x, enemy %d (type %d), no enemies yet, seed %d' % (
                    flags, enemy, types[enemy], seed_bit)
                yield c
    c = case(random, 2, 5, [0, 0, 1 << 5, 0, 0, 0, 0], 0, types)
    c['note'] = 'already at war with the enemy: refused, nothing drawn'
    yield c
    c = case(random, 2, 5, [0, 0, 0x4b, 0, 0, 0, 0], 0, types, [0, 1, 3, 6, None, 0, 5, 3])
    c['note'] = 'three enemies dropped first (each a peace request), task forces ended'
    yield c
    c = case(random, 1, -1, [0] * 7, 0, types)
    c['note'] = 'enemy -1: bit 31 set, odds outside the row written'
    yield c
    c = case(random, 1, -1, [0, 0x80000000, 0, 0, 0, 0, 0], 0, types)
    c['note'] = 'enemy -1 already in the mask (bit 31): refused'
    yield c
    c = case(random, 1, -1, [0] * 7, 0x40, types)
    c['note'] = 'enemy -1 with computers allied: the type byte before slot 0 is read'
    yield c
    c = case(random, 3, 3, [0] * 7, 0, types)
    c['note'] = 'war on itself'
    yield c
    c = case(random, 0, 2, [0] * 7, 0x40, [1, 3, -1, 2, 5, 6, 3])
    c['note'] = 'computers allied, enemy of type -1: war declared'
    yield c
    c = case(random, 0, 33, [2, 0, 0, 0, 0, 0, 0], 0, types)
    c['note'] = 'enemy 33: bit 1 tested, already set: refused'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        enemy = random.choice([random.randrange(7)] * 6 + [-1])
        masks = [random.choice([0, 0, random.getrandbits(7), 1 << random.randrange(7)]) for _ in range(7)]
        types = [random.choice([0, 1, 2, 3, 4, 5, 6, -1]) for _ in range(7)]
        tfe = [random.choice([None, random.randrange(-1, 7)]) for _ in range(8)]
        yield case(random, player, enemy, masks, random.choice([0, 0x40, random.getrandbits(8)]), types, tfe,
                   random.randrange(7), random.randrange(7))
