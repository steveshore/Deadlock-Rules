# Formula of 0x415e2a ComputerPlayerBuildUpBuildingCountsByType, from
# rewrite\pseudocode\12_computer_players\0x415e2a_ComputerPlayerBuildUpBuildingCountsByType.md
# The C runtime memset 0x45f34c runs as the exe's code and as its formula file. The building table's family
# bytes (0x4979ab + 40 x type) are the exe's own.
ADDRESS = 0x415e2a
KEEP = 30

BUILDING_TABLE = 0x4979a4               # 40-byte records by building type; + 7 family
BUILDINGS, BUILDING_SIZE, BUILDINGS_END = 0x521e3e, 0x114, 0x56545e
TERRITORY_OWNER = 0x4f243e              # i8, territory records 0x4f241e + 0x6ce x number, + 0x20
FINISHED, UNDER_CONSTRUCTION = 0x4b54a0, 0x4b5590


def formula(m, player):
    building_table = BUILDING_TABLE                                          # 0x415e33
    m.call(0x45f34c, FINISHED, 0, 0x8c, site=0x415e44)                       # 0x415e38-0x415e49
    m.call(0x45f34c, UNDER_CONSTRUCTION, 0, 0x8c, site=0x415e58)             # 0x415e4c-0x415e5d
    building = BUILDINGS                                                     # 0x415e60
    while building < BUILDINGS_END:                                          # 0x415eba-0x415ebf (unsigned)
        if m.u8(building + 4) != 0:                                          # 0x415e67-0x415e6b
            owner = m.i8(u32(TERRITORY_OWNER + m.i16(building + 8) * 0x6ce))     # 0x415e6d-0x415e77
            if player == owner:                                              # 0x415e7f-0x415e81
                type = m.i8(building + 4)                                    # 0x415e83
                while (m.u8(u32(building_table + type * 40 + 7))
                       == m.u8(u32(building_table + m.i8(building + 4) * 40 + 7))):   # 0x415ea1-0x415eb3
                    if m.u16(building + 0x14) != 0:                          # 0x415e89-0x415e8e
                        place = u32(UNDER_CONSTRUCTION + type * 4)
                        m.set_u32(place, u32(m.u32(place) + 1))              # 0x415e90-0x415e97
                    else:
                        place = u32(FINISHED + type * 4)
                        m.set_u32(place, u32(m.u32(place) + 1))              # 0x415e99
                    type = type - 1                                          # 0x415ea0
        building = building + BUILDING_SIZE                                  # 0x415eb5
    return None


# ---------------------------------------------------------------- cases

FAMILY = [0, 13, 13, 13, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 6, 6, 3, 7, 7, 8, 8, 12, 14, 14, 14,
          10, 10, 9, 11, 0]             # the exe's family bytes, types 0 to 35 (for the case notes only)


def case(random, player, buildings, owners, junk_counts=True):
    """buildings: (index, type, territory, labor_left); owners: {territory: owner}."""
    g = []
    for index, type, territory, labor in buildings:
        b = BUILDINGS + BUILDING_SIZE * index
        g += [[b + 4, 'i8', type], [b + 8, 'i16', territory], [b + 0x14, 'u16', labor]]
    for t, o in owners.items():
        g.append([TERRITORY_OWNER + 0x6ce * t, 'i8', o])
    if junk_counts:     # the counts before the run: cleared by the routine
        g += [[FINISHED + 4 * k, 'u32', random.getrandbits(32)] for k in range(0, 35, 5)]
        g += [[UNDER_CONSTRUCTION + 4 * k, 'u32', random.getrandbits(32)] for k in range(2, 35, 6)]
    return {'arguments': {'player': player}, 'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(random, 2, [], {}), 'no buildings: both tables cleared')
    yield noted(case(random, 0, [(3, 4, 0, 0)], {}), 'player 0, territory 0 (owner 0 by default): a finished Farm')
    yield noted(case(random, 2, [(3, 6, 5, 0)], {5: 2}), 'type 6 (family 1) counts for 6, 5 and 4')
    yield noted(case(random, 2, [(3, 6, 5, 7)], {5: 2}), 'type 6 under construction counts for 6, 5 and 4')
    yield noted(case(random, 2, [(3, 1, 5, 0)], {5: 2}), 'type 1: type 0 is family 0, only type 1')
    yield noted(case(random, 2, [(3, 3, 5, 0)], {5: 2}), 'type 3 (family 13) counts for 3, 2 and 1')
    yield noted(case(random, 2, [(3, 22, 5, 0)], {5: 2}), 'type 22 (family 3, below it 21 of family 6): only 22')
    yield noted(case(random, 2, [(3, 34, 5, 0)], {5: 2}), 'type 34: only 34')
    yield noted(case(random, 2, [(3, 16, 5, 0), (999, 16, 5, 1)], {5: 2}),
                'type 16 finished and under construction (records 3 and 999): 13 to 16 each once in both')
    yield noted(case(random, 2, [(3, 4, 5, 0)], {5: 3}), 'another player\'s territory: not counted')
    yield noted(case(random, 2, [(3, 4, -1, 0)], {-1: 2}), 'territory -1: the owner byte before the table')
    yield noted(case(random, -1, [(3, 4, 6, 0)], {6: -1}), 'player -1 and owner -1')
    for _ in range(runs):
        player = random.randrange(7)
        owners, buildings = {}, []
        for _ in range(random.randrange(0, 12)):
            t = random.randrange(1, 60)
            owners.setdefault(t, random.choice([player, player, -1, random.randrange(7)]))
            buildings.append((random.randrange(1000), random.randrange(1, 35), t, random.choice([0, 0, 1, 300, 0xffff])))
        yield case(random, player, buildings, owners, junk_counts=random.random() < 0.5)
