# Formula of 0x411957 WilliamTheCoolTurn, from rewrite\pseudocode\12_computer_players\0x411957_WilliamTheCoolTurn.md
# The test proves the routine's own instructions: the order of its calls, the arguments it passes (the two
# out pointers to its local [ebp-4]), its tests of the turn number, the opening script, the research-list
# override, the enemy mask, its three rolls (1 in 10, 1 in 8, 1 in 8) and the Spy task-force search, and the
# research list put back.
# Callees that run as the exe's code and as their formula files (with everything they reach):
#   0x41452b ComputerPlayerEnemyDropDeparted (0x4143c0, 0x42b204, 0x41cf43), 0x4117f7 WilliamTheCoolMinisterWeightsSet
#   (0x412de5, 0x45f34c), 0x416c0d ComputerPlayerAllWorkersHomeInColony, 0x415084
#   ComputerPlayerSeaTransportResearchListOverride, 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign, 0x414575
#   ComputerPlayerWarOnNearWinnerDeclare (0x42b204, 0x41447d, 0x41444c), 0x440696 FirstGeneratorNext, 0x4140a9
#   ComputerPlayerEnemyAndTaskForceKindChoose (0x455c5c, 0x41f30c), 0x41447d ComputerPlayerWarDeclare, 0x41d0f1
#   ComputerTaskForceOfKindFind, 0x41cec4 ComputerTaskForceCreate (0x41bf98, 0x41cf43, 0x45f34c), 0x419d6a
#   ComputerPlayerResearchBuildingsShutDown, 0x412ea9 ComputerPlayerGrantsCutToRequests, 0x413ee2
#   ComputerPlayerUnitMissionsAssign, 0x4155b6 ComputerPlayerDiplomaticTauntsSend.
# Stubbed on both sides (calls and arguments compared), large callees with no formula file, answers built from
# the player argument (a stub does not see the case):
#   0x417800 ComputerPlayerOpeningScriptRun: 1 for player 5 (the opening-script path), else 0;
#   0x413bae, 0x414a20, 0x411849, 0x412eef, 0x415cb8, 0x412aa2, 0x416fcd, 0x416b34, 0x414949, 0x41cd5f:
#   no answer (Returns none).
# Stubbed below the callees that run: ComputerTaskForceFill 0x41c2f8 (no answer, as in 0x41cec4's file), the send
# routines 0x4459e0, 0x445d30, 0x4463e1, 0x446924, 0x445617, 0x4455d8 (answer 0), AttackOfMapUnit 0x423b25 (as in
# 0x413ee2's file) and the allocator 0x41f1a0 (the fake-heap block 0x20200000 up to 64 bytes).
# The local [ebp-4] is the stack place 0x0fefeff8 (the entry stack pointer less 8); the formula passes that
# address to 0x4140a9 as the exe does, and both write it.
ADDRESS = 0x411957
KEEP = 16


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


def attack_of_unit(arguments):
    return (arguments[0] >> 5) % 37 + 1


def opening_script(arguments):
    return 1 if arguments[0] == 5 else 0


STUBS = {0x417800: opening_script,
         0x413bae: None, 0x414a20: None, 0x411849: None, 0x412eef: None, 0x415cb8: None, 0x412aa2: None,
         0x416fcd: None, 0x416b34: None, 0x414949: None, 0x41cd5f: None, 0x41c2f8: None,
         0x4459e0: 0, 0x445d30: 0, 0x4463e1: 0, 0x446924: 0, 0x445617: 0, 0x4455d8: 0,
         0x423b25: attack_of_unit, 0x41f1a0: allocate}

RESEARCH_LISTS = 0x4b5218               # u32 per player
ENEMY_MASKS = 0x4b5330                  # u32 per player
TURN = 0x4ed500                         # i32
RING = 0x4b4d60                         # the colony's territory list ring, first entry
LOCAL = 0x0FEFF000 - 8                  # [ebp-4]: the entry stack pointer 0x0fefeff0 + 0x1000 - 8


def formula(m, player):
    saved_research_list = m.u32(u32(RESEARCH_LISTS + player * 4))            # 0x411960
    m.call(0x41452b, player, site=0x411968)                                  # ComputerPlayerEnemyDropDeparted
    m.call(0x4117f7, player, site=0x41196e)                                  # WilliamTheCoolMinisterWeightsSet
    m.call(0x416c0d, player, RING, site=0x411979)                            # ComputerPlayerAllWorkersHomeInColony
    if m.i32(TURN) < 10:                                                     # 0x41197e-0x411985
        m.call(0x413bae, player, site=0x411988)                              # ComputerPlayerExtraDefensesPlace
    if m.call(0x417800, player, site=0x41198e) == 0:                         # 0x41198d-0x411995
        m.call(0x414a20, player, RING, site=0x4119a1)                        # ComputerPlayerEmptyTerritoriesRaze
        saved_research_list = m.u32(u32(RESEARCH_LISTS + player * 4))        # 0x4119a6
        m.set_u32(u32(RESEARCH_LISTS + player * 4), m.call(0x415084, player, site=0x4119ae))   # 0x4119ad-0x4119b3
        if m.u32(u32(RESEARCH_LISTS + player * 4)) == 0:                     # 0x4119ba-0x4119c2
            m.set_u32(u32(RESEARCH_LISTS + player * 4), saved_research_list)  # 0x4119c4
        m.call(0x413b08, player, site=0x4119cc)                              # ComputerPlayerBuildingsWithoutMinisterAssign
        m.call(0x414575, player, site=0x4119d2)                              # ComputerPlayerWarOnNearWinnerDeclare
        if m.u32(u32(ENEMY_MASKS + player * 4)) == 0:                        # 0x4119d7-0x4119df
            war_roll = m.call(0x440696, site=0x4119e1)                       # FirstGeneratorNext
            if u32(war_roll) % 10 == 0:                                      # 0x4119e6-0x4119f1
                enemy = m.call(0x4140a9, player, 0, LOCAL, LOCAL, site=0x4119fe)   # 0x4119f3-0x4119fe
                m.call(0x41447d, player, enemy, site=0x411a05)               # ComputerPlayerWarDeclare
                if m.call(0x41d0f1, player, 6, site=0x411a0d) == 0:          # 0x411a0a-0x411a14
                    m.call(0x41cec4, player, -1, -1, 0, 6, 100, site=0x411a21)   # ComputerTaskForceCreate
        roll = m.call(0x440696, site=0x411a26)                               # FirstGeneratorNext
        if roll & 7 == 0:                                                    # 0x411a2b-0x411a2d
            m.call(0x411849, player, site=0x411a30)                          # WilliamTheCoolColonizersQueue
        m.call(0x412eef, player, 0, site=0x411a38)                           # ComputerPlayerMinistersPhaseRun, phase 0
        roll = m.call(0x440696, site=0x411a3d)                               # FirstGeneratorNext
        if roll & 7 == 0:                                                    # 0x411a42-0x411a44
            m.call(0x415cb8, player, site=0x411a47)                          # ComputerPlayerBlackMarketTrade
        m.call(0x412aa2, player, 100, site=0x411a4f)                         # ComputerPlayerBudgetAllocate
        m.call(0x412eef, player, 1, site=0x411a57)                           # phase 1
        m.call(0x416fcd, player, RING, site=0x411a62)                        # LaborMinisterFreeWorkersShareOut
        m.call(0x412eef, player, 2, site=0x411a6a)                           # phase 2
        m.call(0x416b34, player, site=0x411a70)                              # ComputerPlayerLastStaffingRun
        m.call(0x419d6a, player, site=0x411a76)                              # ComputerPlayerResearchBuildingsShutDown
    m.call(0x412ea9, player, site=0x411a7c)                                  # ComputerPlayerGrantsCutToRequests
    m.call(0x414949, RING, site=0x411a86)                                    # ComputerPlayerColonistsToSmallTerritoriesMove
    m.call(0x413ee2, player, site=0x411a8c)                                  # ComputerPlayerUnitMissionsAssign
    m.call(0x41cd5f, player, site=0x411a92)                                  # ComputerPlayerEnemyAttackTaskForcesUpdate
    m.call(0x4155b6, player, 50, site=0x411a9a)                              # ComputerPlayerDiplomaticTauntsSend
    m.set_u32(u32(RESEARCH_LISTS + player * 4), saved_research_list)         # 0x411a9f
    return None


# ---------------------------------------------------------------- the world of a case

TERRITORIES, TERRITORY_SIZE = 0x4f241e, 0x6ce
TERRITORY_COUNT = 0x47fb68              # i16
PLAYER_TYPE = 0x4ed50d                  # i8, player records + 1 (0x25e bytes each)
PLAYER_RACE = 0x4ed50e                  # i8, player records + 2
CREDITS = 0x4ed518                      # i32, player records + 0xc
DIPLOMACY_ODDS = 0x4b526c               # i32, 7 x 7
COMPUTER_FLAGS = 0x47fb5c
CITY_CENTERS, VICTORY_TARGET = 0x57e854, 0x57e870
TASK_FORCES = 0x4b6904                  # 8 of 0x84 bytes per player
SHOCKWAVE_KNOWN_BY = 0x498cd4
WRITE_POSITION, READ_POSITION, RING_FIRST = 0x478eac, 0x478ea8, 0x4bf91c
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8
UNITS, UNIT_SIZE = 0x56545e, 0x5c
PATROL_FLAG = 0x4b53c0
GRANTS = 0x4ed54e                       # player record + 0x42; minister slot k at + 0x18 + 0x56 k
PLAYER_COUNT = 0x47fb48                 # u32
CONTINENTS, CONTINENT_SIZE = 0x4b8f78, 0x14e
CONTINENT_COUNT = 0x571db4              # i32
RACE_SPY_ABILITY = 0x4b88a0             # u16 per race
ADVANCED_CLOAKING_KNOWN_BY = 0x4990e4   # i16


def draws_from(seed, count):
    out = []
    for _ in range(count):
        seed = (seed * 1103515245 + 12345) & 0xffffffff
        out.append((seed >> 16) & 0x7fff)
    return out


def seed_with_first_draw(random, test):
    while True:
        seed = random.getrandbits(32)
        if test(draws_from(seed, 1)[0]):
            return seed


def world(random, player, masks=None, types=None, territory_count=None, ring_length=None, leader=False,
          turn=None, continents=None, spy_force=None, slot_weight=None, wants_transport=None, shockwave=None,
          credits=None, seed=None, local=None):
    """A small world: territories 1..n of the exe's table, the colony's ring over the player's own ones,
    diplomacy odds, City Centers, continents, the player's task forces, a few units and the message queue."""
    g, records = [], {}
    types = types if types is not None else [random.choice([0, 1, 2, 3, 3, 4, 5, 6]) for _ in range(7)]
    masks = masks if masks is not None else [random.choice([0, 0, random.getrandbits(7)]) for _ in range(7)]
    g += [[ENEMY_MASKS + 4 * p, 'u32', v] for p, v in enumerate(masks)]
    g += [[PLAYER_TYPE + 0x25e * p, 'i8', t] for p, t in enumerate(types)]
    g += [[RESEARCH_LISTS + 4 * p, 'u32', random.choice([0, 0x470c40 + 8 * p, random.getrandbits(32)])] for p in range(7)]
    g.append([CREDITS + 0x25e * player, 'i32', credits if credits is not None else random.choice([0, 500, 1000, 1001, 5000])])
    g.append([TURN, 'i32', turn if turn is not None else random.choice([0, 5, 9, 10, 11, 40, random.randrange(-3, 200)])])
    g += [[DIPLOMACY_ODDS + 4 * k, 'i32', random.choice([random.randrange(-5, 12000), 10000, 5000])] for k in range(49)]
    g.append([COMPUTER_FLAGS, 'u8', random.choice([0, 0, 0x40, random.getrandbits(8)])])
    # the Spy choice of 0x4140a9
    race = random.randrange(7)
    g += [[PLAYER_RACE + 0x25e * player, 'i8', race], [RACE_SPY_ABILITY + 2 * race, 'u16', random.choice([0, 1])],
          [ADVANCED_CLOAKING_KNOWN_BY, 'i16', random.choice([0, 0, 0x7f])]]
    # territories 1..n; the ring holds the player's own ones (at least one)
    n = territory_count if territory_count is not None else random.randrange(1, 7)
    g.append([TERRITORY_COUNT, 'i16', n])
    own = []
    for t in range(1, n + 1):
        base = TERRITORIES + TERRITORY_SIZE * t
        owner = player if t == 1 else random.choice([player, -1, random.randrange(7)])
        if owner == player:
            own.append(t)
        words = [0] * 7
        for other in range(1, n + 1):
            if other != t and random.random() < 0.4:
                words[other >> 4] |= 1 << (other & 15)
        g += [[base + 0x20, 'i8', owner], [base + 0x7e, 'u8', random.choice([0, 1, 5])]]
        g += [[base + 0x5c0 + 2 * k, 'u16', w] for k, w in enumerate(words) if w]
        g += [[base + 0x66 + p, 'i8', random.choice([0, 0, 1, 3])] for p in range(7)]
    length = ring_length if ring_length is not None else random.randrange(1, len(own) + 1)
    ring = (own * 3)[:length]
    g.append([RING, 'u32', TERRITORIES + TERRITORY_SIZE * ring[0]])
    g.append([RING + 4, 'ptr', {'record': 'entry1'}] if length > 1 else [RING + 4, 'u32', RING])
    for k in range(1, length):
        fields = [[0x0, 'u32', TERRITORIES + TERRITORY_SIZE * ring[k]]]
        fields.append([0x4, 'ptr', {'record': 'entry%d' % (k + 1)}] if k + 1 < length else [0x4, 'u32', RING])
        records['entry%d' % k] = {'size': 8, 'fields': fields}
    # continents for the enemy pick of 0x4140a9 (passes 2 and 3)
    g.append([PLAYER_COUNT, 'u32', 7])
    continents = continents if continents is not None else random.choice([0, 0, 1, 2, 3])
    g.append([CONTINENT_COUNT, 'i32', continents])
    for c in range(continents):
        base = CONTINENTS + CONTINENT_SIZE * c
        g += [[base, 'i16', c], [base + 0x10, 'i16', random.choice([0, 1, 2])], [base + 0x12, 'i16', random.choice([0, 1, 1])],
              [base + 0x14, 'u16', random.choice([0, 1])]]
        g += [[base + 0x18 + 4 * p, 'i32', random.choice([0, 1, 5, 6])] for p in range(7)]
    g.append([CONTINENTS + CONTINENT_SIZE * continents, 'i16', continents])
    # City Centers: a near winner when `leader`
    target = random.choice([5, 8])
    centers = [random.randrange(0, target - 2) for _ in range(7)]
    if leader:
        centers[random.choice([p for p in range(7) if p != player])] = target - random.choice([0, 1, 2])
        centers[player] = min(centers[player], target - 3)
    g += [[CITY_CENTERS + 4 * p, 'i32', c] for p, c in enumerate(centers)] + [[VICTORY_TARGET, 'i32', target]]
    # the player's task forces: a Spy one (kind 6) or not; weights decide the slot 0x41cec4 claims
    spy_force = random.random() < 0.4 if spy_force is None else spy_force
    spy_slot = random.randrange(8)
    for s in range(8):
        base = TASK_FORCES + 0x420 * player + 0x84 * s
        kind = 6 if spy_force and s == spy_slot else random.choice([0, 0, 3, 9, 12])
        weight = slot_weight if slot_weight is not None else random.choice([0, 50, 100, 101, 150])
        g += [[base, 'u32', kind], [base + 0x8, 'i16', random.randrange(-1, 7)], [base + 0xe, 'i16', weight]]
        if kind and random.random() < 0.3:
            g.append([base + 0x10, 'u32', TERRITORIES + TERRITORY_SIZE * random.randrange(1, n + 1)])
    wants_transport = random.random() < 0.4 if wants_transport is None else wants_transport
    if wants_transport:
        s, slot = random.randrange(8), random.randrange(16)
        g.append([TASK_FORCES + 0x420 * player + 0x84 * s + 0x24 + 2 * slot, 'u16', 0xfffc])
    shockwave = random.choice([0, 1 << player, 0x7f]) if shockwave is None else shockwave
    g.append([SHOCKWAVE_KNOWN_BY, 'i16', shockwave])
    # units: a few with a mission (0x413ee2 passes them by)
    for k in range(random.randrange(0, 4)):
        number = random.randrange(560)
        g += [[UNITS + UNIT_SIZE * number + 6, 'i8', random.randrange(1, 36)],
              [UNITS + UNIT_SIZE * number + 8, 'i8', random.choice([player, random.randrange(7)])],
              [UNITS + UNIT_SIZE * number + 0x25, 'u8', 9]]
    g.append([PATROL_FLAG + player, 'i8', random.choice([0, 1, 2])])
    slot = GRANTS + 0x25e * player + 0x18 + 0x56 * random.randrange(6)
    g += [[slot + 0xe, 'i16', random.randrange(0, 100)], [slot + 0x26, 'i16', random.randrange(0, 100)]]
    local = random.randrange(7) if local is None else local
    g += [[WRITE_POSITION, 'u32', RING_FIRST + 0x1c * random.randrange(10)], [READ_POSITION, 'u32', RING_FIRST + 0x1c * 30],
          [LOCAL_PLAYER, 'u32', local], [HOST_PLAYER, 'u32', random.choice([local, random.randrange(7)])]]
    return {'arguments': {'player': player}, 'globals': g, 'records': records,
            'first_seed': seed if seed is not None else random.getrandbits(32)}


def noted(c, note):
    c['note'] = note
    return c


def war_roll_seed(random, hit):
    """At war with nobody and no near winner, the first draw is the own one at 0x4119e1."""
    return seed_with_first_draw(random, (lambda d: d % 10 == 0) if hit else (lambda d: d % 10 == 9))


def cases(random, runs):
    peace = [0] * 7
    for turn in (9, 10, -1, -0x80000000, 0x7fffffff):
        yield noted(world(random, 3, turn=turn), 'turn number %d (extra defenses below 10)' % turn)
    yield noted(world(random, 5, turn=0), 'player 5: the opening script answers 1, straight to the grants cut')
    yield noted(world(random, 3, masks=[0, 0, 0, 0x20, 0, 0, 0], types=[3] * 7),
                'at war with player 5: no war roll')
    yield noted(world(random, 3, masks=[0, 0, 0, 0x20, 0, 0, 0], types=[3, 3, 3, 3, 3, 0, 3], seed=war_roll_seed(random, True)),
                'the only enemy departed (dropped first): the war roll is drawn and hits')
    yield noted(world(random, 3, masks=peace, leader=True), 'a near winner: war declared on it, so no war roll')
    yield noted(world(random, 3, masks=peace, seed=war_roll_seed(random, False)), 'war roll mod 10 is 9: no enemy pick')
    yield noted(world(random, 3, masks=peace, continents=0, territory_count=1, spy_force=True, seed=war_roll_seed(random, True)),
                'war roll hits, no enemy found: war declared on -1 unchecked; a Spy task force exists')
    yield noted(world(random, 3, masks=peace, continents=0, territory_count=1, spy_force=False, slot_weight=50,
                      seed=war_roll_seed(random, True)),
                'war roll hits, no enemy found, no Spy task force: one made (weight 100) in a slot of weight 50')
    yield noted(world(random, 3, masks=peace, continents=0, territory_count=1, spy_force=False, slot_weight=101,
                      seed=war_roll_seed(random, True)),
                'war roll hits, no Spy task force, every slot weight 101: none claimed')
    for k in range(3):
        yield noted(world(random, k * 2, masks=peace, continents=3, types=[3] * 7, seed=war_roll_seed(random, True)),
                    'war roll hits, three continents: an enemy pick and its declaration (player %d)' % (k * 2))
    for wants, shockwave in ((True, 0), (True, 1 << 4), (False, 0)):
        yield noted(world(random, 4, wants_transport=wants, shockwave=shockwave),
                    'player 4, Sea Transport wanted %s, Shockwave Projector known-by 0x%x' % (wants, shockwave))
    for _ in range(runs):
        if random.random() < 0.3:
            yield world(random, random.randrange(7), masks=[0] * 7, seed=war_roll_seed(random, True))
        else:
            yield world(random, random.randrange(7))
