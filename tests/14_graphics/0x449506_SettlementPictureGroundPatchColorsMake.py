# Formula of 0x449506 SettlementPictureGroundPatchColorsMake, from
# rewrite\pseudocode\14_graphics\0x449506_SettlementPictureGroundPatchColorsMake.md
# No callees, no draws. The 7 x 7 color block and the 10 x 10 patch are records (the patch starts with
# junk, so all 100 bytes are compared); the noise table 0x577c68 (192 entries) and the noise index
# 0x577f68 are set by each case.
ADDRESS = 0x449506
KEEP = 30
WORLD_PICTURE_HEIGHT, WORLD_PICTURE_WIDTH = 0x4dd884, 0x4dd888
NOISE_TABLE, NOISE_INDEX = 0x577c68, 0x577f68


def noise_next(m):
    noise_index = m.i32(NOISE_INDEX)                                  # 0x4495b8 (and the same at each pass)
    m.set_u32(NOISE_INDEX, noise_index + 1)                           # 0x4495be
    return m.i32(u32(NOISE_TABLE + noise_index * 4))


def noise_index_wrap(m):
    if m.i32(NOISE_INDEX) > 101:                                      # 0x4495e2-0x4495ed
        m.set_u32(NOISE_INDEX, 0)


def formula(m, column, row, colors, patch, detail):
    if (column < 0 or row < 0 or column >= m.i32(WORLD_PICTURE_WIDTH)
            or row >= m.i32(WORLD_PICTURE_HEIGHT)):                   # 0x449513-0x449529
        centre_colour = 0                                             # 0x44953d
    else:
        centre_colour = m.u8(u32(colors + row * 7 + column))          # 0x44952b-0x449538
    for index in range(100):                                          # 0x44953f-0x44954b
        m.set_u8(patch + index, centre_colour)
    if detail < 3:                                                    # 0x44954d-0x449551
        return None
    centre = u32(colors + row * 7 + column)                           # 0x449557-0x44959d
    colour_above = m.u8(u32(centre - 7))                              # 0x449564-0x449568
    colour_left = m.u8(u32(centre - 1))                               # 0x449578-0x44957c
    colour_right = m.u8(u32(centre + 1))                              # 0x44958c-0x449590
    colour_below = m.u8(u32(centre + 7))                              # 0x4495a0-0x4495a4
    if centre_colour != colour_above:                                 # 0x4495a7-0x4495aa
        out = patch                                                   # 0x4495ac
        threshold = 60                                                # 0x4495b1
        for band in range(5):                                         # 0x4495af, 0x4495d9-0x4495e0
            for step in range(10):                                    # 0x4495b6, 0x4495d2-0x4495d7
                if threshold > noise_next(m):                         # 0x4495c4-0x4495d0
                    m.set_u8(out, colour_above)
                out += 1                                              # 0x4495d3
            threshold -= 10                                           # 0x4495da
        noise_index_wrap(m)                                           # 0x4495e2-0x4495ed
    if centre_colour != colour_below:                                 # 0x4495f2-0x4495f5
        out = patch + 99                                              # 0x4495f7-0x4495fa
        threshold = 60
        for band in range(5):                                         # 0x4495fd, 0x449627-0x44962e
            for step in range(10):                                    # 0x449604, 0x449620-0x449625
                if threshold > noise_next(m):                         # 0x449606-0x44961e
                    m.set_u8(out, colour_below)
                out -= 1                                              # 0x449621
            threshold -= 10                                           # 0x449628
        noise_index_wrap(m)                                           # 0x449630-0x44963b
    if centre_colour != colour_left:                                  # 0x449640-0x449643
        for row_start in range(0, 100, 10):                           # 0x449645, 0x449677-0x44967d
            out = patch + row_start                                   # 0x449647-0x44964a
            threshold = 60                                            # 0x44964e
            for step in range(5):                                     # 0x44964c, 0x44966d-0x449675
                if threshold > noise_next(m):                         # 0x449653-0x44966b
                    m.set_u8(out, colour_left)
                threshold -= 10                                       # 0x44966e
                out += 1                                              # 0x449671
        noise_index_wrap(m)                                           # 0x44967f-0x44968a
    if centre_colour != colour_right:                                 # 0x44968f-0x449692
        for row_start in range(0, 100, 10):                           # 0x449694, 0x4496c9-0x4496cf
            out = patch + row_start + 9                               # 0x449696-0x44969b
            threshold = 60                                            # 0x4496a0
            for step in range(5):                                     # 0x44969e, 0x4496bf-0x4496c7
                if threshold > noise_next(m):                         # 0x4496a5-0x4496bd
                    m.set_u8(out, colour_right)
                threshold -= 10                                       # 0x4496c0
                out -= 1                                              # 0x4496c3
        noise_index_wrap(m)                                           # 0x4496d1-0x4496dc
    return None


def table_bytes(values):
    return b''.join((v & 0xffffffff).to_bytes(4, 'little') for v in values).hex()


def case(random, column, row, colors, detail, noise, noise_index, width=640, height=480):
    return {'arguments': {'column': column, 'row': row, 'colors': {'record': 'colors'},
                          'patch': {'record': 'patch'}, 'detail': detail},
            'globals': [[WORLD_PICTURE_WIDTH, 'i32', width], [WORLD_PICTURE_HEIGHT, 'i32', height],
                        [NOISE_TABLE, 'bytes', table_bytes(noise)], [NOISE_INDEX, 'i32', noise_index]],
            'records': {'colors': {'size': 49, 'fields': [[0, 'bytes', bytes(colors).hex()]]},
                        'patch': {'size': 100, 'fields': [[0, 'bytes', bytes(random.getrandbits(8) for _ in range(100)).hex()]]}}}


def random_noise(random):
    return [random.randrange(128) for _ in range(192)]


def block(random, palette):
    return [random.choice(palette) for _ in range(49)]


def cases(random, runs):
    # each neighbor differing alone, then all four, at detail 3 and 4
    for detail in (3, 4):
        for side, offset in (('above', -7), ('below', 7), ('left', -1), ('right', 1), ('all four', None)):
            colors = [0x30] * 49
            if offset is None:
                for o in (-7, 7, -1, 1):
                    colors[3 * 7 + 3 + o] = 0x50 + o
            else:
                colors[3 * 7 + 3 + offset] = 0x48
            c = case(random, 3, 3, colors, detail, random_noise(random), random.randrange(0, 102))
            c['note'] = 'detail %d, neighbor %s differs' % (detail, side)
            yield c
    for detail in (-1, 0, 1, 2, 5):
        c = case(random, 2, 2, block(random, [0x10, 0x20, 0x40]), detail, random_noise(random), 7)
        c['note'] = 'detail %d' % detail
        yield c
    # the noise table: every value 0 (all taken), 127 (none), the thresholds and their neighbors, out of range
    for label, noise in (('all 0', [0] * 192), ('all 127', [127] * 192),
                         ('thresholds 19 to 61', [random.choice([19, 20, 21, 29, 30, 31, 39, 40, 41, 49, 50, 51, 59, 60, 61]) for _ in range(192)]),
                         ('negative and large', [random.choice([-1, -128, -0x80000000, 0x7fffffff, 128, 1000]) for _ in range(192)])):
        c = case(random, 4, 2, [0x11, 0x22, 0x33, 0x44] * 12 + [0x55], 4, noise, 0)
        c['note'] = 'noise table %s' % label
        yield c
    # the noise index: 0, 101 and 102 (the wrap is tested after each band), 141 (reads up to entry 191)
    for noise_index in (0, 51, 52, 101, 102, 141):
        c = case(random, 1, 5, block(random, [0x10, 0x20, 0x40, 0x48]), 4, random_noise(random), noise_index)
        c['note'] = 'noise index starts at %d' % noise_index
        yield c
    # the center tested against the world picture size, not the block's: centre color 0
    for column, row, width, height in ((3, 3, 3, 480), (3, 3, 4, 480), (3, 3, 640, 3), (3, 3, 640, 4),
                                       (5, 1, 5, 1), (1, 1, 0, 0), (2, 4, -1, 480)):
        c = case(random, column, row, block(random, [0x10, 0x20, 0x40]), 4, random_noise(random), 10, width, height)
        c['note'] = 'column %d row %d, world picture %d x %d' % (column, row, width, height)
        yield c
    for _ in range(runs):
        colors = block(random, random.choice([[0x10, 0x20, 0x40], [0x10, 0x10, 0x10, 0x48], list(range(256))]))
        width = random.choice([640, 640, 320, random.randrange(-1, 8)])
        height = random.choice([480, 480, 240, random.randrange(-1, 8)])
        yield case(random, random.randrange(1, 6), random.randrange(1, 6), colors,
                   random.choice([3, 4, 4, 4, random.randrange(-1, 6)]), random_noise(random),
                   random.randrange(0, 103), width, height)
