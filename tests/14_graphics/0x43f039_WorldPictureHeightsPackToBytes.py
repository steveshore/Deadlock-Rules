# Formula of 0x43f039 WorldPictureHeightsPackToBytes, from
# rewrite\pseudocode\14_graphics\0x43f039_WorldPictureHeightsPackToBytes.md
# The routine reads only the pixel count 0x4dd88c, so the cases use short pictures (0 to 300 pixels): the height
# block (2N bytes) and the color map (N bytes) are records and are covered whole.
# The memory copy 0x45f2dc runs as its own formula file (00_program\0x45f2dc_CRuntimeMemoryCopy.py).
# MemoryAllocationTableFree 0x41f260 (the allocation table, GlobalFree and the debug log) is stubbed on both
# sides with the answer 0; its call and argument (the old color map) are compared. eax is not compared (Returns
# none), so the stub's answer does not matter.
ADDRESS = 0x43f039
KEEP = 24
STUBS = {0x41f260: 0}
COLOR_MAP, HEIGHT_MAP, PIXEL_COUNT = 0x4dd87c, 0x4dd880, 0x4dd88c


def formula(m):
    height_map_cell = HEIGHT_MAP                                     # 0x43f042
    highest = 0                                                      # 0x43f04d-0x43f04f
    pixel = 0                                                        # 0x43f051
    while pixel < m.i32(PIXEL_COUNT):                                # 0x43f068-0x43f06e
        if m.i16(m.u32(height_map_cell) + pixel * 2) > highest:      # 0x43f055-0x43f05d
            highest = m.i16(m.u32(height_map_cell) + pixel * 2)      # 0x43f05f-0x43f065
        pixel = pixel + 1                                            # 0x43f067
    floor_127 = 0x7f                                                 # 0x43f070
    if highest > floor_127:                                          # 0x43f077-0x43f07c
        highest = highest                                            # 0x43f07e-0x43f087 kept
    else:
        highest = floor_127                                          # 0x43f082-0x43f087
    pixel = 0                                                        # 0x43f089
    while pixel < m.i32(PIXEL_COUNT):                                # 0x43f0bf-0x43f0c5
        height = m.i16(m.u32(height_map_cell) + pixel * 2)           # 0x43f08d-0x43f08f
        scaled = i32(height * 127)                                   # 0x43f093-0x43f098
        scaled = quotient(scaled, highest)                           # 0x43f09a-0x43f09b
        scaled = scaled >> 2                                         # 0x43f09d-0x43f0a0 sar
        zero = 0                                                     # 0x43f0a2-0x43f0a4
        if zero > scaled:                                            # 0x43f0a7-0x43f0ac
            scaled = zero                                            # 0x43f0ae-0x43f0b1
        m.set_u16(m.u32(height_map_cell) + pixel * 2, scaled)        # 0x43f0b5-0x43f0ba
        pixel = pixel + 1                                            # 0x43f0be
    byte_target = m.u32(height_map_cell)                             # 0x43f0c7
    word_source = m.u32(height_map_cell)                             # 0x43f0c9
    pixel = 0                                                        # 0x43f0cb
    while pixel < m.i32(PIXEL_COUNT):                                # 0x43f0d8-0x43f0de
        m.set_u8(byte_target, m.u8(word_source))                     # 0x43f0cf-0x43f0d1
        word_source = word_source + 2                                # 0x43f0d3
        byte_target = byte_target + 1                                # 0x43f0d6
        pixel = pixel + 1                                            # 0x43f0d7
    colors_behind = u32(m.u32(height_map_cell) + m.i32(PIXEL_COUNT))   # 0x43f0e0-0x43f0e2
    m.call(0x45f2dc, colors_behind, m.u32(COLOR_MAP), m.u32(PIXEL_COUNT), site=0x43f0f5)   # 0x43f0e8-0x43f0fa
    m.call(0x41f260, m.u32(COLOR_MAP), site=0x43f103)                # 0x43f0fd-0x43f103
    m.set_u32(COLOR_MAP, colors_behind)                              # 0x43f108
    return None


def case(random, heights):
    n = len(heights)
    data = b''.join((h & 0xffff).to_bytes(2, 'little') for h in heights).hex()
    colors = bytes(random.randrange(256) for _ in range(n)).hex()
    return {'globals': [[COLOR_MAP, 'ptr', {'record': 'colors'}], [HEIGHT_MAP, 'ptr', {'record': 'heights'}],
                        [PIXEL_COUNT, 'i32', n]],
            'records': {'heights': {'size': max(2, 2 * n), 'fields': [[0, 'bytes', data]] if n else []},
                        'colors': {'size': max(1, n), 'fields': [[0, 'bytes', colors]] if n else []}}}


def cases(random, runs):
    edges = [
        ([], 'pixel count 0: only the copy of 0 bytes, the free and the new pointer'),
        ([0], 'one pixel of height 0'),
        ([0, -1, -100, -32768], 'all at or below 0: highest 0, divisor 127, all scaled to 0'),
        ([1, 2, 3, 4, 5, 126], 'highest 126 below 127: divisor 127'),
        ([127, 64, 63, 4, 3, 1], 'highest exactly 127'),
        ([128, 127, 64, 5, 4, 3], 'highest 128'),
        ([32767, 32766, 16384, 1032, 1031, -5], 'highest 32767'),
        ([-3, 300, -1, 600, -32768, 2], 'negative heights among land: scaled to 0'),
        ([7, 1, 2, 3], 'a 4-pixel picture: the copy uses one 4-byte move'),
        ([7, 1, 2, 3, 9, 11, 13], 'a 7-pixel picture: one 4-byte move and three single bytes'),
    ]
    for heights, note in edges:
        c = case(random, heights)
        c['note'] = note
        yield c
    for _ in range(runs):
        n = random.randrange(1, 300)
        top = random.choice([60, 127, 128, 700, 32767])
        yield case(random, [random.randrange(-top // 4 - 1, top + 1) for _ in range(n)])
