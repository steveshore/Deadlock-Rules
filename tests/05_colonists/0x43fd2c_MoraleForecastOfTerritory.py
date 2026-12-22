# Formula of 0x43fd2c MoraleForecastOfTerritory, from
# rewrite\pseudocode\05_colonists\0x43fd2c_MoraleForecastOfTerritory.md
# The memory fill 0x45f34c, TaxLevelOfTerritory 0x43f579, PatrollingUnitCountOfTerritory 0x43fd06 and
# SuppressionMoraleOfTerritory 0x43fcd5 run as their own formula files. AttackOfMapUnit 0x423b25 (called by
# 0x43fcd5) is stubbed as in 0x43fcd5's file: the answer is made from the unit's address.
ADDRESS = 0x43fd2c
KEEP = 40


def attack_of_unit(arguments):
    return (arguments[0] >> 5) % 37 + 1


STUBS = {0x423b25: attack_of_unit}
COMPONENTS = 0x4dd898                   # 9 x i32
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
PLAYER_TAX_LEVEL = 0x4ed517             # i8, player records + 0xb
PLAYERS = 0x4ed50c
RACE_ROW_21 = 0x4b8726                  # u16 per race: riot threshold (0 for Cyth); 0 in the exe image
RACE_ROW_18 = 0x4b86fc                  # i16 per race: housing %; 0 in the exe image
TAX_MORALE = 0x47f934                   # i32 x 6: 10, 5, 0, -2, -5, -10
OVERPOPULATION_LIMIT = 0x47f960         # i32 x 5: 0, 2000, 1500, 1000, 1000
STARVATION_MORALE = 0x47f98c            # i32 x 8: 0, -1, -1, -3, -5, -10, -15, -20
UNIT_STRIDE = 0x60


def formula(m, territory):
    components = COMPONENTS                                          # 0x43fd38
    m.call(0x45f34c, components, 0, 0x24, site=0x43fd42)             # 0x43fd3d-0x43fd47 memory fill, 9 components to 0
    if m.i8(territory + 0x20) != -1:                                 # 0x43fd4a-0x43fd4f
        race = m.i8(PLAYER_RACE + m.i8(territory + 0x20) * 0x25e)    # 0x43fd55-0x43fd5f
        if m.u16(RACE_ROW_21 + race * 2) == 0:                       # 0x43fd67-0x43fd70
            m.set_u32(components + 0, 80)                            # 0x43fd72-0x43fd78
        else:
            m.set_u32(components + 0, m.i8(territory + 0x27))        # 0x43fd7d-0x43fd81
            tax_level = m.call(0x43f579, PLAYERS + m.i8(territory + 0x20) * 0x25e, territory,
                               site=0x43fd95)                        # 0x43fd83-0x43fd95
            m.set_u32(components + 0x10, m.i32(TAX_MORALE + tax_level * 4))           # 0x43fd9a-0x43fda1
            limit = quotient(i32(m.i32(OVERPOPULATION_LIMIT + m.i8(territory + 0x21) * 4)
                                 * m.i16(RACE_ROW_18 + race * 2)), 100)               # 0x43fda4-0x43fdc1
            population = m.i16(territory + 0x30)                     # 0x43fdc3
            if limit < population:                                   # 0x43fdc7-0x43fdc9 (signed)
                overpopulation = quotient(i32(i32(limit - population) * 25), population)     # 0x43fdcb-0x43fde0
                overpopulation = max(overpopulation, -20)            # 0x43fde3-0x43fdfc
            else:
                overpopulation = 0                                   # 0x43fdfe
            m.set_u32(components + 4, overpopulation)                # 0x43fe00
            m.set_u32(components + 8, m.i32(STARVATION_MORALE + m.i8(territory + 0x29) * 4))    # 0x43fe03-0x43fe0e
            m.set_u32(components + 0xc, 0 - m.call(0x43fd06, territory, site=0x43fe12))       # 0x43fe11-0x43fe19
            m.set_u32(components + 0x14, m.call(0x43fcd5, territory, site=0x43fe1d))          # 0x43fe1c-0x43fe22
            m.set_u32(components + 0x18, min(m.i16(territory + 0x2c), 25))                     # 0x43fe25-0x43fe45
            m.set_u32(components + 0x1c, min(i32(m.i32(territory + 0x62) * 2), 10))            # 0x43fe48-0x43fe69
        index = 0                                                    # 0x43fe6c
        while True:
            m.set_u32(components + 0x20, m.i32(components + 0x20) + m.i32(components + index * 4))   # 0x43fe6e-0x43fe71
            index = index + 1                                        # 0x43fe74
            if not index < 8:                                        # 0x43fe75-0x43fe78
                break
        morale = sx16(m.u32(components + 0x20))                      # 0x43fe7a-0x43fe7e
        morale = max(morale, 0)                                      # 0x43fe81-0x43fe98
        morale = min(morale, 100)                                    # 0x43fe9b-0x43feb4
        morale = min(morale, i32(m.i32(components + 0) + 10))        # 0x43feb7-0x43fed4
    else:
        m.set_u32(components + 0, 100)                               # 0x43fed6
        m.set_u32(components + 0x20, 100)                            # 0x43fedc
        morale = 100                                                 # 0x43fee3
    return morale                                                    # 0x43feea


def case(random, owner=2, race=1, row21=60, row18=100, tax_level=2, adjustment=0, terrain=1, morale=50,
         starvation=0, culture=0, population=1000, art=0, missions=(), junk=True):
    missions = list(missions)
    order = list(range(len(missions)))
    random.shuffle(order)
    unit_fields = [[k * UNIT_STRIDE + 0x25, 'i8', mission] for k, mission in enumerate(missions)]
    for position, k in enumerate(order):
        following = {'record': 'units', 'offset': order[position + 1] * UNIT_STRIDE} if position + 1 < len(order) else 0
        unit_fields.append([k * UNIT_STRIDE + 0x54, 'ptr', following])
    first = {'record': 'units', 'offset': order[0] * UNIT_STRIDE} if order else 0
    g = [[PLAYER_RACE + owner * 0x25e, 'i8', race], [PLAYER_TAX_LEVEL + owner * 0x25e, 'i8', tax_level],
         [RACE_ROW_21 + race * 2, 'u16', row21], [RACE_ROW_18 + race * 2, 'i16', row18]]
    if junk:
        g += [[COMPONENTS + 4 * k, 'u32', random.getrandbits(32)] for k in range(9)]
    return {'arguments': {'territory': {'record': 'territory'}},
            'records': {'territory': {'size': 0x80, 'fields': [
                [0x20, 'i8', owner], [0x21, 'i8', terrain], [0x26, 'i8', adjustment], [0x27, 'i8', morale],
                [0x29, 'i8', starvation], [0x2c, 'i16', culture], [0x30, 'i16', population], [0x62, 'i32', art],
                [0x76, 'ptr', first]]},
                'units': {'size': max(1, len(missions)) * UNIT_STRIDE, 'fields': unit_fields}},
            'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(random, owner=-1), 'no owner: 100')
    yield noted(case(random, row21=0, morale=5, culture=25, missions=[9, 12]), 'Cyth owner (race row 21 is 0): 80')
    yield noted(case(random), 'morale 50, nothing else: at most current + 10 is not reached (50)')
    yield noted(case(random, culture=10, art=2), 'morale 50, culture 10, art 2: 64 held to current + 10 = 60')
    for tax_level in range(6):
        yield noted(case(random, tax_level=tax_level, morale=60), 'tax level %d' % tax_level)
    yield noted(case(random, tax_level=5, adjustment=1, morale=60), 'tax level 5 + adjustment 1: held to 5')
    yield noted(case(random, tax_level=0, adjustment=-1, morale=60), 'tax level 0 + adjustment -1: held to 0')
    for starvation in range(8):
        yield noted(case(random, starvation=starvation, morale=60), 'starvation counter %d' % starvation)
    for terrain in range(5):
        yield noted(case(random, terrain=terrain, population=1100, morale=60),
                    'terrain %d, population 1100, housing 100%%' % terrain)
    yield noted(case(random, terrain=3, population=1001), 'population 1001 over a limit of 1000: -25/1001 rounds to 0')
    yield noted(case(random, terrain=3, population=1100), 'population 1100 over 1000: -2500/1100 = -2')
    yield noted(case(random, terrain=3, population=30000), 'population 30000 over 1000: held to -20')
    yield noted(case(random, terrain=0, population=1), 'terrain 0 (limit 0), population 1: -25 held to -20')
    yield noted(case(random, terrain=0, population=0), 'limit 0, population 0: no overpopulation')
    yield noted(case(random, terrain=1, row18=150, population=2999), 'housing 150%: limit 3000, population 2999')
    yield noted(case(random, terrain=1, row18=33, population=661), 'housing 33%: 66000 / 100 = 660, population 661')
    yield noted(case(random, terrain=1, row18=-50, population=-5), 'negative housing: limit -1000, population -5: +24')
    yield noted(case(random, terrain=1, row18=-50, population=0), 'negative housing, population 0: division by zero')
    yield noted(case(random, terrain=1, row18=32767, population=100), 'housing 32767%: the product 65534000 / 100')
    yield noted(case(random, morale=-128), 'current morale -128: held to 0')
    yield noted(case(random, morale=127, culture=25, art=5, tax_level=0), 'current morale 127: held to 100')
    yield noted(case(random, morale=95, culture=25), 'current morale 95 + culture 25: held to 100')
    yield noted(case(random, morale=40, culture=26, art=6), 'culture 26 held to 25, art 6 objects held to 10')
    yield noted(case(random, morale=40, culture=-30000), 'culture -30000: total negative, held to 0')
    yield noted(case(random, morale=50, art=0x40000000), 'art 0x40000000 objects: 2 x art wraps to -2147483648; '
                'only the low 16 bits of the total count')
    yield noted(case(random, morale=50, art=-3), 'art -3 objects: -6')
    yield noted(case(random, morale=40, culture=-32768, art=-0x3fff0000),
                'culture -32768, art -0x3fff0000: the low 16 bits of the total')
    yield noted(case(random, morale=50, missions=[9, 9, 9, 12, 12, 0, 5]), 'three units on Patrol, two on Suppress')
    yield noted(case(random, morale=50, missions=[12] * 14), 'fourteen units on Suppress Population')
    yield noted(case(random, morale=70, junk=False), 'the components start at their image values')
    yield noted(case(random, owner=6, race=6, morale=30, tax_level=3), 'owner 6, race 6')
    yield noted(case(random, owner=0, race=0, morale=30, tax_level=1), 'owner 0, race 0')
    for _ in range(runs):
        owner = random.choice([-1, random.randrange(0, 7), random.randrange(0, 7), random.randrange(0, 7),
                               random.randrange(-128, 128)])
        race = random.choice([random.randrange(0, 7), random.randrange(0, 7), random.randrange(-128, 128)])
        n = random.choice([0, 0, random.randrange(0, 8)])
        yield case(random, owner=owner, race=race,
                   row21=random.choice([0, random.randrange(1, 100), random.randrange(1, 100), random.getrandbits(16)]),
                   row18=random.choice([100, 75, 125, 150, random.randrange(-200, 400), sx16(random.getrandbits(16))]),
                   tax_level=random.choice([random.randrange(0, 6), random.randrange(-128, 128)]),
                   adjustment=random.choice([-1, 0, 1]),
                   terrain=random.choice([random.randrange(0, 5), random.randrange(0, 5), random.randrange(-128, 128)]),
                   morale=random.choice([random.randrange(0, 101), random.randrange(-128, 128)]),
                   starvation=random.choice([random.randrange(0, 8), random.randrange(0, 8), random.randrange(-128, 128)]),
                   culture=random.choice([random.randrange(0, 40), random.randrange(-50, 60), sx16(random.getrandbits(16))]),
                   population=random.choice([random.randrange(0, 4000), random.randrange(1, 4000),
                                             sx16(random.getrandbits(16))]),
                   art=random.choice([random.randrange(0, 8), random.randrange(-5, 12), i32(random.getrandbits(32))]),
                   missions=[random.choice([9, 12, 0, 1, random.randrange(-128, 128)]) for _ in range(n)],
                   junk=random.random() < 0.8)
