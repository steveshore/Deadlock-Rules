# Formula of 0x43532a WorldMapViewCenterOnTerritoryAtCell, from
# rewrite\pseudocode\13_interface\0x43532a_WorldMapViewCenterOnTerritoryAtCell.md
# Stubbed on both sides (interface refreshes; their calls and arguments are logged and compared, each answers 0):
# SelectedTerritorySet 0x435117 (it reaches MapAreaRedraw and the Satellite Map refresh) and
# MapAreaScrollBarsFollowOrigin 0x425a48 (it reaches the scroll bar messages).
# The origin setters 0x435171 and 0x435205 run as their own formula files.
ADDRESS = 0x43532a
KEEP = 40
STUBS = {0x435117: 0, 0x425a48: 0}
VIEW = 0x47fa9c                  # u32: 0 world, 1 settlement, 2 battle
CELL_TERRITORY = 0x4ee5a0        # i16 world cell + 2; cell (x, y) at + 400 y + 10 x
CELLS = 0x4ee59e
TERRITORIES = 0x4f241e           # 0x6ce bytes each
ISOMETRIC = 0x47faf4             # u32: 0 top-down
VISIBLE_COLUMNS, VISIBLE_ROWS = 0x4bf67c, 0x4bf680
SHOWN_WIDTH, SHOWN_HEIGHT = 0x4d1e68, 0x4d1e6c
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b
LIMITS = (0x4d1e48, 0x4d1e4c, 0x4d1e50, 0x4d1e54)


def formula(m, column, row):
    if m.u32(VIEW) != 0:                                                         # 0x435335-0x43533c
        return None
    territory_number = m.i16(u32(CELL_TERRITORY + row * 400 + column * 10))      # 0x435342-0x43534f
    territory = u32(TERRITORIES + territory_number * 0x6ce)                      # 0x435353-0x435359
    if m.u32(ISOMETRIC) == 0:                                                    # 0x43535f-0x435366
        first_column = m.i8(m.u32(u32(territory + 0x80)))                        # 0x435368-0x43536e
        half_columns = quotient(m.i32(VISIBLE_COLUMNS), 2)                       # 0x435371-0x43537b
        origin_column = i32(first_column - half_columns)                         # 0x43537e
        first_row = m.i8(u32(m.u32(u32(territory + 0x80)) + 1))                  # 0x435380-0x435386
        half_rows = quotient(m.i32(VISIBLE_ROWS), 2)                             # 0x43538a-0x435394
        origin_row = i32(first_row - half_rows)                                  # 0x435397
        m.call(0x435171, origin_column, origin_row, site=0x43539b)               # WorldMapViewTopDownOriginSet
    else:
        origin_x = i32(column - row)                                             # 0x4353a2-0x4353a4
        half_width = quotient(m.i32(SHOWN_WIDTH), 2)                             # 0x4353a6-0x4353b0
        half_width = quotient(half_width, 32)                                    # 0x4353b3-0x4353ba
        origin_x = i32(origin_x - half_width)                                    # 0x4353bd
        origin_y = quotient(i32(row + column), 2)                                # 0x4353bf-0x4353c6
        half_height = quotient(m.i32(SHOWN_HEIGHT), 2)                           # 0x4353c9-0x4353d3
        half_height = quotient(half_height, 32)                                  # 0x4353d6-0x4353dd
        origin_y = i32(origin_y - half_height)                                   # 0x4353e0
        m.call(0x435205, origin_x, origin_y, site=0x4353e4)                      # WorldMapViewIsometricOriginSet
    territory_number = m.i16(u32(CELL_TERRITORY + row * 400 + column * 10))      # 0x4353eb-0x4353f8
    m.call(0x435117, territory_number, 1, site=0x4353fd)                         # SelectedTerritorySet(territory, 1)
    m.call(0x425a48, site=0x435402)                                              # MapAreaScrollBarsFollowOrigin
    return None


def case(random, column, row, view=0, isometric=0, territory=None, first_cell=None, first_bytes=None,
         visible=(24, 18), shown=(640, 480), world=(40, 40), list_pointer=None):
    """territory: the word of cell (column, row); first_cell: (x, y) of the territory's first listed cell, whose
    bytes + 0 and + 1 are set to first_bytes (default x, y)."""
    if territory is None:
        territory = random.randrange(0, 40)
    if first_cell is None:
        first_cell = (random.randrange(40), random.randrange(40))
    if first_bytes is None:
        first_bytes = first_cell
    g = [[VIEW, 'u32', view], [ISOMETRIC, 'u32', isometric],
         [VISIBLE_COLUMNS, 'i32', visible[0]], [VISIBLE_ROWS, 'i32', visible[1]],
         [SHOWN_WIDTH, 'i32', shown[0]], [SHOWN_HEIGHT, 'i32', shown[1]],
         [WORLD_WIDTH, 'i8', world[0]], [WORLD_HEIGHT, 'i8', world[1]],
         [LIMITS[0], 'i32', -40], [LIMITS[1], 'i32', 40], [LIMITS[2], 'i32', 0], [LIMITS[3], 'i32', 40]]
    cell = u32(CELL_TERRITORY + row * 400 + column * 10)
    if 0x470000 <= cell < 0x500000:
        g.append([cell, 'i16', territory])
    record = TERRITORIES + territory * 0x6ce
    first = CELLS + first_cell[1] * 400 + first_cell[0] * 10
    g.append([record + 0x80, 'u32', first if list_pointer is None else list_pointer])
    if list_pointer is None and (first, first + 1) != (cell - 2, cell - 1):
        g.append([first, 'i8', first_bytes[0]])
        g.append([first + 1, 'i8', first_bytes[1]])
    return {'arguments': {'column': column, 'row': row}, 'globals': g}


def cases(random, runs):
    for view in (1, 2, 3):
        c = case(random, 5, 5, view=view)
        c['note'] = 'view %d: not the world view, nothing changes' % view
        yield c
    for isometric in (0, 1):
        for column, row in ((0, 0), (39, 39), (0, 39), (39, 0), (10, 20), (20, 10), (-1, 0), (0, -1), (-3, -3)):
            c = case(random, column, row, isometric=isometric)
            c['note'] = '%s view, cell (%d, %d)' % ('isometric' if isometric else 'top-down', column, row)
            yield c
    for visible in ((0, 0), (1, 1), (3, 5), (-1, -3), (-2, -5), (40, 40), (41, 41)):
        c = case(random, 7, 9, visible=visible, first_cell=(12, 14))
        c['note'] = 'top-down, visible %d x %d (halving rounds toward zero)' % visible
        yield c
    for shown in ((0, 0), (31, 31), (63, 63), (64, 64), (65, 65), (-1, -1), (-63, -64), (-64, -65), (-130, -200), (1024, 768)):
        c = case(random, 7, 9, isometric=1, shown=shown)
        c['note'] = 'isometric, shown %d x %d pixels (halving and / 32 round toward zero)' % shown
        yield c
    for column, row in ((-3, 0), (0, -3), (-2, -1), (-1, -2), (5, -8)):
        c = case(random, column, row, isometric=1)
        c['note'] = 'isometric, odd negative sum %d: (row + column) / 2 rounds toward zero' % (row + column)
        yield c
    for first_bytes in ((-1, -1), (-128, 127), (127, -128)):
        c = case(random, 3, 3, first_cell=(8, 8), first_bytes=first_bytes)
        c['note'] = 'top-down, first cell bytes %d, %d read signed' % first_bytes
        yield c
    for territory in (-1, 0, 111):
        c = case(random, 4, 6, territory=territory, first_cell=(2, 2))
        c['note'] = 'territory word %d of the cell' % territory
        yield c
    c = case(random, 4, 6, territory=5, list_pointer=0)
    c['note'] = 'top-down, territory with no cell list (pointer 0): both sides fault'
    yield c
    c = case(random, 4, 6, isometric=1, territory=5, list_pointer=0)
    c['note'] = 'isometric, territory with no cell list: the list is not read'
    yield c
    for _ in range(runs):
        yield case(random, random.randrange(-2, 42), random.randrange(-2, 42),
                   view=random.choice([0, 0, 0, 0, 1, 2]), isometric=random.choice([0, 0, 1, 1, 7]),
                   visible=(random.randrange(-3, 45), random.randrange(-3, 45)),
                   shown=(random.randrange(-100, 2000), random.randrange(-100, 1500)),
                   world=(random.randrange(1, 41), random.randrange(1, 41)))
