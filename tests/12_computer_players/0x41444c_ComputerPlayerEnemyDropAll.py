# Formula of 0x41444c ComputerPlayerEnemyDropAll, from
# rewrite\pseudocode\12_computer_players\0x41444c_ComputerPlayerEnemyDropAll.md
# ComputerPlayerEnemyDrop 0x4143c0 runs as its formula file (and through it 0x42b204 and 0x41cf43).
# Stubbed on both sides (calls and arguments compared): the send routines 0x446924, 0x445617, 0x4455d8
# (answer 0) and the allocator 0x41f1a0 (a function stub handing out the fake-heap block 0x20200000;
# not reached here).
ADDRESS = 0x41444c
KEEP = 40


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

ENEMY_MASKS = 0x4b5330
TASK_FORCES = 0x4b6904
UNIT_SIZE = 0x38


def formula(m, player):
    any_dropped = 0                                                          # 0x414455
    enemy = 0                                                                # 0x414457
    while m.u32(u32(ENEMY_MASKS + player * 4)) != 0 and enemy < 7:           # 0x414459, 0x414465-0x414472
        any_dropped = any_dropped | m.call(0x4143c0, player, enemy, site=0x41445d)   # 0x41445b-0x414462
        enemy += 1                                                           # 0x414464
    return any_dropped                                                       # 0x414474


def case(random, player, masks, enemies):
    c = {'arguments': {'player': player}, 'globals': [], 'records': {}}
    for p, mask in enumerate(masks):
        c['globals'].append([ENEMY_MASKS + 4 * p, 'u32', mask])
    for slot, enemy in enumerate(enemies):
        if enemy is None:
            continue
        base = TASK_FORCES + 0x420 * player + 0x84 * slot
        c['globals'].append([base, 'u32', random.choice([3, 6, 12])])
        c['globals'].append([base + 0x8, 'i16', enemy])
        if random.random() < 0.5:
            name = 'unit%d' % slot
            c['records'][name] = {'size': UNIT_SIZE, 'fields': [[0x36, 'u16', random.randrange(1, 9)]]}
            c['globals'].append([base + 0x44 + 4 * random.randrange(16), 'ptr', {'record': name}])
    return c


def cases(random, runs):
    for player in (0, 3, 6):
        for mask, why in ((0, 'no enemies: no call, returns 0'), (1, 'enemy 0 only'), (0x40, 'enemy 6 only'),
                          (0x7f, 'all seven'), (0x80, 'only bit 7: seven calls, nothing dropped, returns 0'),
                          (0x80000000, 'only bit 31 (enemy -1): never dropped, returns 0'),
                          (0x81, 'bit 0 and bit 7: the loop runs to 7'), (0x48, 'enemies 3 and 6'),
                          (1 << player, 'the player itself')):
            masks = [random.getrandbits(7) for _ in range(7)]
            masks[player] = mask
            c = case(random, player, masks, [random.choice([None, 0, 3, 6, -1]) for _ in range(8)])
            c['note'] = 'player %d, mask 0x%x: %s' % (player, mask, why)
            yield c
    for _ in range(runs):
        player = random.randrange(7)
        masks = [random.choice([random.getrandbits(7), random.getrandbits(32), 0, 1 << random.randrange(7)])
                 for _ in range(7)]
        yield case(random, player, masks, [random.choice([None, random.randrange(-1, 8)]) for _ in range(8)])
