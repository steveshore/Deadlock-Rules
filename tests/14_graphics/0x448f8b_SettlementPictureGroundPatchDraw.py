# Formula of 0x448f8b SettlementPictureGroundPatchDraw, from
# rewrite\pseudocode\14_graphics\0x448f8b_SettlementPictureGroundPatchDraw.md
# Its only callee, 0x454d8d ScreenHeightColumnDrawAboveColumnTop (lot F), is stubbed on both sides: the
# routine's whole effect is its column draws, so the logged calls (screen column, foot row, height,
# color, in order) are what is compared. The colors (n x n bytes) and heights (n x n 32-bit) are records.
ADDRESS = 0x448f8b
KEEP = 20
COLUMN_DRAW = 0x454d8d
STUBS = {COLUMN_DRAW: 0}


def formula(m, x, y, colors, heights, n):
    x = i32(x - n)                                                    # 0x448f94-0x448f97
    y = i32(y + quotient(n, 2))                                       # 0x448f9a-0x448fa4 sar, adc: toward zero
    heights = u32(heights + i32((n - 1) * n) * 4)                     # 0x448fa7-0x448fb1
    colors = u32(colors + i32((n - 1) * n))                           # 0x448fb4-0x448fbb
    row = 0                                                           # 0x448fbe-0x448fc0
    while row < n:                                                    # 0x448fc3-0x448fc9, 0x449092-0x449098
        height_pointer = heights                                      # 0x448fcf
        color_pointer = colors                                        # 0x448fd2
        column_x = x                                                  # 0x448fd5
        foot_row = y                                                  # 0x448fd8-0x448fdb
        if row & 1 == 0:                                              # 0x448fde-0x448fe2
            color = m.i8(color_pointer)                               # 0x448fe4, 0x448fe7
            color_pointer += 1                                        # 0x448fe6
            height = m.i32(height_pointer)                            # 0x448feb
            height_pointer += 4                                       # 0x448fed
            m.call(COLUMN_DRAW, column_x, foot_row, height, color, site=0x448ffc)
            foot_row += 1                                             # 0x448ff4
            column_x += 1                                             # 0x448ffa
            pairs = i32(n - 2)                                        # 0x449001-0x449007
        else:
            pairs = n                                                 # 0x44900c-0x44900f
        pair = 0                                                      # 0x449012-0x449014
        pairs = pairs >> 1                                            # 0x449017 sar
        while pair < pairs:                                           # 0x44901a-0x449020, 0x44905b-0x449061
            color = m.i8(color_pointer)                               # 0x449022, 0x449025
            color_pointer += 1                                        # 0x449024
            height = m.i32(height_pointer)                            # 0x449029
            height_pointer += 4                                       # 0x44902b
            m.call(COLUMN_DRAW, column_x, foot_row, height, color, site=0x449036)
            column_x += 1                                             # 0x449034
            color = m.i8(color_pointer)                               # 0x44903b, 0x44903e
            color_pointer += 1                                        # 0x44903d
            height = m.i32(height_pointer)                            # 0x449042
            height_pointer += 4                                       # 0x449044
            m.call(COLUMN_DRAW, column_x, foot_row, height, color, site=0x449053)
            foot_row += 1                                             # 0x44904b
            column_x += 1                                             # 0x449051
            pair += 1                                                 # 0x449058
        if row & 1 == 0:                                              # 0x449063-0x449067
            m.call(COLUMN_DRAW, column_x, foot_row, m.i32(height_pointer), m.i8(color_pointer), site=0x449073)
        else:
            y = i32(y - 1)                                            # 0x44907a
        x = i32(x + 1)                                                # 0x44907d
        heights = u32(heights - n * 4)                                # 0x449080-0x449086
        colors = u32(colors - n)                                      # 0x449089-0x44908c
        row += 1                                                      # 0x44908f
    return None


def case(random, x, y, n, colors=None, heights=None):
    count = max(n, 0) * max(n, 0)
    if colors is None:
        colors = [random.getrandbits(8) for _ in range(count)]
    if heights is None:
        heights = [random.choice([8 * random.randrange(32) + random.randrange(-20, 60), random.getrandbits(32)])
                   for _ in range(count)]
    return {'arguments': {'x': x, 'y': y, 'colors': {'record': 'colors'}, 'heights': {'record': 'heights'}, 'n': n},
            'records': {'colors': {'size': max(count, 1), 'fields': [[0, 'bytes', bytes(colors).hex()]] if count else []},
                        'heights': {'size': max(4 * count, 4), 'fields': [[0, 'u32', [h & 0xffffffff for h in heights], 4]] if count else []}}}


def cases(random, runs):
    for n in range(-3, 13):
        c = case(random, 300, 200, n)
        c['note'] = 'side n = %d (the caller passes 10; odd n draws n - 1 points a row)' % n
        yield c
    c = case(random, 0, 0, 10, colors=[0x7f, 0x80, 0xff, 0x00] * 25, heights=[0, -1, 0x7fffffff, -0x80000000] * 25)
    c['note'] = 'colors read signed (0x80, 0xff) and extreme heights'
    yield c
    for x, y in ((0, 0), (-1, -1), (-0x80000000, 0x7fffffff), (0x7ffffff5, -0x7ffffffb), (5, -3)):
        for n in (9, 10):
            c = case(random, x, y, n)
            c['note'] = 'reference point (%d, %d), n %d (negative y with odd n: n / 2 toward zero)' % (x, y, n)
            yield c
    for _ in range(runs):
        n = random.choice([10, 10, 10, random.randrange(0, 13)])
        yield case(random, random.randrange(-50, 700), random.randrange(-50, 500), n)
