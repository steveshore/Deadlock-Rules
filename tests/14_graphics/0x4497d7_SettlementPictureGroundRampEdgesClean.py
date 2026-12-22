# Formula of 0x4497d7 SettlementPictureGroundRampEdgesClean, from
# rewrite\pseudocode\14_graphics\0x4497d7_SettlementPictureGroundRampEdgesClean.md
# The current surface is a small record ('pixels', rows of `pitch` bytes) with its row table ('rows'):
# 2 to 12 rows of 3 to 12 columns, top-down (row step +pitch) or bottom-up (row step -pitch), with
# pitch = width or width + 3. Every pixel is compared. No draws of its own.
# SoundTick 0x44e7fa (system 15) is stubbed on both sides, answer 0; it is called at pass 0 of every
# surface of 3 rows or more, and at pass 256 in one case of 259 rows x 3 columns.
ADDRESS = 0x4497d7
KEEP = 40
SOUND_TICK = 0x44e7fa
STUBS = {SOUND_TICK: 0}
PIXELS, ROWS, WIDTH, HEIGHT, STEP = 0x4d2d6c, 0x4d2d70, 0x4d2d74, 0x4d2d78, 0x4d2d7c


def formula(m):
    step = m.i32(STEP)
    row_pointer = u32(m.u32(PIXELS) + m.i32(m.u32(ROWS)))             # 0x4497e0-0x4497ed
    centre = m.u8(u32(row_pointer + 1)) & 0xf8                        # 0x4497f0-0x4497f6
    middle_right = m.u8(u32(row_pointer + 2)) & 0xf8                  # 0x4497fc-0x449807
    row_pointer = u32(row_pointer + m.i32(STEP))                      # 0x449809-0x44980e
    bottom_middle = m.u8(u32(row_pointer + 1)) & 0xf8                 # 0x449811-0x44981c
    bottom_right = m.u8(u32(row_pointer + 2)) & 0xf8                  # 0x44981e-0x449829
    pass_number = 0                                                   # 0x44982c-0x44982e
    while pass_number < m.i32(HEIGHT) - 2:                            # 0x449831, 0x449a52-0x449a5d
        if pass_number & 0xff == 0:                                   # 0x449836-0x44983a
            m.call(SOUND_TICK, 0, site=0x44983e)
        target = u32(row_pointer + 1)                                 # 0x449843-0x449847
        top_pointer = u32(row_pointer - m.i32(STEP) + 1)              # 0x44984a-0x449854
        row_pointer = u32(row_pointer + m.i32(STEP))                  # 0x449857-0x44985c
        top_middle = centre                                           # 0x44985f
        top_right = middle_right                                      # 0x449862
        centre = bottom_middle                                        # 0x449865
        middle_right = bottom_right                                   # 0x449867
        bottom_middle = m.u8(row_pointer) & 0xf8                      # 0x44986a-0x449874
        bottom_right = m.u8(u32(row_pointer + 1)) & 0xf8              # 0x449876-0x449881
        column = 1                                                    # 0x449884
        while column < m.i32(WIDTH) - 2:                              # 0x44988b, 0x449a3e-0x449a49
            top_pointer = u32(top_pointer + 1)                        # 0x449890
            top_left = top_middle                                     # 0x449893-0x449896
            middle_left = centre                                      # 0x449899
            bottom_left = bottom_middle                               # 0x44989c
            top_middle = top_right                                    # 0x44989f-0x4498a2
            centre = middle_right                                     # 0x4498a5
            bottom_middle = bottom_right                              # 0x4498a7
            top_right = m.u8(top_pointer) & 0xf8                      # 0x4498aa-0x4498b4
            middle_right = m.u8(u32(top_pointer + m.i32(STEP))) & 0xf8        # 0x4498b7-0x4498c8
            bottom_right = m.u8(u32(top_pointer + i32(m.i32(STEP) * 2))) & 0xf8   # 0x4498ca-0x4498db
            neighbours = (top_left, top_middle, top_right, middle_left, middle_right,
                          bottom_left, bottom_middle, bottom_right)
            if centre == 0x40 or centre == 0x10 or centre == 0x20:    # 0x4498de-0x4498eb
                differ = 0                                            # 0x4498ed
                for neighbour in neighbours:                          # 0x4498ef-0x44991c
                    if neighbour != centre:
                        differ += 1
                if differ >= 5:                                       # 0x44991d-0x449920
                    m.set_u8(target, (m.u8(target) & 7) | (top_left & 0xff))   # 0x449926-0x449932
            else:
                count_10 = count_40 = count_20 = 0                    # 0x449939-0x44993d
                for neighbour in neighbours:                          # 0x44993f-0x449a00
                    if neighbour == 0x40:
                        count_40 += 1
                    elif neighbour == 0x10:
                        count_10 += 1
                    elif neighbour == 0x20:
                        count_20 += 1
                if count_40 >= 5:                                     # 0x449a01-0x449a04
                    m.set_u8(target, (m.u8(target) & 7) | 0x40)      # 0x449a06-0x449a0f
                elif count_10 >= 5:                                   # 0x449a14-0x449a17
                    m.set_u8(target, (m.u8(target) & 7) | 0x10)      # 0x449a19-0x449a22
                elif count_20 >= 5:                                   # 0x449a27-0x449a2a
                    m.set_u8(target, (m.u8(target) & 7) | 0x20)      # 0x449a2c-0x449a35
            column += 1                                               # 0x449a38
            target = u32(target + 1)                                  # 0x449a3b
        pass_number += 1                                              # 0x449a4f
    return None


def case(random, width, height, bottom_up=False, padding=0, ramps=None, pixels=None):
    pitch = width + padding
    if pixels is None:
        if ramps is None:
            ramps = random.choice([[0x10, 0x20, 0x40], [0x10, 0x20, 0x40, 0x48, 0x08],
                                   [0x40, 0x40, 0x40, 0x10], [0x10, 0x10, 0x10, 0x20, 0x98], list(range(0, 256, 8))])
        pixels = [random.choice(ramps) | random.randrange(8) for _ in range(pitch * height)]
    offsets = [((height - 1 - r) if bottom_up else r) * pitch for r in range(height)]
    return {'globals': [[PIXELS, 'ptr', {'record': 'pixels'}], [ROWS, 'ptr', {'record': 'rows'}],
                        [WIDTH, 'i32', width], [HEIGHT, 'i32', height],
                        [STEP, 'i32', -pitch if bottom_up else pitch]],
            'records': {'pixels': {'size': pitch * height, 'fields': [[0, 'bytes', bytes(pixels).hex()]]},
                        'rows': {'size': 4 * height, 'fields': [[0, 'i32', offsets, 4]]}}}


def blob(random, width, height, inner, outer):
    """A ramp `outer` field with a ragged patch of ramp `inner`: centers with 5 or more other neighbors."""
    pixels = []
    for r in range(height):
        for c in range(width):
            inside = abs(r - height // 2) + abs(c - width // 2) <= random.choice([1, 2, 2, 3])
            pixels.append((inner if inside else outer) | random.randrange(8))
    return pixels


def cases(random, runs):
    for width, height in ((3, 2), (3, 3), (4, 3), (5, 3), (3, 6), (12, 3), (12, 12)):
        c = case(random, width, height)
        c['note'] = '%d x %d surface (rows 1 to height - 2, columns 1 to width - 3)' % (width, height)
        yield c
    for inner, outer in ((0x40, 0x10), (0x10, 0x20), (0x20, 0x40), (0x48, 0x40), (0x48, 0x10), (0x48, 0x20),
                         (0x08, 0x48), (0x40, 0x98)):
        c = case(random, 9, 9, pixels=blob(random, 9, 9, inner, outer))
        c['note'] = 'ramp 0x%02x patch in ramp 0x%02x' % (inner, outer)
        yield c
    c = case(random, 8, 8, bottom_up=True)
    c['note'] = 'bottom-up surface (negative row step)'
    yield c
    c = case(random, 7, 6, padding=3)
    c['note'] = 'row pitch 3 bytes wider than the width'
    yield c
    c = case(random, 10, 5, pixels=[0x40 | (k % 8) for k in range(50)])
    c['note'] = 'every ramp 0x40: nothing changes'
    yield c
    c = case(random, 3, 259, ramps=[0x10, 0x20, 0x40, 0x48])
    c['note'] = '259 rows of 3: SoundTick at passes 0 and 256'
    yield c
    for _ in range(runs):
        width, height = random.randrange(3, 13), random.randrange(2, 13)
        if random.random() < 0.4:
            c = case(random, width, height, pixels=blob(random, width, height, random.choice([0x10, 0x20, 0x40, 0x48]),
                                                        random.choice([0x10, 0x20, 0x40, 0x98])))
        else:
            c = case(random, width, height, bottom_up=random.random() < 0.3, padding=random.choice([0, 0, 3]))
        yield c
