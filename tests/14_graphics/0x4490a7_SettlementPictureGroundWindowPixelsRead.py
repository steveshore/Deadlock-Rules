# Formula of 0x4490a7 SettlementPictureGroundWindowPixelsRead, from
# rewrite\pseudocode\14_graphics\0x4490a7_SettlementPictureGroundWindowPixelsRead.md
# (a callee of 0x449bd3, lot G). A small world picture: color map and height buffer records of
# width x height bytes (width, height 1 to 12; 0x4dd888 is the row width), so the 7 x 7 window runs off
# every edge. The memset 0x45f34c runs as its formula file. The outputs start with junk.
ADDRESS = 0x4490a7
KEEP = 30
COLOUR_MAP, HEIGHT_BUFFER, WORLD_HEIGHT, WORLD_WIDTH = 0x4dd87c, 0x4dd880, 0x4dd884, 0x4dd888


def formula(m, left_column, top_row, colors, heights):
    colour_source = u32(i32(top_row * m.i32(WORLD_WIDTH)) + left_column + m.u32(COLOUR_MAP))     # 0x4490b1-0x4490bd
    height_source = u32(i32(top_row * m.i32(WORLD_WIDTH)) + left_column + m.u32(HEIGHT_BUFFER))  # 0x4490c3-0x4490cf
    m.call(0x45f34c, colors, 0, 0x31, site=0x4490dc)                  # 0x4490d5-0x4490e1
    m.call(0x45f34c, heights, 0, 0xc4, site=0x4490eb)                 # 0x4490e4-0x4490f3
    window_row = 0                                                    # 0x4490f6-0x4490f8
    while True:                                                       # 0x4490fb-0x449164
        if top_row + window_row >= 0 and top_row + window_row < m.i32(WORLD_HEIGHT):     # 0x4490fb-0x449111
            window_column = 0                                         # 0x449113
            while True:
                if left_column + window_column >= 0 and left_column + window_column < m.i32(WORLD_WIDTH):  # 0x449115-0x449125
                    m.set_u8(colors, m.u8(colour_source))             # 0x449127-0x44912c
                    m.set_u32(heights, m.u8(height_source) << 3)      # 0x44912e-0x449138
                colors = u32(colors + 1)                              # 0x44913a
                heights = u32(heights + 4)                            # 0x44913d
                colour_source = u32(colour_source + 1)                # 0x449141
                height_source = u32(height_source + 1)                # 0x449142
                window_column += 1                                    # 0x449143
                if not window_column < 7:                             # 0x449144-0x449147
                    break
        colour_source = u32(colour_source + m.i32(WORLD_WIDTH) - 7)   # 0x449149-0x449151
        height_source = u32(height_source + m.i32(WORLD_WIDTH) - 7)   # 0x449153-0x44915b
        window_row += 1                                               # 0x44915d
        if not window_row < 7:                                        # 0x449160-0x449164
            break
    return None


def case(random, left, top, width, height):
    # the pictures sit 16 bytes into records with 16 bytes of margin each side (reads off the world stay inside)
    size = width * height + 32
    return {'arguments': {'left_column': left, 'top_row': top, 'colors': {'record': 'colors'},
                          'heights': {'record': 'heights'}},
            'globals': [[COLOUR_MAP, 'ptr', {'record': 'colour_map', 'offset': 16}],
                        [HEIGHT_BUFFER, 'ptr', {'record': 'height_map', 'offset': 16}],
                        [WORLD_HEIGHT, 'i32', height], [WORLD_WIDTH, 'i32', width]],
            'records': {'colour_map': {'size': size, 'fields': [[0, 'bytes', bytes(random.getrandbits(8) for _ in range(size)).hex()]]},
                        'height_map': {'size': size, 'fields': [[0, 'bytes', bytes(random.getrandbits(8) for _ in range(size)).hex()]]},
                        'colors': {'size': 49, 'fields': [[0, 'bytes', bytes(random.getrandbits(8) for _ in range(49)).hex()]]},
                        'heights': {'size': 196, 'fields': [[0, 'bytes', bytes(random.getrandbits(8) for _ in range(196)).hex()]]}}}


def cases(random, runs):
    for left, top, width, height in ((0, 0, 7, 7), (0, 0, 12, 12), (-1, 0, 12, 12), (5, 5, 12, 12), (6, 6, 12, 12),
                                     (0, -1, 12, 12), (-1, -2, 8, 8), (2, 0, 12, 3), (0, 2, 3, 12), (-1, -1, 1, 1)):
        c = case(random, left, top, width, height)
        c['note'] = 'window at (%d, %d) on a %d x %d world picture' % (left, top, width, height)
        yield c
    for _ in range(runs):
        width, height = random.randrange(1, 13), random.randrange(1, 13)
        yield case(random, random.randrange(-1, width + 1), random.randrange(-1, height + 1), width, height)
