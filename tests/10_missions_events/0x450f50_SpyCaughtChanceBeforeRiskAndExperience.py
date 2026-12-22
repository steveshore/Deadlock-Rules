# Formula of 0x450f50 SpyCaughtChanceBeforeRiskAndExperience, from
# rewrite\pseudocode\10_missions_events\0x450f50_SpyCaughtChanceBeforeRiskAndExperience.md
ADDRESS = 0x450f50
KEEP = 40
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
RACE_ROW_42 = 0x4b884c                  # i16 per race: spy caught base
RACE_ROW_43 = 0x4b885a                  # i16 per race: spy catching bonus
UNIT_SIZE = 0x58
TERRITORY_SIZE = 0x80


def formula(m, spy, territory):
    has_defender = 0                                                             # 0x450f57
    spy_player = m.i8(spy + 0x8)                                                 # 0x450f5c
    chance = m.i16(RACE_ROW_42 + m.i8(PLAYER_RACE + i32(spy_player * 0x12f) * 2) * 2)     # 0x450f60-0x450f6e
    owner = m.i8(territory + 0x20)                                               # 0x450f76
    chance = i32(chance + m.i16(RACE_ROW_43 + m.i8(PLAYER_RACE + i32(owner * 0x12f) * 2) * 2))     # 0x450f7a-0x450f90
    defender = m.u32(territory + 0x76)                                           # 0x450f92
    while defender != 0:                                                         # 0x450f95-0x450f97, 0x450fb6-0x450fb8
        if m.i8(defender + 0x7) != 9:                                            # 0x450f99-0x450fa0
            has_defender = 1                                                     # 0x450fa2
            if m.i8(defender + 0x25) == 9:                                       # 0x450fa7-0x450fae
                chance = i32(chance + 10)                                        # 0x450fb0
        defender = m.u32(defender + 0x54)                                        # 0x450fb3
    if has_defender != 0:                                                        # 0x450fba-0x450fbc
        chance = i32(chance + 10)                                                # 0x450fbe
    return chance                                                                # 0x450fc1


def race_globals(races, bases, bonuses):
    """races: the race of player slots 0 to 7; bases, bonuses: {race: value} of rows 42 and 43."""
    g = [[PLAYER_RACE + p * 0x25e, 'i8', race] for p, race in enumerate(races)]
    g += [[RACE_ROW_42 + race * 2, 'i16', v] for race, v in bases.items()]
    g += [[RACE_ROW_43 + race * 2, 'i16', v] for race, v in bonuses.items()]
    return g


def case(spy_owner, owner, defenders, globals_=()):
    """defenders: [(class, mission)] in list order."""
    records = {'spy': {'size': UNIT_SIZE, 'fields': [[0x8, 'i8', spy_owner]]},
               'territory': {'size': TERRITORY_SIZE, 'fields': [[0x20, 'i8', owner]]}}
    if defenders:
        records['territory']['fields'].append([0x76, 'ptr', {'record': 'd0'}])
    for k, (unit_class, mission) in enumerate(defenders):
        fields = [[0x7, 'i8', unit_class], [0x25, 'i8', mission]]
        if k + 1 < len(defenders):
            fields.append([0x54, 'ptr', {'record': 'd%d' % (k + 1)}])
        records['d%d' % k] = {'size': UNIT_SIZE, 'fields': fields}
    return {'arguments': {'spy': {'record': 'spy'}, 'territory': {'record': 'territory'}},
            'records': records, 'globals': list(globals_)}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(1, 2, []), 'no defenders, the exe\'s race tables')
    yield noted(case(1, -1, []), 'unowned territory (owner -1): the record before player 0 is read')
    yield noted(case(-1, 3, []), 'spy owner -1')
    yield noted(case(1, 2, [(9, 9)]), 'one warhead on Patrol: skipped, no defender bonus')
    yield noted(case(1, 2, [(9, 0), (9, 9), (9, 1)]), 'only warheads')
    yield noted(case(1, 2, [(1, 0)]), 'one defender not on Patrol: + 10 once')
    yield noted(case(1, 2, [(1, 9)]), 'one defender on Patrol: + 20')
    yield noted(case(1, 2, [(1, 9), (2, 9), (9, 9), (3, 9), (4, 8)]), 'three on Patrol, a warhead on Patrol, one other')
    yield noted(case(1, 2, [(-9, 9), (0, -9), (127, 9)]), 'classes and missions with other values')
    g = race_globals([0, 1, 2, 3, 4, 5, 6, 0], {0: 0x7fff, 1: -0x8000, 2: 10, 3: -1},
                     {0: 0x7fff, 1: -0x8000, 2: 7, 3: 1})
    yield noted(case(0, 0, [], g), 'both rows 0x7fff (sum 0xfffe)')
    yield noted(case(1, 1, [(1, 9)] * 3, g), 'both rows -0x8000 and three Patrols')
    yield noted(case(3, 2, [], g), 'base -1, bonus 7')
    for _ in range(runs):
        races = [random.choice([random.randrange(7), random.randrange(-8, 16)]) for _ in range(8)]
        bases = {r: random.choice([random.randrange(-20, 60), sx16(random.getrandbits(16))]) for r in set(races)}
        bonuses = {r: random.choice([random.randrange(-20, 60), sx16(random.getrandbits(16))]) for r in set(races)}
        g = race_globals(races, bases, bonuses) if random.random() < 0.7 else []
        defenders = [(random.choice([9, random.randrange(10), random.randrange(-128, 128)]),
                      random.choice([9, 9, random.randrange(12), random.randrange(-128, 128)]))
                     for _ in range(random.choice([0, 1, 2, random.randrange(10)]))]
        yield case(random.choice([random.randrange(8), random.randrange(-1, 8)]),
                   random.choice([random.randrange(8), -1]), defenders, g)
