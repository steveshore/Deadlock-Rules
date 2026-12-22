# Formula of 0x419d6a ComputerPlayerResearchBuildingsShutDown, from
# rewrite\pseudocode\12_computer_players\0x419d6a_ComputerPlayerResearchBuildingsShutDown.md
# Stubbed on both sides (calls and arguments compared): SendBuildingSettings 0x445d30 (a send routine,
# answer 0). Buildings are records of the exe's table (0x521e3e to 0x56545e, 0x114 bytes each).
ADDRESS = 0x419d6a
KEEP = 30
STUBS = {0x445d30: 0}
BUILDINGS = 0x521e3e
BUILDINGS_END = 0x56545e
BUILDING_SIZE = 0x114
TERRITORIES = 0x4f241e
PLAYER_RESEARCH = 0x4ed546              # player records + 0x3a, 0x25e bytes each


def formula(m, player):
    lab_shut_down = 0                                                        # 0x419d73
    building = BUILDINGS                                                     # 0x419d75
    while building < BUILDINGS_END:                                          # 0x419d7a, 0x419e0e-0x419e14
        if building != 0:                                                    # 0x419d7f-0x419d81
            if m.i8(building + 0xe) == 4:                                    # 0x419d87-0x419d8e
                territory_offset = i32(m.i16(building + 0x8) * 0x6ce)
                if m.i8(u32(0x4f243e + territory_offset)) == player:         # 0x419d90-0x419da4
                    if m.u16(building + 0x14) == 0:                          # 0x419da6-0x419dab
                        if (m.u8(building + 0x18) == 0 or m.u8(u32(PLAYER_RESEARCH + i32(player * 0x25e))) == 0
                                or (m.i8(u32(0x4f2453 + territory_offset)) < 50 and lab_shut_down == 0)):   # 0x419dad-0x419ddc
                            if m.i8(building + 0x5) == 5:                    # 0x419dde-0x419de5
                                lab_shut_down = 1                            # 0x419de7
                                m.set_u16(building + 0x2, m.u16(building + 0x2) & 0xfffb)   # 0x419dec
                                m.call(0x445d30, u32(TERRITORIES + i32(m.i16(building + 0x8) * 0x6ce)), building,
                                       site=0x419e03)                        # SendBuildingSettings
        building = building + BUILDING_SIZE                                  # 0x419e08
    return None


def case(random, player, buildings, territories, research):
    """buildings: {record: (flags, family, territory, minister, labor left, workers)};
    territories: {number: (owner, energy)}; research: the player's technology being researched (+0x3a)."""
    g = [[PLAYER_RESEARCH + 0x25e * player, 'u8', research]]
    for n, (flags, family, territory, minister, labor, workers) in buildings.items():
        b = BUILDINGS + BUILDING_SIZE * n
        g += [[b + 0x2, 'u16', flags], [b + 0x5, 'i8', family], [b + 0x8, 'i16', territory],
              [b + 0xe, 'i8', minister], [b + 0x14, 'u16', labor], [b + 0x18, 'u8', workers]]
    for t, (owner, energy) in territories.items():
        g += [[TERRITORIES + 0x6ce * t + 0x20, 'i8', owner], [TERRITORIES + 0x6ce * t + 0x35, 'i8', energy]]
    return {'arguments': {'player': player}, 'globals': g}


def cases(random, runs):
    c = case(random, 2, {}, {}, 0)
    c['note'] = 'no Technology buildings'
    yield c
    labs = {0: (0xffff, 5, 3, 4, 0, 2), 500: (0x0004, 5, 3, 4, 0, 2), 999: (0x0005, 5, 3, 4, 0, 2)}
    for energy in (49, 50, -1, 100):
        c = case(random, 2, labs, {3: (2, energy)}, 7)
        c['note'] = 'three labs with workers, research on, energy %d: under 50 only the first shuts down' % energy
        yield c
    c = case(random, 2, labs, {3: (2, 80)}, 0)
    c['note'] = 'no technology researched: every lab shut down'
    yield c
    c = case(random, 2, {0: (0xffff, 5, 3, 4, 0, 0), 1: (0xffff, 5, 3, 4, 0, 0)}, {3: (2, 80)}, 7)
    c['note'] = 'labs without workers: each shut down'
    yield c
    c = case(random, 2, {0: (0xffff, 5, 3, 4, 1, 0), 1: (0xffff, 5, 3, 3, 0, 0), 2: (0xffff, 4, 3, 4, 0, 0)},
             {3: (2, 10)}, 0)
    c['note'] = 'unfinished lab, a lab of another minister, a Technology building of family 4: kept'
    yield c
    c = case(random, 2, {0: (0xffff, 5, 4, 4, 0, 0)}, {4: (3, 10)}, 0)
    c['note'] = 'a lab in another player\'s territory: kept'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        territories = {t: (random.choice([player, player, random.randrange(-1, 7)]), random.choice([0, 49, 50, 100, random.randrange(-128, 128)]))
                       for t in range(1, 10)}
        buildings = {}
        for n in random.sample(range(1000), random.randrange(0, 12)):
            buildings[n] = (random.getrandbits(16), random.choice([5, 5, 4, random.randrange(-1, 16)]), random.randrange(1, 10),
                            random.choice([4, 4, random.randrange(-1, 7)]), random.choice([0, 0, random.getrandbits(16)]),
                            random.choice([0, 1, 3]))
        yield case(random, player, buildings, territories, random.choice([0, random.randrange(1, 40)]))
