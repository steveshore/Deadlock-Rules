# Formula of 0x42dd0c BattleCellMoveCost, from
# rewrite\pseudocode\09_battles\0x42dd0c_BattleCellMoveCost.md
ADDRESS = 0x42dd0c
KEEP = 40
MOVEMENT_TYPE = 0x4d186c        # u32, movement type of the unit acting (1 ground, 2 sea, 3 air)
STRIP = 0x478f4c                # u8, approach strip table (18 rows of 9 bytes, columns 18 to 26)
FIELD = 0x4d10cc                # u8, battle field cells (27 x 18)
GROUND_COST = 0x478f0c          # i32, ground cell cost by cell type
ATTACKER_MOVING = 0x478f48      # u32, attacker-moving flag
COVER = 0x4d12b2                # u8, fortification cover layer (27 x 18)


def formula(m, column, row):
    # row = argument 2, column = argument 1                                  0x42dd0f-0x42dd12
    if row >= 18:                                                            # 0x42dd15-0x42dd18
        on_field = 0                                                         # 0x42dd1a-0x42dd1c
    elif column < 18:                                                        # 0x42dd1e-0x42dd21
        on_field = 1                                                         # 0x42dd23-0x42dd28
    elif column >= 27:                                                       # 0x42dd2a-0x42dd2d
        on_field = 0                                                         # 0x42dd2f-0x42dd31
    else:
        on_field = m.u8(u32(STRIP + row * 9 + column - 18))                  # 0x42dd33-0x42dd3c
    if on_field == 0:                                                        # 0x42dd41-0x42dd43
        return 0x8000                                                        # 0x42dd68-0x42dd6d
    cell = u32(FIELD + row * 27 + column)
    if m.u32(MOVEMENT_TYPE) == 1 and (m.u8(cell) & 2) != 0:                  # 0x42dd45-0x42dd66
        return 0x8000                                                        # 0x42dd68-0x42dd6d
    if m.u32(MOVEMENT_TYPE) != 3 and (m.u8(cell) & 1) != 0:                  # 0x42dd72-0x42dd93
        return 50                                                            # 0x42dd95-0x42dd9a
    movement_type = m.u32(MOVEMENT_TYPE)                                     # 0x42dd9f
    if movement_type == 1:                                                   # 0x42dda5-0x42dda6
        if (m.u8(cell) & 4) != 0:                                            # 0x42dde8-0x42de00
            cost = 1                                                         # 0x42de02-0x42de07
        else:
            cell_type = m.u8(cell) >> 4                                      # 0x42de09-0x42de19
            cost = m.i32(GROUND_COST + cell_type * 4)                        # 0x42de1c
        if m.u32(ATTACKER_MOVING) != 0:                                      # 0x42de23-0x42de2a
            cost = i32(cost + m.u8(u32(COVER + row * 27 + column)))          # 0x42de2c-0x42de3c
        return cost                                                          # 0x42de3e-0x42de40
    elif movement_type == 2:                                                 # 0x42dda8-0x42dda9
        sea_cost = 1                                                         # 0x42ddbc
        sea_cell_type = m.u8(cell) >> 4                                      # 0x42ddc1-0x42ddd1
        if sea_cell_type != 6:                                               # 0x42ddd4-0x42dddf
            sea_cost = sea_cost + 0x31                                       # 0x42dde1
        return sea_cost                                                      # 0x42dde4-0x42dde6
    elif movement_type == 3:                                                 # 0x42ddab-0x42ddac
        return 1                                                             # 0x42ddb2-0x42ddb7
    else:
        return 50                                                            # 0x42de42


def case(random, column, row, movement, cell=None, cover=None, attacker=None, strip=None):
    g = [[MOVEMENT_TYPE, 'u32', movement]]
    if cell is not None and row < 18 and column < 27:
        g.append([FIELD + row * 27 + column, 'u8', cell])
    if cover is not None and row < 18 and column < 27:
        g.append([COVER + row * 27 + column, 'u8', cover])
    if attacker is not None:
        g.append([ATTACKER_MOVING, 'u32', attacker])
    if strip is not None and row < 18 and 18 <= column < 27:
        g.append([STRIP + row * 9 + column - 18, 'u8', strip])
    return {'arguments': {'column': column, 'row': row}, 'globals': g}


def cases(random, runs):
    for column, row, note in ((0, 18, 'row 18: off'), (0, 0xffffffff, 'row -1: off (unsigned)'),
                              (27, 0, 'column 27: off'), (0xffffffff, 3, 'column -1: off (unsigned)'),
                              (17, 17, 'column 17, row 17: always on'), (18, 0, 'column 18 row 0 by the strip table'),
                              (26, 17, 'column 26 row 17 by the strip table'), (26, 0, 'column 26 row 0')):
        for movement in (1, 2, 3):
            c = case(random, column, row, movement, cell=0x10, cover=3, attacker=1)
            c['note'] = note + ', movement type %d' % movement
            yield c
    for strip in (0, 1, 2, 0xff):
        c = case(random, 20, 5, 1, cell=0x20, strip=strip)
        c['note'] = 'strip table byte %d' % strip
        yield c
    for movement in (1, 2, 3, 0, 4, 0xffffffff):
        for cell in (0x02, 0x01, 0x03, 0x04, 0x05, 0x60, 0x61, 0x62, 0x66, 0x00, 0xf0, 0x70, 0x84):
            c = case(random, 5, 6, movement, cell=cell, cover=200, attacker=1)
            c['note'] = 'movement type %d, cell byte 0x%02x, cover 200, attacker moving' % (movement, cell)
            yield c
    for cell_type in range(16):
        for attacker in (0, 1, 0x80000000):
            c = case(random, 9, 9, 1, cell=cell_type << 4, cover=255, attacker=attacker)
            c['note'] = 'ground, cell type %d, attacker flag 0x%x, cover 255' % (cell_type, attacker)
            yield c
    for _ in range(runs):
        column = random.choice([random.randrange(27), random.randrange(27), random.randrange(18, 27),
                                random.choice([27, 30, 0xffffffff, 0x80000000])])
        row = random.choice([random.randrange(18), random.randrange(18), random.choice([18, 19, 0xffffffff])])
        movement = random.choice([1, 1, 2, 3, random.randrange(6)])
        cell = random.choice([None, random.randrange(256), random.randrange(8) << 4 | random.choice([0, 4])])
        yield case(random, column, row, movement, cell=cell,
                   cover=random.choice([None, 0, random.randrange(256)]),
                   attacker=random.choice([None, 0, 1]),
                   strip=random.choice([None, None, 0, 1]))
