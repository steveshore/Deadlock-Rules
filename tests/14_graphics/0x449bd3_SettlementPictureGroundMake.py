# Formula of 0x449bd3 SettlementPictureGroundMake, from
# rewrite\pseudocode\14_graphics\0x449bd3_SettlementPictureGroundMake.md
# Every callee runs its formula file on the model side and its real code in the exe: the memset 0x45f34c,
# 0x448f48, 0x448f63 (192 draws, site 0x449c50), 0x449b51, 0x449ad8, 0x4490a7, 0x44916e, 0x449506,
# 0x448f8b, the column draw 0x454d8d (lot F's file), 0x4496e9 (one draw a row, site 0x449dfd) and 0x4497d7.
# SoundTick 0x44e7fa (system 15) is stubbed on both sides, answer 0; its calls (row passes 4, 8, ...) are
# compared.
# The case: a small settlement picture (record 'picture', W x H bytes plus 4 spare rows below it, as the
# column draw writes up to two rows under a foot), which is also the current surface (row table 'rows',
# row step W) with the column clip box (0, 0, W, H), as 0x449a6a sets them in the game; a small world
# picture (records 'colour_map' and 'height_map', world width x height bytes) with the view's world cell
# near its corner; the grid origin placed so the walk crosses the world picture's edges.
# Every byte of the picture (and its spare rows), the column top table and the noise table is compared;
# the routine's own stack locals (window and patch arrays, the square and row point) are not
# (IGNORE_WRITES), only what they become in the picture.
ADDRESS = 0x449bd3
KEEP = 12
SOUND_TICK = 0x44e7fa
STUBS = {SOUND_TICK: 0}
PICTURE, DETAIL = 0x480a70, 0x47fad8
WIDTH, HEIGHT, GRID_X0, GRID_Y0, TERRITORY = 0x577f74, 0x577f78, 0x577f6c, 0x577f70, 0x577f7c
NO_DETAIL_COLOUR = 0x480c50
CELL_X, CELL_Y = 0x480a68, 0x480a6c
WORLD_HEIGHT, WORLD_WIDTH, COLOUR_MAP, HEIGHT_MAP = 0x4dd884, 0x4dd888, 0x4dd87c, 0x4dd880
SURFACE_PIXELS, SURFACE_ROWS, SURFACE_WIDTH, SURFACE_HEIGHT, SURFACE_STEP = 0x4d2d6c, 0x4d2d70, 0x4d2d74, 0x4d2d78, 0x4d2d7c
CLIP_LEFT, CLIP_TOP, CLIP_RIGHT, CLIP_BOTTOM = 0x4d1e58, 0x4d1e5c, 0x4d1e60, 0x4d1e64
# the routine's frame: ebp = the entry stack pointer - 4
EBP = 0x0FE00000 + 0x100000 - 0x1000 - 4
ROW_X, ROW_Y, SQUARE_I, SQUARE_J = EBP - 0x4, EBP - 0x8, EBP - 0xc, EBP - 0x10
WINDOW_HEIGHTS, WINDOW_COLOURS, PATCH_COLOURS, PATCH_HEIGHTS = EBP - 0x320, EBP - 0x25c, EBP - 0x228, EBP - 0x1c4
IGNORE_WRITES = [(EBP - 0x320, 0x320)]


def formula(m):
    if m.u32(PICTURE) == 0:                                           # 0x449bdf-0x449be6
        return None
    detail = m.i32(DETAIL)                                            # 0x449bec
    if detail == 0:                                                   # 0x449bf2-0x449bf4
        byte_count = i32(m.i32(WIDTH) * m.i32(HEIGHT))                # 0x449bf6-0x449c01
        territory = m.u32(TERRITORY)                                  # 0x449c02
        terrain = m.i8(u32(territory + 0x21))                         # 0x449c07
        fill = m.u32(u32(NO_DETAIL_COLOUR + terrain * 4)) | 3         # 0x449c0b-0x449c15
        m.call(0x45f34c, m.u32(PICTURE), fill, byte_count, site=0x449c1c)
        return None                                                   # 0x449c24
    byte_count = i32(m.i32(WIDTH) * m.i32(HEIGHT))                    # 0x449c29-0x449c34
    m.call(0x45f34c, m.u32(PICTURE), 0, byte_count, site=0x449c3d)    # 0x449c35-0x449c42
    m.call(0x448f48, m.i32(HEIGHT), site=0x449c4b)                    # ScreenColumnTopTableFill
    m.call(0x448f63, site=0x449c50)                                   # SettlementPictureGroundNoiseTableFill
    m.call(0x449b51, i32(0 - m.i32(GRID_X0)), i32(m.i32(HEIGHT) - m.i32(GRID_Y0)),
           SQUARE_I, SQUARE_J, site=0x449c71)                         # SettlementViewPicturePointToSquare
    square_i, square_j = m.i32(SQUARE_I), m.i32(SQUARE_J)
    m.call(0x449ad8, square_i, square_j, ROW_X, ROW_Y, site=0x449c84)     # SettlementViewSquareToPicturePoint
    row_x = i32(m.i32(ROW_X) + 50)                                    # 0x449c89
    row_y = m.i32(ROW_Y)
    world_column_base = i32(m.i32(CELL_X) << 5)                       # 0x449c8d-0x449c95
    world_row_base = i32(m.i32(CELL_Y) << 5)                          # 0x449c98-0x449ca0
    pass_number = 0                                                   # 0x449ca3-0x449ca5
    while row_y > -50:                                                # 0x449ca8-0x449cac, 0x449dee-0x449df2
        pass_number += 1                                              # 0x449cb2
        if pass_number & 3 == 0:                                      # 0x449cb5-0x449cbe
            m.call(SOUND_TICK, 0, site=0x449cbe)
        world_column = i32(square_i * 5 + world_column_base - 1)      # 0x449cc3-0x449ccd
        world_row = i32(square_j * 5 + world_row_base - 1)            # 0x449cd0-0x449cda
        square_x = row_x                                              # 0x449cdd-0x449ce0
        square_y = row_y                                              # 0x449ce3-0x449ce6
        while (square_x <= i32(m.i32(WIDTH) + 50) and world_column < i32(m.i32(WORLD_WIDTH) - 3)
               and world_row >= 0):                                   # 0x449ce9, 0x449db0-0x449dce
            if world_column >= -1 and world_row < i32(m.i32(WORLD_HEIGHT) - 3):   # 0x449cee-0x449d03
                m.call(0x4490a7, world_column, world_row, WINDOW_COLOURS, WINDOW_HEIGHTS, site=0x449d1d)
                pixel_row = 4                                         # 0x449d22
                while True:
                    pixel_column = 4                                  # 0x449d27
                    while True:
                        patch_x = i32((pixel_column - pixel_row) * 10 + square_x)    # 0x449d2c-0x449d38
                        patch_y = i32((pixel_row + pixel_column) * 5 + square_y)     # 0x449d3b-0x449d44
                        m.call(0x44916e, pixel_column + 1, pixel_row + 1, WINDOW_HEIGHTS, PATCH_HEIGHTS,
                               detail, site=0x449d5e)                 # SettlementPictureGroundPatchHeightsMake
                        m.call(0x449506, pixel_column + 1, pixel_row + 1, WINDOW_COLOURS, PATCH_COLOURS,
                               detail, site=0x449d7a)                 # SettlementPictureGroundPatchColorsMake
                        m.call(0x448f8b, patch_x, patch_y, PATCH_COLOURS, PATCH_HEIGHTS, 10,
                               site=0x449d95)                         # SettlementPictureGroundPatchDraw
                        pixel_column -= 1                             # 0x449d9a-0x449d9d
                        if not pixel_column >= 0:
                            break
                    pixel_row -= 1                                    # 0x449d9f-0x449da2
                    if not pixel_row >= 0:
                        break
            square_x = i32(square_x + 100)                            # 0x449da4
            world_column = i32(world_column + 5)                      # 0x449da8
            world_row = i32(world_row - 5)                            # 0x449dac
        if row_x < -50:                                               # 0x449dd4-0x449dd8
            square_j -= 1                                             # 0x449dda
            row_x = i32(row_x + 50)                                   # 0x449ddd-0x449de1
        else:
            square_i -= 1                                             # 0x449de3
            row_x = i32(row_x - 50)                                   # 0x449de6
        row_y = i32(row_y - 25)                                       # 0x449dea
    if detail >= 3:                                                   # 0x449df8-0x449dfd
        m.call(0x4496e9, site=0x449dfd)                               # SettlementPictureGroundShadesSmooth
    if detail == 4:                                                   # 0x449e02-0x449e07
        m.call(0x4497d7, site=0x449e07)                               # SettlementPictureGroundRampEdgesClean
    return None


def case(random, width, height, detail, x0, y0, world_width, world_height, cell_x=0, cell_y=0,
         terrain=0, picture=True, heights_range=32, palette=None):
    if palette is None:
        palette = random.choice([[0x10, 0x20, 0x40], [0x10, 0x20, 0x40, 0x48, 0x88], list(range(0, 256, 8))])
    world = world_width * world_height
    rows = height + 4
    globals_ = [[PICTURE, 'ptr', {'record': 'picture'} if picture else 0], [DETAIL, 'i32', detail],
                [WIDTH, 'i32', width], [HEIGHT, 'i32', height], [GRID_X0, 'i32', x0], [GRID_Y0, 'i32', y0],
                [TERRITORY, 'ptr', {'record': 'territory'}], [CELL_X, 'i32', cell_x], [CELL_Y, 'i32', cell_y],
                [WORLD_HEIGHT, 'i32', world_height], [WORLD_WIDTH, 'i32', world_width],
                [COLOUR_MAP, 'ptr', {'record': 'colour_map'}], [HEIGHT_MAP, 'ptr', {'record': 'height_map'}],
                [SURFACE_PIXELS, 'ptr', {'record': 'picture'}], [SURFACE_ROWS, 'ptr', {'record': 'rows'}],
                [SURFACE_WIDTH, 'i32', width], [SURFACE_HEIGHT, 'i32', height], [SURFACE_STEP, 'i32', width],
                [CLIP_LEFT, 'i32', 0], [CLIP_TOP, 'i32', 0], [CLIP_RIGHT, 'i32', width], [CLIP_BOTTOM, 'i32', height]]
    records = {'picture': {'size': max(width * rows, 1),
                           'fields': [[0, 'bytes', bytes(random.getrandbits(8) for _ in range(width * rows)).hex()]] if width else []},
               'rows': {'size': 4 * rows, 'fields': [[0, 'i32', [r * width for r in range(rows)], 4]]},
               'territory': {'size': 0x40, 'fields': [[0x21, 'i8', terrain]]},
               'colour_map': {'size': max(world, 1),
                              'fields': [[0, 'bytes', bytes(random.choice(palette) | random.randrange(8) for _ in range(world)).hex()]] if world else []},
               'height_map': {'size': max(world, 1),
                              'fields': [[0, 'bytes', bytes(random.randrange(heights_range) for _ in range(world)).hex()]] if world else []}}
    return {'first_seed': random.getrandbits(32), 'globals': globals_, 'records': records}


def cases(random, runs):
    c = case(random, 40, 30, 4, 20, 0, 24, 24, picture=False)
    c['note'] = 'no settlement picture buffer: nothing is made'
    yield c
    for terrain in (0, 1, 3, 7, -1):
        c = case(random, 30, 20, 0, 20, 0, 24, 24, terrain=terrain)
        c['note'] = 'No Detail, terrain %d: one flat color' % terrain
        yield c
    # world cell (1, 1) on a 48 x 48 world picture: windows of squares i, j -6 to 3 all fit
    for detail in (1, 2, 3, 4, 5, -1):
        c = case(random, 48, 30, detail, 74, -90, 48, 48, cell_x=1, cell_y=1)
        c['note'] = 'detail %d (patches always; smoothing from 3; ramp cleaning only at 4)' % detail
        yield c
    c = case(random, 60, 70, 4, 80, -100, 48, 48, cell_x=1, cell_y=1)
    c['note'] = 'a tall picture: row passes 4, 8 call SoundTick'
    yield c
    c = case(random, 50, 30, 4, 60, -10, 9, 9)
    c['note'] = 'world picture 9 x 9, cell (0, 0): only windows at column -1 or 4 and row 4 fit; j = 0 ends a row walk'
    yield c
    c = case(random, 50, 30, 4, 60, -60, 12, 30)
    c['note'] = 'world picture 12 x 30, cell (0, 0): windows cut by the right edge (column < width - 3)'
    yield c
    c = case(random, 50, 30, 3, 60, -60, 40, 40, cell_x=1, cell_y=0)
    c['note'] = 'world cell column 1 (base 32) on a 40 x 40 world picture'
    yield c
    c = case(random, 40, 24, 4, 70, -80, 48, 48, cell_x=1, cell_y=1, heights_range=256)
    c['note'] = 'height bytes 0 to 255 (heights up to 2040, columns cut at the picture top)'
    yield c
    c = case(random, 3, 3, 4, 50, -40, 48, 48, cell_x=1, cell_y=1)
    c['note'] = 'a 3 x 3 picture'
    yield c
    for _ in range(runs):
        width, height = random.randrange(8, 61), random.randrange(6, 41)
        detail = random.choice([1, 2, 3, 4, 4, 4, random.randrange(-1, 6)])
        if random.random() < 0.6:
            # cell (1, 1) on a 40 to 64 world picture: most squares in view are drawn
            world_width, world_height, cell = random.randrange(40, 65), random.randrange(40, 65), 1
            y0 = random.randrange(-250, height)
        else:
            # cell (0, 0) on a small world picture: the window limits and the row walk's end at j = 0
            world_width, world_height, cell = random.randrange(6, 30), random.randrange(6, 30), 0
            y0 = random.randrange(-150, height)
        yield case(random, width, height, detail, random.randrange(-50, width + 150), y0,
                   world_width, world_height, cell_x=cell, cell_y=cell, terrain=random.randrange(0, 8),
                   heights_range=random.choice([32, 32, 32, 256]))
