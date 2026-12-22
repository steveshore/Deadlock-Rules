# Formula of 0x4280c8 WorkerLimitOfBuilding, from
# rewrite\pseudocode\06_buildings\0x4280c8_WorkerLimitOfBuilding.md
# (written in session 175 lot L as a callee of 0x429d62 BarOutputsOfBuilding and 0x42a312)
ADDRESS = 0x4280c8
KEEP = 30
BUILDING_SIZE = 0x30
TERRITORY_RECORDS = 0x4f241e        # world territory records, 0x6ce bytes each
PLAYER_RECORDS = 0x4ed50c           # player records, 0x25e bytes each
HOUSING_PERCENT = 0x4b86fc          # race table row 18 (working table 0x4b8600 + 14 x 18), word per race


def formula(m, building):
    if building == 0 or m.u8(building + 4) == 0:                         # 0x4280cf-0x4280db
        return 0                                                         # 0x428161
    if ((m.u8(building + 2) & 4) == 0 and m.i8(building + 5) != 13) or (m.u8(building + 2) & 2) == 0:   # 0x4280e1-0x4280f4
        return 0                                                         # 0x4280f6-0x4280f8
    if m.u16(building + 0x14) != 0:                                      # 0x4280fa-0x4280ff
        return 4                                                         # 0x428101-0x428106
    limit = m.i8(0x4979ac + m.i8(building + 4) * 40)                     # 0x428108-0x42810f
    if m.i8(building + 5) == 13:                                         # 0x428117-0x42811e housing
        territory = TERRITORY_RECORDS + m.i16(building + 8) * 0x6ce      # 0x428120-0x42812a
        if m.i8(territory + 0x20) != -1:                                 # 0x428130-0x428135
            race = m.i8(0x4ed50e + m.i8(territory + 0x20) * 0x25e)       # 0x428137-0x428141
            limit = quotient(i32(m.i16(HOUSING_PERCENT + race * 2) * limit), 100)   # 0x428149-0x42815b
    return limit                                                         # 0x42815d-0x42815f


def case(random, kind, flags, family, labor, number, owner, race, percent):
    globals_ = [[TERRITORY_RECORDS + number * 0x6ce + 0x20, 'i8', owner]]
    if owner != -1:
        globals_.append([0x4ed50e + owner * 0x25e, 'i8', race])
        globals_.append([HOUSING_PERCENT + race * 2, 'i16', percent])
    return {'arguments': {'building': {'record': 'building'}},
            'records': {'building': {'size': BUILDING_SIZE, 'fields': [
                [2, 'u8', flags], [4, 'i8', kind], [5, 'i8', family], [8, 'i16', number], [0x14, 'u16', labor]]}},
            'globals': globals_,
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = {'arguments': {'building': 0}, 'second_seed': random.getrandbits(64), 'note': 'no building (pointer 0)'}
    yield c
    for kind, family in ((0, 0), (1, 13), (4, 1), (13, 4), (33, 9), (-1, 0), (34, 11)):
        for flags in (0, 2, 4, 6, 0xff):
            for labor in (0, 1, 0xffff):
                c = case(random, kind, flags, family, labor, 3, 2, 1, 200)
                c['note'] = 'type %d, family %d, flags 0x%x, labor left %d' % (kind, family, flags, labor)
                yield c
    for owner in (-1, 0, 6):
        for percent in (0, 100, 200, -100, 32767, -32768):
            c = case(random, 2, 6, 13, 0, 5, owner, 4, percent)
            c['note'] = 'housing, owner %d, housing percent %d' % (owner, percent)
            yield c
    for _ in range(runs):
        yield case(random, random.randrange(-3, 40), random.choice([6, 6, 4, 2, random.randrange(256)]),
                   random.choice([13, 13, random.randrange(-2, 16)]), random.choice([0, 0, random.randrange(65536)]),
                   random.randrange(0, 60), random.randrange(-1, 7), random.randrange(0, 7),
                   random.choice([100, 200, sx16(random.getrandbits(16))]))
