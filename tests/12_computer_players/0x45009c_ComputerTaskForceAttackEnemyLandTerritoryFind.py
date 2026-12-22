# Formula of 0x45009c ComputerTaskForceAttackEnemyLandTerritoryFind, from
# rewrite\pseudocode\12_computer_players\0x45009c_ComputerTaskForceAttackEnemyLandTerritoryFind.md
ADDRESS = 0x45009c
KEEP = 20
TERRITORIES = 0x4f241e
COUNT = 0x47fb68
CONTINENT_LEVELS = 0x4b8f90     # continent records + 0x18, 0x14e bytes each, 4 bytes per player


def formula(m, enemy, player):
    first_found = 0                                                          # 0x4500a7
    territory = 0x4f2aec                                                     # 0x4500a9
    while territory <= u32(TERRITORIES + m.i16(COUNT) * 0x6ce):              # 0x4500e0-0x4500f5 (tested first)
        if m.u8(territory + 0x21) != 0 and m.i8(territory + 0x20) == enemy:  # 0x4500b0-0x4500bc
            continent = m.i8(territory + 0x22)                               # 0x4500be
            if m.i32(u32(CONTINENT_LEVELS + continent * 0x14e + player * 4)) >= 6:   # 0x4500c2-0x4500cf
                return territory                                             # 0x4500d3
            if first_found == 0:                                             # 0x4500d5-0x4500d9
                first_found = territory
        territory = territory + 0x6ce                                        # 0x4500db
    return first_found                                                       # 0x4500f7


def make_case(random, enemy, player, count, territories, levels):
    """territories: {n: (owner, terrain, continent)}; levels: {(continent, player): level}"""
    g = [[COUNT, 'i16', count]]
    for n, (owner, terrain, continent) in territories.items():
        a = TERRITORIES + n * 0x6ce
        g += [[a + 0x20, 'i8', owner], [a + 0x21, 'u8', terrain], [a + 0x22, 'i8', continent]]
    for (continent, p), level in levels.items():
        g.append([CONTINENT_LEVELS + continent * 0x14e + p * 4, 'i32', level])
    return {'arguments': {'enemy': enemy, 'player': player}, 'globals': g}


def cases(random, runs):
    t = {0: (3, 1, 0), 2: (3, 0, 1), 4: (3, 1, 1), 6: (3, 2, 2), 9: (4, 1, 2)}
    c = make_case(random, 3, 1, 10, t, {(1, 1): 5, (2, 1): 6})
    c['note'] = 'territory 0 is not looked at; the first land one (4) is kept, 6 is on a level-6 continent'
    yield c
    c = make_case(random, 3, 1, 10, t, {(1, 1): 5, (2, 1): 5})
    c['note'] = 'no level 6: the first enemy land territory'
    yield c
    c = make_case(random, 3, 1, 5, t, {(2, 1): 7})
    c['note'] = 'the count ends the walk before territory 6'
    yield c
    c = make_case(random, 5, 1, 10, t, {})
    c['note'] = 'the enemy holds no land: 0'
    yield c
    c = make_case(random, 3, 1, 0, t, {})
    c['note'] = 'territory count 0: no record walked'
    yield c
    for _ in range(runs):
        enemy, player = random.randrange(7), random.randrange(7)
        territories = {n: (random.choice([enemy, enemy, -1, random.randrange(7)]), random.choice([0, 1, 1, 2]),
                           random.randrange(-1, 6)) for n in random.sample(range(112), random.randrange(1, 12))}
        levels = {(c_, p): random.randrange(0, 8) for c_ in range(-1, 6) for p in (player, random.randrange(7))}
        yield make_case(random, enemy, player, random.choice([111, random.randrange(112)]), territories, levels)
