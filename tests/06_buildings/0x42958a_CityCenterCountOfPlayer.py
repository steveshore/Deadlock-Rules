# Formula of 0x42958a CityCenterCountOfPlayer, from
# rewrite\pseudocode\06_buildings\0x42958a_CityCenterCountOfPlayer.md
ADDRESS = 0x42958a
KEEP = 40
BUILDINGS = 0x521e3e                    # 1,000 building records of 0x114 bytes: + 0x4 i8 type, + 0x8 i16 territory
BUILDINGS_END = 0x56545e
TERRITORY_OWNER = 0x4f243e              # i8, territory records (0x6ce bytes from 0x4f241e) + 0x20


def formula(m, player):
    count = 0                                                        # 0x429591
    building = BUILDINGS                                             # 0x429593
    while building < BUILDINGS_END:                                  # 0x429598, 0x4295bf-0x4295c4 (unsigned)
        if m.i8(building + 0x4) == 33:                               # 0x42959a-0x4295a1
            owner = m.i8(TERRITORY_OWNER + m.i16(building + 0x8) * 0x6ce)    # 0x4295a3-0x4295ad
            if player == owner:                                      # 0x4295b5-0x4295b9
                count = count + 1
        building = building + 0x114                                  # 0x4295ba
    return count                                                     # 0x4295c6


def world(random, centers, others, territories=40):
    """Globals for a set of building records and territory owners: `centers` City Centers and `others`
    buildings of other types (some of them under type numbers whose low byte is 33)."""
    out = []
    owners = {t: random.choice([-1, 0, 1, 2, 3, 4, 5, 6, random.randrange(-128, 128)]) for t in range(territories)}
    for t, owner in owners.items():
        out.append([TERRITORY_OWNER + t * 0x6ce, 'i8', owner])
    slots = random.sample(range(1000), centers + others)
    for k, slot in enumerate(slots):
        if k < centers:
            out.append([BUILDINGS + slot * 0x114 + 0x4, 'i8', 33])
        elif random.random() < 0.2:
            out.append([BUILDINGS + slot * 0x114 + 0x4, 'u16', 33 + 256])    # the byte at + 0x4 is 33, the next one 1
        else:
            out.append([BUILDINGS + slot * 0x114 + 0x4, 'i8', random.choice([1, 2, 32, 34, 35, -33, random.randrange(-128, 128)])])
        out.append([BUILDINGS + slot * 0x114 + 0x8, 'i16', random.choice([random.randrange(territories), -1, territories + 5])])
    return out


def cases(random, runs):
    yield {'note': 'no buildings at all (every record free): player 0', 'arguments': {'player': 0}}
    for player in (0, 1, 6, -1, 7, 127, -128, 128, -129):
        yield {'note': 'twelve City Centers, player %d' % player, 'arguments': {'player': player},
               'globals': world(random, 12, 10)}
    yield {'note': 'the first and the last record are City Centers of territory 0, owner 0',
           'arguments': {'player': 0},
           'globals': [[BUILDINGS + 0x4, 'i8', 33], [BUILDINGS + 999 * 0x114 + 0x4, 'i8', 33],
                       [BUILDINGS + 999 * 0x114 + 0x8, 'i16', 0]]}
    yield {'note': 'a City Center of territory -1 (the record before territory 0)', 'arguments': {'player': 3},
           'globals': [[BUILDINGS + 7 * 0x114 + 0x4, 'i8', 33], [BUILDINGS + 7 * 0x114 + 0x8, 'i16', -1],
                       [TERRITORY_OWNER - 0x6ce, 'i8', 3]]}
    for _ in range(runs):
        yield {'arguments': {'player': random.choice([random.randrange(-1, 8), random.randrange(-128, 128)])},
               'globals': world(random, random.randrange(0, 30), random.randrange(0, 30))}
