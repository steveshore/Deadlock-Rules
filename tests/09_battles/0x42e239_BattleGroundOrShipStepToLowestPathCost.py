# Formula of 0x42e239 BattleGroundOrShipStepToLowestPathCost, from
# rewrite\pseudocode\09_battles\0x42e239_BattleGroundOrShipStepToLowestPathCost.md
# AircraftFlightStepTowardCell 0x42e049 runs as the exe's own code and as its formula file.
ADDRESS = 0x42e239
KEEP = 40
MOVEMENT_TYPE = 0x4d186c        # u32, movement type of the unit acting
SHIP_DX = 0x4790c6              # i8, 13 headings x 3 choices x (dx, dy)
SHIP_DY = 0x4790c7
STRIP = 0x478f4c                # u8, approach strip table (18 rows of 9 bytes, columns 18 to 26)
COST_MAP = 0x4d1498             # u16, 18 rows of 27 words
BATTLE = 0x4d10c4
BATTLE_UNIT_SIZE = 0x38


def formula(m, unit):
    best_cost = 0x8000                                                       # 0x42e245
    best_column = best_row = None                                            # locals [ebp-4], [ebp-8]
    if m.u32(MOVEMENT_TYPE) == 2:                                            # 0x42e24a-0x42e251
        choice = 0                                                           # 0x42e257
        while True:
            candidate_column = m.i8(SHIP_DX + m.u8(unit + 0x1d) * 6 + choice * 2) + m.i8(unit + 0x19)   # 0x42e259-0x42e270
            candidate_row = m.i8(SHIP_DY + m.u8(unit + 0x1d) * 6 + choice * 2) + m.i8(unit + 0x1a)      # 0x42e272-0x42e28b
            if u32(candidate_row) >= 18:                                     # 0x42e28e-0x42e292
                on_field = 0                                                 # 0x42e294-0x42e296
            elif u32(candidate_column) < 18:                                 # 0x42e298-0x42e29b
                on_field = 1                                                 # 0x42e29d-0x42e29f
            elif u32(candidate_column) >= 27:                                # 0x42e2a1-0x42e2a4
                on_field = 0                                                 # 0x42e2a6-0x42e2a8
            else:
                on_field = m.u8(u32(STRIP + candidate_row * 9 + candidate_column - 18))   # 0x42e2aa-0x42e2b6
            if on_field != 0:                                                # 0x42e2ba-0x42e2bc
                cost = m.u16(u32(COST_MAP + candidate_row * 54 + candidate_column * 2))   # 0x42e2be-0x42e2ce
                if cost < best_cost:                                         # 0x42e2d2-0x42e2d4
                    best_cost = cost                                         # 0x42e2d6
                    best_column = candidate_column                           # 0x42e2d8
                    best_row = candidate_row                                 # 0x42e2db-0x42e2de
            choice = choice + 1                                              # 0x42e2e1
            if not choice < 3:                                               # 0x42e2e2-0x42e2e5
                break
        if best_cost >= 0x8000:                                              # 0x42e2eb-0x42e2f1
            m.call(0x42e049, unit, 9, 9, site=0x42e2fc)                      # AircraftFlightStepTowardCell 0x42e2f7-0x42e2fc
            return None                                                      # 0x42e301
    else:
        scan_row = m.i8(unit + 0x1a) - 1                                     # 0x42e306-0x42e30b
        while scan_row <= m.i8(unit + 0x1a) + 1:                             # 0x42e378-0x42e37f
            scan_column = m.i8(unit + 0x19) - 1                              # 0x42e30d-0x42e312
            while scan_column <= m.i8(unit + 0x19) + 1:                      # 0x42e36e-0x42e375
                if u32(scan_row) >= 18:                                      # 0x42e314-0x42e317
                    neighbour_on_field = 0                                   # 0x42e319-0x42e31b
                elif u32(scan_column) < 18:                                  # 0x42e31d-0x42e320
                    neighbour_on_field = 1                                   # 0x42e322-0x42e324
                elif u32(scan_column) >= 27:                                 # 0x42e326-0x42e329
                    neighbour_on_field = 0                                   # 0x42e32b-0x42e32d
                else:
                    neighbour_on_field = m.u8(u32(STRIP + scan_row * 9 + scan_column - 18))   # 0x42e32f-0x42e338
                if neighbour_on_field != 0:                                  # 0x42e33c-0x42e33e
                    if scan_column != m.i8(unit + 0x19) or scan_row != m.i8(unit + 0x1a):   # 0x42e340-0x42e34e
                        neighbour_cost = m.u16(u32(COST_MAP + scan_row * 54 + scan_column * 2))   # 0x42e350-0x42e35d
                        if neighbour_cost < best_cost:                       # 0x42e361-0x42e363
                            best_cost = neighbour_cost                       # 0x42e365
                            best_column = scan_column                        # 0x42e367
                            best_row = scan_row                              # 0x42e36a
                scan_column = scan_column + 1                                # 0x42e36d
            scan_row = scan_row + 1                                          # 0x42e377
    if best_cost < 0x8000:                                                   # 0x42e381-0x42e387
        m.set_u8(unit + 0x1d, 0)                                             # 0x42e389
        if m.i8(unit + 0x1a) > best_row:                                     # 0x42e38d-0x42e394
            m.set_u8(unit + 0x1d, m.u8(unit + 0x1d) | 1)                     # 0x42e396-0x42e39a
        elif m.i8(unit + 0x1a) < best_row:                                   # 0x42e39c-0x42e3a3
            m.set_u8(unit + 0x1d, m.u8(unit + 0x1d) | 4)                     # 0x42e3a5
        if m.i8(unit + 0x19) > best_column:                                  # 0x42e3a9-0x42e3b0
            m.set_u8(unit + 0x1d, m.u8(unit + 0x1d) | 8)                     # 0x42e3b2-0x42e3b6
        elif m.i8(unit + 0x19) < best_column:                                # 0x42e3b8-0x42e3bf
            m.set_u8(unit + 0x1d, m.u8(unit + 0x1d) | 2)                     # 0x42e3c1
        m.set_u8(unit + 0x19, best_column & 0xff)                            # 0x42e3c5-0x42e3c8
        m.set_u8(unit + 0x1a, best_row & 0xff)                               # 0x42e3cb-0x42e3ce
    return None                                                              # 0x42e3d1-0x42e3d7


HEADINGS = (1, 2, 4, 8, 3, 6, 12, 9)


def case(random, movement, column, row, heading, costs, unit_type=12):
    """costs: {(column, row): u16 cost} for cells of the grid (others keep the exe's initial 0)."""
    g = [[MOVEMENT_TYPE, 'u32', movement], [BATTLE, 'ptr', {'record': 'battle'}]]
    for (x, y), value in sorted(costs.items()):
        if 0 <= x < 27 and 0 <= y < 18:
            g.append([COST_MAP + y * 54 + x * 2, 'u16', value])
    return {'arguments': {'unit': {'record': 'unit'}},
            'globals': g,
            'records': {'battle': {'size': 0x68, 'fields': []},
                        'unit': {'size': BATTLE_UNIT_SIZE, 'fields': [
                            [0x4, 'u32', unit_type], [0x17, 'u8', 1], [0x19, 'u8', column & 0xff],
                            [0x1a, 'u8', row & 0xff], [0x1d, 'u8', heading]]}}}


def around(column, row, value):
    return {(column + dx, row + dy): value for dx in (-1, 0, 1) for dy in (-1, 0, 1)}


def cases(random, runs):
    # ground: ties, the first in scan order wins
    c = case(random, 1, 10, 10, 2, around(10, 10, 5), unit_type=1)
    c['note'] = 'ground, all 9 cells cost 5: the north-west cell (first) is taken'
    yield c
    for (dx, dy) in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 0)):
        costs = around(10, 10, 100)
        costs[(10 + dx, 10 + dy)] = 7
        c = case(random, 1, 10, 10, 2, costs, unit_type=1)
        c['note'] = 'ground, the lowest cost at (%d, %d) from the unit' % (dx, dy)
        yield c
    c = case(random, 1, 10, 10, 6, around(10, 10, 0x8000), unit_type=1)
    c['note'] = 'ground, no cell below 0x8000: stays, heading unchanged'
    yield c
    c = case(random, 1, 10, 10, 6, {**around(10, 10, 0x8000), (11, 11): 0x7fff}, unit_type=1)
    c['note'] = 'ground, one cell 0x7fff'
    yield c
    c = case(random, 1, 10, 10, 6, {**around(10, 10, 0xffff), (9, 9): 0x8001}, unit_type=1)
    c['note'] = 'ground, costs 0xffff and 0x8001: none taken'
    yield c
    for column, row, note in ((0, 0, 'corner (0, 0)'), (17, 17, 'corner (17, 17)'), (26, 9, 'column 26'),
                              (19, 1, 'column 19 row 1 (strip edges)'), (-1, 5, 'column -1'), (5, 18, 'row 18'),
                              (127, 127, 'cell (127, 127)')):
        c = case(random, 1, column, row, 2, {k: random.randrange(1, 60) for k in around(column, row, 0)}, unit_type=1)
        c['note'] = 'ground at ' + note
        yield c
    # ships: the 3 cells ahead
    for heading in range(13):
        c = case(random, 2, 10, 10, heading, {k: random.randrange(1, 9) for k in around(10, 10, 0)})
        c['note'] = 'ship heading %d, random costs around' % heading
        yield c
    c = case(random, 2, 10, 10, 2, around(10, 10, 0x8000))
    c['note'] = 'ship, no cell ahead: steers like an aircraft toward (9, 9)'
    yield c
    c = case(random, 2, 26, 9, 2, around(26, 9, 3))
    c['note'] = 'ship at the east edge heading east: steers toward (9, 9)'
    yield c
    c = case(random, 2, 10, 10, 0, around(10, 10, 3))
    c['note'] = 'ship with heading 0: its own cell three times'
    yield c
    c = case(random, 3, 10, 10, 2, around(10, 10, 4), unit_type=9)
    c['note'] = 'movement type 3 takes the ground scan'
    yield c
    for _ in range(runs):
        movement = random.choice([1, 1, 2, 2, 3, 0])
        column = random.choice([random.randrange(27), random.randrange(27), random.randrange(-1, 28)])
        row = random.choice([random.randrange(18), random.randrange(18), random.randrange(-1, 19)])
        costs = {}
        for k in around(column, row, 0):
            costs[k] = random.choice([0x8000, random.randrange(0, 30), random.randrange(0, 30), random.randrange(0x10000)])
        heading = random.choice(HEADINGS + (0, random.randrange(13)))
        yield case(random, movement, column, row, heading, costs, unit_type=random.randrange(25))
