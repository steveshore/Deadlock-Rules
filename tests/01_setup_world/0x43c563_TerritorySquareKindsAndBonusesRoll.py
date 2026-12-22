# Formula of 0x43c563 TerritorySquareKindsAndBonusesRoll, from
# rewrite\pseudocode\01_setup_world\0x43c563_TerritorySquareKindsAndBonusesRoll.md
# Its callees run their own formula files: 0x43c29e WorldPictureSeaPixelsInSquareCount, 0x440678 RandomBelowLimit.
ADDRESS = 0x43c563
KEEP = 30
KIND_ROLL_TABLE = 0x47f338      # u16, 10 per terrain (the exe's own values)
BONUS_BY_KIND = 0x47f2d8        # low byte of 32-bit entries (the exe's own values)
PICTURE = 0x4dd87c
ROW_WIDTH = 0x4dd888
TERRITORY_SIZE = 0x140 + 36 * 32


def formula(m, territory):
    marker_cell = m.u32(u32(territory + 0x80 + m.i8(territory + 0x74) * 4))
    origin_x = i32(m.i8(marker_cell + 0) << 5)                                       # 0x43c56f-0x43c580
    origin_y = i32(m.i8(u32(marker_cell + 1)) << 5)                                  # 0x43c583-0x43c595
    usable_count = 0                                                                 # 0x43c598-0x43c59a
    square_number = 0                                                                # 0x43c59d
    while True:
        square = territory + 0x140 + square_number * 32                              # 0x43c59f-0x43c5a6
        m.set_u8(square + 0x0, remainder(square_number, 6))                          # 0x43c5ac-0x43c5b6
        m.set_u8(square + 0x1, quotient(square_number, 6))                           # 0x43c5b8-0x43c5c2
        sea_pixels = m.call(0x43c29e, origin_x, origin_y, m.i8(square + 0x0), m.i8(square + 0x1), site=0x43c5d4)
        if i32(sea_pixels) > 10:                                                     # 0x43c5d9-0x43c5dc
            m.set_u16(square + 0x2, 0xfff)                                           # 0x43c5de-0x43c5e4
        else:
            slot = m.call(0x440678, 10, 0x47f3b6, site=0x43c5ed)                     # RandomBelowLimit(10, "SBld")
            m.set_u16(square + 0x2, m.u16(u32(KIND_ROLL_TABLE + m.i8(territory + 0x21) * 20 + slot * 2)))   # 0x43c5f2-0x43c604
            usable_count = usable_count + 1                                          # 0x43c608
        if m.u16(square + 0x2) != 0xfff and m.call(0x440678, 16, 0x47f3bb, site=0x43c61a) == 0:     # 0x43c60b-0x43c621
            m.set_u8(square + 0x4, m.u8(u32(BONUS_BY_KIND + m.i16(square + 0x2) * 4)))   # 0x43c623-0x43c631
        else:
            m.set_u8(square + 0x4, 0)                                                # 0x43c633
        square_number = square_number + 1                                            # 0x43c637
        if not square_number < 36:                                                   # 0x43c638-0x43c63b
            break
    return usable_count                                                              # 0x43c641


def pixel_byte(random, sea):
    if random.random() < sea:
        return random.randrange(0x40, 0x48)
    return random.choice([random.randrange(256), 0x3f, 0x48, 0xc0, 0x50, 0x00])


def case(random, terrain, cell_x, cell_y, width, sea, marker=None, junk=True):
    """sea: the chance of a sea pixel, one value per square (a list of 36) or one for all."""
    seas = sea if isinstance(sea, list) else [sea] * 36
    origin_x, origin_y = sx8(cell_x) << 5, sx8(cell_y) << 5
    reads = {}
    for k in range(36):
        for r in range(5):
            for c in range(5):
                offset = ((k // 6) * 5 + r) * width + (k % 6) * 5 + c
                reads.setdefault(offset, seas[k])
    low, high = min(reads), max(reads)
    fields, run_start, data = [], None, bytearray()
    for offset in sorted(reads):
        if run_start is not None and offset - low != run_start + len(data):
            fields.append([run_start, 'bytes', data.hex()])
            run_start, data = None, bytearray()
        if run_start is None:
            run_start = offset - low
        data.append(pixel_byte(random, reads[offset]))
    fields.append([run_start, 'bytes', data.hex()])
    start = origin_y * width + origin_x
    if marker is None:
        marker = random.randrange(0, 48)
    territory_fields = [[0x21, 'i8', terrain], [0x74, 'i8', marker],
                        [0x80 + marker * 4, 'ptr', {'record': 'cell'}]]
    if junk:      # bytes of the squares the routine writes, set beforehand so a missed write shows
        territory_fields.append([0x140, 'bytes', bytes(random.randrange(256) for _ in range(36 * 32)).hex()])
        territory_fields = territory_fields[-1:] + territory_fields[:-1]
    return {'arguments': {'territory': {'record': 'territory'}},
            'records': {'territory': {'size': TERRITORY_SIZE, 'fields': territory_fields},
                        'cell': {'size': 16, 'fields': [[0, 'i8', cell_x], [1, 'i8', cell_y]]},
                        'picture': {'size': high - low + 1, 'fields': fields}},
            'globals': [[PICTURE, 'ptr', {'record': 'picture', 'offset': -low - start}], [ROW_WIDTH, 'i32', width]],
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for terrain in range(5):
        for sea in (0.0, 1.0):
            c = case(random, terrain, 3, 4, 800, sea)
            c['note'] = 'terrain %d, %s' % (terrain, 'every pixel sea: 36 water squares' if sea else 'no sea pixel')
            yield c
    for terrain in (0, 1, 4):
        c = case(random, terrain, 5, 6, 800, [0.0] * 18 + [1.0] * 18)
        c['note'] = 'terrain %d, upper half land, lower half sea' % terrain
        yield c
    # a square with exactly 10 or 11 sea pixels: the boundary of "more than 10"
    for terrain in (1, 3):
        c = case(random, terrain, 0, 0, 30, 0.0, junk=False)
        picture = c['records']['picture']
        data = bytearray(900)
        for k in range(900):
            data[k] = 0x10
        for k in range(36):
            sea_wanted = 10 if k % 2 == 0 else 11
            placed = 0
            for r in range(5):
                for col in range(5):
                    if placed < sea_wanted:
                        data[((k // 6) * 5 + r) * 30 + (k % 6) * 5 + col] = 0x40 + placed % 8
                        placed += 1
        picture['size'] = 900
        picture['fields'] = [[0, 'bytes', data.hex()]]
        c['globals'][0][2] = {'record': 'picture'}
        c['note'] = 'terrain %d, squares of 10 and 11 sea pixels in turn' % terrain
        yield c
    for terrain in (5, -1, 9):
        c = case(random, terrain, 2, 2, 800, 0.2)
        c['note'] = 'terrain %d outside 0 to 4: the kind roll table read on' % terrain
        yield c
    for cell_x, cell_y in ((0, 0), (-1, -1), (127, 127), (-128, 0)):
        c = case(random, 2, cell_x, cell_y, 800, 0.3)
        c['note'] = 'marker cell column %d row %d' % (cell_x, cell_y)
        yield c
    for width in (5, 0, -30):
        c = case(random, 1, 1, 1, width, 0.4)
        c['note'] = 'picture row width %d' % width
        yield c
    for _ in range(runs):
        sea = random.choice([random.choice([0.0, 0.2, 0.4, 0.44, 0.5, 0.6, 1.0]),
                             [random.choice([0.0, 0.3, 0.42, 0.5, 1.0]) for _ in range(36)]])
        yield case(random, random.randrange(5), random.randrange(0, 40), random.randrange(0, 40),
                   random.choice([800, 1280, 640, random.randrange(30, 1500)]), sea)
