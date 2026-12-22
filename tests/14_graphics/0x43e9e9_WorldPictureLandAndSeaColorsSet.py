# Formula of 0x43e9e9 WorldPictureLandAndSeaColorsSet, from
# rewrite\pseudocode\14_graphics\0x43e9e9_WorldPictureLandAndSeaColorsSet.md
# The routine reads only the pixel count 0x4dd88c, so the cases use short pictures (0 to 300 pixels) whose height
# map and color map are records; the whole of each buffer is covered. The color map record is 4 bytes longer than
# the count, so a write past the count would show.
ADDRESS = 0x43e9e9
KEEP = 24
COLOR_MAP, HEIGHT_MAP, PIXEL_COUNT = 0x4dd87c, 0x4dd880, 0x4dd88c


def formula(m):
    height_pixel = m.u32(HEIGHT_MAP)                                 # 0x43e9e9
    colour_pixel = m.u32(COLOR_MAP)                                  # 0x43e9ef
    index = 0                                                        # 0x43e9f4-0x43e9f6
    while index < m.i32(PIXEL_COUNT):                                # 0x43ea0b-0x43ea11
        if m.i16(height_pixel) <= 0:                                 # 0x43e9f8-0x43e9fc
            m.set_u8(colour_pixel, 0x40)                             # 0x43e9fe-0x43ea01 sea
        else:
            m.set_u8(colour_pixel, 0x30)                             # 0x43ea03 land
        height_pixel = height_pixel + 2                              # 0x43ea06
        colour_pixel = colour_pixel + 1                              # 0x43ea09
        index = index + 1                                            # 0x43ea0a
    return None


def case(random, heights, count=None):
    n = len(heights)
    data = b''.join((h & 0xffff).to_bytes(2, 'little') for h in heights).hex()
    colors = bytes(random.randrange(256) for _ in range(n + 4)).hex()
    return {'globals': [[COLOR_MAP, 'ptr', {'record': 'colors'}], [HEIGHT_MAP, 'ptr', {'record': 'heights'}],
                        [PIXEL_COUNT, 'i32', n if count is None else count]],
            'records': {'heights': {'size': max(2, 2 * n), 'fields': [[0, 'bytes', data]] if n else []},
                        'colors': {'size': n + 4, 'fields': [[0, 'bytes', colors]]}}}


def cases(random, runs):
    yield dict(case(random, []), note='pixel count 0: nothing written')
    yield dict(case(random, [5, 5], count=-1), note='negative pixel count: nothing written')
    yield dict(case(random, [0, -1, 1, -32768, 32767, 2, -2, 0x100, -0x100]),
               note='heights 0, -1, 1, the 16-bit limits, 256 and -256 (low byte 0)')
    yield dict(case(random, [1] * 7), note='all land')
    yield dict(case(random, [0] * 7), note='all height 0: sea')
    for _ in range(runs):
        n = random.randrange(1, 300)
        spread = random.choice([3, 300, 32768])
        yield case(random, [random.randrange(-spread, spread) for _ in range(n)])
