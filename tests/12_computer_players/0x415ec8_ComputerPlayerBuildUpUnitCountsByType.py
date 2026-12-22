# Formula of 0x415ec8 ComputerPlayerBuildUpUnitCountsByType, from
# rewrite\pseudocode\12_computer_players\0x415ec8_ComputerPlayerBuildUpUnitCountsByType.md
# The C runtime memset 0x45f34c runs as the exe's code and as its formula file. The unit table's class bytes
# (0x49854b + 24 x type) are the exe's own.
ADDRESS = 0x415ec8
KEEP = 30

UNIT_CLASS = 0x49854b                   # u8, unit table byte 11 (24-byte records by unit type)
UNITS, UNIT_SIZE, UNITS_END = 0x56545e, 0x5c, 0x571d9e
BUILDINGS, BUILDING_SIZE, BUILDINGS_END = 0x521e3e, 0x114, 0x56545e
TERRITORY_OWNER = 0x4f243e              # i8, territory records 0x4f241e + 0x6ce x number, + 0x20
OWNED, QUEUED = 0x4b552c, 0x4b561c


def formula(m, player):
    owned_counts = OWNED                                                     # 0x415ece
    m.call(0x45f34c, owned_counts, 0, 0x64, site=0x415ed8)                   # 0x415ed3-0x415edd
    m.call(0x45f34c, QUEUED, 0, 0x64, site=0x415ee9)                         # 0x415ee0-0x415eee
    unit = UNITS                                                             # 0x415ef1
    while unit < UNITS_END:                                                  # 0x415f2e-0x415f33 (unsigned)
        if m.u8(unit + 6) != 0:                                              # 0x415ef8-0x415efc
            if m.i8(unit + 8) == player:                                     # 0x415efe-0x415f05
                type = m.i8(unit + 6)                                        # 0x415f07
                while m.u8(u32(UNIT_CLASS + type * 24)) == m.u8(u32(UNIT_CLASS + m.i8(unit + 6) * 24)):   # 0x415f11-0x415f29
                    place = u32(owned_counts + type * 4)
                    m.set_u32(place, u32(m.u32(place) + 1))                  # 0x415f0d
                    type = type - 1                                          # 0x415f10
        unit = unit + UNIT_SIZE                                              # 0x415f2b
    building = BUILDINGS                                                     # 0x415f35
    while building < BUILDINGS_END:                                          # 0x415f95-0x415f9b (unsigned)
        if m.u8(building + 4) != 0:                                          # 0x415f3c-0x415f40
            owner = m.i8(u32(TERRITORY_OWNER + m.i16(building + 8) * 0x6ce))     # 0x415f42-0x415f4c
            if owner == player:                                              # 0x415f54-0x415f57
                place_index = 0                                              # 0x415f59
                while True:
                    if m.u8(building + 0x23 + place_index) != 0:             # 0x415f5b-0x415f60
                        queued_type = m.i8(building + 0x23 + place_index)    # 0x415f62
                        counted_type = queued_type                           # 0x415f67
                        while m.u8(u32(UNIT_CLASS + counted_type * 24)) == m.u8(u32(UNIT_CLASS + queued_type * 24)):   # 0x415f73-0x415f87
                            place = u32(QUEUED + counted_type * 4)
                            m.set_u32(place, u32(m.u32(place) + 1))          # 0x415f6b
                            counted_type = counted_type - 1                  # 0x415f72
                    place_index = place_index + 1                            # 0x415f89
                    if not place_index < 4:                                  # 0x415f8a-0x415f8d
                        break
        building = building + BUILDING_SIZE                                  # 0x415f8f
    return None


# ---------------------------------------------------------------- cases

CLASS = [0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 5, 5, 6, 9, 9, 9, 10, 10, 10, 1, 7, 8, 0]   # the exe's (notes only)


def case(random, player, units, buildings, owners, junk_counts=True):
    """units: (index, type, owner); buildings: (index, territory, [4 queue types]); owners: {territory: owner}."""
    g = []
    for index, type, owner in units:
        u = UNITS + UNIT_SIZE * index
        g += [[u + 6, 'i8', type], [u + 8, 'i8', owner]]
    for index, territory, queue in buildings:
        b = BUILDINGS + BUILDING_SIZE * index
        g += [[b + 4, 'i8', random.randrange(1, 35)], [b + 8, 'i16', territory]]
        g += [[b + 0x23 + k, 'i8', q] for k, q in enumerate(queue)]
    for t, o in owners.items():
        g.append([TERRITORY_OWNER + 0x6ce * t, 'i8', o])
    if junk_counts:
        g += [[OWNED + 4 * k, 'u32', random.getrandbits(32)] for k in range(0, 25, 4)]
        g += [[QUEUED + 4 * k, 'u32', random.getrandbits(32)] for k in range(1, 25, 5)]
    return {'arguments': {'player': player}, 'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(random, 2, [], [], {}), 'no units or buildings: both tables cleared')
    yield noted(case(random, 2, [(0, 4, 2)], [], {}), 'unit record 0, type 4 (class 1): counts for 4, 3, 2 and 1')
    yield noted(case(random, 2, [(559, 22, 2)], [], {}), 'the last unit record, type 22 (class 1, 21 is class 10): only 22')
    yield noted(case(random, 2, [(5, 24, 2), (6, 24, 3)], [], {}), 'type 24 of the player and of player 3')
    yield noted(case(random, 2, [(5, 8, 2)], [], {}), 'type 8 (class 2): counts for 8 to 5')
    yield noted(case(random, -1, [(5, 1, -1)], [], {}), 'player -1, owner -1')
    yield noted(case(random, 2, [], [(3, 5, [4, 0, 0, 0])], {5: 2}), 'a queued type 4 in place 0: queued 4 to 1')
    yield noted(case(random, 2, [], [(3, 5, [0, 0, 0, 13])], {5: 2}), 'a queued type 13 in place 3 (13 is class 5, 12 is class 4): only 13')
    yield noted(case(random, 2, [], [(3, 5, [9, 9, 11, 1])], {5: 2}), 'four queued units in one building')
    yield noted(case(random, 2, [], [(3, 5, [9, 0, 0, 0])], {5: 3}), 'a queue in another player\'s territory: not counted')
    yield noted(case(random, 0, [], [(999, 0, [16, 0, 0, 0])], {}), 'player 0, territory 0, the last building record')
    for _ in range(runs):
        player = random.randrange(7)
        units = [(random.randrange(560), random.randrange(1, 25), random.choice([player, player, random.randrange(7)]))
                 for _ in range(random.randrange(0, 10))]
        owners, buildings = {}, []
        for _ in range(random.randrange(0, 6)):
            t = random.randrange(1, 60)
            owners.setdefault(t, random.choice([player, player, -1, random.randrange(7)]))
            buildings.append((random.randrange(1000), t, [random.choice([0, 0, random.randrange(1, 25)]) for _ in range(4)]))
        yield case(random, player, units, buildings, owners, junk_counts=random.random() < 0.5)
