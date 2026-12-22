# Formula of 0x43ea14 WorldPictureShadesMake, from rewrite\pseudocode\14_graphics\0x43ea14_WorldPictureShadesMake.md
# Callees: WorldPicturePixelShadeAndShadow 0x43e88c and WorldPictureColorBandOfHeightAndSlope 0x43e85b run as
# their own formula files (14_graphics). Stand-ins as in the other world picture steps' files:
# - WorldBuildMessagePumpAndQuitCheck 0x438944 runs as its own formula file; its message pump 0x4411b8 is stubbed
#   (answer 0). The quit flag 0x4dd918 is the case's, so the quit return is reached (at row 0).
# - SetDlgItemInt (0x465a5b, import slot 0x580244, no fake): each case points the slot at 0x4129a9 (never reached
#   here, stdcall ret 0x10 with 4 arguments), stubbed (answer 1), so the progress bar calls are logged on both sides.
# - VideoTick 0x454266 is stubbed (answer 0); its calls are compared.
# The routine reads the picture's size in pixels only, so the cases use small pictures (1 to 24 pixels wide, 1 to
# 40 rows, so rows 16 and 32 are reached; the height map and color map are records, covered whole). The heights
# reach every band of 0x43e85b (below 0, 640 and more, steep slopes) and many color bytes are band 0x38.
ADDRESS = 0x43ea14
KEEP = 16
SET_DLG_ITEM_INT_SLOT, SET_DLG_ITEM_INT_STAND_IN = 0x580244, 0x4129a9
STUBS = {0x4411b8: 0, 0x454266: 0, SET_DLG_ITEM_INT_STAND_IN: 1}
PROGRESS_BOX, QUIT_FLAG = 0x4d2d10, 0x4dd918
COLOR_MAP, HEIGHT_MAP, PICTURE_HEIGHT, ROW_LENGTH = 0x4dd87c, 0x4dd880, 0x4dd884, 0x4dd888
SLOPE_LENGTH, HORIZON = 0x4dd890, 0x4dd894


def formula(m):
    y = 0                                                            # 0x43ea1d
    while y < m.i32(PICTURE_HEIGHT):                                 # 0x43ea1f, 0x43eb90-0x43eb96
        if (y & 0xf) == 0:                                           # 0x43ea24-0x43ea2a
            if m.call(0x438944, site=0x43ea2c) != 0:                 # 0x43ea2c-0x43ea31
                return None                                          # 0x43ea33
            bar = quotient(i32(y * 0x64), m.i32(PICTURE_HEIGHT))     # 0x43ea3b-0x43ea3f
            m.call(SET_DLG_ITEM_INT_STAND_IN, m.u32(PROGRESS_BOX), 0xc, bar, 0, site=0x43ea4e)   # SetDlgItemInt 0x465a5b
        m.call(0x454266, site=0x43ea53)                              # 0x43ea53 VideoTick
        m.set_u32(HORIZON, 0)                                        # 0x43ea58-0x43ea5a
        x = m.i32(ROW_LENGTH) - 1                                    # 0x43ea5f-0x43ea65
        if x >= 0:                                                   # 0x43ea66-0x43ea68
            while True:
                row_offset = i32(y * m.i32(ROW_LENGTH))
                height = m.i16(u32(m.u32(HEIGHT_MAP) + (row_offset + x) * 2))       # 0x43ea6e-0x43ea7e
                band = m.u8(u32(m.u32(COLOR_MAP) + row_offset + x)) & 0xf8          # 0x43ea82-0x43ea9b
                if band == 0x38:                                     # 0x43ea9e-0x43eaa2
                    bump_chance_draw = m.call(0x4636fc, site=0x43eaa4)   # 0x43eaa4
                    if remainder(bump_chance_draw, 6) == 0:          # 0x43eaa9-0x43eab3
                        bump_draw = m.call(0x4636fc, site=0x43eab5)  # 0x43eab5
                        height = height + (remainder(bump_draw, 8) + 0x20)   # 0x43eaba-0x43eac9
                if x < m.i32(ROW_LENGTH) - 2:                        # 0x43eacb-0x43ead5
                    right_height = m.i16(u32(m.u32(HEIGHT_MAP) + (i32(y * m.i32(ROW_LENGTH)) + x) * 2 + 4))   # 0x43ead7-0x43eaec
                else:
                    right_height = height                            # 0x43eaee
                if y >= 2:                                           # 0x43eaf0-0x43eaf3
                    up_height = m.i16(u32(m.u32(HEIGHT_MAP) + (i32((y - 2) * m.i32(ROW_LENGTH)) + x) * 2))    # 0x43eaf5-0x43eb0b
                else:
                    up_height = height                               # 0x43eb0d
                shade = m.call(0x43e88c, height, right_height, up_height, site=0x43eb12)   # 0x43eb0f-0x43eb17
                new_band = m.call(0x43e85b, height, m.i32(SLOPE_LENGTH), site=0x43eb21)    # 0x43eb1a-0x43eb26
                if new_band == 0:                                    # 0x43eb29-0x43eb2b
                    band = m.u8(u32(m.u32(COLOR_MAP) + i32(y * m.i32(ROW_LENGTH)) + x)) & 0xf8   # 0x43eb2d-0x43eb49
                else:
                    band = new_band                                  # 0x43eb26
                    if band == 0x20 and shade > 2:                   # 0x43eb4b-0x43eb55
                        darken_draw = m.call(0x4636fc, site=0x43eb57)    # 0x43eb57
                        shade = shade - remainder(darken_draw, 2)    # 0x43eb5c-0x43eb68
                m.set_u8(u32(m.u32(COLOR_MAP) + i32(y * m.i32(ROW_LENGTH)) + x), (band & 0xff) | (shade & 0xff))   # 0x43eb6b-0x43eb83
                x = x - 1                                            # 0x43eb86
                if not x >= 0:                                       # 0x43eb86-0x43eb89
                    break
        y = y + 1                                                    # 0x43eb8f
    return None


def case(random, width, height, heights=None, colors=None, quit=0, band38=0.4, spread=None):
    n = width * height
    if heights is None:
        kind = spread or random.choice(['flat', 'hills', 'steep', 'mixed'])
        if kind == 'flat':
            heights = [random.randrange(-3, 6) for _ in range(n)]
        elif kind == 'hills':
            heights = [random.randrange(-40, 200) for _ in range(n)]
        elif kind == 'steep':
            heights = [random.randrange(-200, 1200) for _ in range(n)]
        else:
            heights = [random.choice([random.randrange(-32768, 32768), random.randrange(600, 700), random.randrange(-10, 10)])
                       for _ in range(n)]
    if colors is None:
        colors = [random.choice([0x38, 0x3a, 0x3f]) if random.random() < band38 else
                  random.choice([0x30, 0x40, 0x47, 0x20, 0x18, 0x28, 0x48, 0x10, 0xf8, 0x00]) for _ in range(n)]
    records = {'heights': {'size': max(2, 2 * n), 'fields': [[0, 'bytes', b''.join((h & 0xffff).to_bytes(2, 'little') for h in heights).hex()]] if n else []},
               'colors': {'size': max(1, n), 'fields': [[0, 'bytes', bytes(colors).hex()]] if n else []}}
    return {'globals': [[COLOR_MAP, 'ptr', {'record': 'colors'}], [HEIGHT_MAP, 'ptr', {'record': 'heights'}],
                        [PICTURE_HEIGHT, 'i32', height], [ROW_LENGTH, 'i32', width], [QUIT_FLAG, 'u32', quit],
                        [PROGRESS_BOX, 'u32', 0x9850], [SET_DLG_ITEM_INT_SLOT, 'u32', SET_DLG_ITEM_INT_STAND_IN],
                        [SLOPE_LENGTH, 'i32', random.randrange(0, 50)], [HORIZON, 'i32', random.randrange(-100, 100)]],
            'records': records, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    yield dict(case(random, 8, 8, quit=1), note='quit flag set: returns at the first check (row 0)')
    yield dict(case(random, 8, 0), note='picture height 0: nothing')
    yield dict(case(random, 0, 18), note='picture width 0: rows only (ticks, horizon reset, bars at rows 0 and 16)')
    yield dict(case(random, 1, 3), note='one column: the right neighbor is the pixel itself')
    yield dict(case(random, 2, 3), note='two columns: no right neighbor in the picture')
    yield dict(case(random, 3, 3), note='three columns: column 0 reads column 2')
    yield dict(case(random, 6, 2), note='two rows: no up neighbor')
    yield dict(case(random, 6, 6, colors=[0x38] * 36), note='all band 0x38: the 1-in-6 bump draw on every pixel')
    yield dict(case(random, 6, 6, colors=[0x38] * 36, heights=[639] * 36), note='band 0x38 at height 639: the bump lifts to 0x10')
    yield dict(case(random, 6, 6, heights=[-1] * 36), note='all below 0: sea band 0x40')
    yield dict(case(random, 6, 6, heights=[0] * 36), note='all height 0: water shading, the band kept')
    yield dict(case(random, 6, 6, heights=[640] * 36), note='all 640: band 0x10')
    yield dict(case(random, 6, 6, heights=[(x % 2) * 900 for x in range(36)]), note='alternate 0 and 900: steep slopes, band 0x20 and darkening')
    yield dict(case(random, 20, 33, spread='steep'), note='33 rows: bars at rows 0, 16 and 32')
    yield dict(case(random, 6, 6, heights=[32767, -32768] * 18), note='16-bit extremes')
    for _ in range(runs):
        yield case(random, random.randrange(1, 25), random.randrange(1, 41), band38=random.choice([0, 0.4, 0.9]))
