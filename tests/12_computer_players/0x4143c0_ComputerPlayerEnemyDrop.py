# Formula of 0x4143c0 ComputerPlayerEnemyDrop, from
# rewrite\pseudocode\12_computer_players\0x4143c0_ComputerPlayerEnemyDrop.md
# DiplomacyMessageQueueAdd 0x42b204 and ComputerTaskForceEnd 0x41cf43 run as their formula files.
# Stubbed on both sides (calls and arguments compared): the send routines 0x446924, 0x445617, 0x4455d8
# (answer 0) and the allocator 0x41f1a0 (a function stub handing out the fake-heap block 0x20200000;
# not reached here, kind -2 is never queued).
ADDRESS = 0x4143c0
KEEP = 40


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

ENEMY_MASKS = 0x4b5330
TASK_FORCES = 0x4b6904          # 7 players x 8 records of 0x84 bytes
UNIT_SIZE = 0x38


def formula(m, player, enemy):
    mask = m.u32(u32(ENEMY_MASKS + player * 4))
    bit = u32(1 << (enemy & 31))
    if mask & bit == 0:                                                      # 0x4143cc-0x4143dc
        return 0                                                             # 0x414443
    m.set_u32(u32(ENEMY_MASKS + player * 4), m.u32(u32(ENEMY_MASKS + player * 4)) & ~bit)   # 0x4143de-0x4143e9
    m.call(0x42b204, player, bit, -1, 1, 0, 0, 0, site=0x414405)            # DiplomacyMessageQueueAdd: peace request
    task_force = u32(player * 0x420 + TASK_FORCES)                           # 0x41440a-0x414410
    while task_force < u32(player * 0x420 + 0x4b6d24):                       # 0x414416, 0x41442c-0x41443a
        if enemy == m.i16(u32(task_force + 0x8)):                            # 0x414418-0x41441f
            m.call(0x41cf43, task_force, site=0x414421)                     # ComputerTaskForceEnd
        task_force = u32(task_force + 0x84)                                  # 0x414426
    return 1                                                                 # 0x41443c-0x414441


def world(random, c, player, enemies, masks, unit_records=True):
    """enemies: the task-force enemy (+0x8) of the player's 8 records, None for a record left 0."""
    c.setdefault('globals', [])
    c.setdefault('records', {})
    for p, mask in enumerate(masks):
        c['globals'].append([ENEMY_MASKS + 4 * p, 'u32', mask])
    for slot, enemy in enumerate(enemies):
        base = TASK_FORCES + 0x420 * player + 0x84 * slot
        if enemy is None:
            continue
        c['globals'].append([base, 'u32', random.choice([1, 3, 6, 12])])
        c['globals'].append([base + 0x8, 'i16', enemy])
        c['globals'].append([base + 0x40, 'u32', random.getrandbits(32)])
        if unit_records and random.random() < 0.6:
            name = 'unit%d' % slot
            c['records'][name] = {'size': UNIT_SIZE, 'fields': [[0x36, 'u16', random.randrange(1, 9)]]}
            c['globals'].append([base + 0x44 + 4 * random.randrange(16), 'ptr', {'record': name}])
    return c


def case(random, player, enemy, enemies, masks):
    c = {'arguments': {'player': player, 'enemy': enemy}}
    return world(random, c, player, enemies, masks)


def cases(random, runs):
    for player in (0, 6):
        for enemy in (0, 3, 6):
            masks = [random.getrandbits(7) for _ in range(7)]
            masks[player] |= 1 << enemy
            c = case(random, player, enemy, [enemy, None, 1, enemy, None, None, 2, enemy], masks)
            c['note'] = 'player %d, enemy %d in the mask, three task forces against it' % (player, enemy)
            yield c
            masks[player] &= ~(1 << enemy)
            c = case(random, player, enemy, [enemy] * 8, masks)
            c['note'] = 'player %d, enemy %d not in the mask: nothing changes' % (player, enemy)
            yield c
    c = case(random, 2, -1, [-1, 0, -1, None, None, None, None, -1], [0, 0, 0x80000000, 0, 0, 0, 0])
    c['note'] = 'enemy -1: bit 31, task forces with enemy -1 ended'
    yield c
    c = case(random, 2, 32, [32, 0, 0, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0, 0])
    c['note'] = 'enemy 32: bit 0 tested and cleared, task-force enemy 0 kept (32 is compared)'
    yield c
    c = case(random, 3, 5, [5] * 8, [0x7f] * 7)
    c['note'] = 'every task force against the enemy'
    yield c
    c = case(random, 4, 1, [None] * 8, [0, 0, 0, 0, 2, 0, 0])
    c['note'] = 'empty task-force records (enemy 0, not 1)'
    yield c
    c = case(random, 4, 0, [None] * 8, [0, 0, 0, 0, 1, 0, 0])
    c['note'] = 'enemy 0 and empty task-force records (enemy 0): every record ended'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        enemy = random.choice([random.randrange(7), random.randrange(7), -1])
        enemies = [random.choice([None, enemy, random.randrange(-1, 7)]) for _ in range(8)]
        masks = [random.getrandbits(7) | (random.getrandbits(1) << 31) for _ in range(7)]
        yield case(random, player, enemy, enemies, masks)
