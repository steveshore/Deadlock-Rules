# Formula of 0x43f5dc TaxOfTerritory, from rewrite\pseudocode\04_economy\0x43f5dc_TaxOfTerritory.md
# Run as their formula files: 0x43f579 TaxLevelOfTerritory, 0x43f2bc WholeSquareRoot,
# 0x428d9a FinishedBuildingOfFamilyFind.
ADDRESS = 0x43f5dc
KEEP = 40
TAX_RATES = 0x47f974                    # i32 x 6, tax rate % by tax level
RACE_TAX = 0x4b8718                     # i16, race table row 20 (0x4b8600 + 14 x 20), word per race
FAST_PRODUCTION = 0x47fb54
PLAYER_TAX_LEVEL = 0x4ed517             # i8, player records (0x25e bytes from 0x4ed50c) + 0xb
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x20


def formula(m, player, territory):
    tax = 0                                                          # 0x43f5e8
    if player != 0 and territory != 0 and m.u8(territory + 0x20) == m.u8(player + 0):    # 0x43f5ea-0x43f5f7
        level = m.call(0x43f579, player, territory, site=0x43f5fb)  # 0x43f5f9-0x43f600
        root = m.call(0x43f2bc, m.i16(territory + 0x30), site=0x43f607)    # 0x43f602-0x43f607
        tax = quotient(i32(root * m.i32(TAX_RATES + level * 4)), 100)      # 0x43f60c-0x43f61b
        tax = quotient(i32(m.i16(RACE_TAX + m.i8(player + 2) * 2) * tax), 100)   # 0x43f61d-0x43f633
        if m.call(0x428d9a, territory, 9, 0, site=0x43f63a) != -1:   # 0x43f635-0x43f642 a finished City Center
            tax = i32(tax + tax)
    if m.u32(FAST_PRODUCTION) != 0:                                  # 0x43f644-0x43f651
        tax = i32(tax * 2)
    return tax                                                       # 0x43f653


def case(random, number, owner, population, race=1, colony_level=3, adjustment=0, center=None, fast=0,
         player_zero=False, territory_zero=False, race_percent=None):
    records = {'player': {'size': 0x10, 'fields': [[0, 'u8', number], [2, 'i8', race]]},
               'territory': {'size': TERRITORY_SIZE, 'fields': [[0x20, 'i8', owner], [0x26, 'i8', adjustment],
                                                                [0x30, 'i16', population]]}}
    if center is not None:                    # (square, family, labor left)
        records['building'] = {'size': BUILDING_SIZE, 'fields': [[5, 'i8', center[1]], [0x14, 'u16', center[2]]]}
        records['territory']['fields'].append([0x154 + center[0] * 32, 'ptr', {'record': 'building'}])
    globals_ = [[FAST_PRODUCTION, 'u32', fast]]
    if -128 <= owner < 128:
        globals_.append([PLAYER_TAX_LEVEL + owner * 0x25e, 'i8', colony_level])
    if race_percent is not None:
        globals_.append([RACE_TAX + race * 2, 'i16', race_percent])
    return {'arguments': {'player': 0 if player_zero else {'record': 'player'},
                          'territory': 0 if territory_zero else {'record': 'territory'}},
            'records': records, 'globals': globals_}


def cases(random, runs):
    for race in range(7):
        for level in (0, 1, 2, 3, 4, 5):
            c = case(random, 2, 2, 1600, race=race, colony_level=level)
            c['note'] = 'race %d, tax level %d, 1600 colonists' % (race, level)
            yield c
    for population in (0, 1, 2, 3, 99, 100, 32767, -1, -100, -32768):
        c = case(random, 3, 3, population)
        c['note'] = 'population %d' % population
        yield c
    c = case(random, 3, 4, 1600)
    c['note'] = 'not the owner'
    yield c
    c = case(random, 3, 4, 1600, fast=1)
    c['note'] = 'not the owner, Fast Production: 0 doubled'
    yield c
    c = case(random, 3, 3, 1600, player_zero=True, fast=1)
    c['note'] = 'player record 0'
    yield c
    c = case(random, 3, 3, 1600, territory_zero=True)
    c['note'] = 'territory record 0'
    yield c
    c = case(random, 0xff, -1, 1600)
    c['note'] = 'player number 0xff and owner -1 (bytes compared)'
    yield c
    for center in ((0, 9, 0), (35, 9, 0), (5, 9, 1), (5, 8, 0)):
        for fast in (0, 1):
            c = case(random, 1, 1, 2500, center=center, fast=fast)
            c['note'] = 'building at square %d of family %d, labor left %d, Fast Production %d' % (center + (fast,))
            yield c
    c = case(random, 1, 1, -2500, center=(0, 9, 0), race_percent=-150)
    c['note'] = 'negative population and race percent'
    yield c
    c = case(random, 1, 1, 32767, center=(0, 9, 0), race_percent=32767, fast=0xffffffff)
    c['note'] = 'largest population and race percent'
    yield c
    for _ in range(runs):
        number = random.randrange(0, 7)
        owner = random.choice([number, number, number, -1, random.randrange(0, 7)])
        center = None
        if random.random() < 0.5:
            center = (random.randrange(36), random.choice([9, 9, 8]), random.choice([0, 0, 5]))
        yield case(random, number, owner, random.choice([random.randrange(0, 6000), sx16(random.getrandbits(16))]),
                   race=random.choice([random.randrange(0, 7), random.randrange(-128, 128)]),
                   colony_level=random.randrange(-1, 7), adjustment=random.choice([0, 0, -1, 1, 2]),
                   center=center, fast=random.choice([0, 0, 1]),
                   race_percent=random.choice([None, None, sx16(random.getrandbits(16))]))
