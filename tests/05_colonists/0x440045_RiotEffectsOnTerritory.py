# Formula of 0x440045 RiotEffectsOnTerritory, from
# rewrite\pseudocode\05_colonists\0x440045_RiotEffectsOnTerritory.md
# EventMessagePost 0x437021 is stubbed on both sides (answers 0; its calls and arguments are compared).
# RandomBelowLimit 0x440678 and PriceOfBuildingType 0x4295cd (with CityCenterCountOfPlayer 0x42958a) run as
# their own formula files. The cost record is the routine's local at [ebp - 0x38] and the damaged labor its
# local at [ebp - 4]: the formula writes them at the same stack addresses, so the final stack bytes are compared.
ADDRESS = 0x440045
KEEP = 40
STUBS = {0x437021: 0}
FRAME = 0x0FEFF000 - 4                  # ebp of the routine: the harness's entry esp less the pushed ebp
COST = FRAME - 0x38                     # local_0x38: cost record, 0x34 bytes
LOCAL_4 = FRAME - 4                     # local_0x4: damaged labor
PLAYERS = 0x4ed50c                      # player records of 0x25e bytes
BUILDING_NAME = 0x4979a4                # ptr, building table (40-byte records) + 0
BUILDING_LABOR = 0x4979ae               # i16, building table + 10: full labor cost
TERRITORY_SIZE = 0x154 + 36 * 32
BUILDING_SIZE = 0x18


def formula(m, territory, killed):
    killed = killed & 0xffff                                                     # 0x440051
    m.set_u16(territory + 0x30, m.u16(territory + 0x30) - killed)                # 0x440055 (wraps)
    square = 0                                                                   # 0x440059
    while True:
        offset = square << 5                                                     # 0x44005b-0x44005d
        building = m.u32(territory + offset + 0x154)                             # 0x440060
        if building != 0:                                                        # 0x440067-0x440069
            draw = m.call(0x440678, 100, 0x47f9ac, site=0x440076)                # 0x44006f-0x440076 "DoRiot"
            chance = 100 - m.i8(territory + 0x27)                                # 0x44007b-0x440084
            chance = quotient(chance, 4)                                         # 0x440086-0x44008d
            if u32(draw) <= u32(chance):                                         # 0x440090-0x440092 (ja skips)
                cost = COST                                                      # 0x440094
                m.call(0x4295cd, u32(PLAYERS + m.i8(territory + 0x20) * 0x25e), m.i8(building + 4),
                       m.i8(territory + 0x21), cost, site=0x4400b3)              # 0x440097-0x4400b3
                damaged = i32(m.i16(building + 0x14) + quotient(m.i32(cost + 0), 2))     # 0x4400b8-0x4400c6
                m.set_u32(LOCAL_4, damaged)                                      # 0x4400c8
                if m.i32(cost + 0) < damaged:                                    # 0x4400cb-0x4400d1
                    chosen = cost                                                # 0x4400d3
                else:
                    chosen = LOCAL_4                                             # 0x4400d8
                m.set_u16(building + 0x14, m.u16(chosen))                        # 0x4400db-0x4400de
                m.call(0x437021, m.i8(territory + 0x20), 61, territory,
                       m.u32(BUILDING_NAME + m.i8(building + 4) * 40), 0, 0, site=0x4400fc)  # 0x4400e2-0x4400fc
        square = square + 1                                                      # 0x440101
        if not square < 36:                                                      # 0x440102-0x440105
            break
    return None


def case(random, killed, population, morale, buildings, owner=2, terrain=1, globals_=()):
    """buildings: {square: (type, labor left)} or {square: name of another square's building} (shared record)."""
    fields = [[0x20, 'i8', owner], [0x21, 'i8', terrain], [0x27, 'i8', morale], [0x30, 'u16', population]]
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': fields}}
    for square, b in sorted(buildings.items()):
        if isinstance(b, str):
            fields.append([0x154 + 32 * square, 'ptr', {'record': b}])
            continue
        name = 'b%d' % square
        records[name] = {'size': BUILDING_SIZE, 'fields': [[4, 'i8', b[0]], [0x14, 'i16', b[1]]]}
        fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
    return {'arguments': {'territory': {'record': 'territory'}, 'killed': killed},
            'records': records, 'globals': list(globals_), 'second_seed': random.getrandbits(64)}


def noted(c, note):
    c['note'] = note
    return c


def some_buildings(random, count, types=None):
    return {s: (random.choice(types or list(range(36))), random.choice([0, random.randrange(0, 400)]))
            for s in random.sample(range(36), count)}


def cases(random, runs):
    yield noted(case(random, 0, 100, 50, {}), 'no buildings, nothing killed')
    yield noted(case(random, 50, 30, 50, {}), 'population 30 less 50 wraps to 65516')
    yield noted(case(random, 0x10032, 100, 50, {}), 'killed 0x10032: only the lower 16 bits (50) are used')
    yield noted(case(random, 0xffff, 0, 50, {}), 'killed 65535 from 0')
    for morale in (-128, -1, 0, 1, 3, 4, 50, 96, 97, 99, 100, 101, 103, 104, 105, 127):
        yield noted(case(random, 150, 1000, morale, some_buildings(random, 12)),
                    'morale %d: chance (100 - morale) / 4 rounded toward zero, unsigned compare' % morale)
    all36 = {s: (s, 10 * s) for s in range(36)}
    yield noted(case(random, 0, 500, 127, all36), 'every square a building of type 0 to 35, morale 127 (all hit)')
    yield noted(case(random, 0, 500, -128, all36), 'every square a building, morale -128')
    for labor in (-0x8000, -1, 0, 1, 0x7ffe, 0x7fff):
        yield noted(case(random, 0, 500, 127, {0: (5, labor), 35: (20, labor)}),
                    'labor left %d (sum past 16 bits keeps the lower 16 bits)' % labor)
    for cost in (-0x8000, -3, -1, 0, 1, 3, 0x7fff):
        yield noted(case(random, 0, 500, 127, {7: (5, 10), 8: (5, -10), 9: (5, 0x7000)},
                         globals_=[[BUILDING_LABOR + 5 * 40, 'i16', cost]]),
                    'full labor cost %d (signed half rounds toward zero; the lower of the two)' % cost)
    yield noted(case(random, 0, 500, 127, {3: (33, 0), 4: (33, 100)}), 'City Center buildings (count path)')
    yield noted(case(random, 0, 500, 127, {3: (5, 0), 4: 'b3', 5: 'b3'}), 'one building record in three squares')
    yield noted(case(random, 0, 500, 127, {0: (5, 0)}, owner=-1), 'owner -1')
    yield noted(case(random, 0, 500, 127, {0: (-1, 0), 1: (36, 5), 2: (-128, 5), 3: (127, 5)}),
                'building types outside 0 to 35')
    for _ in range(runs):
        morale = random.choice([random.randrange(0, 101), random.randrange(-128, 128)])
        types = None if random.random() < 0.8 else [33]
        b = some_buildings(random, random.choice([0, 1, 5, random.randrange(37)]), types)
        for s in b:
            if random.random() < 0.2:
                b[s] = (b[s][0], sx16(random.getrandbits(16)))
        g = []
        if random.random() < 0.3:
            g = [[BUILDING_LABOR + t * 40, 'i16', random.choice([random.randrange(0, 600), sx16(random.getrandbits(16))])]
                 for t in random.sample(range(36), 5)]
        yield case(random, random.choice([random.randrange(0, 300), random.getrandbits(32)]),
                   random.getrandbits(16), morale, b, random.randrange(-1, 8), random.randrange(-1, 6), g)
