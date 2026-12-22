# Formula of 0x411d33 SpyderTheSpoilerTurn, from
# rewrite\pseudocode\12_computer_players\0x411d33_SpyderTheSpoilerTurn.md
# What the test proves: the routine's own instructions (its call order and arguments, its two technology
# tests, the enemy-mask test, the opening-script and one-step tests, its draw at 0x411de8 and the 1 in 8
# test, the pool's upkeep subtraction, the extra worker mask, the research-list save, override and restore).
#
# Callees that run as real code on the exe side and as their formula files on the formula side:
#   0x41452b ComputerPlayerEnemyDropDeparted (and 0x4143c0, 0x42b204, 0x41cf43 through it);
#   0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose (and 0x455c5c, 0x41f30c);
#   0x41447d ComputerPlayerWarDeclare (and 0x41444c, 0x4143c0, 0x42b204, 0x41cf43);
#   0x412de5 ComputerPlayerMinisterSlotsSet; 0x416c0d ComputerPlayerAllWorkersHomeInColony;
#   0x415084 ComputerPlayerSeaTransportResearchListOverride; 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign;
#   0x440696 FirstGeneratorNext; 0x43f9c8 UnitUpkeepOfPlayer; 0x419d6a ComputerPlayerResearchBuildingsShutDown;
#   0x412ea9 ComputerPlayerGrantsCutToRequests; 0x413ee2 ComputerPlayerUnitMissionsAssign (and 0x43fd2c,
#   0x455cde); 0x4155b6 ComputerPlayerDiplomaticTauntsSend (and 0x42b204).
# Stubbed on both sides (calls and arguments compared, which checks the call order):
#   large callees, each answering from its arguments:
#     0x417800 ComputerPlayerOpeningScriptRun: 1 for players 1 and 4, else 0 (the stub sees only the player);
#     0x41483c ComputerPlayerBuildUpOneStepScriptChoose: 0x470cdc for players 2 and 5, else 0;
#     0x413bae ComputerPlayerExtraDefensesPlace, 0x412eef ComputerPlayerMinistersPhaseRun (it calls the
#     ministers' routines through the slots), 0x415cb8 ComputerPlayerBlackMarketTrade, 0x412aa2
#     ComputerPlayerBudgetAllocate, 0x4163b4 ComputerPlayerBuildUpScriptRun, 0x416fcd
#     LaborMinisterFreeWorkersShareOut, 0x416b34 ComputerPlayerLastStaffingRun, 0x414949
#     ComputerPlayerColonistsToSmallTerritoriesMove, 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate: 0;
#   the boundary routines of the callees' own files: the send routines 0x446924, 0x445617, 0x4455d8,
#   0x4459e0, 0x445d30, 0x4463e1 (0), UnitOrderListBuild 0x442be2 (0), AttackOfMapUnit 0x423b25 (from the
#   unit's address) and the allocator 0x41f1a0 (the fake-heap block 0x20200000 up to 64 bytes).
# The kind and continent of 0x4140a9 go to the routine's stack local on the exe side; the formula passes the
# scratch place SCRATCH for both, and IGNORE_WRITES leaves it out.
ADDRESS = 0x411d33
KEEP = 24

OPENING_PLAYERS = (1, 4)
ONE_STEP_PLAYERS = (2, 5)


def opening(arguments):
    return 1 if arguments[0] in OPENING_PLAYERS else 0


def one_step(arguments):
    return 0x470cdc if arguments[0] in ONE_STEP_PLAYERS else 0


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


def attack_of_unit(arguments):
    return (arguments[0] >> 5) % 37 + 1


STUBS = {0x417800: opening, 0x41483c: one_step,
         0x413bae: 0, 0x412eef: 0, 0x415cb8: 0, 0x412aa2: 0, 0x4163b4: 0, 0x416fcd: 0, 0x416b34: 0,
         0x414949: 0, 0x41cd5f: 0,
         0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x4459e0: 0, 0x445d30: 0, 0x4463e1: 0, 0x442be2: 0,
         0x423b25: attack_of_unit, 0x41f1a0: allocate}

SCRATCH = 0x201ff000
IGNORE_WRITES = [(SCRATCH, 4)]

RESEARCH_LISTS = 0x4b5218               # u32 per player
ENEMY_MASKS = 0x4b5330                  # u32 per player
EXTRA_WORKER_MASKS = 0x4b534c           # u32 per player
POOL_CREDITS = 0x4b51c4                 # i32, shared budget pool entry 0
WARHEAD_TECHNOLOGY = 0x4986cf           # i8, unit table byte 0xf of unit 16 (9 Rocketry)
TECHNOLOGY_KNOWN_BY = 0x498be4          # i16, technology table + 0, 40 bytes per technology
ROCKETRY_KNOWN_BY = 0x498d4c            # i16, technology 9
RING = 0x4b4d60                         # the colony's territory list ring, first entry
WEIGHT_LIST = 0x470a04
BUILD_UP_SCRIPT = 0x4709d4


def formula(m, player):
    saved_research_list = m.u32(u32(RESEARCH_LISTS + player * 4))            # 0x411d3c
    m.call(0x41452b, player, site=0x411d44)                                  # ComputerPlayerEnemyDropDeparted
    player_bit = u32(1 << (player & 31))                                     # 0x411d49-0x411d50
    warhead_technology = m.i8(WARHEAD_TECHNOLOGY)                            # 0x411d52
    known_bits = m.i16(u32(TECHNOLOGY_KNOWN_BY + i32(warhead_technology * 40)))   # 0x411d59-0x411d5c
    if player_bit & u32(known_bits) != 0 and m.u32(u32(ENEMY_MASKS + player * 4)) == 0:   # 0x411d64-0x411d70
        enemy = m.call(0x4140a9, player, 0, SCRATCH, SCRATCH, site=0x411d7d)     # kind and continent: the local
        m.call(0x41447d, player, enemy, site=0x411d84)                       # ComputerPlayerWarDeclare
    m.call(0x412de5, player, WEIGHT_LIST, 0, site=0x411d91)                  # ComputerPlayerMinisterSlotsSet
    m.call(0x416c0d, player, RING, site=0x411d9c)                            # ComputerPlayerAllWorkersHomeInColony
    m.call(0x413bae, player, site=0x411da2)                                  # ComputerPlayerExtraDefensesPlace
    opening_script_ran = m.call(0x417800, player, site=0x411da8)             # ComputerPlayerOpeningScriptRun
    if opening_script_ran == 0:                                              # 0x411dad-0x411daf
        saved_research_list = m.u32(u32(RESEARCH_LISTS + player * 4))        # 0x411db5
        override = m.call(0x415084, player, site=0x411dbd)                   # ComputerPlayerSeaTransportResearchListOverride
        m.set_u32(u32(RESEARCH_LISTS + player * 4), override)                # 0x411dc2
        if m.u32(u32(RESEARCH_LISTS + player * 4)) == 0:                     # 0x411dc9-0x411dd1
            m.set_u32(u32(RESEARCH_LISTS + player * 4), saved_research_list) # 0x411dd3
        m.call(0x413b08, player, site=0x411ddb)                              # ComputerPlayerBuildingsWithoutMinisterAssign
        m.call(0x412eef, player, 0, site=0x411de3)                           # ComputerPlayerMinistersPhaseRun, scores
        roll = m.call(0x440696, site=0x411de8)                               # FirstGeneratorNext
        if roll & 7 == 0:                                                    # 0x411ded-0x411def
            m.call(0x415cb8, player, site=0x411df2)                          # ComputerPlayerBlackMarketTrade
        m.call(0x412aa2, player, 100, site=0x411dfa)                         # ComputerPlayerBudgetAllocate
        upkeep = m.call(0x43f9c8, player, site=0x411e00)                     # UnitUpkeepOfPlayer
        m.set_u32(POOL_CREDITS, u32(m.u32(POOL_CREDITS) - upkeep))           # 0x411e05
        build_up_script = m.call(0x41483c, player, site=0x411e0c)            # ComputerPlayerBuildUpOneStepScriptChoose
        if build_up_script == 0:                                             # 0x411e11-0x411e13
            build_up_script = BUILD_UP_SCRIPT                                # 0x411e15
        m.call(0x4163b4, player, build_up_script, site=0x411e1c)             # ComputerPlayerBuildUpScriptRun
        player_bit = u32(1 << (player & 31))                                 # 0x411e21-0x411e28
        if player_bit & u32(m.i16(ROCKETRY_KNOWN_BY)) == 0:                  # 0x411e2a-0x411e33
            m.set_u32(u32(EXTRA_WORKER_MASKS + player * 4), 0x20)            # 0x411e35-0x411e40
        else:
            m.set_u32(u32(EXTRA_WORKER_MASKS + player * 4), 0x4000)          # 0x411e42
        m.call(0x412eef, player, 1, site=0x411e50)                           # orders
        m.call(0x416fcd, player, RING, site=0x411e5b)                        # LaborMinisterFreeWorkersShareOut
        m.call(0x412eef, player, 2, site=0x411e63)                           # follow-up
        m.call(0x416b34, player, site=0x411e69)                              # ComputerPlayerLastStaffingRun
        m.call(0x419d6a, player, site=0x411e6f)                              # ComputerPlayerResearchBuildingsShutDown
    m.call(0x412ea9, player, site=0x411e75)                                  # ComputerPlayerGrantsCutToRequests
    m.call(0x414949, RING, site=0x411e7f)                                    # ComputerPlayerColonistsToSmallTerritoriesMove
    m.call(0x413ee2, player, site=0x411e85)                                  # ComputerPlayerUnitMissionsAssign
    m.call(0x41cd5f, player, site=0x411e8b)                                  # ComputerPlayerEnemyAttackTaskForcesUpdate
    m.call(0x4155b6, player, 70, site=0x411e93)                              # ComputerPlayerDiplomaticTauntsSend
    m.set_u32(u32(RESEARCH_LISTS + player * 4), saved_research_list)         # 0x411e98
    return None


# ---------------------------------------------------------------- cases

TERRITORIES = 0x4f241e                  # territory records, 0x6ce bytes each
TERRITORY_COUNT = 0x47fb68              # i16
PLAYERS = 0x4ed50c                      # player records, 0x25e bytes each: + 0x1 type, + 0x2 race
COMPUTER_FLAGS = 0x47fb5c
DIPLOMACY_ODDS = 0x4b526c               # i32, 7 x 7
RACE_SPY_ABILITY = 0x4b88a0             # u16 per race
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8
TASK_FORCES = 0x4b6904
SHOCKWAVE_KNOWN_BY = 0x498cd4
UNITS = 0x56545e                        # unit record 0 (the order list is left 0: record 0, 560 times)
SKILL_LEVEL = 0x47fb58


def i32_bytes(values):
    return b''.join((v & 0xffffffff).to_bytes(4, 'little') for v in values).hex()


def words_of(numbers):
    words = [0] * 7
    for n in numbers:
        words[n >> 4] |= 1 << (n & 15)
    return words


def next_draw(seed):
    seed = (seed * 1103515245 + 12345) & 0xffffffff
    return seed, (seed >> 16) & 0x7fff


def seed_for(random, test):
    """A first seed whose first draw passes test(draw)."""
    while True:
        seed = random.getrandbits(32)
        if test(next_draw(seed)[1]):
            return seed


def world(random, player, known=None, masks=None, types=None, rocketry=None, warhead=None, territories=None,
          ring=None, transport=None, shockwave=None, research=None, pool=None, unit=None, skill=None,
          disruptor=None, assault=None, seed=None, flags=None):
    """Every part has a random default. territories: {number: (owner, cells, [neighbour numbers], [7 seen])};
    ring: the territory numbers of the ring entries (the first at 0x4b4d60)."""
    g = []
    records = {}
    rand_bits = lambda: random.choice([0, 0, 1 << player, random.getrandbits(7), -1, random.getrandbits(16) - 0x8000])
    # technologies
    if warhead is not None:
        g.append([WARHEAD_TECHNOLOGY, 'i8', warhead])
    g.append([ROCKETRY_KNOWN_BY, 'i16', rand_bits() if rocketry is None else rocketry])
    if known is not None:
        technology = 9 if warhead is None else warhead
        if technology != 9:
            g.append([TECHNOLOGY_KNOWN_BY + 40 * technology, 'i16', known])
        else:
            g[-1][2] = known
    g.append([0x498fcc, 'i16', rand_bits() if disruptor is None else disruptor])
    g.append([0x49906c, 'i16', rand_bits() if assault is None else assault])
    g.append([SHOCKWAVE_KNOWN_BY, 'i16', rand_bits() if shockwave is None else shockwave])
    g.append([SKILL_LEVEL, 'i32', random.choice([0, 1, 2, 3]) if skill is None else skill])
    # players
    types = types if types is not None else [random.choice([0, 1, 2, 3, 4, 5, 6]) for _ in range(7)]
    masks = masks if masks is not None else [random.choice([0, 0, random.getrandbits(7), 1 << random.randrange(7)]) for _ in range(7)]
    research = research if research is not None else [random.choice([0, 0x470c00, 0x470c10, random.getrandbits(32)]) for _ in range(7)]
    for q in range(7):
        g.append([PLAYERS + 0x25e * q + 1, 'i8', types[q]])
        g.append([PLAYERS + 0x25e * q + 2, 'i8', random.randrange(7)])
        g.append([ENEMY_MASKS + 4 * q, 'u32', masks[q]])
        g.append([RESEARCH_LISTS + 4 * q, 'u32', research[q]])
        g.append([EXTRA_WORKER_MASKS + 4 * q, 'u32', random.choice([0, 0x20, 0x4000, random.getrandbits(32)])])
    for race in range(7):
        g.append([RACE_SPY_ABILITY + 2 * race, 'u16', random.choice([0, 0, 1])])
    g.append([COMPUTER_FLAGS, 'u8', random.choice([0, 0, 0x40]) if flags is None else flags])
    g.append([DIPLOMACY_ODDS, 'bytes', i32_bytes([random.choice([random.randrange(0, 12000), 10000, -1])
                                                  for _ in range(49)])])
    g.append([LOCAL_PLAYER, 'u32', random.randrange(7)])
    g.append([HOST_PLAYER, 'u32', random.randrange(7)])
    g.append([POOL_CREDITS, 'i32', random.choice([0, 5000, -1, 0x7fffffff, -0x80000000, random.getrandbits(32) - 0x80000000])
              if pool is None else pool])
    # territories
    if territories is None:
        count = random.choice([0, 1, 3, 6, 10])
        territories = {}
        for n in range(1, count + 1):
            near = [k for k in range(1, count + 1) if k != n and random.random() < 0.3]
            territories[n] = (random.choice([player, player, -1, random.randrange(7)]), random.choice([0, 1, 1, 9]),
                              near, [random.choice([0, 0, 1, 3, 4]) for _ in range(7)])
    g.append([TERRITORY_COUNT, 'i16', max(territories) if territories else 0])
    for n, (owner, cells, near, seen) in territories.items():
        t = TERRITORIES + 0x6ce * n
        g += [[t + 0x20, 'i8', owner], [t + 0x7e, 'u8', cells],
              [t + 0x5c0, 'bytes', b''.join(w.to_bytes(2, 'little') for w in words_of(near)).hex()],
              [t + 0x66, 'bytes', bytes(seen).hex()]]
    if ring is None:
        own = [n for n, v in territories.items() if v[0] == player]
        ring = random.sample(own, min(len(own), random.randrange(1, 4))) if own else [random.randrange(1, 12)]
    g.append([RING, 'u32', TERRITORIES + 0x6ce * ring[0]])
    g.append([RING + 4, 'ptr', {'record': 'entry1'}] if len(ring) > 1 else [RING + 4, 'u32', RING])
    for k in range(1, len(ring)):
        nxt = {'record': 'entry%d' % (k + 1)} if k + 1 < len(ring) else RING
        records['entry%d' % k] = {'size': 12, 'fields': [[0, 'u32', TERRITORIES + 0x6ce * ring[k]],
                                                         [4, 'ptr' if isinstance(nxt, dict) else 'u32', nxt]]}
    # task forces asking for a Sea Transport (0x415084)
    if transport is None:
        transport = random.random() < 0.4
    if transport:
        g.append([TASK_FORCES + 0x420 * player + 0x84 * random.randrange(8) + 0x24 + 2 * random.randrange(16), 'u16', 0xfffc])
    # unit record 0 (0x43f9c8 counts it 560 times when it is the player's; mission byte + 0x25 set, so
    # 0x413ee2 passes it over)
    unit = unit if unit is not None else (random.choice([player, player, -1, random.randrange(7)]), random.randrange(0, 40))
    g += [[UNITS + 6, 'i8', unit[1]], [UNITS + 8, 'i8', unit[0]], [UNITS + 0x25, 'u8', 1]]
    return {'arguments': {'player': player}, 'globals': g, 'records': records,
            'first_seed': random.getrandbits(32) if seed is None else seed, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    """One case per branch first (the vector file keeps the first KEEP / 2 noted cases), then the others."""
    edges = list(edge_cases(random))
    first = [c for c, lead in edges if lead]
    for c in first + [c for c, lead in edges if not lead]:
        yield c
    for _ in range(runs):
        player = random.randrange(7)
        known = random.choice([None, 1 << player, 1 << player, 0])
        masks = [random.choice([0, 0, random.getrandbits(7)]) for _ in range(7)]
        yield world(random, player, known=known, masks=masks)


LEADS = ('player 0, Rocketry bits 0x0, enemy mask 0x0', 'player 2, Rocketry bits 0x4, enemy mask 0x8',
         'war test passes: the pick', 'war test passes with no territory', 'warhead technology byte 25, its known-by bits 0x4',
         'player 1:', 'player 5:', 'player 6:', 'research override: transport asked True, Shockwave bits 0x0, own list 0x470c10',
         'player 3, own draw & 7 ==', 'player 0, Rocketry bits 0x1:', 'pool credits -2147483648')


def edge_cases(random):
    for c in war_and_branch_cases(random):
        yield c, any(c['note'].startswith(lead) for lead in LEADS)


def war_and_branch_cases(random):
    # the war test (Rocketry = the warhead's technology, and an enemy mask of 0)
    for player in (0, 2, 6):
        for known, mask in ((0, 0), (1 << player, 0), (1 << player, 1 << ((player + 1) % 7)), (-1, 0), (~(1 << player), 0)):
            masks = [0] * 7
            masks[player] = mask
            c = world(random, player, known=known, masks=masks)
            c['note'] = 'player %d, Rocketry bits 0x%x, enemy mask 0x%x: war %s' % (
                player, known & 0xffff, mask, 'tested' if (known & (1 << player)) and mask == 0 else 'not tested')
            yield c
    masks = [0] * 7
    c = world(random, 3, known=1 << 3, masks=masks, territories={}, ring=[5])
    c['note'] = 'war test passes with no territory to pick from: 0x4140a9 gives -1, war declared on -1'
    yield c
    c = world(random, 3, known=1 << 3, masks=[0] * 7, types=[4, 1, 4, 4, 4, 2, 4],
              territories={1: (3, 1, [2, 4], [0] * 7), 2: (1, 1, [1], [0, 0, 0, 1, 0, 0, 0]),
                           4: (5, 1, [1], [0, 0, 0, 1, 0, 0, 0])}, ring=[1])
    c['note'] = 'war test passes: the pick from territory 1\'s neighbours (players 1 and 5), war declared'
    yield c
    # the warhead's technology byte read from the unit table
    for warhead, known in ((25, 1 << 2), (25, 0), (-1, 1 << 2), (0, 1 << 2)):
        c = world(random, 2, known=known, masks=[0] * 7, warhead=warhead, rocketry=0)
        c['note'] = 'warhead technology byte %d, its known-by bits 0x%x, Rocketry bits 0' % (warhead, known & 0xffff)
        yield c
    # the opening script (players 1 and 4 by the stub) and the full turn
    for player in range(7):
        c = world(random, player, known=0, transport=False)
        c['note'] = 'player %d: %s' % (player, 'opening script runs: straight to the grants cut' if player in OPENING_PLAYERS
                                       else 'full turn' + (', one-step script' if player in ONE_STEP_PLAYERS else ', script 0x4709d4'))
        yield c
    # the research-list override (0x415084: 0x470c00 when a task force asks for a Sea Transport and Shockwave is not known)
    for transport, shockwave, lists in ((True, 0, [0x470c10] * 7), (True, 1 << 3, [0x470c10] * 7), (False, 0, [0x470c10] * 7),
                                        (True, 0, [0] * 7), (False, 0, [0] * 7)):
        c = world(random, 3, known=0, transport=transport, shockwave=shockwave, research=lists)
        c['note'] = 'research override: transport asked %s, Shockwave bits 0x%x, own list 0x%x' % (transport, shockwave, lists[3])
        yield c
    # the own draw at 0x411de8 (the first draw of the turn when no war is tested): 1 in 8
    for passes in (True, False):
        for player in (0, 3, 6):
            seed = seed_for(random, (lambda d: d & 7 == 0) if passes else (lambda d: d & 7 != 0))
            c = world(random, player, known=0, seed=seed)
            c['note'] = 'player %d, own draw & 7 %s 0: black-market trade %s' % (player, '==' if passes else '!=',
                                                                                  'called' if passes else 'not called')
            yield c
    # the extra worker mask (Rocketry bits read again at 0x498d4c)
    for rocketry in (0, 1 << 0, -1, 0x7f, -0x8000):
        c = world(random, 0, rocketry=rocketry, masks=[1] + [0] * 6)     # Rocketry is also the war test's technology
        c['note'] = 'player 0, Rocketry bits 0x%x: extra worker mask %s' % (rocketry & 0xffff, '0x4000' if rocketry & 1 else '0x20')
        yield c
    # the pool's upkeep subtraction (wraps)
    for pool, unit in ((0, (0, 5)), (-0x80000000, (0, 20)), (0x7fffffff, (0, 1)), (12345, (1, 20)), (-1, (0, 0))):
        c = world(random, 0, known=0, pool=pool, unit=unit)
        c['note'] = 'pool credits %d, unit record 0 of player %d type %d (counted 560 times)' % (pool, unit[0], unit[1])
        yield c
