# Formula of 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign, from
# rewrite\pseudocode\12_computer_players\0x413b08_ComputerPlayerBuildingsWithoutMinisterAssign.md
# No callees; nothing is stubbed. Buildings are records of the exe's table (0x521e3e, 0x114 bytes each);
# only records 0 to 34 are seen.
ADDRESS = 0x413b08
KEEP = 30
BUILDINGS = 0x521e3e
BUILDING_SIZE = 0x114
TERRITORY_OWNER = 0x4f243e              # territory records 0x4f241e + 0x20, 0x6ce bytes each
# family -> minister, from the index table 0x413b50 and the jump table 0x413b5f
MINISTER_OF_FAMILY = {6: 5, 13: 5, 1: 3, 2: 3, 3: 3, 4: 1, 7: 1, 8: 1, 9: 1, 10: 1, 12: 1, 5: 4, 11: 4}


def formula(m, player):
    building = BUILDINGS                                                     # 0x413b0e
    while building < 0x5243fa:                                               # 0x413b13, 0x413b9f-0x413ba4
        if (m.u8(building + 0x4) != 0
                and player == m.i8(u32(TERRITORY_OWNER + i32(m.i16(building + 0x8) * 0x6ce)))
                and m.u8(building + 0xe) == 0):                              # 0x413b18-0x413b38
            family = m.i8(building + 0x5)                                    # 0x413b3a
            if u32(family) <= 14:                                            # 0x413b3e-0x413b41
                minister = MINISTER_OF_FAMILY.get(family)                    # 0x413b43-0x413b89
                if minister is not None:
                    m.set_u8(building + 0xe, minister)
            if m.i8(building + 0x4) == 33:                                   # 0x413b8d-0x413b96
                m.set_u8(building + 0xe, 1)
        building = building + BUILDING_SIZE                                  # 0x413b9a
    return None


def case(random, player, buildings, owners):
    """buildings: {record number: (type, family, territory, minister)}; owners: {territory: owner}."""
    g = []
    for n, (type_, family, territory, minister) in buildings.items():
        b = BUILDINGS + BUILDING_SIZE * n
        g += [[b + 0x4, 'i8', type_], [b + 0x5, 'i8', family], [b + 0x8, 'i16', territory], [b + 0xe, 'u8', minister]]
    for t, owner in owners.items():
        g.append([TERRITORY_OWNER + 0x6ce * t, 'i8', owner])
    return {'arguments': {'player': player}, 'globals': g}


def cases(random, runs):
    c = case(random, 0, {}, {})
    c['note'] = 'no buildings in use'
    yield c
    c = case(random, 3, {n: (10 + n, n, 5, 0) for n in range(16)}, {5: 3})
    c['note'] = 'families 0 to 15 in the player\'s territory'
    yield c
    c = case(random, 3, {n: (10 + n, n, 5, 2) for n in range(16)}, {5: 3})
    c['note'] = 'every building already has a minister: kept'
    yield c
    c = case(random, 3, {0: (33, 9, 5, 0), 1: (33, 0, 5, 0), 2: (33, 14, 5, 0), 3: (33, 5, 5, 0)}, {5: 3})
    c['note'] = 'City Center type 33: War whatever the family'
    yield c
    c = case(random, 3, {0: (12, 2, 5, 0), 34: (12, 2, 5, 0), 35: (12, 2, 5, 0)}, {5: 3})
    c['note'] = 'records 0 and 34 seen, record 35 not'
    yield c
    c = case(random, 3, {0: (12, 2, 5, 0), 1: (12, 2, 6, 0)}, {5: 2, 6: 3})
    c['note'] = 'a building in another player\'s territory: kept'
    yield c
    c = case(random, 3, {0: (12, -1, 5, 0), 1: (-5, 15, 5, 0), 2: (12, 127, 5, 0)}, {5: 3})
    c['note'] = 'family -1, 15, 127 (above 14 unsigned) and type -5'
    yield c
    c = case(random, -1, {0: (12, 2, 0, 0)}, {})
    c['note'] = 'player -1, the building in territory 0 (owner byte as in the image): kept'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        owners = {t: random.choice([player, player, random.randrange(-1, 7)]) for t in range(1, 12)}
        buildings = {}
        for n in random.sample(range(36), random.randrange(0, 20)):
            buildings[n] = (random.choice([0, 33, random.randrange(1, 60)]), random.choice(list(range(-1, 16))),
                            random.randrange(0, 12), random.choice([0, 0, 0, random.randrange(1, 7)]))
        yield case(random, player, buildings, owners)
