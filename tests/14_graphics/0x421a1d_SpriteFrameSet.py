# Formula of 0x421a1d SpriteFrameSet, from
# rewrite\pseudocode\14_graphics\0x421a1d_SpriteFrameSet.md
# SpriteChangedAreaAddRectangle 0x4218de runs as the exe's own code (its formula file on the formula side).
ADDRESS = 0x421a1d
KEEP = 40
AREA = 0x4bce78
FRAMES = 6


def formula(m, sprite, frame_number):
    frame_number = i32(frame_number)                                         # 0x421a22
    m.call(0x4218de, m.i16(sprite + 0xe), m.i16(sprite + 0x10),              # 0x421a28-0x421a3c
           m.i16(sprite + 0x12), m.i16(sprite + 0x14), site=0x421a3c)
    m.set_u16(sprite + 0x1e, m.u16(sprite + 0x20))                           # 0x421a41-0x421a45
    frame_list = m.u32(sprite + 0x1a)                                        # 0x421a49-0x421a4e
    record = u32(frame_list + frame_number * 16)
    if m.u32(u32(record + 0x8)) == 0 or (m.u16(u32(record + 0x4)) == 0 and m.u16(u32(record + 0x6)) == 0):   # 0x421a51-0x421a76
        m.set_u32(sprite + 0x16, m.u32(sprite + 0x1a))                       # 0x421a78-0x421a7e
    else:
        m.set_u32(sprite + 0x16, record)                                     # 0x421a80-0x421a86
    frame = m.u32(sprite + 0x16)                                             # 0x421a89
    height = m.i16(u32(frame + 0x6))                                         # 0x421a8c-0x421a90
    width = m.i16(u32(frame + 0x4))                                          # 0x421a91-0x421a98
    top = i32((m.i32(sprite + 0xa) >> 8) + m.i16(u32(frame + 0x2)))          # 0x421a99-0x421aa8
    left = i32((m.i32(sprite + 0x6) >> 8) + m.i16(u32(frame + 0x0)))         # 0x421aa9-0x421ab7
    m.call(0x4218de, left, top, width, height, site=0x421ab8)                # 0x421ab8
    return None


def frame_fields(random, kinds):
    """Frame records of 16 bytes: hot spot x, y, width, height, picture."""
    fields = []
    for k, kind in enumerate(kinds):
        w, h = random.randrange(1, 80), random.randrange(1, 80)
        picture = 0x1000 + k
        if kind == 'no picture':
            picture = 0
        elif kind == 'empty':
            w = h = 0
        elif kind == 'wide only':
            h = 0
        elif kind == 'negative':
            w, h = sx16(random.getrandbits(16)), sx16(random.getrandbits(16)) or 1
        fields += [[16 * k + 0, 'i16', random.randrange(-40, 40)], [16 * k + 2, 'i16', random.randrange(-40, 40)],
                   [16 * k + 4, 'i16', w], [16 * k + 6, 'i16', h], [16 * k + 8, 'u32', picture]]
    return fields


def case(random, frame_number, kinds, x, y, area, current=0):
    sprite = [[0x6, 'i32', x], [0xa, 'i32', y],
              [0xe, 'i16', random.randrange(-50, 640)], [0x10, 'i16', random.randrange(-50, 480)],
              [0x12, 'i16', random.randrange(0, 100)], [0x14, 'i16', random.randrange(0, 100)],
              [0x16, 'ptr', {'record': 'frames', 'offset': 16 * current}], [0x1a, 'ptr', {'record': 'frames'}],
              [0x1e, 'u16', random.getrandbits(16)], [0x20, 'u16', random.getrandbits(16)]]
    return {'arguments': {'sprite': {'record': 'sprite'}, 'frame': frame_number},
            'globals': [[AREA + 4 * k, 'i32', v] for k, v in enumerate(area)],
            'records': {'sprite': {'size': 0x40, 'fields': sprite},
                        'pad': {'size': 16},
                        'frames': {'size': 16 * FRAMES, 'fields': frame_fields(random, kinds)}}}


def cases(random, runs):
    normal = ['normal'] * FRAMES
    for frame_number, kinds, x, y, note in (
            (0, normal, 0, 0, 'frame 0 at 0, 0'),
            (5, normal, 0x1234, 0x5678, 'last frame'),
            (2, ['normal', 'normal', 'no picture', 'normal', 'normal', 'normal'], 1000, 1000, 'no picture: the first record'),
            (2, ['normal', 'normal', 'empty', 'normal', 'normal', 'normal'], 1000, 1000, 'frame 0 x 0: the first record'),
            (2, ['normal', 'normal', 'wide only', 'normal', 'normal', 'normal'], 1000, 1000, 'height 0 only: kept'),
            (3, ['normal', 'normal', 'normal', 'negative', 'normal', 'normal'], 1000, 1000, 'negative width and height'),
            (6, normal, 256, 256, 'one past the list: zero bytes, the first record'),
            (-1, normal, 256, 256, 'frame -1: the record before the list (zero), the first record'),
            (1, normal, -1, -257, 'negative x and y: the shift rounds toward minus infinity'),
            (4, normal, -0x80000000, 0x7fffffff, 'x and y at the limits')):
        c = case(random, frame_number, kinds, x, y, [10, 20, 300, 200])
        c['note'] = note
        yield c
    kinds_choice = ['normal', 'normal', 'normal', 'no picture', 'empty', 'wide only', 'negative']
    for _ in range(runs):
        kinds = [random.choice(kinds_choice) for _ in range(FRAMES)]
        l, t = random.randrange(-50, 640), random.randrange(-50, 480)
        area = [l, t, l + random.choice([0, random.randrange(0, 300)]), t + random.choice([0, random.randrange(0, 300)])]
        yield case(random, random.randrange(-1, FRAMES + 1), kinds,
                   random.choice([random.randrange(-0x1000, 0x30000), i32(random.getrandbits(32))]),
                   random.choice([random.randrange(-0x1000, 0x30000), i32(random.getrandbits(32))]),
                   area, random.randrange(0, FRAMES))
