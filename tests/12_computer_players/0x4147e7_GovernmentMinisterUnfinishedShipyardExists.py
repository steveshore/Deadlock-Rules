# Formula of 0x4147e7 GovernmentMinisterUnfinishedShipyardExists, from
# rewrite\pseudocode\12_computer_players\0x4147e7_GovernmentMinisterUnfinishedShipyardExists.md
# No callees. The cases set a few building records (0x521e3e + 0x114 x index) and territory owners.
ADDRESS = 0x4147e7
KEEP = 30

BUILDINGS, BUILDING_SIZE, BUILDINGS_END = 0x521e3e, 0x114, 0x56545e
TERRITORY_OWNER = 0x4f243e              # i8, territory records 0x4f241e + 0x6ce x number, + 0x20


def formula(m, player):
    building = BUILDINGS                                                     # 0x4147ed
    while building < BUILDINGS_END:                                          # 0x41482f-0x414834 (unsigned)
        if (m.i8(building + 0x4) == 23 and m.u16(building + 0x14) != 0
                and m.i8(building + 0xe) == 2):                              # 0x4147f4-0x41480b
            owner = m.i8(u32(TERRITORY_OWNER + m.i16(building + 0x8) * 0x6ce))   # 0x41480d-0x414817
            if player == owner:                                              # 0x41481f-0x414821
                return 1                                                     # 0x414823
        building = building + BUILDING_SIZE                                  # 0x41482a
    return 0                                                                 # 0x414836


# ---------------------------------------------------------------- cases

def building_globals(index, type, territory, labor, minister):
    b = BUILDINGS + BUILDING_SIZE * index
    return [[b + 0x4, 'i8', type], [b + 0x8, 'i16', territory], [b + 0x14, 'u16', labor], [b + 0xe, 'i8', minister]]


def case(player, buildings, owners):
    """buildings: (index, type, territory, labor, minister); owners: {territory: owner}."""
    g = []
    for b in buildings:
        g += building_globals(*b)
    for t, o in owners.items():
        g.append([TERRITORY_OWNER + 0x6ce * t, 'i8', o])
    return {'arguments': {'player': player}, 'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(3, [], {}), 'no buildings: 0')
    yield noted(case(3, [(5, 23, 4, 10, 2)], {4: 3}), 'an unfinished Government Shipyard in an own territory: 1')
    yield noted(case(3, [(999, 23, 4, 1, 2)], {4: 3}), 'in the last building record (999): 1')
    yield noted(case(3, [(0, 23, 4, 0xffff, 2)], {4: 3}), 'in the first record, labor 0xffff: 1')
    yield noted(case(3, [(5, 23, 4, 0, 2)], {4: 3}), 'a finished Shipyard: 0')
    yield noted(case(3, [(5, 23, 4, 10, 3)], {4: 3}), 'owned by minister 3: 0')
    yield noted(case(3, [(5, 22, 4, 10, 2)], {4: 3}), 'type 22: 0')
    yield noted(case(3, [(5, 23, 4, 10, 2)], {4: 2}), 'another player\'s territory: 0')
    yield noted(case(0, [(5, 23, 0, 10, 2)], {}), 'player 0, territory 0 (owner byte 0 by default): 1')
    yield noted(case(-1, [(5, 23, 6, 10, 2)], {6: -1}), 'player -1, territory owner -1: 1')
    yield noted(case(2, [(5, 23, -1, 10, 2)], {-1: 2}), 'territory -1 (signed): the owner byte before the table, 2: 1')
    for _ in range(runs):
        player = random.randrange(7)
        buildings = []
        owners = {}
        for _ in range(random.randrange(0, 5)):
            t = random.randrange(1, 40)
            owners[t] = random.choice([player, player, -1, random.randrange(7)])
            buildings.append((random.randrange(1000), random.choice([23, 23, 22, random.randrange(1, 35)]), t,
                              random.choice([0, 1, 50, 0xffff]), random.choice([2, 2, 0, 5])))
        yield case(player, buildings, owners)
