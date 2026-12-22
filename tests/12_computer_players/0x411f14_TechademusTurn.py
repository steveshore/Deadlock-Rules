# Formula of 0x411f14 TechademusTurn, from
# rewrite\pseudocode\12_computer_players\0x411f14_TechademusTurn.md
# What the test proves: the routine's own instructions (its call order and arguments, the two skill-level
# tests, the opening-script and one-step tests, the Disruptor Beams and Assault Armor tests, the war list,
# its draw at 0x411ff6 and the 1 in 10 test, the pool's upkeep subtraction, the Labor slot address, the
# research-list save, override and restore).
#
# Callees that run as real code on the exe side and as their formula files on the formula side:
#   0x41452b ComputerPlayerEnemyDropDeparted (and 0x4143c0, 0x42b204, 0x41cf43 through it);
#   0x412de5 ComputerPlayerMinisterSlotsSet; 0x416c0d ComputerPlayerAllWorkersHomeInColony;
#   0x411459 ComputerPlayerWarTargetChoose; 0x41447d ComputerPlayerWarDeclare (and 0x41444c, 0x4143c0,
#   0x42b204, 0x41cf43); 0x415084 ComputerPlayerSeaTransportResearchListOverride; 0x413b08
#   ComputerPlayerBuildingsWithoutMinisterAssign; 0x440696 FirstGeneratorNext; 0x43f9c8 UnitUpkeepOfPlayer;
#   0x419d6a ComputerPlayerResearchBuildingsShutDown; 0x412ea9 ComputerPlayerGrantsCutToRequests; 0x413ee2
#   ComputerPlayerUnitMissionsAssign (and 0x43fd2c, 0x455cde); 0x4155b6 ComputerPlayerDiplomaticTauntsSend.
# Stubbed on both sides (calls and arguments compared, which checks the call order):
#   large callees, each answering from its arguments:
#     0x417800 ComputerPlayerOpeningScriptRun: 1 for players 1 and 4, else 0 (the stub sees only the player);
#     0x41483c ComputerPlayerBuildUpOneStepScriptChoose: 0x470cdc for players 2 and 5, else 0;
#     0x413bae ComputerPlayerExtraDefensesPlace, 0x414a20 ComputerPlayerEmptyTerritoriesRaze, 0x412eef
#     ComputerPlayerMinistersPhaseRun (it calls the ministers' routines through the slots), 0x415cb8
#     ComputerPlayerBlackMarketTrade, 0x412aa2 ComputerPlayerBudgetAllocate, 0x4170ea
#     ComputerPlayerMinisterWorkersPlace, 0x4163b4 ComputerPlayerBuildUpScriptRun, 0x416fcd
#     LaborMinisterFreeWorkersShareOut, 0x416b34 ComputerPlayerLastStaffingRun, 0x414949
#     ComputerPlayerColonistsToSmallTerritoriesMove, 0x41cd5f ComputerPlayerEnemyAttackTaskForcesUpdate: 0;
#   the boundary routines of the callees' own files: the send routines 0x446924, 0x445617, 0x4455d8,
#   0x4459e0, 0x445d30, 0x4463e1 (0), UnitOrderListBuild 0x442be2 (0), AttackOfMapUnit 0x423b25 (from the
#   unit's address) and the allocator 0x41f1a0 (the fake-heap block 0x20200000 up to 64 bytes).
ADDRESS = 0x411f14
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
         0x413bae: 0, 0x414a20: 0, 0x412eef: 0, 0x415cb8: 0, 0x412aa2: 0, 0x4170ea: 0, 0x4163b4: 0, 0x416fcd: 0,
         0x416b34: 0, 0x414949: 0, 0x41cd5f: 0,
         0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x4459e0: 0, 0x445d30: 0, 0x4463e1: 0, 0x442be2: 0,
         0x423b25: attack_of_unit, 0x41f1a0: allocate}

RESEARCH_LISTS = 0x4b5218               # u32 per player
POOL_CREDITS = 0x4b51c4                 # i32, shared budget pool entry 0
SKILL_LEVEL = 0x47fb58                  # i32 computer skill level
DISRUPTOR_BEAMS_KNOWN_BY = 0x498fcc     # i16, technology 25
ASSAULT_ARMOR_KNOWN_BY = 0x49906c       # i16, technology 29
RING = 0x4b4d60                         # the colony's territory list ring, first entry
WEIGHT_LIST = 0x470ae0
PEACE_LIST = 0x470aa0
WAR_LIST = 0x470acc
LABOR_SLOT_OF_PLAYER_0 = 0x4ed714       # player records 0x4ed50c + 0x208: minister slot 5 (Labor)


def formula(m, player):
    saved_research_list = m.u32(u32(RESEARCH_LISTS + player * 4))            # 0x411f1d
    m.call(0x41452b, player, site=0x411f25)                                  # ComputerPlayerEnemyDropDeparted
    m.call(0x412de5, player, WEIGHT_LIST, 0, site=0x411f32)                  # ComputerPlayerMinisterSlotsSet
    m.call(0x416c0d, player, RING, site=0x411f3d)                            # ComputerPlayerAllWorkersHomeInColony
    if m.i32(SKILL_LEVEL) >= 2:                                              # 0x411f42-0x411f49
        m.call(0x413bae, player, site=0x411f4c)                              # ComputerPlayerExtraDefensesPlace
    opening_script_running = m.call(0x417800, player, site=0x411f52)         # ComputerPlayerOpeningScriptRun
    if opening_script_running == 0:                                          # 0x411f57-0x411f59
        if m.i32(SKILL_LEVEL) >= 2:                                          # 0x411f5f-0x411f66
            m.call(0x414a20, player, RING, site=0x411f6e)                    # ComputerPlayerEmptyTerritoriesRaze
        build_up_list = m.call(0x41483c, player, site=0x411f74)              # ComputerPlayerBuildUpOneStepScriptChoose
        if build_up_list == 0:                                               # 0x411f7b-0x411f7d
            build_up_list = PEACE_LIST                                       # 0x411f7f
            player_bit = u32(1 << (player & 31))                             # 0x411f84-0x411f8b
            disruptor_beams_known_by = m.i16(DISRUPTOR_BEAMS_KNOWN_BY)       # 0x411f8d
            if player_bit & u32(disruptor_beams_known_by) != 0 or \
                    player_bit & u32(m.i16(ASSAULT_ARMOR_KNOWN_BY)) != 0:    # 0x411f94-0x411f96, 0x411f98-0x411faa
                target = m.call(0x411459, player, RING, site=0x411fb2)       # ComputerPlayerWarTargetChoose
                m.call(0x41447d, player, target, site=0x411fb9)              # ComputerPlayerWarDeclare
                build_up_list = WAR_LIST                                     # 0x411fbe
        saved_research_list = m.u32(u32(RESEARCH_LISTS + player * 4))        # 0x411fc3
        override = m.call(0x415084, player, site=0x411fcb)                   # ComputerPlayerSeaTransportResearchListOverride
        m.set_u32(u32(RESEARCH_LISTS + player * 4), override)                # 0x411fd0
        if m.u32(u32(RESEARCH_LISTS + player * 4)) == 0:                     # 0x411fd7-0x411fdf
            m.set_u32(u32(RESEARCH_LISTS + player * 4), saved_research_list) # 0x411fe1
        m.call(0x413b08, player, site=0x411fe9)                              # ComputerPlayerBuildingsWithoutMinisterAssign
        m.call(0x412eef, player, 0, site=0x411ff1)                           # ComputerPlayerMinistersPhaseRun, scores
        roll = m.call(0x440696, site=0x411ff6)                               # FirstGeneratorNext
        if u32(roll) % 10 == 0:                                              # 0x411ffb-0x412006
            m.call(0x415cb8, player, site=0x412009)                          # ComputerPlayerBlackMarketTrade
        m.call(0x412aa2, player, 100, site=0x412011)                         # ComputerPlayerBudgetAllocate
        upkeep = m.call(0x43f9c8, player, site=0x412017)                     # UnitUpkeepOfPlayer
        m.set_u32(POOL_CREDITS, u32(m.i32(POOL_CREDITS) - upkeep))           # 0x41201c
        labor_slot = u32(LABOR_SLOT_OF_PLAYER_0 + i32(player * 0x25e))       # 0x41202e-0x412034
        m.call(0x4170ea, player, labor_slot, RING, 0x1180, 0, site=0x41203c) # ComputerPlayerMinisterWorkersPlace
        m.call(0x4163b4, player, build_up_list, site=0x412043)               # ComputerPlayerBuildUpScriptRun
        m.call(0x412eef, player, 1, site=0x41204b)                           # orders
        m.call(0x416fcd, player, RING, site=0x412056)                        # LaborMinisterFreeWorkersShareOut
        m.call(0x412eef, player, 2, site=0x41205e)                           # follow-up
        m.call(0x416b34, player, site=0x412064)                              # ComputerPlayerLastStaffingRun
        m.call(0x419d6a, player, site=0x41206a)                              # ComputerPlayerResearchBuildingsShutDown
    m.call(0x412ea9, player, site=0x412070)                                  # ComputerPlayerGrantsCutToRequests
    m.call(0x414949, RING, site=0x41207a)                                    # ComputerPlayerColonistsToSmallTerritoriesMove
    m.call(0x413ee2, player, site=0x412080)                                  # ComputerPlayerUnitMissionsAssign
    m.call(0x41cd5f, player, site=0x412086)                                  # ComputerPlayerEnemyAttackTaskForcesUpdate
    m.call(0x4155b6, player, 40, site=0x41208e)                              # ComputerPlayerDiplomaticTauntsSend
    m.set_u32(u32(RESEARCH_LISTS + player * 4), saved_research_list)         # 0x412093
    return None


# ---------------------------------------------------------------- cases

ENEMY_MASKS = 0x4b5330
EXTRA_WORKER_MASKS = 0x4b534c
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


def world(random, player, skill=None, disruptor=None, assault=None, masks=None, types=None, territories=None,
          ring=None, transport=None, shockwave=None, research=None, pool=None, unit=None, seed=None, flags=None,
          odds=None):
    """Every part has a random default. territories: {number: (owner, cells, [neighbour numbers], [7 seen])};
    ring: the territory numbers of the ring entries (the first at 0x4b4d60)."""
    g = []
    records = {}
    rand_bits = lambda: random.choice([0, 0, 1 << player, random.getrandbits(7), -1, random.getrandbits(16) - 0x8000])
    # technologies and skill
    g.append([DISRUPTOR_BEAMS_KNOWN_BY, 'i16', rand_bits() if disruptor is None else disruptor])
    g.append([ASSAULT_ARMOR_KNOWN_BY, 'i16', rand_bits() if assault is None else assault])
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
    odds = odds if odds is not None else [random.choice([random.randrange(0, 12000), 10000, -1, 0x7fffffff]) for _ in range(49)]
    g.append([DIPLOMACY_ODDS, 'bytes', i32_bytes(odds)])
    g.append([LOCAL_PLAYER, 'u32', random.randrange(7)])
    g.append([HOST_PLAYER, 'u32', random.randrange(7)])
    g.append([POOL_CREDITS, 'i32', random.choice([0, 5000, -1, 0x7fffffff, -0x80000000, random.getrandbits(32) - 0x80000000])
              if pool is None else pool])
    # territories
    if territories is None:
        count = random.choice([0, 1, 3, 6, 10, 20])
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
    edges = list(branch_cases(random))
    lead = [any(c['note'].startswith(x) for x in LEADS) for c in edges]
    for c in [c for c, k in zip(edges, lead) if k] + [c for c, k in zip(edges, lead) if not k]:
        yield c
    for _ in range(runs):
        yield world(random, random.randrange(7))


LEADS = ('skill level 1, player 0', 'skill level 2, player 1', 'skill level -1, player 3', 'player 2 (one-step',
         'player 3: no technology', 'player 3: Disruptor Beams known', 'player 6: Assault Armor known',
         'war target from territory 1', 'war target 0:',
         'research override: transport asked True, Shockwave bits 0x0, own list 0x470c10',
         'player 0, own draw % 10 == 0', 'pool credits -2147483648')


def branch_cases(random):
    # the two skill-level tests (signed), with and without the opening script
    for skill in (-1, 0, 1, 2, 3, 0x7fffffff, -0x80000000):
        for player in (0, 1, 3):
            c = world(random, player, skill=skill, disruptor=0, assault=0)
            c['note'] = 'skill level %d, player %d (%s): extra defenses %s' % (
                skill, player, 'opening script' if player in OPENING_PLAYERS else 'no opening script',
                ('and razing ' if player not in OPENING_PLAYERS else '') + ('called' if skill >= 2 else 'not called'))
            yield c
    # the build-up list: one-step (players 2 and 5 by the stub), else the peace list or, with Disruptor Beams or
    # Assault Armor known, a war declaration and the war list
    for player in (2, 5):
        c = world(random, player, disruptor=-1, assault=-1)
        c['note'] = 'player %d (one-step script): the technology tests are skipped even when both are known' % player
        yield c
    for player in (0, 3, 6):
        for disruptor, assault, text in ((0, 0, 'no technology known'), (1 << player, 0, 'Disruptor Beams known'),
                                         (0, 1 << player, 'Assault Armor known'), (1 << player, 1 << player, 'both known'),
                                         (~(1 << player), ~(1 << player), 'both known by every other player only'),
                                         (-0x8000, 0, 'Disruptor Beams bits 0x8000 only')):
            c = world(random, player, disruptor=disruptor, assault=assault)
            c['note'] = 'player %d: %s' % (player, text)
            yield c
    # the war target: from the ring territories' neighbours; 0 when none qualifies
    c = world(random, 3, disruptor=1 << 3, assault=0, masks=[0] * 7, types=[1, 1, 4, 4, 1, 2, 4],
              territories={1: (3, 1, [2, 4], [0] * 7), 2: (1, 1, [1], [0] * 7), 4: (5, 1, [1], [0] * 7)}, ring=[1],
              odds=[5000] * 49)
    c['note'] = 'war target from territory 1\'s neighbours (players 1 and 5, equal odds: the first, 1)'
    yield c
    c = world(random, 3, disruptor=1 << 3, assault=0, masks=[0] * 7, territories={1: (3, 1, [], [0] * 7)}, ring=[1])
    c['note'] = 'war target 0: no neighbour, war declared on player 0'
    yield c
    c = world(random, 0, disruptor=0, assault=1, masks=[0] * 7, territories={1: (0, 1, [], [0] * 7)}, ring=[1])
    c['note'] = 'war target 0 for player 0: war declared on itself'
    yield c
    # the research-list override (0x415084: 0x470c00 when a task force asks for a Sea Transport and Shockwave is not known)
    for transport, shockwave, lists in ((True, 0, [0x470c10] * 7), (True, 1 << 3, [0x470c10] * 7), (False, 0, [0x470c10] * 7),
                                        (True, 0, [0] * 7), (False, 0, [0] * 7)):
        c = world(random, 3, transport=transport, shockwave=shockwave, research=lists)
        c['note'] = 'research override: transport asked %s, Shockwave bits 0x%x, own list 0x%x' % (transport, shockwave, lists[3])
        yield c
    # the own draw at 0x411ff6 (the first draw of the turn when no war is declared): 1 in 10, unsigned
    for passes in (True, False):
        for player in (0, 3, 6):
            seed = seed_for(random, (lambda d: d % 10 == 0) if passes else (lambda d: d % 10 != 0))
            c = world(random, player, disruptor=0, assault=0, seed=seed)
            c['note'] = 'player %d, own draw %% 10 %s 0: black-market trade %s' % (player, '==' if passes else '!=',
                                                                                   'called' if passes else 'not called')
            yield c
    # the pool's upkeep subtraction (wraps)
    for pool, unit in ((0, (0, 5)), (-0x80000000, (0, 20)), (0x7fffffff, (0, 1)), (12345, (1, 20)), (-1, (0, 0))):
        c = world(random, 0, disruptor=0, assault=0, pool=pool, unit=unit)
        c['note'] = 'pool credits %d, unit record 0 of player %d type %d (counted 560 times)' % (pool, unit[0], unit[1])
        yield c
