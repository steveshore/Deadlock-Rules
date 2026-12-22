# Formula of 0x441680 NewGamePlayersAndWorldSetup, from
# rewrite\pseudocode\01_setup_world\0x441680_NewGamePlayersAndWorldSetup.md
# Stubbed on both sides (answer 0; every call and its arguments are compared, which checks the call order):
#   0x45bcef RaceDialogRun, 0x439737 WorldBuild, 0x45cd1c LandingStageRun (dialogs and windows: they reach
#   Windows functions with no fake); 0x4424e5 NetworkSynchronizationWait (network); 0x430287 DebugLogMessageWrite
#   (file); 0x44eee3 MusicChannelEndAndFileClose (sound, under 0x44f592);
#   0x422f48 ReachableTerritoriesSearch (its search 0x4229fb is recursive and large; stubbed whole so the
#   route costs of the case stay in place and the ranking of the homes is tested);
#   0x4414c8 HomeSettlementSetup (440 bytes, six callees including the worker assignment 0x4281d3);
#   0x4294c2 AutomaticBuildingPlace (under 0x43c420); 0x437021 and 0x437118 (event messages, under 0x42306f);
#   the five personality setup routines 0x4115ba, 0x4117b0, 0x411c9d, 0x411ea8, 0x411ce8 (under 0x4120a4).
# Run as their formula files: 0x4636cc, 0x4636e0, 0x44f592, 0x440678 (0x4636fc), 0x4120a4, 0x42306f
# (0x428d62, 0x441aea with 0x44de3b), 0x43c420.
# A stub does not write memory, so the quit flag 0x4dd918 keeps the case's value through the run: the cases
# reach "quit before the landing" (nonzero) and "no quit" (zero); a quit set by the landing stage or by the
# network wait cannot be given.
ADDRESS = 0x441680
KEEP = 30
STUBS = {0x45bcef: 0, 0x439737: 0, 0x45cd1c: 0, 0x4424e5: 0, 0x430287: 0, 0x44eee3: 0,
         0x422f48: 0, 0x4414c8: 0, 0x4294c2: 0, 0x437021: 0, 0x437118: 0,
         0x4115ba: 0, 0x4117b0: 0, 0x411c9d: 0, 0x411ea8: 0, 0x411ce8: 0}
RECORDS = 0x4ed50c                      # player records, 0x25e bytes each
RECORD_SIZE = 0x25e
TERRITORIES = 0x4f241e                  # territory records, 0x6ce bytes each
TERRITORY_SIZE = 0x6ce
LOCAL_PLAYER = 0x4dd920
TUTORIAL_RUNS = 0x499c20
GAME_SEED = 0x4ed504
SKILL = 0x47fb58
SKILL_FLAGS = 0x4af074
COMPUTER_FLAGS = 0x47fb5c
WORLD_SEED_1 = 0x47fb60
WORLD_SEED_2 = 0x47fb64
PLAYER_COUNT = 0x47fb48
LOCAL_RECORD = 0x47fa78
TURN = 0x4ed500
TUTORIAL_STEP = 0x499c34
QUIT = 0x4dd918
TEAM_ROLL = 0x4ed4f8
TYPE_TABLE = 0x4994ac
CURRENT_TERRITORY = 0x478014
TERRITORY_FLAGS = 0x4f243a              # territory + 0x1c
RANDOM_EVENTS = 0x47fb50
TERRITORY_COUNT = 0x47fb68
COLOUR_MAP = 0x4dd87c
SHRINE_COUNT = 0x4dd7f0
LIMITS_POINTER = 0x479338


def formula(m):
    records = RECORDS                                                            # 0x441689
    computer_count = 0                                                           # 0x44168e-0x441690
    m.set_u32(TURN, 0)                                                           # 0x441693-0x441695
    local_player = m.i32(LOCAL_PLAYER)
    m.set_u32(LOCAL_RECORD, u32(records + local_player * RECORD_SIZE))           # 0x44169a-0x4416a6
    tutorial_runs = m.u32(TUTORIAL_RUNS)
    if tutorial_runs != 0:                                                       # 0x4416ab-0x4416b2
        m.call(0x4636cc, 0, site=0x4416b6)                                       # 0x4416b4-0x4416bc
    else:
        m.call(0x4636cc, m.u32(GAME_SEED), site=0x4416c4)                        # 0x4416be-0x4416c9
    skill = m.i32(SKILL)
    if skill < 5:                                                                # 0x4416ca-0x4416d1
        m.set_u32(COMPUTER_FLAGS, m.u32(u32(SKILL_FLAGS + 4 * skill)))           # 0x4416d3-0x4416df
    if tutorial_runs == 0:                                                       # 0x4416e4-0x4416eb
        m.set_u32(WORLD_SEED_1, m.call(0x4636e0, site=0x4416ed))                 # 0x4416ed-0x4416f2
        m.set_u32(WORLD_SEED_2, m.call(0x4636e0, site=0x4416f7))                 # 0x4416f7-0x4416fc
    slot = 0                                                                     # 0x441701-0x441703
    while slot < m.i32(PLAYER_COUNT):                                            # 0x44172b-0x441731
        record = u32(records + slot * RECORD_SIZE)
        if slot == local_player:                                                 # 0x441705-0x44170b
            m.set_u8(record + 0x1, 1)                                            # 0x44170d-0x441718
        else:
            if m.u8(record + 0x1) == 0:                                          # 0x44171a-0x441727
                computer_count = computer_count + 1
        slot = slot + 1                                                          # 0x44172a
    slot = 0                                                                     # 0x441733-0x441735
    while slot < m.i32(PLAYER_COUNT):                                            # 0x441793-0x441799
        record = u32(records + slot * RECORD_SIZE)                               # 0x441737
        m.set_u8(record + 0x0, slot & 0xff)                                      # 0x44173d
        m.set_u32(record + 0xc, 500)                                             # 0x441740-0x441746
        m.set_u8(record + 0x3a, 0)                                               # 0x44174e-0x441754
        m.set_u8(record + 0xb, 2)                                                # 0x441759-0x44175f
        m.set_u8(record + 0x2, 0xff)                                             # 0x441764-0x44176a
        m.set_u8(record + 0x38, 0x7f)                                            # 0x44176f-0x441775
        if m.u8(record + 0x1) == 0:                                              # 0x44177a-0x441785
            m.set_u8(record + 0x1, 0x7f)                                         # 0x441787-0x44178d
        slot = slot + 1                                                          # 0x441792
    m.set_u32(TUTORIAL_STEP, 5)                                                  # 0x44179b
    m.call(0x44f592, site=0x4417a5)                                              # MusicModeSetStopped
    m.call(0x45bcef, site=0x4417aa)                                              # RaceDialogRun
    m.set_u32(TUTORIAL_STEP, 6)                                                  # 0x4417af
    m.call(0x439737, site=0x4417b9)                                              # WorldBuild
    if m.u32(QUIT) == 0:                                                         # 0x4417be-0x4417c5
        m.set_u32(TUTORIAL_STEP, 7)                                              # 0x4417c7
        m.call(0x45cd1c, site=0x4417d1)                                          # LandingStageRun
    if m.u32(QUIT) != 0:                                                         # 0x4417d6-0x4417dd
        return 0
    m.set_u32(TEAM_ROLL, m.call(0x440678, 8, 0x47fdef, site=0x4417ea))          # 0x4417e3-0x4417ef "AiTeam"
    local_record = m.u32(LOCAL_RECORD)
    m.call(0x422f48, u32(TERRITORIES + m.i16(local_record + 0x6) * TERRITORY_SIZE), 50, 3, 1, 0x1000,
           site=0x441815)                                                        # 0x4417f4-0x441815
    placed = 0                                                                   # 0x44181a
    while placed < computer_count:                                               # 0x44181c-0x44181f, 0x4418c4-0x4418c7
        best_cost = 1000                                                         # 0x441825
        best_slot = 0                                                            # 0x44182a-0x44182c
        candidate = 1                                                            # 0x44182f-0x441834
        while candidate < m.i32(PLAYER_COUNT):                                   # 0x441873-0x441879
            record = u32(records + candidate * RECORD_SIZE)
            home = u32(TERRITORIES + m.i16(record + 0x6) * TERRITORY_SIZE)       # 0x441836-0x441847
            if m.i8(record + 0x1) == 0x7f:                                       # 0x44184d-0x44185b
                if m.i16(home + 0x664) < best_cost:                              # 0x44185d-0x441866
                    best_cost = m.i16(home + 0x664)                              # 0x441868
                    best_slot = candidate                                        # 0x44186f
            candidate = candidate + 1                                            # 0x441872
        if best_slot != 0:                                                       # 0x44187b-0x44187f
            kind = m.u8(u32(TYPE_TABLE + 56 * computer_count + 7 * m.u32(TEAM_ROLL) + placed))   # 0x441881-0x4418a1
            m.set_u8(u32(records + best_slot * RECORD_SIZE) + 0x1, kind)        # 0x4418a4-0x4418ab
            m.call(0x4120a4, best_slot, site=0x4418b2)                           # 0x4418af-0x4418b7
        else:
            m.call(0x430287, 0x47fdf6, site=0x4418be)                            # 0x4418b9-0x4418be "Bad Controller"
        placed = placed + 1                                                      # 0x4418c3
    m.call(0x4424e5, m.u32(TURN), site=0x4418d3)                                 # 0x4418cd-0x4418d3
    if m.u32(QUIT) != 0:                                                         # 0x4418d8-0x4418df
        return 0
    slot = 0                                                                     # 0x4418e1-0x4418e3
    while slot < m.i32(PLAYER_COUNT):                                            # 0x441917-0x44191d
        record = u32(records + slot * RECORD_SIZE)
        if m.u8(record + 0x1) != 0:                                              # 0x4418e5-0x4418f0
            home_territory = u32(TERRITORIES + m.i16(record + 0x6) * TERRITORY_SIZE)   # 0x4418f2-0x441903
            m.call(0x4414c8, slot, home_territory, site=0x44190b)                # 0x441909-0x44190b
            m.call(0x42306f, home_territory, site=0x441911)                      # 0x441910-0x441911
        slot = slot + 1                                                          # 0x441916
    current = m.i16(u32(records + local_player * RECORD_SIZE) + 0x6)
    m.set_u32(CURRENT_TERRITORY, current)                                        # 0x44191f-0x44192e
    flags = u32(TERRITORY_FLAGS + current * TERRITORY_SIZE)
    m.set_u32(flags, m.u32(flags) | 1)                                           # 0x441933-0x44193d
    if m.u32(RANDOM_EVENTS) != 0:                                                # 0x441945-0x44194c
        m.call(0x43c420, site=0x44194e)                                          # ArtifactsAndNativeShrinesPlacement
    return 0                                                                     # 0x441953


# ---------------------------------------------------------------- cases

def case(random, local=0, count=4, types=None, homes=None, costs=None, tutorial=0, skill=None, quit=0,
         events=0, artifact_homes=(), territory_count=None, colour_map=1, shrines=0, extra=()):
    """types, homes: by slot 0 to 6; costs: {territory: route cost of player 1}."""
    if types is None:
        types = [0] * 7
    if homes is None:
        homes = random.sample(range(1, 20), 7)
    if costs is None:
        costs = {h: random.choice([random.randrange(0, 60), random.randrange(0, 1000), 1000, 999])
                 for h in homes}
    if skill is None:
        skill = random.randrange(0, 6)
    g = [[LOCAL_PLAYER, 'i32', local], [TUTORIAL_RUNS, 'u32', tutorial], [GAME_SEED, 'u32', random.getrandbits(32)],
         [SKILL, 'i32', skill], [COMPUTER_FLAGS, 'u32', random.getrandbits(32)], [PLAYER_COUNT, 'i32', count],
         [QUIT, 'u32', quit], [RANDOM_EVENTS, 'u32', events], [LIMITS_POINTER, 'u32', 0x42fdf4],
         [TUTORIAL_STEP, 'u32', random.randrange(0, 5)]]
    slots = list(range(7))
    if not 0 <= local < 7:
        slots.append(local)                 # the local record read back for its home
    for s in slots:
        r = RECORDS + s * RECORD_SIZE
        g.append([r + 0x1, 'u8', types[s] if s < 7 else 0])
        g.append([r + 0x6, 'i16', homes[s] if s < 7 else homes[0]])
    for h, cost in costs.items():
        g.append([TERRITORIES + h * TERRITORY_SIZE + 0x664, 'i16', cost])
    for h in set(homes):
        flags = random.choice([0, 0, 0x100, 0x20]) | (0x10 if h in artifact_homes else 0)
        g.append([TERRITORIES + h * TERRITORY_SIZE + 0x1c, 'u32', flags])
        g.append([TERRITORIES + h * TERRITORY_SIZE + 0x20, 'i8', random.choice([-1, 0, 2])])
    if territory_count is None:
        territory_count = random.randrange(0, 8)
    g += [[TERRITORY_COUNT, 'i16', territory_count], [COLOUR_MAP, 'u32', colour_map], [SHRINE_COUNT, 'u32', shrines]]
    for n in range(territory_count + 1):
        t = TERRITORIES + n * TERRITORY_SIZE
        g += [[t + 0x7e, 'u8', random.choice([0, 1, 1])], [t + 0x21, 'u8', random.choice([0, 1, 1])]]
        if n not in homes:
            g += [[t + 0x20, 'i8', random.choice([-1, -1, 3])], [t + 0x1c, 'u32', random.choice([0, 0x100])]]
    g += list(extra)
    return {'globals': g, 'second_seed': random.getrandbits(64), 'first_seed': random.getrandbits(32)}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    # the branch cases first: the vector file keeps the first KEEP / 2 noted cases
    yield noted(case(random, tutorial=1, count=4), 'tutorial: seed 0, no world seeds')
    yield noted(case(random, quit=1, count=5), 'quit after the world build: no landing, nothing after')
    yield noted(case(random, count=4, types=[0, 1, 1, 1, 0, 0, 0]), 'no computers: humans only')
    yield noted(case(random, count=0, events=1), 'player count 0: no slot set, the local home still made current')
    yield noted(case(random, local=3, count=7), 'local slot 3: slot 0 a computer, never a candidate: Bad Controller')
    yield noted(case(random, count=7, homes=[1, 2, 3, 4, 5, 6, 7], costs={h: 1000 for h in range(1, 8)}),
                'every cost 1000: Bad Controller six times')
    yield noted(case(random, count=7, homes=[1, 2, 3, 4, 5, 6, 7], costs={h: 7 for h in range(1, 8)}),
                'equal costs: the earlier slot first')
    yield noted(case(random, count=6, types=[0, 0x7f, 0, 3, 0, 0, 0]),
                'slot 1 already 0x7f (not counted, still a candidate), slot 3 type 3')
    yield noted(case(random, count=4, homes=[3, 0, 5, 9, 1, 2, 4], artifact_homes=(3, 5)),
                'artifact flag on two homes: ArtifactFind runs')
    yield noted(case(random, count=4, events=1, territory_count=10, shrines=0), 'random events on, 11 territories')
    yield noted(case(random, local=7, count=6), 'local player 7, outside the player count: six computers, five candidates')
    yield noted(case(random, skill=5, count=3), 'computer skill level 5 (Custom): flags kept')
    yield noted(case(random, skill=3, count=3), 'computer skill level 3: flags 0x380')
    yield noted(case(random, count=7, events=1), '6 computers (local slot 0): the full table row')
    yield noted(case(random, count=2), '1 computer (local slot 0)')
    # the other noted cases
    yield noted(case(random, tutorial=0x80000000, count=3, quit=1), 'tutorial and quit')
    for skill in (0, 1, 2, 4, 6, -1, -0x80000000):
        yield noted(case(random, skill=skill, count=3), 'computer skill level %d' % skill)
    yield noted(case(random, quit=0xffffffff, count=7, events=1), 'quit flag 0xffffffff')
    yield noted(case(random, count=1), 'one player: the local slot only')
    yield noted(case(random, count=-1), 'player count -1')
    for n in range(1, 7):
        for roll_seed in range(2):
            yield noted(case(random, count=n + 1, events=roll_seed),
                        '%d computers (local slot 0), seed %d of 2' % (n, roll_seed + 1))
    yield noted(case(random, local=6, count=7, events=1), 'local slot 6')
    homes = [1, 2, 3, 4, 5, 6, 7]
    yield noted(case(random, count=7, homes=homes, costs={h: 1500 + h for h in homes}), 'every cost above 1000')
    yield noted(case(random, count=7, homes=homes, costs={h: 999 - h for h in homes}), 'costs 998 to 992: last slot first')
    yield noted(case(random, count=7, homes=homes, costs={h: -h * 1000 for h in homes}), 'negative costs')
    yield noted(case(random, count=5, homes=[1, 2, 2, 3, 3, 4, 4]), 'shared home territories')
    yield noted(case(random, count=7, types=[0, 0, 5, 0, 0x80, 0, 0xff]), 'types 5, 0x80 and 0xff kept')
    yield noted(case(random, local=-1, count=4), 'local player -1')
    yield noted(case(random, count=3, homes=[-1, 2, 5, 6, 1, 3, 4]), 'local home -1')
    yield noted(case(random, count=4, events=0x100, colour_map=0), 'random events 0x100, no colour map')
    yield noted(case(random, count=4, events=0, territory_count=5), 'random events off')
    for _ in range(runs):
        count = random.choice([random.randrange(1, 8), random.randrange(1, 8), random.randrange(-1, 8)])
        local = random.choice([0, 0, 0, random.randrange(7), random.randrange(7)])
        types = [random.choice([0, 0, 0, 0, 1, 1, 0x7f, 3, 5]) for _ in range(7)]
        homes = [random.randrange(0, 24) for _ in range(7)]
        costs = {h: random.choice([random.randrange(0, 60), random.randrange(0, 1001), 1000, 999,
                                   sx16(random.getrandbits(16))]) for h in homes}
        artifact = tuple(h for h in homes if random.random() < 0.15)
        yield case(random, local=local, count=count, types=types, homes=homes, costs=costs,
                   tutorial=random.choice([0, 0, 0, 0, 1]), skill=random.randrange(-1, 7),
                   quit=random.choice([0] * 9 + [1]), events=random.choice([0, 1, 1]), artifact_homes=artifact,
                   territory_count=random.randrange(0, 12), colour_map=random.choice([0, 1, 1]),
                   shrines=random.choice([0, 0, 1, 3]))
