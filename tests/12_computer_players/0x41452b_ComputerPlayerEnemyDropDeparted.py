# Formula of 0x41452b ComputerPlayerEnemyDropDeparted, from
# rewrite\pseudocode\12_computer_players\0x41452b_ComputerPlayerEnemyDropDeparted.md
# ComputerPlayerEnemyDrop 0x4143c0 runs as its formula file (and through it 0x42b204 and 0x41cf43).
# Stubbed on both sides (calls and arguments compared), as in 0x4143c0's file: the send routines 0x446924,
# 0x445617, 0x4455d8 (answer 0) and the allocator 0x41f1a0 (the fake-heap block 0x20200000 up to 64 bytes).
ADDRESS = 0x41452b
KEEP = 30


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

ENEMY_MASKS = 0x4b5330
PLAYER_TYPE = 0x4ed50d                  # player records + 1, 0x25e bytes each
TASK_FORCES = 0x4b6904


def formula(m, player):
    enemy_masks = ENEMY_MASKS                                            # 0x414534
    enemy = 0                                                            # 0x414539
    while m.u32(u32(enemy_masks + player * 4)) != 0 and enemy < 7:       # 0x41453b, 0x414563-0x41456c
        if u32(1 << (enemy & 31)) & m.u32(u32(enemy_masks + player * 4)) != 0:    # 0x41453d-0x414549
            if m.u8(u32(PLAYER_TYPE + i32(enemy * 0x25e))) == 0:          # 0x41454b-0x414559
                m.call(0x4143c0, player, enemy, site=0x41455d)           # ComputerPlayerEnemyDrop
        enemy = enemy + 1                                                # 0x414562
    return None


def case(random, player, masks, types, enemies=None):
    g = []
    for p, mask in enumerate(masks):
        g.append([ENEMY_MASKS + 4 * p, 'u32', mask])
    for p, t in enumerate(types):
        g.append([PLAYER_TYPE + 0x25e * p, 'i8', t])
    for slot, e in enumerate(enemies or []):
        if e is not None:
            base = TASK_FORCES + 0x420 * player + 0x84 * slot
            g.append([base, 'u32', random.choice([1, 3, 6, 12])])
            g.append([base + 0x8, 'i16', e])
    return {'arguments': {'player': player}, 'globals': g}


def cases(random, runs):
    c = case(random, 2, [0] * 7, [0] * 7)
    c['note'] = 'mask 0: the loop never runs'
    yield c
    c = case(random, 2, [0, 0, 0x7f, 0, 0, 0, 0], [4] * 7)
    c['note'] = 'every enemy still in the game: nothing dropped'
    yield c
    c = case(random, 2, [0, 0, 0x7f, 0, 0, 0, 0], [0] * 7, [1, 3, None, 6, None, None, 0, 5])
    c['note'] = 'every slot empty: each enemy dropped in turn, the loop stops once the mask is 0'
    yield c
    c = case(random, 5, [0, 0, 0, 0, 0, 0x28, 0], [4, 4, 4, 0, 4, 0, 4], [3, 5, 3, None, None, None, None, None])
    c['note'] = 'enemies 3 and 5 left the game'
    yield c
    c = case(random, 1, [0, 0x80000080, 0, 0, 0, 0, 0], [0] * 7)
    c['note'] = 'mask with bits 7 and 31 only: never 0, the bound 7 ends the loop'
    yield c
    c = case(random, 0, [0x41, 0, 0, 0, 0, 0, 0], [0, 4, 4, 4, 4, 4, 0])
    c['note'] = 'player 0 has itself (bit 0) and 6 as enemies, both slots empty'
    yield c
    c = case(random, 3, [0, 0, 0, 0x10, 0, 0, 0], [4, 4, 4, 4, -1, 4, 4])
    c['note'] = 'type -1 (0xff) is not 0: kept'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        masks = [random.choice([0, random.getrandbits(7), random.getrandbits(7) | (random.getrandbits(1) << 31)])
                 for _ in range(7)]
        types = [random.choice([0, 0, 1, 3, 4, 5, 6, -1]) for _ in range(7)]
        enemies = [random.choice([None, random.randrange(-1, 7)]) for _ in range(8)]
        yield case(random, player, masks, types, enemies)
