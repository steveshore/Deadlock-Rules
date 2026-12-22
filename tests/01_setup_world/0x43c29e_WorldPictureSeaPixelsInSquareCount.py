# Formula of 0x43c29e WorldPictureSeaPixelsInSquareCount, from
# rewrite\pseudocode\01_setup_world\0x43c29e_WorldPictureSeaPixelsInSquareCount.md
ADDRESS = 0x43c29e
KEEP = 30
PICTURE = 0x4dd87c          # ptr colour map buffer (world picture pixels)
ROW_WIDTH = 0x4dd888        # i32 world picture row width in bytes


def formula(m, origin_x, origin_y, column, row):
    sea_count = 0                                                                    # 0x43c2a3
    pixel = u32(m.u32(PICTURE) + i32((row * 5 + origin_y) * m.i32(ROW_WIDTH)) + origin_x + column * 5)   # 0x43c2a5-0x43c2c3
    pixel_row = 0                                                                    # 0x43c2c5
    while True:
        pixel_column = 0                                                             # 0x43c2c7
        while True:
            if m.u8(pixel) & 0xf8 == 0x40:                                           # 0x43c2c9-0x43c2d6
                sea_count = sea_count + 1
            pixel = u32(pixel + 1)                                                   # 0x43c2d7
            pixel_column = pixel_column + 1                                          # 0x43c2d8
            if not pixel_column < 5:                                                 # 0x43c2d9-0x43c2dc
                break
        pixel = u32(pixel + m.i32(ROW_WIDTH) - 5)                                    # 0x43c2de-0x43c2e7
        pixel_row = pixel_row + 1                                                    # 0x43c2e9
        if not pixel_row < 5:                                                        # 0x43c2ea-0x43c2ed
            break
    return sea_count                                                                 # 0x43c2ef


def pixel_byte(random, sea):
    if random.random() < sea:
        return random.randrange(0x40, 0x48)
    return random.choice([random.randrange(256), 0x3f, 0x48, 0xc0, 0x50, 0x00])


def picture(random, width, start, pixels, sea):
    """The picture record and the picture pointer such that the pixel at offset `start` from the
    pointer is at offset -low of the record; pixels are the offsets from that pixel the routine reads."""
    low, high = min(pixels), max(pixels)
    size = high - low + 1
    fields, run_start, data = [], None, bytearray()      # only the bytes read are set, in runs of neighbours
    for offset in sorted(set(p - low for p in pixels)):
        if run_start is not None and offset != run_start + len(data):
            fields.append([run_start, 'bytes', data.hex()])
            run_start, data = None, bytearray()
        if run_start is None:
            run_start = offset
        data.append(pixel_byte(random, sea))
    fields.append([run_start, 'bytes', data.hex()])
    record = {'size': size, 'fields': fields}
    pointer = {'record': 'picture', 'offset': -low - start}
    return record, [[PICTURE, 'ptr', pointer], [ROW_WIDTH, 'i32', width]]


def case(random, origin_x, origin_y, column, row, width, sea):
    start = (row * 5 + origin_y) * width + origin_x + column * 5
    pixels = [r * width + c for r in range(5) for c in range(5)]
    record, globals_ = picture(random, width, start, pixels, sea)
    return {'arguments': {'origin_x': origin_x, 'origin_y': origin_y, 'column': column, 'row': row},
            'records': {'picture': record}, 'globals': globals_}


def cases(random, runs):
    for sea in (0.0, 1.0):
        c = case(random, 0, 0, 0, 0, 160, sea)
        c['note'] = 'every pixel %s' % ('sea' if sea else 'not sea')
        yield c
    for column, row in ((0, 0), (5, 5), (5, 0), (0, 5)):
        c = case(random, 64, 96, column, row, 800, 0.45)
        c['note'] = 'square column %d row %d' % (column, row)
        yield c
    for width in (5, 1, 0, -5, -800):
        c = case(random, 32, 32, 2, 3, width, 0.5)
        c['note'] = 'row width %d' % width
        yield c
    c = case(random, -32, -64, 1, 1, 100, 0.5)
    c['note'] = 'negative origin'
    yield c
    for _ in range(runs):
        width = random.choice([800, 640, 1280, random.randrange(30, 2000)])
        yield case(random, random.randrange(0, 40) * 32, random.randrange(0, 40) * 32, random.randrange(6),
                   random.randrange(6), width, random.choice([0.0, 0.2, 0.4, 0.44, 0.5, 0.8, 1.0]))
