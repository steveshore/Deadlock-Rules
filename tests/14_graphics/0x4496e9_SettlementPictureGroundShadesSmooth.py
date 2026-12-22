# Formula of 0x4496e9 SettlementPictureGroundShadesSmooth, from
# rewrite\pseudocode\14_graphics\0x4496e9_SettlementPictureGroundShadesSmooth.md
# The current surface is a small record ('pixels', rows of `pitch` bytes) with its row table ('rows'):
# 0 to 12 rows of 0 to 12 columns, top-down (row step +pitch) or bottom-up (row step -pitch), with
# pitch = width or width + 3 (bytes past the width are never written). Every pixel is compared.
# FirstGeneratorNext 0x440696 runs as its own formula file (one draw per row, site 0x44971d).
# SoundTick 0x44e7fa (system 15, reaches the sound library through pointers) is stubbed on both sides,
# answer 0; its calls before row 256 are compared (one case of 258 rows x 3 columns reaches it).
ADDRESS = 0x4496e9
KEEP = 40
SOUND_TICK = 0x44e7fa
STUBS = {SOUND_TICK: 0}
PIXELS, ROWS, WIDTH, HEIGHT, STEP = 0x4d2d6c, 0x4d2d70, 0x4d2d74, 0x4d2d78, 0x4d2d7c
NOISE_TABLE, NOISE_INDEX = 0x577c68, 0x577f68


def formula(m):
    row = 1                                                           # 0x4496f2
    while row < m.i32(HEIGHT) - 1:                                    # 0x4496f9, 0x4497c1-0x4497ca
        if row & 0xff == 0:                                           # 0x4496fe-0x449702
            m.call(SOUND_TICK, 0, site=0x449706)
        pixel = u32(m.u32(PIXELS) + m.i32(u32(m.u32(ROWS) + row * 4)) + 1)   # 0x44970b-0x44971c
        draw = m.call(0x440696, site=0x44971d)                        # FirstGeneratorNext
        m.set_u32(NOISE_INDEX, draw & 0x3f)                           # 0x449722-0x449725
        column = 1                                                    # 0x44972a
        while column < m.i32(WIDTH) - 1:                              # 0x44972f, 0x4497b0-0x4497b8
            centre = m.u8(pixel)                                      # 0x449731
            left = m.u8(u32(pixel - 1))                               # 0x449733
            right = m.u8(u32(pixel + 1))                              # 0x449736-0x449739
            below = m.u8(u32(pixel + m.i32(STEP)))                    # 0x44973c-0x449745
            above = m.u8(u32(pixel - m.i32(STEP)))                    # 0x449748-0x449752
            total = (centre & 7) * 11 + (left & 7) + (right & 7) + (below & 7) + (above & 7)   # 0x449755-0x449778
            entry = m.i32(NOISE_INDEX)                                # 0x44977a
            m.set_u32(NOISE_INDEX, entry + 1)                         # 0x449780
            total = i32(total + (m.i32(u32(NOISE_TABLE + entry * 4)) & 7))     # 0x449786-0x449790
            if m.i32(NOISE_INDEX) >= 101:                             # 0x449792-0x44979d
                m.set_u32(NOISE_INDEX, 0)
            m.set_u8(pixel, (centre & 0xf8) | ((total >> 4) & 0xff))  # 0x4497a3-0x4497ac
            column += 1                                               # 0x4497ae
            pixel = u32(pixel + 1)                                    # 0x4497af
        row += 1                                                      # 0x4497be
    return None


def table_bytes(values):
    return b''.join((v & 0xffffffff).to_bytes(4, 'little') for v in values).hex()


def case(random, width, height, bottom_up=False, padding=0, pixels=None, noise=None, noise_index=None):
    pitch = max(width, 0) + padding
    rows = max(height, 0)
    if pixels is None:
        ramps = random.choice([[0x10, 0x20, 0x40], list(range(0, 256, 8))])
        pixels = [random.choice(ramps) | random.randrange(8) for _ in range(pitch * rows)]
    if noise is None:
        noise = [random.randrange(128) for _ in range(192)]
    if noise_index is None:
        noise_index = random.randrange(0, 192)
    offsets = [((rows - 1 - r) if bottom_up else r) * pitch for r in range(rows)]
    return {'first_seed': random.getrandbits(32),
            'globals': [[PIXELS, 'ptr', {'record': 'pixels'}], [ROWS, 'ptr', {'record': 'rows'}],
                        [WIDTH, 'i32', width], [HEIGHT, 'i32', height],
                        [STEP, 'i32', -pitch if bottom_up else pitch],
                        [NOISE_TABLE, 'bytes', table_bytes(noise)], [NOISE_INDEX, 'i32', noise_index]],
            'records': {'pixels': {'size': max(pitch * rows, 1), 'fields': [[0, 'bytes', bytes(pixels).hex()]] if pixels else []},
                        'rows': {'size': max(4 * rows, 4), 'fields': [[0, 'i32', offsets, 4]] if rows else []}}}


def cases(random, runs):
    for width, height in ((0, 0), (3, 1), (3, 2), (3, 3), (1, 5), (2, 5), (3, 5), (12, 3), (12, 12)):
        c = case(random, width, height)
        c['note'] = '%d x %d surface (rows 1 to height - 2, columns 1 to width - 2)' % (width, height)
        yield c
    c = case(random, 8, 8, bottom_up=True)
    c['note'] = 'bottom-up surface (negative row step)'
    yield c
    c = case(random, 7, 6, padding=3)
    c['note'] = 'row pitch 3 bytes wider than the width'
    yield c
    c = case(random, 9, 9, pixels=[0xff] * 81, noise=[127] * 192)
    c['note'] = 'every shade 7 and noise 7: sum 112, shade 7'
    yield c
    c = case(random, 9, 9, pixels=[0xf8] * 81, noise=[0] * 192)
    c['note'] = 'every shade 0 and noise 0'
    yield c
    c = case(random, 9, 9, noise=[random.choice([-1, -8, 0x7fffffff, -0x80000000, 255]) for _ in range(192)])
    c['note'] = 'noise entries out of range (only the low 3 bits are used)'
    yield c
    for noise_index in (0, 100, 101, 150):
        c = case(random, 12, 4, noise_index=noise_index)
        c['note'] = 'noise index starts at %d (each row resets it from its draw)' % noise_index
        yield c
    c = case(random, 3, 258)
    c['note'] = '258 rows of 3: SoundTick before row 256'
    yield c
    for _ in range(runs):
        yield case(random, random.randrange(0, 13), random.randrange(0, 13), bottom_up=random.random() < 0.3,
                   padding=random.choice([0, 0, 3]))
