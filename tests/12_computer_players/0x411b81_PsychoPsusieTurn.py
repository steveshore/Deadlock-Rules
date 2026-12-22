# Formula of 0x411b81 PsychoPsusieTurn, from rewrite\pseudocode\12_computer_players\0x411b81_PsychoPsusieTurn.md
# The test proves the routine's own instructions: the order of its calls and their arguments, the opening-script
# test, the enemy-mask test after the war step (which build-up script is passed), the research-list override and
# its put-back, the pool's upkeep subtraction and the Labor slot address.
# Callees that run as the exe's code and as their formula files (with everything they reach):
#   0x416c0d ComputerPlayerAllWorkersHomeInColony; 0x411ab0 PsychoPsusieWarStep (0x41d0f1, 0x4140a9 with 0x455c5c,
#   0x41f30c and 0x440696, 0x41447d with 0x41444c and 0x42b204, 0x41cec4 with 0x41bf98, 0x41cf43, 0x45f34c);
#   0x415084 ComputerPlayerSeaTransportResearchListOverride; 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign;
#   0x43f9c8 UnitUpkeepOfPlayer; 0x416fcd LaborMinisterFreeWorkersShareOut (lot C's file, with 0x416c2c, 0x416edc,
#   0x4280c8); 0x412aa2 ComputerPlayerBudgetAllocate (lot C's file, with 0x4435f8, 0x412555, 0x416eb1, 0x412944,
#   0x416c7c, 0x412795 and what they reach); 0x419d6a ComputerPlayerResearchBuildingsShutDown; 0x412ea9 ComputerPlayerGrantsCutToRequests;
#   0x413ee2 ComputerPlayerUnitMissionsAssign; 0x4155b6 ComputerPlayerDiplomaticTauntsSend; 0x4163b4
#   ComputerPlayerBuildUpScriptRun on Psusie's own scripts (with 0x415ec8, 0x415e2a, 0x4162f0, 0x41476c, 0x429547,
#   0x415de6, 0x41cec4, and its stubs below).
# Stubbed on both sides (calls and arguments compared, which checks the call order), answers built from the
# player argument (a stub does not see the case):
#   0x417800 ComputerPlayerOpeningScriptRun (lot C's routine, no formula file when this was written):
#   1 for player 5 (the opening-script path), else 0;
#   0x413bae, 0x414a20, 0x412eef,
#   0x4170ea, 0x416b34, 0x414949, 0x41cd5f: no answer (Returns none; the large ones as in 0x411652's file).
# Stubbed below 0x4163b4, as in its file: 0x41468f (1 when the need is at most the credits argument), 0x41609e
# (0 for unit types with type % 5 == 3, else 1), 0x4161b2, 0x41634e, 0x416249 (no answer).
# Stubbed below the callees that run, as in their own files: the send routines 0x4459e0, 0x445d30, 0x4463e1,
# 0x446924, 0x445617, 0x4455d8, 0x445dd5, 0x446945 (answer 0), TerritoryWorkersAssignAutomatically 0x4281d3
# (no answer, below 0x412aa2 as in its file), UnitOrderListBuild 0x442be2 (0), AttackOfMapUnit 0x423b25 (from the
# unit's address), ComputerTaskForceFill 0x41c2f8 (no answer) and the allocator 0x41f1a0 (the fake-heap block
# 0x20200000 up to 64 bytes).
# Scratch places of the callees' stack locals (IGNORE_WRITES): the war step's kind and continent at
# 0x201ff000 (the cost record of 0x4163b4 at the same place, 0x34 bytes) and the arrays of 0x416fcd and 0x412aa2 in the machine's stack.
ADDRESS = 0x411b81
KEEP = 32


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


def attack_of_unit(arguments):
    return (arguments[0] >> 5) % 37 + 1


def opening_script(arguments):
    return 1 if arguments[0] == 5 else 0


def farms_staff(arguments):
    need, credits = i32(arguments[2]), i32(arguments[3])
    return 1 if need <= credits else 0


def unit_queue(arguments):
    return 0 if i32(arguments[1]) % 5 == 3 else 1


STUBS = {0x417800: opening_script, 0x445dd5: 0, 0x446945: 0, 0x4281d3: None,
         0x413bae: None, 0x414a20: None, 0x412eef: None, 0x4170ea: None, 0x416b34: None,
         0x414949: None, 0x41cd5f: None,
         0x4459e0: 0, 0x445d30: 0, 0x4463e1: 0, 0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x442be2: 0,
         0x423b25: attack_of_unit, 0x41c2f8: None, 0x41f1a0: allocate,
         0x41468f: farms_staff, 0x41609e: unit_queue, 0x4161b2: None, 0x41634e: None, 0x416249: None}

IGNORE_WRITES = [(0x201ff000, 0x34), (0x0FE00000, 0x100000)]

RESEARCH_LISTS = 0x4b5218               # u32 per player
ENEMY_MASKS = 0x4b5330                  # u32 per player
BUDGET_POOL = 0x4b51c4                  # i32, credits
RING = 0x4b4d60                         # the colony's territory list ring, first entry
LABOR_SLOT = 0x4ed714                   # player records + 0x208
SCRIPT_AT_WAR, SCRIPT_AT_PEACE = 0x470994, 0x470970


def formula(m, player):
    saved_research_list = m.u32(u32(RESEARCH_LISTS + player * 4))            # 0x411b8a
    m.call(0x416c0d, player, RING, site=0x411b97)                            # ComputerPlayerAllWorkersHomeInColony
    m.call(0x413bae, player, site=0x411b9d)                                  # ComputerPlayerExtraDefensesPlace
    opening_script_ran = m.call(0x417800, player, site=0x411ba3)             # ComputerPlayerOpeningScriptRun
    if opening_script_ran == 0:                                              # 0x411ba8-0x411baa
        m.call(0x414a20, player, RING, site=0x411bb6)                        # ComputerPlayerEmptyTerritoriesRaze
        m.call(0x411ab0, player, site=0x411bbc)                              # PsychoPsusieWarStep
        if m.u32(u32(ENEMY_MASKS + player * 4)) != 0:                        # 0x411bc1-0x411bc9
            build_up_script = SCRIPT_AT_WAR                                  # 0x411bcb-0x411bd0
        else:
            build_up_script = SCRIPT_AT_PEACE                                # 0x411bd2
        saved_research_list = m.u32(u32(RESEARCH_LISTS + player * 4))        # 0x411bd7
        m.set_u32(u32(RESEARCH_LISTS + player * 4), m.call(0x415084, player, site=0x411bdf))   # 0x411bde-0x411be4
        if m.u32(u32(RESEARCH_LISTS + player * 4)) == 0:                     # 0x411beb-0x411bf3
            m.set_u32(u32(RESEARCH_LISTS + player * 4), saved_research_list)  # 0x411bf5
        m.call(0x413b08, player, site=0x411bfd)                              # ComputerPlayerBuildingsWithoutMinisterAssign
        m.call(0x412eef, player, 0, site=0x411c05)                           # ComputerPlayerMinistersPhaseRun, phase 0
        m.call(0x412aa2, player, 100, site=0x411c0d)                         # ComputerPlayerBudgetAllocate
        upkeep = m.call(0x43f9c8, player, site=0x411c13)                     # UnitUpkeepOfPlayer
        m.set_u32(BUDGET_POOL, u32(m.u32(BUDGET_POOL) - upkeep))             # 0x411c12-0x411c18
        labor_slot = u32(LABOR_SLOT + player * 0x25e)                        # 0x411c2a-0x411c30
        m.call(0x4170ea, player, labor_slot, RING, 0x1180, 0, site=0x411c38)  # ComputerPlayerMinisterWorkersPlace
        m.call(0x4163b4, player, build_up_script, site=0x411c3f)             # ComputerPlayerBuildUpScriptRun
        m.call(0x412eef, player, 1, site=0x411c47)                           # phase 1
        m.call(0x416fcd, player, RING, site=0x411c52)                        # LaborMinisterFreeWorkersShareOut
        m.call(0x412eef, player, 2, site=0x411c5a)                           # phase 2
        m.call(0x416b34, player, site=0x411c60)                              # ComputerPlayerLastStaffingRun
        m.call(0x419d6a, player, site=0x411c66)                              # ComputerPlayerResearchBuildingsShutDown
    m.call(0x412ea9, player, site=0x411c6c)                                  # ComputerPlayerGrantsCutToRequests
    m.call(0x414949, RING, site=0x411c76)                                    # ComputerPlayerColonistsToSmallTerritoriesMove
    m.call(0x413ee2, player, site=0x411c7c)                                  # ComputerPlayerUnitMissionsAssign
    m.call(0x41cd5f, player, site=0x411c82)                                  # ComputerPlayerEnemyAttackTaskForcesUpdate
    m.call(0x4155b6, player, 20, site=0x411c8a)                              # ComputerPlayerDiplomaticTauntsSend
    m.set_u32(u32(RESEARCH_LISTS + player * 4), saved_research_list)         # 0x411c8f
    return None


# ---------------------------------------------------------------- the world of a case (from 0x411652's file)

TERRITORIES, TERRITORY_SIZE = 0x4f241e, 0x6ce
TERRITORY_COUNT = 0x47fb68              # i16
PLAYER_TYPE = 0x4ed50d                  # i8, player records + 1 (0x25e bytes each)
PLAYER_RACE = 0x4ed50e                  # i8, player records + 2
PLAYER_COUNT = 0x47fb48                 # u32
CREDITS = 0x4ed518                      # i32, player records + 0xc
DIPLOMACY_ODDS = 0x4b526c               # i32, 7 x 7
COMPUTER_FLAGS = 0x47fb5c
RACE_SPY_ABILITY = 0x4b88a0             # u16 per race
CONTINENTS = 0x4b8f78                   # continent records, 0x14e bytes each
CONTINENT_COUNT = 0x571db4              # i32
TASK_FORCES = 0x4b6904                  # 8 of 0x84 bytes per player
SHOCKWAVE_KNOWN_BY = 0x498cd4
WRITE_POSITION, READ_POSITION, RING_FIRST = 0x478eac, 0x478ea8, 0x4bf91c
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8
UNITS, UNIT_SIZE = 0x56545e, 0x5c
ORDER_LIST = 0x4de8e8                   # i32 x 560
PATROL_FLAG = 0x4b53c0
GRANTS = 0x4ed54e                       # player record + 0x42; minister slot k at + 0x18 + 0x56 k


def first_draw(seed):
    seed = (seed * 1103515245 + 12345) & 0xffffffff
    return (seed >> 16) & 0x7fff


def seed_with(random, test):
    while True:
        seed = random.getrandbits(32)
        if test(first_draw(seed)):
            return seed


def world(random, player, masks=None, types=None, kinds=None, territory_count=None, ring_length=None, rival=None,
          colonize=False, ability=0, wants_transport=None, shockwave=None, pool=None, seed=None, odds=None):
    """A small world: territories 1..n of the exe's table (territory 2 the rival's next to the player's
    territory 1 when `rival` is given), the colony's ring over the player's own ones, diplomacy odds, the
    player's task forces, a continent for Colonize Continent, a few units and the message queue."""
    g, records = [], {}
    types = types if types is not None else [random.choice([1, 2, 3, 4, 5, 6]) for _ in range(7)]
    masks = masks if masks is not None else [random.choice([0, 0, random.getrandbits(7)]) for _ in range(7)]
    g += [[ENEMY_MASKS + 4 * p, 'u32', v] for p, v in enumerate(masks)]
    g += [[PLAYER_TYPE + 0x25e * p, 'i8', t] for p, t in enumerate(types)]
    g += [[RESEARCH_LISTS + 4 * p, 'u32', random.choice([0, 0x470c40 + 8 * p, random.getrandbits(32)])] for p in range(7)]
    race = random.randrange(7)
    g += [[PLAYER_RACE + 0x25e * player, 'i8', race], [RACE_SPY_ABILITY + 2 * race, 'u16', ability]]
    g.append([CREDITS + 0x25e * player, 'i32', random.choice([0, 500, 1000, 5000])])
    g.append([BUDGET_POOL, 'i32', pool if pool is not None else random.choice([0, 1000, -50, random.getrandbits(32) - (1 << 31)])])
    odds = odds if odds is not None else [random.choice([random.randrange(-5, 12000), 10000, 5000]) for _ in range(49)]
    g += [[DIPLOMACY_ODDS + 4 * k, 'i32', v] for k, v in enumerate(odds)]
    flags = 0 if rival is not None else random.choice([0, 0, 0x40])
    g += [[COMPUTER_FLAGS, 'u8', flags], [PLAYER_COUNT, 'u32', 7]]
    # territories 1..n; territory 1 is the player's; the ring holds the player's own ones
    n = territory_count if territory_count is not None else random.randrange(2, 7)
    g.append([TERRITORY_COUNT, 'i16', n])
    own = []
    for t in range(1, n + 1):
        base = TERRITORIES + TERRITORY_SIZE * t
        if t == 1:
            owner = player
        elif t == 2 and rival is not None:
            owner = rival
        else:
            owner = random.choice([player, -1, random.randrange(7)])
        if owner == player:
            own.append(t)
        words = [0] * 7
        for other in range(1, n + 1):
            if other != t and (random.random() < 0.3 or (rival is not None and {t, other} == {1, 2})):
                words[other >> 4] |= 1 << (other & 15)
        seen = [random.choice([0, 0, 1, 3]) for _ in range(7)]
        if t == 2 and rival is not None:
            seen[player] = 1
        cells = 1 if t == 1 and rival is not None else random.choice([1, 1, 5, 0])
        g += [[base + 0x20, 'i8', owner], [base + 0x7e, 'u8', cells]]
        g += [[base + 0x5c0 + 2 * k, 'u16', w] for k, w in enumerate(words) if w]
        g += [[base + 0x66 + p, 'i8', s] for p, s in enumerate(seen)]
    length = ring_length if ring_length is not None else random.randrange(1, len(own) + 1)
    ring = (own * 3)[:length]
    g.append([RING, 'u32', TERRITORIES + TERRITORY_SIZE * ring[0]])
    g.append([RING + 4, 'ptr', {'record': 'entry1'}] if length > 1 else [RING + 4, 'u32', RING])
    for k in range(1, length):
        nxt = {'record': 'entry%d' % (k + 1)} if k + 1 < length else None
        fields = [[0x0, 'u32', TERRITORIES + TERRITORY_SIZE * ring[k]]]
        fields.append([0x4, 'ptr', nxt] if nxt else [0x4, 'u32', RING])
        records['entry%d' % k] = {'size': 8, 'fields': fields}
    # a continent where Colonize Continent can be chosen
    if colonize:
        levels = [0] * 7
        levels[player] = 1
        levels[(player + 3) % 7] = 6
        c = CONTINENTS
        g += [[c + 0x0, 'i16', 0], [c + 0x10, 'i16', 1], [c + 0x12, 'i16', 0], [c + 0x14, 'u16', 3]]
        g += [[c + 0x18 + 4 * q, 'i32', v] for q, v in enumerate(levels)]
        g += [[CONTINENTS + 0x14e, 'i16', 1], [CONTINENT_COUNT, 'i32', 1]]
    # the player's task forces
    kinds = kinds if kinds is not None else [random.choice([0, 0, 3, 6, 9, 12, 4]) for _ in range(8)]
    wants_transport = random.random() < 0.4 if wants_transport is None else wants_transport
    for s in range(8):
        base = TASK_FORCES + 0x420 * player + 0x84 * s
        g += [[base, 'u32', kinds[s]], [base + 0x8, 'i16', random.randrange(-1, 7)],
              [base + 0xe, 'i16', random.choice([0, 50, 100, 150])]]
        if kinds[s] and random.random() < 0.3:
            g.append([base + 0x10, 'u32', TERRITORIES + TERRITORY_SIZE * random.randrange(1, n + 1)])
    if wants_transport:
        s, slot = random.randrange(8), random.randrange(16)
        g.append([TASK_FORCES + 0x420 * player + 0x84 * s + 0x24 + 2 * slot, 'u16', 0xfffc])
    shockwave = random.choice([0, 1 << player, 0x7f]) if shockwave is None else shockwave
    g.append([SHOCKWAVE_KNOWN_BY, 'i16', shockwave])
    # units: a few of the player's (with a mission, so 0x413ee2 passes them by) in the order list
    g += [[UNITS + 8, 'i8', -1]]
    for k in range(random.randrange(0, 5)):
        number = 1 + k
        owner = random.choice([player, player, random.randrange(7)])
        g += [[UNITS + UNIT_SIZE * number + 6, 'i8', random.randrange(1, 36)],
              [UNITS + UNIT_SIZE * number + 8, 'i8', owner], [UNITS + UNIT_SIZE * number + 0x25, 'u8', 9],
              [ORDER_LIST + 4 * random.randrange(560), 'i32', number]]
    g.append([PATROL_FLAG + player, 'i8', random.choice([0, 1, 2])])
    # grants above requests for one minister slot
    slot = GRANTS + 0x25e * player + 0x18 + 0x56 * random.randrange(6)
    g += [[slot + 0xe, 'i16', random.randrange(0, 100)], [slot + 0x26, 'i16', random.randrange(0, 100)]]
    # message queue
    local = random.randrange(7)
    g += [[WRITE_POSITION, 'u32', RING_FIRST + 0x1c * random.randrange(10)], [READ_POSITION, 'u32', RING_FIRST + 0x1c * 30],
          [LOCAL_PLAYER, 'u32', local], [HOST_PLAYER, 'u32', random.choice([local, random.randrange(7)])]]
    return {'arguments': {'player': player}, 'globals': g, 'records': records,
            'first_seed': seed if seed is not None else random.getrandbits(32)}


def noted(c, note):
    c['note'] = note
    return c


NO_WAR_KINDS = [0, 6, 12, 0, 0, 0, 0, 0]     # no Attack (3), Ghosts (9) or Colonize Continent (4) task force


def cases(random, runs):
    peace = [5000] * 49
    yield noted(world(random, 5), 'player 5: the opening script answers 1, straight to the grants cut')
    yield noted(world(random, 5, masks=[0x7f] * 7, kinds=NO_WAR_KINDS),
                'player 5, opening script: the war step is not run, the mask stays')
    # the enemy mask after the war step
    for p in (0, 3, 6):
        yield noted(world(random, p, masks=[0] * 7, kinds=NO_WAR_KINDS, rival=(p + 2) % 7, odds=peace, types=[4] * 7),
                    'player %d: at peace, the war step declares war on %d: script 0x470994' % (p, (p + 2) % 7))
    yield noted(world(random, 1, masks=[0] * 7, kinds=NO_WAR_KINDS, territory_count=1, odds=peace),
                'player 1: at peace, no enemy found: script 0x470970')
    yield noted(world(random, 1, masks=[0, 0x40, 0, 0, 0, 0, 0], kinds=NO_WAR_KINDS, territory_count=1, odds=peace),
                'player 1 at war but no Attack or Ghosts task force: the mask cleared, no enemy: script 0x470970')
    yield noted(world(random, 1, masks=[0, 0x40, 0, 0, 0, 0, 0], kinds=[0, 3, 0, 0, 0, 0, 0, 0]),
                'player 1 at war with an Attack task force: mask kept, script 0x470994')
    yield noted(world(random, 1, masks=[0, 0x80000000, 0, 0, 0, 0, 0], kinds=[0, 0, 9, 0, 0, 0, 0, 0]),
                'mask bit 31 only, a Ghosts task force: at war, script 0x470994')
    yield noted(world(random, 2, masks=[0] * 7, kinds=NO_WAR_KINDS, territory_count=1, colonize=True, odds=peace),
                'Colonize Continent chosen: no war, script 0x470970')
    yield noted(world(random, 4, masks=[0] * 7, kinds=NO_WAR_KINDS, rival=1, ability=1, odds=peace, types=[4] * 7,
                      seed=seed_with(random, lambda d: d & 3 == 0)),
                'the race can spy, the draw gives Ghosts: war, script 0x470994')
    # the research list override
    for wants, shockwave in ((True, 0), (True, 1 << 3), (False, 0)):
        yield noted(world(random, 3, wants_transport=wants, shockwave=shockwave),
                    'player 3, Sea Transport wanted %s, Shockwave Projector known-by 0x%x' % (wants, shockwave))
    # the pool
    for pool in (-0x80000000, 0x7fffffff, 0):
        yield noted(world(random, 0, pool=pool), 'pool %d less the upkeep (wraps)' % pool)
    for _ in range(runs):
        player = random.randrange(7)
        rival = random.choice([None, (player + random.randrange(1, 7)) % 7])
        yield world(random, player, rival=rival, colonize=random.random() < 0.3, ability=random.choice([0, 0, 1]))
