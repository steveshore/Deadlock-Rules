# Formula of 0x443828 BuildingTypeInTerritoryPaymentCheck, from
# rewrite\pseudocode\12_computer_players\0x443828_BuildingTypeInTerritoryPaymentCheck.md
# PriceOfBuildingType 0x4295cd (with CityCenterCountOfPlayer 0x42958a) and BuildingOrUnitPaymentCheck 0x4437dc
# run as their own formula files. The price record is the routine's local at [ebp-0x34]: the harness's entry esp
# is 0x0FEFF000, so ebp is 0x0FEFEFFC and the record sits at 0x0FEFEFC8; the formula writes it there, and the
# comparison reads the exe's stack bytes at the same place.
ADDRESS = 0x443828
KEEP = 40
BLANK_PRICE = 0x47ff98                  # 13 zero 32-bit numbers
PLAYERS = 0x4ed50c                      # player records of 0x25e bytes: + 0 u8 number, + 0xc i32 treasury
PRICE = 0x0FEFEFFC - 0x34               # the local price record
TECHNOLOGY_KNOWN_BY = 0x498be4          # i16, 40-byte records
BUILDING_TECHNOLOGY = 0x4979c9          # i8, building table byte 37
BUILDING_COST = 0x497f1c                # i32, 11 amounts, 44-byte records
BUILDINGS = 0x521e3e
TERRITORY_OWNER = 0x4f243e


def formula(m, building_type, territory):
    for k in range(13):                                              # 0x443837-0x443844 rep movsd
        m.set_u32(PRICE + 4 * k, m.u32(BLANK_PRICE + 4 * k))
    if building_type >= 35:                                          # 0x443846-0x443849 (signed)
        return -1                                                    # 0x44386d-0x443870
    m.call(0x4295cd, PLAYERS + m.i8(territory + 0x20) * 0x25e, building_type, m.i8(territory + 0x21), PRICE,
           site=0x443866)                                            # 0x44384b-0x44386b
    return m.call(0x4437dc, PLAYERS + m.i8(territory + 0x20) * 0x25e, territory, PRICE,
                  site=0x443888)                                     # 0x443872-0x443888


def case(random, building_type, owner, number, treasury, known=None, terrain=None, extra=()):
    g = [[PLAYERS + owner * 0x25e, 'u8', number], [PLAYERS + owner * 0x25e + 0xc, 'i32', treasury]]
    if 0 <= building_type < 36:
        technology = [0, 0, 0, 0, 0, 2, 26, 0, 7, 28, 0, 1, 13, 0, 11, 18, 23, 0, 10, 24, 0, 0, 0, 0, 6, 0, 17,
                      0, 0, 14, 27, 9, 22, 0, 0, 0][building_type]     # the exe's building table byte 37
        if technology and known is not None:
            g.append([TECHNOLOGY_KNOWN_BY + technology * 40, 'i16', known])
    g += list(extra)
    if terrain is None:
        terrain = random.choice([0, 1, 2, 3, 4, random.randrange(256)])
    return {'arguments': {'building_type': building_type, 'territory': {'record': 'territory'}},
            'records': {'territory': {'size': 0x30, 'fields': [[0x20, 'i8', owner], [0x21, 'u8', terrain]]}},
            'globals': g}


def city_centers(random, number, count):
    out = []
    for slot in random.sample(range(1000), count):
        territory = random.randrange(50)
        out += [[BUILDINGS + slot * 0x114 + 0x4, 'i8', 33], [BUILDINGS + slot * 0x114 + 0x8, 'i16', territory],
                [TERRITORY_OWNER + territory * 0x6ce, 'i8', number]]
    return out


def cases(random, runs):
    for building_type in (34, 35, 36, 100, 0x7fffffff):
        c = case(random, building_type, 2, 2, 1000, 0)
        c['note'] = 'building type %d (35 or more gives -1)' % building_type
        yield c
    for building_type in (-1, -2):
        c = case(random, building_type, 2, 2, 1000)
        c['note'] = 'building type %d (negative: priced from outside the table)' % building_type
        yield c
    for known in (0, 1 << 2, -1):
        for treasury in (0, 1000, 99999):
            c = case(random, 9, 2, 2, treasury, known)
            c['note'] = 'Scrap Yard 9 (technology 28): known-by %d, treasury %d' % (known, treasury)
            yield c
    for owner in (-1, 0, 6, 7):
        c = case(random, 5, owner, owner & 0xff, 50, 0)
        c['note'] = 'owner %d' % owner
        yield c
    c = case(random, 33, 3, 3, 400, extra=city_centers(random, 3, 0))
    c['note'] = 'City Center, none standing: the credits halved'
    yield c
    c = case(random, 33, 3, 3, 400, extra=city_centers(random, 3, 2))
    c['note'] = 'City Center, two standing: the amounts doubled'
    yield c
    c = case(random, 33, 3, 3, 0, extra=[[BUILDING_COST + 33 * 44, 'i32', -10]])
    c['note'] = 'City Center, none standing, negative credits -10 halved to -5, treasury 0'
    yield c
    for _ in range(runs):
        owner = random.choice([random.randrange(-1, 8), random.randrange(-1, 8), random.randrange(-128, 128)])
        number = random.choice([owner & 0xff, owner & 0xff, random.randrange(256)])
        building_type = random.choice([random.randrange(35), random.randrange(35), 33, random.randrange(-3, 40)])
        extra = city_centers(random, sx8(number), random.choice([0, 1, 3])) if building_type == 33 else []
        yield case(random, building_type, owner, number,
                   random.choice([random.randrange(0, 3000), random.randrange(-100, 100), i32(random.getrandbits(32))]),
                   random.choice([None, 0, sx16(random.getrandbits(16)), sx16(1 << (number & 15))]), extra=extra)
