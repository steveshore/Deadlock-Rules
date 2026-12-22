# Formula of 0x4511dc SpyCaughtRollAndRemove, from
# rewrite\pseudocode\10_missions_events\0x4511dc_SpyCaughtRollAndRemove.md
# Stubbed on both sides (calls and arguments compared): EventMessagePost 0x437021 (answers 0) and
# UnitRemoveWithCargo 0x4227fb (answers 0; it walks the unit lists, the free list and DEBUG.TXT through
# four callees of its own). SpyCaughtChanceBeforeRiskAndExperience 0x450f50 and RandomBelowLimit 0x440678
# run as their own formula files.
ADDRESS = 0x4511dc
KEEP = 40
STUBS = {0x437021: 0, 0x4227fb: 0}
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
RACE_NAMES = 0x4a1068                   # ptr per race
RACE_ROW_42 = 0x4b884c                  # i16 per race: spy caught base
RACE_ROW_43 = 0x4b885a                  # i16 per race: spy catching bonus
UNIT_SIZE = 0x58
TERRITORY_SIZE = 0x80


def race_name(m, player):
    return m.u32(RACE_NAMES + m.i8(PLAYER_RACE + i32(player * 0x12f) * 2) * 4)


def formula(m, territory, unit, risk):
    chance = m.call(0x450f50, unit, territory, site=0x4511ea)               # 0x4511e8-0x4511ea
    chance = i32(chance * risk)                                              # 0x4511ef-0x4511f1
    chance = chance >> (m.u16(unit + 0x2a) & 31)                             # 0x4511f5-0x4511f9 (sar)
    roll = m.call(0x440678, 100, 0x4a72bc, site=0x451202)                    # 0x4511fb-0x451202 'SpyCaught'
    if u32(roll) >= u32(chance):                                             # 0x451207-0x451209 (jae)
        return 0                                                             # 0x4512b9
    unit_class = m.i8(unit + 0x7)                                            # 0x45120f
    if unit_class == 1 or m.i8(unit + 0x7) == 7 or m.i8(unit + 0x7) == 6:   # 0x451213-0x451226
        m.call(0x437021, m.i8(unit + 0x8), 6, race_name(m, m.i8(territory + 0x20)), unit + 0xb, territory, 0,
               site=0x45124f)                                                # 0x451228-0x45124f
    else:
        m.call(0x437021, m.i8(unit + 0x8), 7, race_name(m, m.i8(territory + 0x20)), unit + 0xb, territory, 0,
               site=0x45127d)                                                # 0x451256-0x45127d
    m.call(0x437021, m.i8(territory + 0x20), 8, race_name(m, m.i8(unit + 0x8)), territory, 0, 0,
           site=0x4512a7)                                                    # 0x451282-0x4512a7
    m.call(0x4227fb, unit, site=0x4512ad)                                    # 0x4512ac-0x4512ad
    return 1                                                                 # 0x4512b2


def race_globals(races, bases, bonuses):
    g = [[PLAYER_RACE + p * 0x25e, 'i8', race] for p, race in enumerate(races)]
    g += [[RACE_ROW_42 + race * 2, 'i16', v] for race, v in bases.items()]
    g += [[RACE_ROW_43 + race * 2, 'i16', v] for race, v in bonuses.items()]
    return g


def case(random, risk, rank, unit_class=1, owner=1, territory_owner=2, defenders=(), globals_=(), seed=None):
    """defenders: [(class, mission)] in list order."""
    records = {'unit': {'size': UNIT_SIZE, 'fields': [[0x7, 'i8', unit_class], [0x8, 'i8', owner],
                                                      [0xb, 'text', 'Spy %d' % owner], [0x2a, 'u16', rank]]},
               'territory': {'size': TERRITORY_SIZE, 'fields': [[0x20, 'i8', territory_owner]]}}
    if defenders:
        records['territory']['fields'].append([0x76, 'ptr', {'record': 'd0'}])
    for k, (c, mission) in enumerate(defenders):
        fields = [[0x7, 'i8', c], [0x25, 'i8', mission]]
        if k + 1 < len(defenders):
            fields.append([0x54, 'ptr', {'record': 'd%d' % (k + 1)}])
        records['d%d' % k] = {'size': UNIT_SIZE, 'fields': fields}
    return {'arguments': {'territory': {'record': 'territory'}, 'unit': {'record': 'unit'}, 'risk': risk},
            'records': records, 'globals': list(globals_),
            'second_seed': random.getrandbits(64) if seed is None else seed}


def noted(c, note):
    c['note'] = note
    return c


def chance_globals(base):
    """Every race (0 to 6) of every player slot: row 42 = base, row 43 = 0, so the chance is base (no defenders)."""
    return race_globals([0, 1, 2, 3, 4, 5, 6, 0], {r: base for r in range(7)}, {r: 0 for r in range(7)})


def cases(random, runs):
    for risk in (1, 2, 4):
        for rank in (0, 1, 2, 3):
            yield noted(case(random, risk, rank), 'risk %d, rank %d, the exe\'s race tables' % (risk, rank))
    for base in (0, 1, 99, 100, 101, 0x7fff, -1, -0x8000):
        yield noted(case(random, 1, 0, globals_=chance_globals(base)),
                    'chance %d (unsigned compare: 0 never catches, 100 or more and negative ones always do)' % base)
    for rank in (31, 32, 33, 0xffff, 0x8000):
        yield noted(case(random, 1, rank, globals_=chance_globals(-0x8000)),
                    'rank %d: the shift count is its low 5 bits; chance -32768 stays negative' % rank)
    for risk in (0, -1, 0x10000, 0x7fffffff, -0x80000000):
        yield noted(case(random, risk, 0, globals_=chance_globals(0x7fff)),
                    'risk %d: the product keeps its lower 32 bits' % risk)
    for unit_class in (0, 1, 2, 5, 6, 7, 8, -1, 127, -128):
        yield noted(case(random, 1, 0, unit_class=unit_class, globals_=chance_globals(200)),
                    'caught, unit class %d (message 6 for 1, 6, 7, else 7)' % unit_class)
    yield noted(case(random, 1, 0, territory_owner=-1, globals_=chance_globals(200)),
                'caught in an unowned territory (owner -1)')
    yield noted(case(random, 1, 0, owner=-1, globals_=chance_globals(200)), 'caught, unit owner -1')
    yield noted(case(random, 2, 1, defenders=[(1, 9), (9, 9), (2, 0)], globals_=chance_globals(20)),
                'defenders: one on Patrol, a warhead, one other (chance 20 + 20 + 10 = 50, x 2, halved)')
    for _ in range(runs):
        races = [random.choice([random.randrange(7), random.randrange(-8, 16)]) for _ in range(8)]
        bases = {r: random.choice([random.randrange(-10, 120), sx16(random.getrandbits(16))]) for r in set(races)}
        bonuses = {r: random.choice([random.randrange(-10, 40), sx16(random.getrandbits(16))]) for r in set(races)}
        g = race_globals(races, bases, bonuses) if random.random() < 0.7 else []
        defenders = [(random.choice([9, random.randrange(10)]), random.choice([9, 9, random.randrange(12)]))
                     for _ in range(random.choice([0, 1, 2, random.randrange(8)]))]
        yield case(random, random.choice([1, 2, 4, 4, random.randrange(-5, 10), i32(random.getrandbits(32))]),
                   random.choice([0, 1, 2, 3, random.randrange(40), random.getrandbits(16)]),
                   random.choice([1, 6, 7, random.randrange(10), random.randrange(-128, 128)]),
                   random.choice([random.randrange(8), random.randrange(-1, 8)]),
                   random.choice([random.randrange(8), -1]), defenders, g)
