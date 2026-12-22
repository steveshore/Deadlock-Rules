# Formula of 0x41e2a8 ComputerTaskForceEnemyChooseAgain, from
# rewrite\pseudocode\12_computer_players\0x41e2a8_ComputerTaskForceEnemyChooseAgain.md
# ComputerPlayerEnemyAndTaskForceKindChoose 0x4140a9 (791 bytes, three callees, draws, a whole world as input,
# and two results written into this routine's stack) is stubbed on both sides: its call and arguments are
# compared (the two result addresses as any stack address); its answer, built from the player and the Ghosts
# flag, is a player -1 to 6. Its draws are therefore not part of these runs.
ADDRESS = 0x41e2a8
KEEP = 24
PLAYER_TYPE = 0x4ed50d          # player records + 1 type (0x25e bytes each)
ENEMY_MASKS = 0x4b5330
GHOSTS_FLAG = 0x4b85e4


def enemy_choose(arguments):
    return (arguments[0] + 2 + (arguments[1] & 1)) % 8 - 1


STUBS = {0x4140a9: enemy_choose}


def formula(m, task_force):
    player = m.i16(task_force + 0xa)                                         # 0x41e2b3
    enemy = m.i16(task_force + 0x8)                                          # 0x41e2b7
    if enemy != -1:                                                          # 0x41e2bb-0x41e2be
        if m.u8(u32(PLAYER_TYPE + enemy * 0x25e)) != 0:                      # 0x41e2c0-0x41e2ce
            if u32(1 << (enemy & 31)) & m.u32(u32(ENEMY_MASKS + player * 4)) != 0:   # 0x41e2d0-0x41e2e0
                return
    new_enemy = m.call(0x4140a9, player, m.u32(u32(GHOSTS_FLAG + m.i16(task_force + 0xa) * 4)), ANY, ANY,
                       site=0x41e2f6)                                        # 0x41e2e2-0x41e2f6
    m.set_u16(task_force + 0x8, new_enemy & 0xffff)                          # 0x41e2fb


def make_case(random, player, enemy, types, masks, ghosts):
    g = [[PLAYER_TYPE + p * 0x25e, 'u8', t] for p, t in enumerate(types)]
    g += [[ENEMY_MASKS + 4 * p, 'u32', mk] for p, mk in enumerate(masks)]
    g += [[GHOSTS_FLAG + 4 * p, 'u32', gh] for p, gh in enumerate(ghosts)]
    return {'arguments': {'task_force': {'record': 'task_force'}},
            'records': {'task_force': {'size': 0x84, 'fields': [[0x8, 'i16', enemy], [0xa, 'i16', player]]}},
            'globals': g}


def cases(random, runs):
    types = [1, 2, 2, 3, 2, 0, 1]
    c = make_case(random, 2, 4, types, [0, 0, 1 << 4, 0, 0, 0, 0], [0] * 7)
    c['note'] = 'at war with a live enemy: it stays'
    yield c
    c = make_case(random, 2, 4, types, [0] * 7, [0, 0, 1, 0, 0, 0, 0])
    c['note'] = 'no longer at war: chosen again (Ghosts flag 1)'
    yield c
    c = make_case(random, 2, 5, types, [0, 0, 1 << 5, 0, 0, 0, 0], [0] * 7)
    c['note'] = 'the enemy slot is empty (type 0): chosen again'
    yield c
    c = make_case(random, 6, -1, types, [0xffffffff] * 7, [0] * 7)
    c['note'] = 'no enemy (-1): chosen again'
    yield c
    c = make_case(random, 1, 33, types, [0, 2, 0, 0, 0, 0, 0], [0] * 7)
    c['note'] = 'enemy 33: the shift count is taken mod 32 (bit 1)'
    yield c
    for _ in range(runs):
        yield make_case(random, random.randrange(7), random.choice([-1, random.randrange(7), random.randrange(7)]),
                        [random.choice([0, 1, 2, 3]) for _ in range(7)],
                        [random.choice([0, random.getrandbits(7), 0xffffffff]) for _ in range(7)],
                        [random.choice([0, 1, random.getrandbits(32)]) for _ in range(7)])
