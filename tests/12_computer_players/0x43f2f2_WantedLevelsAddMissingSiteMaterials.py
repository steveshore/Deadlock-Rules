# Formula of 0x43f2f2 WantedLevelsAddMissingSiteMaterials, from
# rewrite\pseudocode\12_computer_players\0x43f2f2_WantedLevelsAddMissingSiteMaterials.md
# Run as their formula files: 0x429641 PriceOfCityCenterByNumber, 0x4295cd PriceOfBuildingType (with 0x42958a),
# 0x443684 MetalValueOfResourceAmounts.
# The price array [ebp - 0x38] is on the exe's stack; the formula keeps it at a scratch heap address (PRICE)
# that the exe never touches, left out of the comparison by IGNORE_WRITES (a caller's test must ignore it too).
ADDRESS = 0x43f2f2
KEEP = 30
PRICE = 0x203fe000
IGNORE_WRITES = [(PRICE, 0x34)]
PLAYER_RECORDS = 0x4ed50c
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x60


def formula(m, territory):
    square = 0                                                       # 0x43f2fe-0x43f300
    while True:
        building = m.u32(territory + 0x154 + square * 32)            # 0x43f303-0x43f309
        if building != 0 and (m.u8(building + 2) & 2) == 0 and (m.u8(building + 2) & 4) != 0:   # 0x43f310-0x43f326
            if m.i8(building + 4) == 0x21:                           # 0x43f328-0x43f32f City Center
                m.call(0x429641, building, PRICE, site=0x43f336)     # 0x43f331-0x43f33b
            else:
                m.call(0x4295cd, u32(PLAYER_RECORDS + m.i8(territory + 0x20) * 0x25e), m.i8(building + 4),
                       m.i8(territory + 0x21), PRICE, site=0x43f35c)  # 0x43f33d-0x43f35c
            resource = 1                                             # 0x43f361
            while True:
                place = territory + 0x670 + resource * 4
                if resource == 4:                                    # 0x43f366-0x43f369 iron
                    metal = m.call(0x443684, building + 0x30, site=0x43f36f)   # 0x43f36b-0x43f36f
                    m.set_u32(place, m.i32(place) + sx16((m.u16(PRICE + 4 + resource * 4) - metal) & 0xffff))   # 0x43f374-0x43f386
                else:
                    m.set_u32(place, m.i32(place) + sx16((m.u16(PRICE + 4 + resource * 4)
                                                          - m.u16(building + 0x30 + resource * 4)) & 0xffff))   # 0x43f388-0x43f395
                resource = resource + 1                              # 0x43f39c
                if not resource < 11:                                # 0x43f39d-0x43f3a0
                    break
        square = square + 1                                          # 0x43f3a2
        if not square < 36:                                          # 0x43f3a5-0x43f3a9
            break
    return None


def case(random, owner, terrain, buildings, wanted=None, number=None):
    """buildings: [(square, type, flags, City Center number, [received amounts 0 to 10])]"""
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': [[0x20, 'i8', owner], [0x21, 'i8', terrain]]}}
    if wanted is not None:
        records['territory']['fields'].append([0x670, 'i32', wanted, 4])
    for k, (square, type_, flags, cc_number, received) in enumerate(buildings):
        name = 'building%d' % k
        records[name] = {'size': BUILDING_SIZE, 'fields': [[2, 'u8', flags], [4, 'i8', type_], [0xc, 'i16', cc_number],
                                                           [0x30, 'i32', received, 4]]}
        records['territory']['fields'].append([0x154 + square * 32, 'ptr', {'record': name}])
    globals_ = []
    if number is not None and -128 <= owner < 128:
        globals_.append([PLAYER_RECORDS + owner * 0x25e, 'i8', number])
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records, 'globals': globals_}


def amounts(random):
    return [random.choice([0, 0, random.randrange(0, 200), random.randrange(0, 70000), i32(random.getrandbits(32))])
            for _ in range(11)]


def cases(random, runs):
    edges = [
        ('no buildings', []),
        ('a switched-on site of type 1 with nothing received', [(0, 1, 4, 0, [0] * 11)]),
        ('materials all received (flag 2)', [(0, 1, 6, 0, [0] * 11)]),
        ('switched off', [(0, 1, 0, 0, [0] * 11)]),
        ('City Center number 0', [(10, 0x21, 4, 0, [0] * 11)]),
        ('City Center number 2', [(10, 0x21, 4, 2, [0] * 11)]),
        ('City Center number -1', [(10, 0x21, 4, -1, [0] * 11)]),
        ('iron metal value: steel, endurium, triidium received', [(3, 12, 4, 0, [0, 0, 0, 0, 1, 2, 3, 4, 0, 0, 0])]),
        ('received more than the price (negative missing)', [(3, 20, 4, 0, [0] + [1000] * 10)]),
        ('received 0x10000 + 5 (low 16 bits)', [(3, 20, 4, 0, [0] + [0x10005] * 10)]),
        ('square 35', [(35, 7, 4, 0, [0] * 11)]),
    ]
    for note, buildings in edges:
        c = case(random, 2, 1, buildings, wanted=[random.randrange(-50, 50) for _ in range(11)], number=2)
        c['note'] = note
        yield c
    c = case(random, -1, 0, [(0, 5, 4, 0, [0] * 11)])
    c['note'] = 'owner -1, ocean'
    yield c
    for _ in range(runs):
        squares = random.sample(range(36), random.randrange(0, 5))
        buildings = [(s, random.choice([random.randrange(1, 35), 0x21, 0x21, random.randrange(-128, 128)]),
                      random.choice([4, 4, 6, 0, random.getrandbits(8)]), random.choice([0, 1, 2, -1, sx16(random.getrandbits(16))]),
                      amounts(random)) for s in squares]
        owner = random.choice([random.randrange(0, 7), -1])
        yield case(random, owner, random.randrange(0, 6), buildings,
                   wanted=random.choice([None, [i32(random.getrandbits(32)) for _ in range(11)]]),
                   number=random.choice([None, owner & 0xff]))
