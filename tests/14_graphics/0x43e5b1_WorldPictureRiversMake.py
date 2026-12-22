# Formula of 0x43e5b1 WorldPictureRiversMake, from rewrite\pseudocode\14_graphics\0x43e5b1_WorldPictureRiversMake.md
# Callees and stand-ins (the same in every world picture step's file):
# - WorldBuildMessagePumpAndQuitCheck 0x438944 runs as its own formula file; the message pump 0x4411b8 it calls
#   reaches Windows and is stubbed on both sides (answer 0). The quit flag 0x4dd918 is the case's, so the quit
#   return is reached (at row 0, the first check).
# - SetDlgItemInt (0x465a5b jumps through the import slot 0x580244) has no fake and its thunk's row has no
#   Arguments cell. Each case points the slot at 0x4129a9 (a game routine none of these steps reaches, stdcall
#   ret 0x10 with 4 arguments, like SetDlgItemInt), which is stubbed (answer 1), so both sides log the progress
#   bar calls (window, control 12, percent, 0) as calls of 0x4129a9.
# - VideoTick 0x454266 is stubbed on both sides (answer 0): its calls are compared, which checks where the movie
#   ticks fall; with no movie window its real code does nothing.
# The routine reads the picture's size in pixels only, so the cases use small pictures (1 to 40 pixels a side; the
# height map and the color map are records and are covered whole) with many pixels of height 1, so that rivers
# start (1 draw in 40) and climb; the heights are 0 to 9 (some negative) and some color bytes are already band 0x40.
ADDRESS = 0x43e5b1
KEEP = 16
SET_DLG_ITEM_INT_SLOT, SET_DLG_ITEM_INT_STAND_IN = 0x580244, 0x4129a9
STUBS = {0x4411b8: 0, 0x454266: 0, SET_DLG_ITEM_INT_STAND_IN: 1}
PROGRESS_BOX, QUIT_FLAG = 0x4d2d10, 0x4dd918
COLOR_MAP, HEIGHT_MAP, PICTURE_HEIGHT, ROW_LENGTH = 0x4dd87c, 0x4dd880, 0x4dd884, 0x4dd888


def formula(m):
    width = lambda: m.i32(ROW_LENGTH)
    height = lambda: m.i32(PICTURE_HEIGHT)
    heights = lambda: m.u32(HEIGHT_MAP)
    colors = lambda: m.u32(COLOR_MAP)
    row = 0                                                          # 0x43e5ba-0x43e5bc
    while row < height():                                            # 0x43e5bf, 0x43e845-0x43e84e
        if (row & 0xf) == 0:                                         # 0x43e5c4-0x43e5c8
            if m.call(0x438944, site=0x43e5ca) != 0:                 # 0x43e5ca-0x43e5d1
                return None
            percent = quotient(i32(row * 100), height())             # 0x43e5d9-0x43e5de
            m.call(SET_DLG_ITEM_INT_STAND_IN, m.u32(PROGRESS_BOX), 0xc, percent, 0, site=0x43e5ed)   # SetDlgItemInt 0x465a5b
        m.call(0x454266, site=0x43e5f2)                              # 0x43e5f2 VideoTick
        column = 0                                                   # 0x43e5f7-0x43e5f9
        while column < width():                                      # 0x43e5fc, 0x43e833-0x43e83c
            if m.u16(u32(heights() + (i32(row * width()) + column) * 2)) != 1:   # 0x43e601-0x43e618
                column = column + 1                                  # next_column
                continue
            draw = m.call(0x4636fc, site=0x43e61e)                   # 0x43e61e
            if remainder(draw, 40) != 0:                             # 0x43e623-0x43e62d
                column = column + 1
                continue
            river_column = column                                    # 0x43e633
            river_row = row                                          # 0x43e636
            river_height = m.i16(u32(heights() + (i32(row * width()) + column) * 2))   # 0x43e639-0x43e64f
            if river_height < 0:                                     # 0x43e652-0x43e656
                column = column + 1
                continue
            while True:                                              # 0x43e65c; tested at 0x43e823-0x43e82a
                best_height = 0                                      # 0x43e65c-0x43e65e
                neighbour_row = river_row - 1                        # 0x43e661
                while neighbour_row <= river_row + 1:                # 0x43e664, 0x43e6ee-0x43e6f3
                    neighbour_column = river_column - 1              # 0x43e669
                    while neighbour_column <= river_column + 1:      # 0x43e66c, 0x43e6e6-0x43e6eb
                        if not (river_column == neighbour_column and river_row == neighbour_row) \
                                and neighbour_column >= 0 and neighbour_row >= 0 \
                                and neighbour_column < width() and neighbour_row < height():   # 0x43e66e-0x43e68c
                            neighbour_height = m.i16(u32(heights() + (i32(neighbour_row * width()) + neighbour_column) * 2))   # 0x43e68e-0x43e6a3
                            if not river_height - 2 >= neighbour_height \
                                    and not neighbour_height < best_height \
                                    and (m.u8(u32(colors() + i32(neighbour_row * width()) + neighbour_column)) & 0xf8) != 0x40:   # 0x43e6a6-0x43e6d7
                                best_height = neighbour_height       # 0x43e6d9-0x43e6dc
                                best_column = neighbour_column       # 0x43e6df
                                best_row = neighbour_row             # 0x43e6e2
                        neighbour_column = neighbour_column + 1      # 0x43e6e5
                    neighbour_row = neighbour_row + 1                # 0x43e6ed
                if best_height == 0:                                 # 0x43e6f9-0x43e6fd
                    break                                            # go to next_column
                row_start = u32(colors() + i32(river_row * width()))     # 0x43e703-0x43e711
                m.set_u8(row_start + river_column, m.u8(row_start + river_column) & 7)    # 0x43e714
                row_start = u32(colors() + i32(river_row * width()))     # 0x43e718-0x43e726
                m.set_u8(row_start + river_column, m.u8(row_start + river_column) | 0x40)   # 0x43e729
                if river_column < width() - 1:                       # 0x43e72d-0x43e735
                    row_start = u32(colors() + i32(river_row * width()))     # 0x43e737-0x43e745
                    m.set_u8(row_start + river_column + 1, m.u8(row_start + river_column + 1) & 7)    # 0x43e748
                    row_start = u32(colors() + i32(river_row * width()))     # 0x43e74d-0x43e75b
                    m.set_u8(row_start + river_column + 1, m.u8(row_start + river_column + 1) | 0x40)   # 0x43e75e
                if river_row < height() - 1:                         # 0x43e763-0x43e76b
                    row_start = u32(colors() + i32((river_row + 1) * width()))   # 0x43e76d-0x43e77c
                    m.set_u8(row_start + river_column, m.u8(row_start + river_column) & 7)    # 0x43e77f
                    row_start = u32(colors() + i32((river_row + 1) * width()))   # 0x43e783-0x43e792
                    m.set_u8(row_start + river_column, m.u8(row_start + river_column) | 0x40)   # 0x43e795
                if river_column < width() - 1 and river_row < height() - 1:     # 0x43e799-0x43e7ab
                    row_start = u32(colors() + i32((river_row + 1) * width()))   # 0x43e7ad-0x43e7bc
                    m.set_u8(row_start + river_column + 1, m.u8(row_start + river_column + 1) & 7)    # 0x43e7bf
                    row_start = u32(colors() + i32((river_row + 1) * width()))   # 0x43e7c4-0x43e7d3
                    m.set_u8(row_start + river_column + 1, m.u8(row_start + river_column + 1) | 0x40)   # 0x43e7d6
                if river_column != 0:                                # 0x43e7db-0x43e7dd
                    place = u32(colors() + river_column + i32(river_row * width()) - 1)
                    left = m.i8(place)                               # 0x43e7df-0x43e7ef
                    shade = (left & 7) - 1                           # 0x43e7f4-0x43e7f9
                    if shade < 0:                                    # 0x43e7fa-0x43e7fe
                        shade = 0
                    left = (left & 0xf8) | shade                     # 0x43e800-0x43e805
                    m.set_u8(place, left)                            # 0x43e807-0x43e816
                river_column = best_column                           # 0x43e81a
                river_row = best_row                                 # 0x43e81d
                river_height = best_height                           # 0x43e820
                if not river_height >= 0:                            # 0x43e823-0x43e82a
                    break
            column = column + 1                                      # 0x43e830 next_column
        row = row + 1                                                # 0x43e842
    return None


def case(random, width, height, heights=None, colors=None, quit=0, ones=0.5, sea=0.15):
    n = width * height
    if heights is None:
        heights = [1 if random.random() < ones else random.choice([0, 2, 3, 4, 5, 6, 7, 9, -1]) for _ in range(n)]
    if colors is None:
        colors = [random.choice([0x40, 0x41, 0x47]) if random.random() < sea else random.choice([0x30, 0x33, 0x37, 0x20, 0x18, 0x80, 0xc5, 0x10])
                  for _ in range(n)]
    records = {'heights': {'size': max(2, 2 * n), 'fields': [[0, 'bytes', b''.join((h & 0xffff).to_bytes(2, 'little') for h in heights).hex()]] if n else []},
               'colors': {'size': max(1, n), 'fields': [[0, 'bytes', bytes(colors).hex()]] if n else []}}
    return {'globals': [[COLOR_MAP, 'ptr', {'record': 'colors'}], [HEIGHT_MAP, 'ptr', {'record': 'heights'}],
                        [PICTURE_HEIGHT, 'i32', height], [ROW_LENGTH, 'i32', width], [QUIT_FLAG, 'u32', quit],
                        [PROGRESS_BOX, 'u32', 0x9850], [SET_DLG_ITEM_INT_SLOT, 'u32', SET_DLG_ITEM_INT_STAND_IN]],
            'records': records, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    yield dict(case(random, 16, 16, quit=1), note='quit flag set: returns at the first check (row 0), no draws')
    yield dict(case(random, 16, 0), note='picture height 0: nothing')
    yield dict(case(random, 0, 20), note='picture width 0: only the per-row checks, ticks and bar')
    yield dict(case(random, 1, 1, heights=[1]), note='one pixel of height 1: a river with no neighbors ends at once')
    yield dict(case(random, 12, 12, heights=[0] * 144), note='no height 1: no draws')
    yield dict(case(random, 12, 12, heights=[1] * 144, sea=0), note='all height 1: every pixel draws')
    yield dict(case(random, 12, 12, heights=[1] * 144, sea=1.0), note='all height 1, all band 0x40: rivers find no neighbor')
    climb = [1 + (x + y) // 2 for y in range(10) for x in range(10)]
    for k in range(4):
        yield dict(case(random, 10, 10, heights=[1] * 100, sea=0), note='all ones, seed %d' % k)
        yield dict(case(random, 10, 10, heights=climb, sea=0), note='a slope rising right and down, seed %d' % k)
    yield dict(case(random, 33, 34), note='rows 0, 16 and 32: three bar calls')
    yield dict(case(random, 8, 8, heights=[1, 0x101, -0x7fff, 1] * 16), note='0x101 and 0x8001 (low byte 1) are not height 1: the 16-bit test')
    for _ in range(runs):
        width, height = random.randrange(1, 41), random.randrange(1, 41)
        yield case(random, width, height, ones=random.choice([0.1, 0.5, 0.9]), sea=random.choice([0, 0.15, 0.5]))
