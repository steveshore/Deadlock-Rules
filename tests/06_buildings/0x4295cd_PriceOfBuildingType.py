# Formula of 0x4295cd PriceOfBuildingType, from rewrite\pseudocode\06_buildings\0x4295cd_PriceOfBuildingType.md
# CityCenterCountOfPlayer 0x42958a runs as its own formula file.
ADDRESS = 0x4295cd
KEEP = 40
BUILDING_LABOR = 0x4979ae               # i16, building table (0x4979a4 + 40 x type) bytes 10-11
BUILDING_COST = 0x497f1c                # i32, building cost table, 11 amounts, 44-byte records
BUILDING_TECHNOLOGY = 0x4979c9          # i8, building table byte 37
BUILDINGS = 0x521e3e                    # building records of 0x114 bytes: + 0x4 i8 type, + 0x8 i16 territory
TERRITORY_OWNER = 0x4f243e              # i8, territory records of 0x6ce bytes + 0x20


def formula(m, player, type, terrain, price):
    # argument 3 (the terrain) is never read
    m.set_u32(price + 0, m.i16(BUILDING_LABOR + type * 40))          # 0x4295d8-0x4295e3
    k = 0                                                            # 0x4295e5
    while True:
        m.set_u32(price + 4 + k * 4, m.i32(BUILDING_COST + type * 44 + k * 4))     # 0x4295e7-0x4295f4
        k = k + 1                                                    # 0x4295f8
        if not k < 11:                                               # 0x4295f9-0x4295fc
            break
    if type == 33:                                                   # 0x4295fe-0x429601
        count = m.call(0x42958a, m.i8(player + 0), site=0x42960a)    # 0x429603-0x42960f
        if count != 0:                                               # 0x429611-0x429613
            k = 0                                                    # 0x429615
            while True:
                m.set_u32(price + 4 + k * 4, i32(count * m.i32(price + 4 + k * 4)))  # 0x429617-0x42961e
                k = k + 1                                            # 0x429622
                if not k < 11:                                       # 0x429623-0x429628
                    break
        else:
            m.set_u32(price + 4, m.i32(price + 4) >> 1)              # 0x42962a sar: rounds toward minus infinity
    m.set_u32(price + 0x30, m.i8(BUILDING_TECHNOLOGY + type * 40))   # 0x42962d-0x429638
    return None


def city_centers(random, number, mine, others):
    """Globals: `mine` City Centers in territories owned by player `number`, `others` in other players' ones."""
    out = []
    slots = random.sample(range(1000), mine + others)
    for k, slot in enumerate(slots):
        territory = random.randrange(60) if k < mine else 60 + random.randrange(20)
        out.append([BUILDINGS + slot * 0x114 + 0x4, 'i8', 33])
        out.append([BUILDINGS + slot * 0x114 + 0x8, 'i16', territory])
        out.append([TERRITORY_OWNER + territory * 0x6ce, 'i8', number if k < mine else number + 1])
    return out


def city_center_costs(amounts):
    """Globals: the City Center's 11 amounts in the building cost table."""
    return [[BUILDING_COST + 33 * 44 + 4 * k, 'i32', amount] for k, amount in enumerate(amounts)]


def case(random, number, type, globals_=(), junk=True):
    fields = [[0, 'u32', [random.getrandbits(32) for _ in range(13)], 4]] if junk else []
    return {'arguments': {'player': {'record': 'player'}, 'type': type, 'terrain': random.randrange(-1, 6),
                          'price': {'record': 'price'}},
            'records': {'player': {'size': 0x10, 'fields': [[0, 'i8', number]]},
                        'price': {'size': 0x34, 'fields': fields}},
            'globals': list(globals_)}


def cases(random, runs):
    for type in range(36):
        c = case(random, 2, type, junk=False)
        c['note'] = 'type %d with the exe\'s tables; no City Center stands' % type
        yield c
    for type in (-1, -2, 36, 40):
        c = case(random, 2, type)
        c['note'] = 'type %d, outside the table' % type
        yield c
    for count in (1, 2, 3, 7):
        c = case(random, 4, 33, city_centers(random, 4, count, 2))
        c['note'] = 'City Center with %d of the player\'s City Centers standing (and 2 of another player)' % count
        yield c
    c = case(random, 4, 33, city_centers(random, 4, 0, 3))
    c['note'] = 'City Center, none of the player\'s own (3 of another player): credits halved'
    yield c
    for credits in (-1, -3, 1, 0x7fffffff, -0x80000000):
        c = case(random, 1, 33)
        c['globals'] = [[BUILDING_COST + 33 * 44, 'i32', credits]]
        c['note'] = 'City Center, no count: credits %d halved by an arithmetic shift' % credits
        yield c
    c = case(random, 5, 33, city_centers(random, 5, 3, 0))
    c['globals'] += city_center_costs([0x7fffffff, -0x80000000, 0x40000000, -1, 0x55555556, 0, 1, 2, 3, 4, 5])
    c['note'] = 'City Center, count 3: products past 32 bits keep the lower 32 bits'
    yield c
    for _ in range(runs):
        number = random.randrange(8)
        type = random.choice([33, 33, random.randrange(36)])
        g = []
        if type == 33:
            g = city_centers(random, number, random.choice([0, 1, 2, random.randrange(10)]), random.randrange(4))
            if random.random() < 0.5:
                g += city_center_costs([random.choice([0, random.randrange(-1000, 5000), i32(random.getrandbits(32))])
                                        for _ in range(11)])
        yield case(random, number, type, g, junk=random.random() < 0.5)
