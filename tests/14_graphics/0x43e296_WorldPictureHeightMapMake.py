# Formula of 0x43e296 WorldPictureHeightMapMake, from
# rewrite\pseudocode\14_graphics\0x43e296_WorldPictureHeightMapMake.md
# Stand-ins as in the other world picture steps' files:
# - WorldBuildMessagePumpAndQuitCheck 0x438944 runs as its own formula file; its message pump 0x4411b8 is stubbed
#   (answer 0). The quit flag 0x4dd918 is the case's, so the quit return is reached (pass 2, row 0, after pass 1).
# - SetDlgItemInt (0x465a5b, import slot 0x580244, no fake): each case points the slot at 0x4129a9 (never reached
#   here, stdcall ret 0x10 with 4 arguments), stubbed (answer 1), so the progress bar calls are logged on both sides.
# - VideoTick 0x454266 is stubbed (answer 0); its calls are compared.
# Size: the cases use worlds of 1 x 1 to 2 x 2 cells (pictures of 32 x 32 to 64 x 64 pixels; the height map is a
# record and is covered whole), with the picture size in pixels set to the cells x 32 (a few edge cases smaller).
# A mountains cell makes 150 bumps of up to 48 x 48 pixels, which passes the harness's 2,000,000-block limit, so
# each case sets the bump count (kind table + 4) of the kinds it uses, mostly 0 to 6; the edge cases also run one
# cell of each kind with the exe's own counts (ocean 40, swamp 10, forest 2, plains 1, kind 4 25; mountains with
# 30). Some cases also set the slope minimum, maximum and flat top; the peak tables are the exe's, but for one
# case that points a kind at a peak table record of its own (zero, small and negative peaks).
ADDRESS = 0x43e296
KEEP = 12
SET_DLG_ITEM_INT_SLOT, SET_DLG_ITEM_INT_STAND_IN = 0x580244, 0x4129a9
STUBS = {0x4411b8: 0, 0x454266: 0, SET_DLG_ITEM_INT_STAND_IN: 1}
PROGRESS_BOX, QUIT_FLAG = 0x4d2d10, 0x4dd918
HEIGHT_MAP, PICTURE_HEIGHT, ROW_LENGTH = 0x4dd880, 0x4dd884, 0x4dd888
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b
GROUND_KIND = 0x4ee5a3                  # world cell + 5; cell (column, row) at + 400 row + 10 column
KIND_TABLE = 0x47f6e0                   # 32 bytes per ground kind 0 to 5


def formula(m):
    heights = m.u32(HEIGHT_MAP)                                      # 0x43e29f-0x43e2a4
    # pass 1: every cell's 32 x 32 block gets its kind's base height
    row = 0                                                          # 0x43e2a7-0x43e2a9
    while m.i8(WORLD_HEIGHT) > row:                                  # 0x43e2ac, 0x43e334-0x43e33e
        column = 0                                                   # 0x43e2b1-0x43e2b3
        while m.i8(WORLD_WIDTH) > column:                            # 0x43e2b6, 0x43e325-0x43e32f
            kind = m.i8(GROUND_KIND + row * 400 + column * 10)       # 0x43e2b8-0x43e2c9
            base_height = m.i32(KIND_TABLE + kind * 32)              # 0x43e2cd-0x43e2d0
            pixel_y = row * 32                                       # 0x43e2d6-0x43e2dc
            while row * 32 + 32 > pixel_y:                           # 0x43e2df, 0x43e314-0x43e320
                pixel_x = column * 32                                # 0x43e2e1-0x43e2e7
                while column * 32 + 32 > pixel_x:                    # 0x43e2ea, 0x43e303-0x43e30f
                    m.set_u16(u32(heights + (i32(pixel_y * m.i32(ROW_LENGTH)) + pixel_x) * 2), base_height)   # 0x43e2ec-0x43e2fc
                    pixel_x = pixel_x + 1                            # 0x43e300
                pixel_y = pixel_y + 1                                # 0x43e311
            column = column + 1                                      # 0x43e322
        row = row + 1                                                # 0x43e331
    # pass 2: the bumps of every cell
    row = 0                                                          # 0x43e344-0x43e346
    while m.i8(WORLD_HEIGHT) > row:                                  # 0x43e349, 0x43e59a-0x43e5a4
        if (row & 1) == 0:                                           # 0x43e34e-0x43e352
            quit = m.call(0x438944, site=0x43e354)                   # 0x43e354
            if quit != 0:                                            # 0x43e359-0x43e35b
                return None
            percent = quotient(i32(row * 50), m.i8(WORLD_HEIGHT))    # 0x43e363-0x43e371
            m.call(SET_DLG_ITEM_INT_STAND_IN, m.u32(PROGRESS_BOX), 12, percent, 0, site=0x43e37c)   # SetDlgItemInt 0x465a5b
        column = 0                                                   # 0x43e381-0x43e383
        while m.i8(WORLD_WIDTH) > column:                            # 0x43e386, 0x43e587-0x43e591
            if (column & 0xf) == 0:                                  # 0x43e38b-0x43e38f
                m.call(0x454266, site=0x43e391)                      # 0x43e391 VideoTick
            kind = m.i8(GROUND_KIND + row * 400 + column * 10)       # 0x43e396-0x43e3a7
            bump_count = m.i32(KIND_TABLE + 4 + kind * 32)           # 0x43e3ab-0x43e3b6
            slope_minimum = m.i32(KIND_TABLE + 0x10 + kind * 32)     # 0x43e3b9-0x43e3c4
            slope_maximum = m.i32(KIND_TABLE + 0x14 + kind * 32)     # 0x43e3c7-0x43e3d2
            peak_table = m.u32(KIND_TABLE + 0x1c + kind * 32)        # 0x43e3d5-0x43e3e0
            flat_top = m.i32(KIND_TABLE + 0x18 + kind * 32)          # 0x43e3e3-0x43e3ec
            bump = 0                                                 # 0x43e3ef-0x43e3f1
            if bump < bump_count:                                    # 0x43e3f4-0x43e3fa
                while True:
                    draw = m.call(0x4636fc, site=0x43e400)           # 0x43e400
                    center_x = remainder(draw, 31) + column * 32     # 0x43e405-0x43e415
                    draw = m.call(0x4636fc, site=0x43e418)           # 0x43e418
                    center_y = remainder(draw, 31) + row * 32        # 0x43e41d-0x43e42d
                    draw = m.call(0x4636fc, site=0x43e430)           # 0x43e430
                    draw = remainder(draw, 64)                       # 0x43e435-0x43e440
                    peak = m.i16(u32(peak_table + draw * 2)) * 8     # 0x43e441-0x43e44b
                    if peak < 0:                                     # 0x43e44e-0x43e452
                        peak_sign = -1                               # 0x43e454
                        peak = 0 - peak                              # 0x43e45b-0x43e45e
                    else:
                        peak_sign = 1                                # 0x43e460
                    draw = m.call(0x4636fc, site=0x43e467)           # 0x43e467
                    draw = remainder(draw, 16)                       # 0x43e46c-0x43e477
                    slope = i32(draw + slope_minimum)                # 0x43e478-0x43e47b
                    if slope > slope_maximum:                        # 0x43e47e-0x43e489
                        slope = slope_maximum
                    reach = quotient(i32(quotient(peak, 8) << 4), slope)   # 0x43e48c-0x43e4a0
                    pixel_x = center_x - reach                       # 0x43e4a3-0x43e4a6
                    while pixel_x < center_x + reach:                # 0x43e4a9, 0x43e567-0x43e56f
                        pixel_y = center_y - reach                   # 0x43e4ae-0x43e4b1
                        while pixel_y < center_y + reach:            # 0x43e4b4, 0x43e558-0x43e560
                            if pixel_x >= 0 and pixel_x < m.i32(ROW_LENGTH) and pixel_y >= 0 and pixel_y < m.i32(PICTURE_HEIGHT):   # 0x43e4b9-0x43e4db
                                across = abs(pixel_x - center_x) * 8     # 0x43e4dd-0x43e4ec
                                down = abs(pixel_y - center_y) * 8       # 0x43e4ee-0x43e4fa
                                if down < across:                    # 0x43e4fd-0x43e4ff
                                    distance = across + (down >> 1)  # 0x43e501-0x43e508
                                else:
                                    distance = down + (across >> 1)  # 0x43e50a-0x43e50e
                                distance = i32(distance * slope)     # 0x43e511-0x43e514
                                distance = quotient(distance, 16)    # 0x43e517-0x43e521
                                if distance < peak:                  # 0x43e524-0x43e52a
                                    if distance > flat_top:          # 0x43e52c-0x43e532
                                        lowered_by = distance        # 0x43e534-0x43e537
                                    else:
                                        lowered_by = flat_top        # 0x43e539
                                    change = i32((peak - lowered_by) * peak_sign)   # 0x43e53c-0x43e541
                                    index = i32(pixel_y * m.i32(ROW_LENGTH) + pixel_x)   # 0x43e545-0x43e54e
                                    place = u32(heights + index * 2)
                                    m.set_u16(place, m.u16(place) + (change & 0xffff))   # 0x43e550-0x43e553
                            pixel_y = pixel_y + 1                    # 0x43e557
                        pixel_x = pixel_x + 1                        # 0x43e566
                    bump = bump + 1                                  # 0x43e575
                    if not bump < bump_count:                        # 0x43e578-0x43e57e
                        break
            column = column + 1                                      # 0x43e584
        row = row + 1                                                # 0x43e597
    return None


def case(random, columns, rows, kinds, counts=None, quit=0, pixel_width=None, pixel_height=None, table=None, peaks=None):
    """kinds: row-major ground kinds; counts: {kind: bump count}; table: {(kind, offset): value}."""
    width = columns * 32 if pixel_width is None else pixel_width
    height = rows * 32 if pixel_height is None else pixel_height
    globals_ = [[WORLD_WIDTH, 'i8', columns], [WORLD_HEIGHT, 'i8', rows], [HEIGHT_MAP, 'ptr', {'record': 'heights'}],
                [PICTURE_HEIGHT, 'i32', height], [ROW_LENGTH, 'i32', width], [QUIT_FLAG, 'u32', quit],
                [PROGRESS_BOX, 'u32', 0x9850], [SET_DLG_ITEM_INT_SLOT, 'u32', SET_DLG_ITEM_INT_STAND_IN]]
    for k, kind in enumerate(kinds):
        globals_.append([GROUND_KIND + (k // columns) * 400 + (k % columns) * 10, 'i8', kind])
    for kind, count in (counts or {}).items():
        globals_.append([KIND_TABLE + kind * 32 + 4, 'i32', count])
    for (kind, offset), value in (table or {}).items():
        globals_.append([KIND_TABLE + kind * 32 + offset, 'i32', value])
    records = {'heights': {'size': max(2, columns * 32 * rows * 32 * 2)}}
    if peaks is not None:
        kind, values = peaks
        records['peaks'] = {'size': 128, 'fields': [[0, 'i16', values, 2]]}
        globals_.append([KIND_TABLE + kind * 32 + 0x1c, 'ptr', {'record': 'peaks'}])
    return {'globals': globals_, 'records': records, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    small = {0: 2, 1: 2, 2: 2, 3: 2, 4: 2, 5: 2}
    yield dict(case(random, 1, 1, [0], quit=1), note='quit flag set: pass 1 done, returns at pass 2 row 0 with no draws')
    yield dict(case(random, 0, 1, []), note='world width 0: nothing written, one bar call')
    yield dict(case(random, 1, 0, [0]), note='world height 0: nothing')
    for kind, count, note in ((0, 40, 'ocean'), (1, 10, 'swamp'), (2, 2, 'forest'), (3, 1, 'plains'), (4, 25, 'kind 4'),
                              (5, 30, 'mountains (30 of its 150 bumps)')):
        yield dict(case(random, 1, 1, [kind], counts={kind: count}), note='one %s cell, %d bumps' % (note, count))
    yield dict(case(random, 2, 2, [0, 1, 2, 5], counts={0: 0, 1: 0, 2: 0, 5: 0}),
               note='bump counts 0: the base heights alone (-5, 2, 1, 1)')
    yield dict(case(random, 2, 1, [3, 4], counts={3: -1, 4: -7}), note='negative bump counts: no bump')
    yield dict(case(random, 2, 2, [5, 5, 5, 5], counts={5: 2}, table={(5, 0x10): 20, (5, 0x14): 9}),
               note='slope minimum 20 above the maximum 9: every slope held to 9')
    yield dict(case(random, 1, 1, [4], counts={4: 3}, table={(4, 0x18): 60}), note='flat top 60: the flat part wide')
    yield dict(case(random, 1, 1, [4], counts={4: 3}, table={(4, 0x18): -50}), note='negative flat top')
    yield dict(case(random, 1, 1, [2], counts={2: 2}, table={(2, 0x10): 1, (2, 0x14): 0}),
               note='slope maximum 0: the reach divides by 0 (a fault on both sides)')
    yield dict(case(random, 1, 1, [3], counts={3: 6}, peaks=(3, [0, 1, -1, 2, -2, 7, -7, 0] * 8)),
               note='a peak table record of zero, small and negative peaks')
    yield dict(case(random, 2, 2, [5, 0, 1, 4], counts=small, pixel_width=40, pixel_height=50),
               note='picture 40 x 50 pixels, smaller than the 2 x 2 cells: pass 1 rows overlap, bumps clipped')
    yield dict(case(random, 1, 1, [0], counts={0: 1}, table={(0, 0): 0x12345}), note='base height above 16 bits: the low 16 bits')
    yield dict(case(random, 2, 2, [0, 0, 0, 0], counts={0: 3}), note='2 x 2 ocean: bumps across the cell edges')
    for _ in range(runs):
        columns, rows = random.choice([(1, 1), (2, 1), (1, 2), (2, 2)])
        kinds = [random.randrange(6) for _ in range(columns * rows)]
        counts = {kind: random.choice([0, 1, 2, 3, 4, 6]) for kind in set(kinds)}
        table = {}
        if random.random() < 0.25:
            kind = random.choice(kinds)
            table[(kind, 0x10)] = random.randrange(4, 20)        # a slope of 4 or more keeps the reach within 48
            table[(kind, 0x14)] = random.randrange(4, 20)
            table[(kind, 0x18)] = random.randrange(-5, 40)
            table[(kind, 0)] = random.randrange(-100, 100)
        yield case(random, columns, rows, kinds, counts=counts, table=table)
