# Formula of 0x411ab0 PsychoPsusieWarStep, from rewrite\pseudocode\12_computer_players\0x411ab0_PsychoPsusieWarStep.md
# Every callee runs as the exe's code and as its formula file: 0x41d0f1 ComputerTaskForceOfKindFind,
# 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose (and 0x455c5c, 0x41f30c, the draws 0x440696),
# 0x41447d ComputerPlayerWarDeclare (and 0x41444c, 0x42b204, 0x440696), 0x41cec4 ComputerTaskForceCreate
# (and 0x41bf98, 0x41cf43, 0x45f34c).
# Stubbed below the callees, as in their own files: the send routines 0x446924, 0x445617, 0x4455d8 (answer 0),
# the allocator 0x41f1a0 (the fake-heap block 0x20200000 up to 64 bytes) and ComputerTaskForceFill 0x41c2f8
# (no answer).
# The kind and continent of 0x4140a9 go to the routine's stack locals [ebp-4] and [ebp-8] on the exe side; the
# formula passes the scratch places KIND_PLACE and CONTINENT_PLACE, which IGNORE_WRITES leaves out.
ADDRESS = 0x411ab0
KEEP = 44


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate, 0x41c2f8: None}

KIND_PLACE, CONTINENT_PLACE = 0x201ff000, 0x201ff004
IGNORE_WRITES = [(KIND_PLACE, 8)]

ENEMY_MASKS = 0x4b5330                  # u32 per player
GHOSTS_FLAG = 0x4b85e4                  # u32 per player


def formula(m, player):
    if m.call(0x41d0f1, player, 3, site=0x411abf) == 0:                      # 0x411abc-0x411ac6
        if m.call(0x41d0f1, player, 9, site=0x411acb) == 0:                  # 0x411ac8-0x411ad2
            m.set_u32(u32(ENEMY_MASKS + player * 4), 0)                      # 0x411ad4-0x411ad6
    if m.u32(u32(ENEMY_MASKS + player * 4)) != 0:                            # 0x411add-0x411ae5
        return None
    enemy = m.call(0x4140a9, player, 0, KIND_PLACE, CONTINENT_PLACE, site=0x411af6)   # 0x411aeb-0x411afb
    if enemy == -1:                                                          # 0x411afd-0x411b00
        return None
    kind = m.i32(KIND_PLACE)                                                 # 0x411b02
    if kind == 3:                                                            # 0x411b02-0x411b08
        m.call(0x41447d, player, enemy, site=0x411b16)                       # ComputerPlayerWarDeclare
        m.set_u32(u32(GHOSTS_FLAG + player * 4), 0)                          # 0x411b1b-0x411b1d
        m.call(0x41cec4, player, -1, enemy, 0, kind, 100, site=0x411b2f)     # ComputerTaskForceCreate
        return None                                                          # 0x411b34
    if kind == 4:                                                            # 0x411b0a-0x411b0b
        if m.call(0x41d0f1, player, 4, site=0x411b52) != 0:                  # 0x411b4f-0x411b59
            return None
        task_force = m.call(0x41cec4, player, -1, -1, 0, kind, 100, site=0x411b67)   # 0x411b5b-0x411b6c
        if task_force != 0:                                                  # 0x411b6e-0x411b70
            m.set_u32(u32(task_force + 0x14), m.i32(CONTINENT_PLACE))        # 0x411b72-0x411b75
        return None                                                          # 0x411b78
    if kind == 9:                                                            # 0x411b0d-0x411b10
        m.call(0x41447d, player, enemy, site=0x411b38)                       # ComputerPlayerWarDeclare
        m.call(0x41cec4, player, -1, enemy, 0, kind, 100, site=0x411b48)     # ComputerTaskForceCreate
        return None                                                          # 0x411b4d
    return None                                                              # 0x411b12


# ---------------------------------------------------------------- cases

PLAYERS = 0x4ed50c                      # player records, 0x25e bytes each: + 0x1 type, + 0x2 race
PLAYER_COUNT = 0x47fb48                 # u32
COMPUTER_FLAGS = 0x47fb5c               # u8
TERRITORY_COUNT = 0x47fb68              # i16
DIPLOMACY_ODDS = 0x4b526c               # i32, 7 x 7
CONTINENTS = 0x4b8f78                   # continent records, 0x14e bytes each
CONTINENT_COUNT = 0x571db4              # i32
TERRITORIES = 0x4f241e                  # territory records, 0x6ce bytes each
RACE_SPY_ABILITY = 0x4b88a0             # u16 per race
ADVANCED_CLOAKING_KNOWN_BY = 0x4990e4   # i16
TASK_FORCES = 0x4b6904                  # 8 records of 0x84 bytes per player
WRITE_POSITION, READ_POSITION, RING_FIRST = 0x478eac, 0x478ea8, 0x4bf91c
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8


def i32_bytes(values):
    return b''.join((v & 0xffffffff).to_bytes(4, 'little') for v in values).hex()


def neighbour_words(numbers):
    words = [0] * 7
    for n in numbers:
        words[n >> 4] |= 1 << (n & 15)
    return words


def first_draw(seed):
    seed = (seed * 1103515245 + 12345) & 0xffffffff
    return (seed >> 16) & 0x7fff


def seed_with(random, test):
    while True:
        seed = random.getrandbits(32)
        if test(first_draw(seed)):
            return seed


def world(random, player, kinds=None, weights=None, masks=None, ghosts_flags=None, race=0, ability=0, known_by=0,
          types=None, flags=0, player_count=7, odds=None, territories=(), continents=(), seed=None):
    """kinds, weights: the player's 8 task-force records; territories: (owner, cells, [7 words], [7 seen]) for
    territory numbers 0, 1, ...; continents: (others +0x10, own +0x12, unowned +0x14, [7 levels])."""
    kinds = kinds if kinds is not None else [0] * 8
    weights = weights if weights is not None else [random.choice([0, 50, 100, 150]) for _ in range(8)]
    masks = masks if masks is not None else [0] * 7
    ghosts_flags = ghosts_flags if ghosts_flags is not None else [random.choice([0, 1]) for _ in range(7)]
    types = types if types is not None else [4] * 7
    odds = odds if odds is not None else [5000] * 49
    g = [[PLAYERS + player * 0x25e + 0x2, 'i8', race], [RACE_SPY_ABILITY + race * 2, 'u16', ability],
         [ADVANCED_CLOAKING_KNOWN_BY, 'i16', known_by], [COMPUTER_FLAGS, 'u8', flags],
         [PLAYER_COUNT, 'u32', player_count], [DIPLOMACY_ODDS, 'bytes', i32_bytes(odds)],
         [TERRITORY_COUNT, 'i16', max(len(territories) - 1, 0)], [CONTINENT_COUNT, 'i32', len(continents)]]
    for q in range(7):
        g += [[PLAYERS + q * 0x25e + 0x1, 'i8', types[q]], [ENEMY_MASKS + 4 * q, 'u32', masks[q]],
              [GHOSTS_FLAG + 4 * q, 'u32', ghosts_flags[q]]]
    for slot in range(8):
        base = TASK_FORCES + player * 0x420 + slot * 0x84
        g += [[base, 'u32', kinds[slot]], [base + 0xe, 'i16', weights[slot]], [base + 0x14, 'u32', random.getrandbits(32)]]
    for n, (owner, cells, words, seen) in enumerate(territories):
        t = TERRITORIES + n * 0x6ce
        g += [[t + 0x20, 'i8', owner], [t + 0x7e, 'u8', cells],
              [t + 0x5c0, 'bytes', b''.join((w & 0xffff).to_bytes(2, 'little') for w in words).hex()],
              [t + 0x66, 'bytes', bytes(seen).hex()]]
    for n, (others, own, unowned, levels) in enumerate(continents):
        c = CONTINENTS + n * 0x14e
        g += [[c + 0x0, 'i16', n], [c + 0x10, 'i16', others], [c + 0x12, 'i16', own], [c + 0x14, 'u16', unowned],
              [c + 0x18, 'bytes', i32_bytes(levels)]]
    g.append([CONTINENTS + len(continents) * 0x14e, 'i16', len(continents)])
    local = random.randrange(7)
    g += [[WRITE_POSITION, 'u32', RING_FIRST + 0x1c * random.randrange(10)], [READ_POSITION, 'u32', RING_FIRST + 0x1c * 30],
          [LOCAL_PLAYER, 'u32', local], [HOST_PLAYER, 'u32', random.choice([local, random.randrange(7)])]]
    return {'arguments': {'player': player}, 'globals': g,
            'first_seed': seed if seed is not None else random.getrandbits(32)}


def attack_territories(player, rival):
    """Territory 1 of the player borders territory 2 of the rival, who is seen."""
    seen = [0] * 7
    seen[player] = 1
    return [(-1, 0, [0] * 7, [0] * 7), (player, 1, neighbour_words([2]), [0] * 7), (rival, 1, [0] * 7, seen)]


def colonize_continents(player, rival):
    levels = [0] * 7
    levels[player], levels[rival] = 1, 6
    return [(1, 0, 3, levels)]


def noted(c, note):
    c['note'] = note
    return c


def random_world(random):
    player = random.randrange(7)
    rival = random.choice([q for q in range(7) if q != player])
    kinds = [random.choice([0, 0, 0, 3, 4, 9, 6, 12]) for _ in range(8)]
    masks = [random.choice([0, 0, 0, random.getrandbits(7)]) for _ in range(7)]
    pick = random.random()
    territories = attack_territories(player, rival) if pick < 0.4 else ()
    continents = colonize_continents(player, rival) if random.random() < 0.4 else ()
    if random.random() < 0.3:
        extra = []
        for n in range(random.randrange(2, 8)):
            owner = random.choice([-1, player, rival, random.randrange(7)])
            near = [k for k in range(8) if k != n and random.random() < 0.3]
            extra.append((owner, random.choice([0, 1, 1]), neighbour_words(near), [random.choice([0, 1]) for _ in range(7)]))
        territories = extra
    return world(random, player, kinds=kinds, masks=masks, race=random.randrange(7), ability=random.choice([0, 0, 1]),
                 known_by=random.choice([0, 0, random.getrandbits(7)]),
                 types=[random.choice([1, 2, 3, 4, 5]) for _ in range(7)], flags=random.choice([0, 0x40, random.getrandbits(8)]),
                 odds=[random.choice([random.randrange(0, 12000), 10000, 5000]) for _ in range(49)],
                 territories=territories, continents=continents)


def cases(random, runs):
    # the task-force tests and the enemy mask
    yield noted(world(random, 2, kinds=[0, 3, 0, 0, 0, 0, 0, 0], masks=[0, 0, 0x10, 0, 0, 0, 0],
                      territories=attack_territories(2, 5)),
                'an Attack task force (slot 1), at war: the mask is kept, nothing more')
    yield noted(world(random, 2, kinds=[0, 0, 0, 0, 0, 0, 0, 9], masks=[0, 0, 0x10, 0, 0, 0, 0],
                      territories=attack_territories(2, 5)),
                'a Ghosts task force (slot 7), at war: the mask is kept, nothing more')
    yield noted(world(random, 2, kinds=[0, 6, 12, 0, 0, 0, 0, 0], masks=[0, 0, 0x10, 0, 0, 0, 0],
                      territories=attack_territories(2, 5)),
                'no Attack or Ghosts task force: the mask 0x10 cleared, then an enemy chosen: Attack on 5')
    yield noted(world(random, 2, kinds=[0, 6, 12, 0, 0, 0, 0, 0], masks=[0, 0, 0x80000000, 0, 0, 0, 0]),
                'mask bit 31 only, no Attack or Ghosts: cleared, no enemy found (-1)')
    yield noted(world(random, 2, kinds=[3, 0, 0, 0, 0, 0, 0, 0], masks=[0] * 7, territories=attack_territories(2, 5)),
                'an Attack task force but at war with nobody: a new Attack on 5')
    yield noted(world(random, 2, masks=[0] * 7), 'at war with nobody and no enemy found: -1, nothing')
    # Attack
    for p, rival in ((0, 6), (6, 0), (3, 1)):
        yield noted(world(random, p, masks=[0] * 7, territories=attack_territories(p, rival)),
                    'player %d: Attack on %d, the Ghosts flag cleared, task force weight 100' % (p, rival))
    yield noted(world(random, 3, masks=[0] * 7, territories=attack_territories(3, 1), weights=[150] * 8),
                'Attack, but every slot weighs above 100: war declared, no task force')
    yield noted(world(random, 3, masks=[0] * 7, territories=attack_territories(3, 1), flags=0x40, types=[4, 3, 4, 4, 4, 4, 4]),
                'computers allied, the rival a computer: no enemy in pass 1, -1')
    # Ghosts
    for seed_test, what in ((lambda d: d & 3 == 0, 'draw & 3 is 0: Ghosts'), (lambda d: d & 3 == 2, 'draw & 3 is 2: Attack')):
        yield noted(world(random, 4, masks=[0] * 7, territories=attack_territories(4, 2), ability=1,
                          ghosts_flags=[1] * 7, seed=seed_with(random, seed_test)),
                    'the race can spy, %s; the Ghosts flag left as the choice set it' % what)
    yield noted(world(random, 4, masks=[0] * 7, territories=attack_territories(4, 2), ability=1, weights=[200] * 8,
                      seed=seed_with(random, lambda d: d & 3 == 0)),
                'Ghosts, every slot above 100: war declared, no task force')
    # Colonize Continent
    yield noted(world(random, 1, masks=[0] * 7, continents=colonize_continents(1, 5)),
                'Colonize Continent on continent 0: no war, a task force with no enemy, target continent 0')
    yield noted(world(random, 1, masks=[0] * 7, continents=[(0, 0, 0, [0] * 7), (0, 0, 0, [0] * 7)] + colonize_continents(1, 5)),
                'Colonize Continent on continent 2: target continent 2')
    yield noted(world(random, 1, kinds=[0, 0, 0, 0, 4, 0, 0, 0], masks=[0] * 7, continents=colonize_continents(1, 5)),
                'Colonize Continent, one exists already (slot 4): nothing')
    yield noted(world(random, 1, masks=[0] * 7, continents=colonize_continents(1, 5), weights=[101] * 8),
                'Colonize Continent, every slot weighs 101: no task force, no continent written')
    yield noted(world(random, 1, masks=[0] * 7, continents=colonize_continents(1, 5), weights=[100] * 8),
                'Colonize Continent, every slot weighs 100: the first slot')
    for _ in range(runs):
        yield random_world(random)
