# Formula of 0x42cefa BuildingFootprintNearestCell, from
# rewrite\pseudocode\09_battles\0x42cefa_BuildingFootprintNearestCell.md
ADDRESS = 0x42cefa
KEEP = 40
BUILDING_SIZE = 0x14
BUILDING_TABLE_SIZE = 0x4979ad       # i8, building table byte 9 size (0x4979a4 + 40 x type)


def formula(m, building, column, row, nearest_column, nearest_row):
    span = i32(m.i8(u32(BUILDING_TABLE_SIZE + m.i16(building + 0x4) * 40)) * 3 - 2)   # 0x42cf08-0x42cf1a
    left = m.u8(building + 0x6)                                              # 0x42cf1d
    if column > left:                                                        # 0x42cf21-0x42cf23 signed
        if column > i32(m.u8(building + 0x6) + span):                        # 0x42cf25-0x42cf2d
            m.set_u32(nearest_column, m.u8(building + 0x6) + span)           # 0x42cf2f-0x42cf3b right edge
        else:
            m.set_u32(nearest_column, column)                                # 0x42cf3d-0x42cf42
    else:
        m.set_u32(nearest_column, m.u8(building + 0x6))                      # 0x42cf44-0x42cf4c left edge
    if row > m.u8(building + 0x7):                                           # 0x42cf4e-0x42cf55 signed
        if row > i32(m.u8(building + 0x7) + span):                           # 0x42cf57-0x42cf60
            m.set_u32(nearest_row, span + m.u8(building + 0x7))              # 0x42cf62-0x42cf6d bottom edge
        else:
            m.set_u32(nearest_row, row)                                      # 0x42cf6f-0x42cf74
    else:
        m.set_u32(nearest_row, m.u8(building + 0x7))                         # 0x42cf76-0x42cf7d top edge
    return None


def case(random, building_type, left, top, column, row, size=None, fill=0):
    c = {'arguments': {'building': {'record': 'building'}, 'column': column, 'row': row,
                       'nearest_column': {'record': 'out'}, 'nearest_row': {'record': 'out', 'offset': 4}},
         'records': {'building': {'size': BUILDING_SIZE, 'fields': [
                         [0x4, 'i16', building_type], [0x6, 'u8', left], [0x7, 'u8', top]]},
                     'out': {'size': 8, 'fields': [[0, 'u32', [fill, fill], 4]]}}}
    if size is not None:
        c['globals'] = [[u32(BUILDING_TABLE_SIZE + building_type * 40), 'i8', size]]
    return c


def cases(random, runs):
    for building_type in range(35):
        c = case(random, building_type, 10, 20, 13, 17, fill=0xdeadbeef)
        c['note'] = 'building type %d with the exe\'s size' % building_type
        yield c
    for size in (1, 2):
        span = 3 * size - 2
        for column in (9, 10, 11, 10 + span - 1, 10 + span, 10 + span + 1):
            for row in (19, 20, 20 + span, 21 + span):
                c = case(random, 1 if size == 1 else 4, 10, 20, column, row)
                c['note'] = 'size %d, column %d, row %d: the edges of the footprint' % (size, column, row)
                yield c
    for size in (0, -1, -128, 127, 3):
        c = case(random, 1, 100, 100, 50, 300, size)
        c['note'] = 'size %d from the table (span 3 x size - 2)' % size
        yield c
    for column, row in ((-0x80000000, 0x7fffffff), (-1, -1), (0x7fffffff, -0x80000000), (255, 255), (0, 0)):
        c = case(random, 4, 255, 0, column, row)
        c['note'] = 'column %d, row %d, footprint at column 255, row 0' % (column, row)
        yield c
    for building_type in (-1, -5, 35, 39, 100):
        c = case(random, building_type, 3, 4, 8, 1)
        c['note'] = 'building type %d, which no caller passes (reads the neighbouring table bytes)' % building_type
        yield c
    for _ in range(runs):
        left, top = random.randrange(256), random.randrange(256)
        size = random.choice([None, None, 1, 2, random.randrange(-3, 6), sx8(random.getrandbits(8))])
        yield case(random, random.randrange(35), left, top,
                   random.choice([left + random.randrange(-6, 8), random.randrange(-10, 270), i32(random.getrandbits(32))]),
                   random.choice([top + random.randrange(-6, 8), random.randrange(-10, 270), i32(random.getrandbits(32))]),
                   size, random.getrandbits(32))
