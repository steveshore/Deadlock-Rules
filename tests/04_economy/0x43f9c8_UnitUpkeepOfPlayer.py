# Formula of 0x43f9c8 UnitUpkeepOfPlayer, from rewrite\pseudocode\04_economy\0x43f9c8_UnitUpkeepOfPlayer.md
# Stubbed on both sides: 0x442be2 UnitOrderListBuild (it sorts the 560 record numbers by serial number with the
# C runtime's QuickSort 0x464ab4; the stub writes nothing, so the order list is the case's own, and the call is
# compared). The order list entries the case does not set are 0 (record 0).
ADDRESS = 0x43f9c8
KEEP = 30
STUBS = {0x442be2: 0}
ORDER_LIST = 0x4de8e8                   # i32 x 560 record numbers
UNITS = 0x56545e                        # unit records of 0x5c bytes
UPKEEP = 0x49854e                       # i8, unit table (0x498540 + 24 x type) byte 14


def formula(m, player):
    upkeep = 0                                                       # 0x43f9d0
    m.call(0x442be2, site=0x43f9d2)                                  # 0x43f9d2 (stubbed)
    index = 0                                                        # 0x43f9d7
    while True:
        unit = u32(UNITS + i32(m.i32(ORDER_LIST + index * 4) * 0x5c))    # 0x43f9d9-0x43f9e1
        if player == m.i8(unit + 8):                                 # 0x43f9e7-0x43f9ed
            upkeep = i32(upkeep + m.i8(UPKEEP + m.i8(unit + 6) * 24))    # 0x43f9ef-0x43f9fe
        index = index + 1                                            # 0x43fa00
        if not index < 560:                                          # 0x43fa01-0x43fa06
            break
    return upkeep                                                    # 0x43fa08


def unit_globals(units):
    """units: {record number: (owner, type)}"""
    out = []
    for number, (owner, type_) in units.items():
        out.append([UNITS + number * 0x5c + 6, 'i8', type_])
        out.append([UNITS + number * 0x5c + 8, 'i8', owner])
    return out


def case(random, player, units, order):
    """order: {position: record number}"""
    globals_ = unit_globals(units) + [[ORDER_LIST + 4 * k, 'i32', n] for k, n in order.items()]
    return {'arguments': {'player': player}, 'globals': globals_}


def world(random, player, count):
    numbers = random.sample(range(1, 560), count)
    units = {n: (random.choice([player, player, random.randrange(-1, 7)]),
                 random.choice([random.randrange(1, 40), random.randrange(-128, 128)])) for n in numbers}
    units[0] = (random.choice([-1, 7, player]), random.choice([0, 0, random.randrange(1, 40)]))
    positions = random.sample(range(560), count)
    order = {p: n for p, n in zip(positions, numbers)}
    return units, order


def cases(random, runs):
    c = case(random, 0, {}, {})
    c['note'] = 'nothing set: player 0 owns record 0 of type 0, 560 times'
    yield c
    c = case(random, 0, {0: (0, 5)}, {})
    c['note'] = 'record 0 of player 0, type 5, counted 560 times'
    yield c
    c = case(random, 3, {0: (-1, 0), 10: (3, 5), 11: (3, 20), 12: (2, 5)}, {0: 10, 1: 11, 2: 12, 559: 10})
    c['note'] = 'record 10 listed twice, so counted twice'
    yield c
    for player in (-1, 6, 7, 127, -128):
        c = case(random, player, {0: (-1, 0), 1: (player if -128 <= player < 128 else 0, 7)}, {5: 1})
        c['note'] = 'player %d' % player
        yield c
    c = case(random, 2, {0: (-1, 0), 1: (2, -1)}, {5: 1})
    c['note'] = 'unit type -1 (reads before the table)'
    yield c
    for _ in range(runs):
        player = random.randrange(0, 7)
        units, order = world(random, player, random.randrange(0, 12))
        yield case(random, player, units, order)
