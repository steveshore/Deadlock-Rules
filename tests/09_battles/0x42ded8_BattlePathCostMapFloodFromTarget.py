# Formula of 0x42ded8 BattlePathCostMapFloodFromTarget, from
# rewrite\pseudocode\09_battles\0x42ded8_BattlePathCostMapFloodFromTarget.md
# BattlePathQueueAddCell 0x42de4b, BattleCellMoveCost 0x42dd0c and BattlePathQueueTakeCell 0x42de83 run as the
# exe's own code and as their formula files.
# The exe passes the addresses of its own arguments 1 and 2 (on its stack) to 0x42de83; the formula keeps those two
# numbers at a scratch heap address (ARGUMENTS) that the exe never uses, left out of the comparison (IGNORE_WRITES).
# A caller's formula file must leave the same 8 bytes out of its comparison.
ADDRESS = 0x42ded8
KEEP = 16
ARGUMENTS = 0x203fe800          # scratch: + 0 argument 1 (column), + 4 argument 2 (row)
IGNORE_WRITES = [(ARGUMENTS, 8)]
STRIP = 0x478f4c                # u8, approach strip table (18 rows of 9 bytes, columns 18 to 26)
STEP_DX = 0x478ff0              # i32 x 4: 0, 1, 0, -1
STEP_DY = 0x479000              # i32 x 4: -1, 0, 1, 0
COST_MAP = 0x4d1498             # u16, 18 rows of 27 words
QUEUE_HEAD = 0x4d1c70
QUEUE_TAIL = 0x4d1c74
MOVEMENT_TYPE = 0x4d186c
FIELD = 0x4d10cc
COVER = 0x4d12b2
ATTACKER_MOVING = 0x478f48


def formula(m, target_column, target_row, mover_column, mover_row):
    best_to_mover = 0x8000                                                   # 0x42dee1
    fill_row = 0x11                                                          # 0x42dee8
    while True:
        word = COST_MAP + fill_row * 0x36                                    # 0x42deed-0x42def0
        fill_column = 0x1a                                                   # 0x42def6
        while True:
            m.set_u16(word, 0x8000)                                          # 0x42defb
            word = word + 2                                                  # 0x42df00
            fill_column = fill_column - 1                                    # 0x42df03
            if not fill_column >= 0:                                         # 0x42df04-0x42df06
                break
        fill_row = fill_row - 1                                              # 0x42df08
        if not fill_row >= 0:                                                # 0x42df09-0x42df0b
            break
    m.set_u32(QUEUE_TAIL, 0)                                                 # 0x42df0d-0x42df0f
    m.set_u32(QUEUE_HEAD, 0)                                                 # 0x42df14
    m.set_u32(ARGUMENTS, target_column)                                      # argument 1 (on the exe's stack)
    m.set_u32(ARGUMENTS + 4, target_row)                                     # argument 2
    argument_1 = m.u32(ARGUMENTS)
    argument_2 = m.u32(ARGUMENTS + 4)
    if argument_2 >= 0x12:                                                   # 0x42df19-0x42df1d
        on_field = 0                                                         # 0x42df1f-0x42df21
    elif argument_1 < 0x12:                                                  # 0x42df23-0x42df27
        on_field = 1                                                         # 0x42df29-0x42df2b
    elif argument_1 >= 0x1b:                                                 # 0x42df2d-0x42df31
        on_field = 0                                                         # 0x42df33-0x42df35
    else:
        on_field = m.u8(u32(STRIP + argument_2 * 9 + argument_1 - 0x12))     # 0x42df37-0x42df45
    if on_field != 0:
        m.set_u16(u32(COST_MAP + argument_2 * 54 + argument_1 * 2), 0)       # 0x42df49-0x42df60
    m.call(0x42de4b, argument_1, argument_2, site=0x42df6c)                  # BattlePathQueueAddCell
    # take_next                                                              0x42df71
    while m.call(0x42de83, ARGUMENTS, ARGUMENTS + 4, site=0x42e035) != 0:    # BattlePathQueueTakeCell 0x42e02b-0x42e03a
        argument_1 = m.u32(ARGUMENTS)
        argument_2 = m.u32(ARGUMENTS + 4)
        own_cost = m.u16(u32(COST_MAP + argument_2 * 54 + argument_1 * 2))   # next_cell: 0x42df76-0x42df8d
        direction = 0                                                        # 0x42df90
        while True:
            column = u32(m.i32(STEP_DX + direction * 4) + argument_1)        # 0x42df92-0x42df99
            row = u32(m.i32(STEP_DY + direction * 4) + argument_2)           # 0x42df9c-0x42dfa3
            if row >= 0x12:                                                  # 0x42dfa6-0x42dfa9
                neighbour_on_field = 0                                       # 0x42dfab-0x42dfad
            elif column < 0x12:                                              # 0x42dfaf-0x42dfb2
                neighbour_on_field = 1                                       # 0x42dfb4-0x42dfb6
            elif column >= 0x1b:                                             # 0x42dfb8-0x42dfbb
                neighbour_on_field = 0                                       # 0x42dfbd-0x42dfbf
            else:
                neighbour_on_field = m.u8(u32(STRIP + row * 9 + column - 0x12))   # 0x42dfc1-0x42dfc9
            if neighbour_on_field != 0:                                      # 0x42dfcd-0x42dfcf
                cost = i32(m.call(0x42dd0c, column, row, site=0x42dfd3) + own_cost)   # 0x42dfd1-0x42dfd8
                if cost < best_to_mover:                                     # 0x42dfdb-0x42dfde
                    if column == u32(mover_column) and row == u32(mover_row):   # 0x42dfe0-0x42dfe8
                        if cost < best_to_mover:                             # 0x42dfea-0x42dff2
                            best_to_mover = cost
                    elif cost < m.u16(u32(COST_MAP + row * 54 + column * 2)):    # 0x42dff4-0x42e007
                        m.set_u16(u32(COST_MAP + row * 54 + column * 2), cost & 0xffff)   # 0x42e009-0x42e016
                        m.call(0x42de4b, column, row, site=0x42e01c)         # BattlePathQueueAddCell 0x42e01a-0x42e01c
            direction = direction + 1                                        # 0x42e021
            if not direction < 4:                                            # 0x42e022-0x42e025
                break
    return None                                                              # 0x42e040-0x42e046


def case(random, target, mover, movement, attacker, cells=(), covers=(), strips=()):
    g = [[MOVEMENT_TYPE, 'u32', movement], [ATTACKER_MOVING, 'u32', attacker]]
    for (column, row), value in cells:
        g.append([FIELD + row * 27 + column, 'u8', value])
    for (column, row), value in covers:
        g.append([COVER + row * 27 + column, 'u8', value])
    for (column, row), value in strips:
        g.append([STRIP + row * 9 + column - 18, 'u8', value])
    return {'arguments': {'target_column': target[0], 'target_row': target[1],
                          'mover_column': mover[0], 'mover_row': mover[1]},
            'globals': g}


def random_cells(random, count):
    out = {}
    for _ in range(count):
        cell = (random.randrange(27), random.randrange(18))
        out[cell] = random.choice([0x01, 0x02, 0x04, 0x10, 0x20, 0x30, 0x40, 0x50, 0x60, 0x61, 0x64, 0x22,
                                   random.randrange(256)])
    return sorted(out.items())


def cases(random, runs):
    c = case(random, (9, 9), (0, 9), 1, 0)
    c['note'] = 'ground, empty field, target the centre, mover at column 0'
    yield c
    c = case(random, (9, 9), (9, 9), 1, 0)
    c['note'] = 'mover on the target cell'
    yield c
    c = case(random, (0, 0), (17, 17), 2, 0, cells=[((x, y), 0x60) for x in range(4) for y in range(4)])
    c['note'] = 'ship, a block of water by the target, mover far'
    yield c
    c = case(random, (5, 5), (6, 5), 3, 1)
    c['note'] = 'aircraft (cost 1 everywhere), mover next to the target'
    yield c
    c = case(random, (30, 5), (3, 3), 1, 0)
    c['note'] = 'target column 30: off the field, still queued (map cell + 54 x 5 + 60 read as its cost)'
    yield c
    c = case(random, (4, 18), (3, 3), 1, 0)
    c['note'] = 'target row 18: off the field'
    yield c
    c = case(random, (0xffffffff, 0xffffffff), (3, 3), 1, 0)
    c['note'] = 'target (-1, -1): off; low bytes 255 queued'
    yield c
    c = case(random, (20, 3), (2, 2), 1, 1, strips=[((20, 3), 0)])
    c['note'] = 'target in a strip cell that does not exist'
    yield c
    c = case(random, (26, 8), (1, 1), 1, 1, cells=[((x, 8), 0x04) for x in range(27)],
             covers=[((x, 7), 9) for x in range(27)], strips=[((26, 8), 1)])
    c['note'] = 'attacker moving, road row 8, cover 9 on row 7'
    yield c
    c = case(random, (9, 9), (-1, 9), 4, 0)
    c['note'] = 'movement type 4 (cost 50), mover column -1'
    yield c
    c = case(random, (8, 8), (8, 9), 1, 0, cells=[((x, y), 0x02) for x in range(6, 11) for y in range(6, 11)
                                                 if (x, y) != (8, 8)])
    c['note'] = 'target walled in by building cells'
    yield c
    for _ in range(runs):
        movement = random.choice([1, 1, 2, 3, random.randrange(5)])
        target = random.choice([(random.randrange(27), random.randrange(18))] * 5 + [(random.choice([27, 40, 0xffffffff]), random.randrange(20))])
        mover = random.choice([(random.randrange(27), random.randrange(18)), (target[0] + 1, target[1]),
                               (random.randrange(-2, 30), random.randrange(-2, 20))])
        cells = random_cells(random, random.randrange(0, 40))
        if movement == 2:
            cells = sorted(dict(cells + [((random.randrange(27), random.randrange(18)), 0x60) for _ in range(40)]).items())
        covers = [((random.randrange(27), random.randrange(18)), random.randrange(256)) for _ in range(random.randrange(0, 8))]
        strips = [((random.randrange(18, 27), random.randrange(18)), random.choice([0, 1])) for _ in range(random.randrange(0, 4))]
        yield case(random, target, mover, movement, random.choice([0, 1]), cells, covers, strips)
