# Formula of 0x43e0b1 WorldPictureGroundPatchesMake, from
# rewrite\pseudocode\14_graphics\0x43e0b1_WorldPictureGroundPatchesMake.md
# Callee: WorldPictureRoundPatchMake 0x43dfe8 runs as its own formula file (14_graphics).
# Stand-ins as in the other world picture steps' files:
# - WorldBuildMessagePumpAndQuitCheck 0x438944 runs as its own formula file; its message pump 0x4411b8 is stubbed
#   (answer 0). The quit flag 0x4dd918 is the case's, so the quit return is reached (pass 0, row 0).
# - SetDlgItemInt (0x465a5b, import slot 0x580244, no fake): each case points the slot at 0x4129a9 (never reached
#   here, stdcall ret 0x10 with 4 arguments), stubbed (answer 1), so the progress bar calls are logged on both sides.
# - VideoTick 0x454266 is stubbed (answer 0); its calls are compared.
# Size: the cases use worlds of 1 x 1 to 2 x 2 cells (color maps of 32 x 32 to 64 x 64 pixels, a record covered
# whole, with sea 0x40 pixels the patches skip), plus edge cases of 0 rows or columns and of a world 3 cells wide
# and 1 high. The patch tables are the exe's (kind 0 has no patches; pass 0 none for any kind); some cases set a
# count, size or percent of one kind and pass to an edge value (0, 1, odd, negative).
ADDRESS = 0x43e0b1
KEEP = 12
SET_DLG_ITEM_INT_SLOT, SET_DLG_ITEM_INT_STAND_IN = 0x580244, 0x4129a9
STUBS = {0x4411b8: 0, 0x454266: 0, SET_DLG_ITEM_INT_STAND_IN: 1}
PROGRESS_BOX, QUIT_FLAG = 0x4d2d10, 0x4dd918
COLOR_MAP, PICTURE_HEIGHT, ROW_LENGTH = 0x4dd87c, 0x4dd884, 0x4dd888
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b
GROUND_KIND = 0x4ee5a3                  # world cell + 5; cell (column, row) at + 400 row + 10 column
PATCH_COLOR, PATCH_COUNT, PATCH_SIZE, PATCH_PERCENT = 0x47f7a0, 0x47f7b4, 0x47f82c, 0x47f8a4


def formula(m):
    pass_number = 0                                                  # 0x43e0ba-0x43e0bc
    while True:
        row = 0                                                      # 0x43e0bf-0x43e0c1
        while row < m.i8(WORLD_HEIGHT):                              # 0x43e0c4, 0x43e272-0x43e27c
            if (row & 1) == 0:                                       # 0x43e0c9-0x43e0cd
                if m.call(0x438944, site=0x43e0cf) != 0:             # 0x43e0cf-0x43e0d4
                    return None                                      # 0x43e0d6
                bar = quotient(i32(row * 10), m.i8(WORLD_HEIGHT))    # 0x43e0de-0x43e0f2
                bar = bar + quotient(i32(pass_number * 0x32), 5) + 0x32   # 0x43e0f4-0x43e102
                m.call(SET_DLG_ITEM_INT_STAND_IN, m.u32(PROGRESS_BOX), 0xc, bar, 0, site=0x43e10e)   # SetDlgItemInt 0x465a5b
            column = 0                                               # 0x43e113-0x43e115
            while column < m.i8(WORLD_WIDTH):                        # 0x43e118, 0x43e25f-0x43e269
                if (column & 0xf) == 0:                              # 0x43e11d-0x43e121
                    m.call(0x454266, site=0x43e123)                  # 0x43e123 VideoTick
                kind = m.i8(u32(GROUND_KIND + i32(row * 0x32) * 8 + column * 10))   # 0x43e128-0x43e139
                count = m.i32(PATCH_COUNT + kind * 20 + pass_number * 4)       # 0x43e13d-0x43e14a
                size = m.i32(PATCH_SIZE + kind * 20 + pass_number * 4)         # 0x43e14d-0x43e15a
                percent = m.i32(PATCH_PERCENT + kind * 20 + pass_number * 4)   # 0x43e15d-0x43e16d
                halvings = 0                                         # 0x43e170
                while True:                                          # 0x43e172
                    halving_draw = m.call(0x4636fc, site=0x43e187)   # 0x43e187
                    if remainder(halving_draw, 2) != 0:              # 0x43e18c-0x43e19a
                        break
                    count = count >> 1                               # 0x43e174 sar
                    if count == 0:                                   # 0x43e176-0x43e17a
                        count = 1
                    size = i32(size + size)                          # 0x43e17f
                    halvings = halvings + 1                          # 0x43e181
                    if halvings >= 2:                                # 0x43e182-0x43e185
                        break
                patch = 0                                            # 0x43e19c-0x43e19e
                while patch < count:                                 # 0x43e1a1-0x43e1a4, 0x43e253-0x43e256
                    x_draw = m.call(0x4636fc, site=0x43e1aa)         # 0x43e1aa
                    x = remainder(x_draw, 64) + (column << 5) + -0x10    # 0x43e1af-0x43e1c6
                    y_draw = m.call(0x4636fc, site=0x43e1c9)         # 0x43e1c9
                    y = remainder(y_draw, 64) + (row << 5) + -0x10   # 0x43e1ce-0x43e1e5
                    half_size = quotient(size, 2)                    # 0x43e1e8-0x43e1ee
                    if half_size != 0:                               # 0x43e1f1-0x43e1f3
                        size_draw = m.call(0x4636fc, site=0x43e1f5)  # 0x43e1f5
                        size_extra = remainder(size_draw, half_size)     # 0x43e1fa-0x43e1fd
                    else:
                        size_extra = 0                               # 0x43e1ff
                    patch_size = size_extra + quotient(size, 2)      # 0x43e201-0x43e20c
                    half_percent = quotient(percent, 2)              # 0x43e20f-0x43e216
                    if half_percent != 0:                            # 0x43e219-0x43e21b
                        percent_draw = m.call(0x4636fc, site=0x43e21d)   # 0x43e21d
                        percent_extra = remainder(percent_draw, half_percent)   # 0x43e222-0x43e227
                    else:
                        percent_extra = 0                            # 0x43e229
                    patch_percent = percent_extra + quotient(percent, 2)    # 0x43e22b-0x43e235
                    m.call(0x43dfe8, x, y, m.i32(PATCH_COLOR + pass_number * 4), patch_size, patch_percent,
                           site=0x43e24b)                            # 0x43e237-0x43e24b
                    patch = patch + 1                                # 0x43e250
                column = column + 1                                  # 0x43e25c
            row = row + 1                                            # 0x43e26f
        pass_number = pass_number + 1                                # 0x43e282
        if not pass_number < 5:                                      # 0x43e285-0x43e289
            break
    return None


def case(random, columns, rows, kinds, quit=0, sea=0.25, table=None, pixel_width=None, pixel_height=None):
    """kinds: row-major ground kinds; table: {(base, kind, pass): value} over the patch tables."""
    width = columns * 32 if pixel_width is None else pixel_width
    height = rows * 32 if pixel_height is None else pixel_height
    n = width * height
    colors = bytes(0x40 if random.random() < sea else random.choice([0x30, 0x10, 0x20, 0x38, 0x18])
                   for _ in range(n)).hex()
    globals_ = [[WORLD_WIDTH, 'i8', columns], [WORLD_HEIGHT, 'i8', rows], [COLOR_MAP, 'ptr', {'record': 'colors'}],
                [PICTURE_HEIGHT, 'i32', height], [ROW_LENGTH, 'i32', width], [QUIT_FLAG, 'u32', quit],
                [PROGRESS_BOX, 'u32', 0x9850], [SET_DLG_ITEM_INT_SLOT, 'u32', SET_DLG_ITEM_INT_STAND_IN]]
    for k, kind in enumerate(kinds):
        globals_.append([GROUND_KIND + (k // columns) * 400 + (k % columns) * 10, 'i8', kind])
    for (base, kind, pass_number), value in (table or {}).items():
        globals_.append([base + kind * 20 + pass_number * 4, 'i32', value])
    return {'globals': globals_, 'records': {'colors': {'size': max(1, n), 'fields': [[0, 'bytes', colors]] if n else []}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    yield dict(case(random, 1, 1, [2], quit=1), note='quit flag set: returns at pass 0, row 0')
    yield dict(case(random, 1, 0, [2]), note='world height 0: five passes over no rows')
    yield dict(case(random, 0, 2, []), note='world width 0: the bar calls of rows 0 in each pass')
    yield dict(case(random, 1, 1, [0]), note='an ocean cell (kind 0, every count 0): a halving makes the count 1, size 0, no paint')
    for kind in (1, 2, 3, 4, 5):
        yield dict(case(random, 1, 1, [kind]), note='one cell of kind %d, the exe tables' % kind)
    yield dict(case(random, 1, 1, [3], sea=1.0), note='all sea: the patches draw but paint nothing')
    yield dict(case(random, 1, 1, [3], sea=0.0), note='no sea')
    yield dict(case(random, 3, 1, [1, 2, 5], pixel_width=96, pixel_height=32), note='a world 3 cells wide and 1 high')
    yield dict(case(random, 2, 2, [1, 2, 3, 5]), note='a 2 x 2 world, rows 0 and 1')
    yield dict(case(random, 1, 1, [2], table={(PATCH_COUNT, 2, 1): -3, (PATCH_COUNT, 2, 2): 1, (PATCH_COUNT, 2, 3): 0}),
               note='counts -3, 1 and 0: sar of -3 gives -2, -1; 1 halves to 0, then 1')
    yield dict(case(random, 1, 1, [2], table={(PATCH_SIZE, 2, 1): 1, (PATCH_SIZE, 2, 2): 3, (PATCH_SIZE, 2, 3): -9}),
               note='sizes 1, 3 and -9: size / 2 rounds toward zero, a negative size paints nothing')
    yield dict(case(random, 1, 1, [3], table={(PATCH_PERCENT, 3, 1): 1, (PATCH_PERCENT, 3, 2): 3, (PATCH_PERCENT, 3, 3): -11}),
               note='percents 1, 3 and -11: no percent draw for 1; a negative percent paints nothing')
    yield dict(case(random, 1, 1, [5], table={(PATCH_COUNT, 5, 0): 2, (PATCH_SIZE, 5, 0): 6, (PATCH_PERCENT, 5, 0): 100}),
               note='pass 0 given patches (the exe has none)')
    yield dict(case(random, 2, 2, [1, 1, 1, 1], pixel_width=40, pixel_height=36),
               note='picture 40 x 36 pixels, smaller than the cells: patches clipped at the right and bottom')
    for _ in range(runs):
        columns, rows = random.choice([(1, 1), (2, 1), (1, 2), (2, 2)])
        kinds = [random.randrange(6) for _ in range(columns * rows)]
        table = {}
        if random.random() < 0.2:
            table[(random.choice([PATCH_COUNT, PATCH_SIZE, PATCH_PERCENT]), random.choice(kinds), random.randrange(5))] = \
                random.randrange(-4, 30)
        yield case(random, columns, rows, kinds, sea=random.choice([0, 0.25, 0.7]), table=table)
