# Formula of 0x41483c ComputerPlayerBuildUpOneStepScriptChoose, from
# rewrite\pseudocode\12_computer_players\0x41483c_ComputerPlayerBuildUpOneStepScriptChoose.md
# Callees that run as the exe's code and as their formula files: 0x41476c ComputerPlayerTerritoryNeedingCultureFind
# (the ring at 0x4b4d60, its territories and buildings are heap records) and 0x4147e7
# GovernmentMinisterUnfinishedShipyardExists (a few building records of the case).
# Stubbed on both sides (the call and its five arguments compared): 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered
# (221 bytes, five callees, a send routine among them); its answer is built from its arguments: 1 when the
# need is at most the credits argument, else 0.
ADDRESS = 0x41483c
KEEP = 30


def farms_staff(arguments):
    need, credits = i32(arguments[2]), i32(arguments[3])
    return 1 if need <= credits else 0


STUBS = {0x41468f: farms_staff}

COLONISTS = 0x4b4cec                    # i32, colony stats + 4
FOOD_STOCK = 0x4b4d0c                   # i32, the colony's stock of resource 1 Food
PLAYER_RACE = 0x4ed50e                  # i8, player records + 2 (0x25e bytes each)
RIOT_THRESHOLD = 0x4b8726               # u16 per race
CREDITS = 0x4ed518                      # i32, player records + 0xc
GOVERNMENT_WANTED = 0x4ed656            # u16, player records + 0x14a
RING = 0x4b4d60
ONE_STEP_LIST = 0x470cdc


def formula(m, player):
    script = 0                                                               # 0x414848
    food_short = quotient(i32(m.i32(COLONISTS) + 99), 100)                   # 0x41484a-0x414858
    food_short = i32(food_short - m.i32(FOOD_STOCK))                         # 0x41485a-0x414860
    zero = 0                                                                 # 0x414863-0x414865
    food_need = food_short if zero <= food_short else zero                   # 0x414868-0x414878
    race = m.i8(u32(PLAYER_RACE + player * 0x25e))                           # 0x41487a-0x414880
    if m.u16(u32(RIOT_THRESHOLD + race * 2)) == 0:                           # 0x414888-0x414891
        food_need = 0                                                        # 0x414893
    if food_need != 0:                                                       # 0x414895-0x414897
        credits_cap = 25                                                     # 0x41489e
        credits = m.i32(u32(CREDITS + player * 0x25e))
        if credits > credits_cap:                                            # 0x4148a5-0x4148b5
            chosen = credits_cap                                             # 0x4148b7-0x4148ba
        else:
            chosen = credits                                                 # 0x4148bc-0x4148c2
        covered = m.call(0x41468f, player, 12, food_need, chosen, RING, site=0x4148ce)   # 0x4148c8-0x4148ce
        if covered == 0:                                                     # 0x4148d3-0x4148d5
            m.set_u8(0x470cdd, 4)                                            # 0x4148dc
            m.set_u8(0x470cde, 5)                                            # 0x4148e3
            return ONE_STEP_LIST                                             # 0x4148d7, 0x4148ea
    territory = m.call(0x41476c, player, RING, site=0x4148f2)                # 0x4148ec-0x4148f2
    if territory != 0:                                                       # 0x4148f7-0x4148f9
        m.set_u8(0x470cdd, 21)                                               # 0x414900
        m.set_u8(0x470cde, 5)                                                # 0x414907
        return ONE_STEP_LIST                                                 # 0x4148fb, 0x41490e
    if m.u16(u32(GOVERNMENT_WANTED + player * 0x25e)) != 23:                 # 0x414910-0x41491f
        if m.call(0x4147e7, player, site=0x414922) == 0:                     # 0x414921-0x414929
            return script
    m.set_u8(0x470cdd, 23)                                                   # 0x414930
    m.set_u8(0x470cde, 2)                                                    # 0x414937
    return ONE_STEP_LIST                                                     # 0x41492b, 0x41493e


# ---------------------------------------------------------------- cases

BUILDINGS, BUILDING_SIZE = 0x521e3e, 0x114
TERRITORY_OWNER = 0x4f243e
TERRITORY_SIZE = 0x154 + 36 * 32


def world(random, player, colonists=0, food=0, race=0, threshold=1, credits=100, wanted=0, ring=None,
          shipyard=None):
    """ring: list of (morale, [(square, labor_left, family)]); shipyard: None or (owner, labor, minister)."""
    g = [[COLONISTS, 'i32', colonists], [FOOD_STOCK, 'i32', food], [PLAYER_RACE + player * 0x25e, 'i8', race],
         [RIOT_THRESHOLD + race * 2, 'u16', threshold], [CREDITS + player * 0x25e, 'i32', credits],
         [GOVERNMENT_WANTED + player * 0x25e, 'u16', wanted]]
    records = {}
    ring = ring if ring is not None else [(100, [])]
    n = len(ring)
    for k, (morale, buildings) in enumerate(ring):
        fields = [[0x27, 'i8', morale]]
        for j, (square, labor, family) in enumerate(buildings):
            name = 'b%d_%d' % (k, j)
            records[name] = {'size': 0x18, 'fields': [[0x5, 'i8', family], [0x14, 'u16', labor]]}
            fields.append([0x154 + square * 32, 'ptr', {'record': name}])
        records['t%d' % k] = {'size': TERRITORY_SIZE, 'fields': fields}
    g.append([RING, 'ptr', {'record': 't0'}])
    g.append([RING + 4, 'ptr', {'record': 'n1'}] if n > 1 else [RING + 4, 'u32', RING])
    for k in range(1, n):
        nxt = {'record': 'n%d' % (k + 1)} if k + 1 < n else None
        records['n%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 't%d' % k}],
                                                    [4, 'ptr', nxt] if nxt else [4, 'u32', RING]]}
    if shipyard is not None:
        owner, labor, minister = shipyard
        index, territory = random.randrange(1000), random.randrange(1, 50)
        b = BUILDINGS + BUILDING_SIZE * index
        g += [[b + 0x4, 'i8', 23], [b + 0x8, 'i16', territory], [b + 0x14, 'u16', labor], [b + 0xe, 'i8', minister],
              [TERRITORY_OWNER + 0x6ce * territory, 'i8', owner]]
    return {'arguments': {'player': player}, 'globals': g, 'records': records}


def noted(c, note):
    c['note'] = note
    return c


NEEDY = [(50, [])]                      # a territory needing culture
CONTENT = [(100, [])]                   # a territory that does not


def cases(random, runs):
    # the food shortfall and the Farm choice
    yield noted(world(random, 1, colonists=0, food=0, ring=CONTENT), 'no colonists, no food: need 0, nothing chosen')
    yield noted(world(random, 1, colonists=1, food=0, credits=0, ring=CONTENT),
                'one colonist: (1 + 99) / 100 = 1 less 0 food: need 1, credits 0: not covered, Farm')
    yield noted(world(random, 1, colonists=1, food=0, credits=1, ring=CONTENT),
                'need 1, credits 1: covered, then the culture test')
    yield noted(world(random, 1, colonists=100, food=1, credits=0, ring=CONTENT), '100 colonists, food 1: need 0')
    yield noted(world(random, 1, colonists=101, food=1, credits=0, ring=CONTENT), '101 colonists, food 1: need 1, Farm')
    yield noted(world(random, 1, colonists=500, food=9, credits=0, ring=CONTENT), 'food above the shortfall: need 0')
    yield noted(world(random, 1, colonists=-150, food=0, credits=0, ring=CONTENT),
                'colonists -150: (-51) / 100 rounds toward zero to 0, need 0')
    yield noted(world(random, 1, colonists=-250, food=-5, credits=0, ring=CONTENT),
                'colonists -250, food -5: -1 + 5 = 4, Farm')
    yield noted(world(random, 1, colonists=0x7fffffff, food=0, credits=0, ring=CONTENT),
                'colonists 0x7fffffff: + 99 wraps negative, need 0')
    yield noted(world(random, 1, colonists=2600, food=0, credits=26, ring=CONTENT),
                'need 26, credits 26: capped at 25, not covered: Farm')
    yield noted(world(random, 1, colonists=2500, food=0, credits=26, ring=CONTENT),
                'need 25, credits 26: capped at 25, covered')
    yield noted(world(random, 1, colonists=2500, food=0, credits=25, ring=CONTENT), 'need 25, credits 25: covered')
    yield noted(world(random, 1, colonists=300, food=0, credits=-5, ring=CONTENT), 'negative credits passed as they are')
    yield noted(world(random, 1, colonists=900, food=0, threshold=0, credits=0, ring=CONTENT),
                'riot threshold 0: need set to 0, and no culture search; no Shipyard: 0')
    yield noted(world(random, 4, colonists=900, food=0, race=-3, threshold=5, credits=0, ring=CONTENT),
                'race -3 (signed index into the race table): Farm')
    # the Museum choice
    yield noted(world(random, 2, ring=NEEDY), 'a territory needs culture: Museum')
    yield noted(world(random, 2, ring=[(100, []), (99, [(4, 0, 6)]), (20, [(5, 1, 6)])]),
                'third ring territory needs culture: Museum')
    yield noted(world(random, 2, ring=[(10, [(4, 0, 6)])]), 'a finished culture building: no Museum, 0')
    yield noted(world(random, 2, colonists=100, food=0, credits=5, ring=NEEDY),
                'need 1 covered by the farms, then a Museum')
    # the Shipyard choice
    yield noted(world(random, 3, wanted=23), 'the Government minister wants a Shipyard: Shipyard')
    yield noted(world(random, 3, wanted=23, threshold=0), 'riot threshold 0 and a Shipyard wanted: Shipyard')
    yield noted(world(random, 3, wanted=22), 'wants type 22, no Shipyard under construction: 0')
    yield noted(world(random, 3, wanted=0x10017), 'wanted given as 0x10017, stored in the 16-bit field as 23: Shipyard')
    yield noted(world(random, 3, shipyard=(3, 5, 2)), 'an unfinished Government Shipyard of the player: Shipyard')
    yield noted(world(random, 3, shipyard=(3, 0, 2)), 'a finished Government Shipyard: 0')
    yield noted(world(random, 3, shipyard=(2, 5, 2)), 'an unfinished Government Shipyard of another player: 0')
    yield noted(world(random, 3, shipyard=(3, 5, 1)), 'an unfinished Shipyard of minister 1: 0')
    yield noted(world(random, 0, colonists=300, food=0, credits=0, ring=NEEDY, wanted=23),
                'all three apply: Farm first')
    for _ in range(runs):
        player = random.randrange(7)
        ring = []
        for _ in range(random.randrange(1, 4)):
            buildings = [(random.randrange(36), random.choice([0, 0, 3]), random.choice([6, 6, 5]))
                         for _ in range(random.choice([0, 1, 2]))]
            ring.append((random.choice([100, 100, 120, 50, 99, -10]), buildings))
        shipyard = None
        if random.random() < 0.4:
            shipyard = (random.choice([player, player, random.randrange(7)]), random.choice([0, 5, 5]),
                        random.choice([2, 2, 3]))
        yield world(random, player, colonists=random.choice([0, 50, 100, 101, 500, 2600, random.randrange(-1000, 100000)]),
                    food=random.choice([0, 0, 1, 5, 30, random.randrange(-50, 1000)]), race=random.randrange(7),
                    threshold=random.choice([0, 1, 1, 40]), credits=random.choice([0, 5, 25, 26, 1000, -3]),
                    wanted=random.choice([0, 0, 23, 22, 4]), ring=ring, shipyard=shipyard)
