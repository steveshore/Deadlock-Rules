# Formula of 0x454d8d ScreenHeightColumnDrawAboveColumnTop, from
# rewrite\pseudocode\14_graphics\0x454d8d_ScreenHeightColumnDrawAboveColumnTop.md
# The cases use a small drawing surface: 16 bytes a row, 48 rows (record 'pixels'), its row offset
# table (record 'rows', row r at r x 16), a clip box inside columns 0 to 15 and rows 0 to 12 at the top,
# and the column top table entries of columns 0 to 15.
ADDRESS = 0x454d8d
KEEP = 40
CLIP_LEFT, CLIP_TOP, CLIP_RIGHT = 0x4d1e58, 0x4d1e5c, 0x4d1e60
COLUMN_TOP = 0x575468       # i32 per screen column
SURFACE_ROWS = 0x4d2d70     # ptr row offset table
SURFACE_PIXELS = 0x4d2d6c   # ptr pixel buffer
SURFACE_STEP = 0x4d2d7c     # i32 row step in bytes
STEP, ROWS = 16, 48


def formula(m, x, foot_row, height, color):
    x = i32(x)                                                          # 0x454d95
    if x < m.i32(CLIP_LEFT):                                            # 0x454d98-0x454d9e
        return None
    if x >= m.i32(CLIP_RIGHT):                                          # 0x454da4-0x454daa
        return None
    span = i32(height)                                                  # 0x454db0
    bottom = i32(foot_row)                                              # 0x454db3
    column_top = m.i32(u32(COLUMN_TOP + x * 4))                         # 0x454db6
    if bottom >= column_top:                                            # 0x454dbd-0x454dbf
        span = i32(span - bottom + column_top - 1)                      # 0x454dc1-0x454dc5
        if span < 0:                                                    # 0x454dc6-0x454dc8
            return None
        bottom = i32(column_top - 1)                                    # 0x454dca-0x454dcc
    top = i32(bottom - span)                                            # 0x454dcd
    clip_top = m.i32(CLIP_TOP)                                          # 0x454dcf
    if top < clip_top:                                                  # 0x454dd5-0x454dd7
        span = i32(span - clip_top + top)                               # 0x454dd9-0x454ddb
        top = clip_top                                                  # 0x454ddd
    if span < 0:                                                        # 0x454ddf-0x454de1
        return None
    m.set_u32(u32(COLUMN_TOP + x * 4), top)                             # 0x454de3
    pixel = u32(m.u32(u32(m.u32(SURFACE_ROWS) + top * 4)) + x + m.u32(SURFACE_PIXELS))   # 0x454dea-0x454dfe
    colour = color & 0xff                                               # 0x454df2
    row_step = m.i32(SURFACE_STEP)                                      # 0x454df8
    pairs = u32(span) >> 1                                              # 0x454e04
    if span & 1 == 0:                                                   # 0x454e06
        m.set_u8(pixel, colour)                                         # 0x454e08
        if pairs == 0:                                                  # 0x454e0a
            return None                                                 # 0x454e0c-0x454e11
        pixel = u32(pixel + row_step)                                   # 0x454e14
    two_rows = i32(row_step << 1)                                       # 0x454e16-0x454e18
    while True:
        m.set_u8(pixel, colour)                                         # 0x454e1a
        m.set_u8(u32(pixel + row_step), colour)                         # 0x454e1c
        pixel = u32(pixel + two_rows)                                   # 0x454e1f
        pairs = pairs - 1                                               # 0x454e21
        if pairs < 0:                                                   # 0x454e22
            break
    return None


def surface(left, top, right, tops):
    """Records and globals of the small surface; tops: column top of columns 0 to 15."""
    records = {'pixels': {'size': STEP * ROWS},
               'rows': {'size': 4 * ROWS, 'fields': [[0, 'i32', [r * STEP for r in range(ROWS)], 4]]}}
    globals_ = [[CLIP_LEFT, 'i32', left], [CLIP_TOP, 'i32', top], [CLIP_RIGHT, 'i32', right],
                [SURFACE_ROWS, 'ptr', {'record': 'rows'}], [SURFACE_PIXELS, 'ptr', {'record': 'pixels'}],
                [SURFACE_STEP, 'i32', STEP]]
    globals_ += [[COLUMN_TOP + 4 * k, 'i32', t] for k, t in enumerate(tops)]
    return records, globals_


def case(x, foot_row, height, color, left=0, top=0, right=STEP, tops=None, note=None):
    if tops is None:
        tops = [ROWS] * STEP
    records, globals_ = surface(left, top, right, tops)
    c = {'arguments': {'x': x, 'foot_row': foot_row, 'height': height, 'color': color},
         'records': records, 'globals': globals_}
    if note:
        c['note'] = note
    return c


def cases(random, runs):
    yield case(5, 30, 0, 0x11, note='span 0: one pixel')
    yield case(5, 30, 1, 0x12, note='span 1 (odd): two rows')
    yield case(5, 30, 2, 0x13, note='span 2 (even): five rows, two below the foot')
    yield case(5, 30, 3, 0x14, note='span 3 (odd): four rows')
    yield case(5, 30, 4, 0x15, note='span 4 (even): seven rows')
    yield case(5, 30, -1, 0x16, note='negative height: nothing')
    yield case(2, 30, 3, 0x17, left=3, note='x one left of the clip left: nothing')
    yield case(3, 30, 3, 0x18, left=3, note='x at the clip left: drawn')
    yield case(9, 30, 3, 0x19, right=10, note='x one left of the clip right: drawn')
    yield case(10, 30, 3, 0x1a, right=10, note='x at the clip right: nothing')
    yield case(5, 30, 3, 0x1b, left=6, right=6, note='empty clip box: nothing')
    tops = [ROWS] * STEP
    tops[5] = 30
    yield case(5, 30, 3, 0x1c, tops=tops, note='foot at the column top: cut to end one row above it')
    tops = [ROWS] * STEP
    tops[5] = 28
    yield case(5, 30, 3, 0x1d, tops=tops, note='foot two below the column top, span 3 left 0')
    yield case(5, 30, 2, 0x1e, tops=tops, note='foot two below the column top, span 2 left -1: nothing')
    tops[5] = 31
    yield case(5, 30, 3, 0x1f, tops=tops, note='foot one above the column top: not cut')
    yield case(5, 30, 20, 0x20, top=12, note='top above the clip top: cut at the clip top, span 18 left (even: two rows below the foot)')
    yield case(5, 30, 18, 0x21, top=12, note='top at the clip top: not cut')
    yield case(5, 11, 3, 0x22, top=12, note='foot above the clip top: nothing')
    yield case(5, 12, 3, 0x23, top=12, note='foot at the clip top: one pixel')
    yield case(5, 30, 6, 0xabcdef42, note='color argument with high bits: low byte drawn')
    tops = [ROWS] * STEP
    tops[7] = 10
    yield case(7, 40, 101, 0x24, top=0, tops=tops, note='column top 10, tall height cut at both ends: span 10, rows 0 to 12 (the overrun passes the column top)')
    for _ in range(runs):
        left = random.randrange(0, 8)
        right = left if random.random() < 0.1 else random.randrange(left + 1, STEP + 1)
        top = random.randrange(0, 13)
        tops = [random.choice([ROWS, ROWS, random.randrange(-2, ROWS + 1)]) for _ in range(STEP)]
        x = random.choice([random.randrange(-2, STEP + 2), random.randrange(left - 1, right + 1),
                           random.randrange(left - 1, right + 1)])
        foot = random.randrange(0, ROWS - 3)
        height = random.choice([random.randrange(-5, 12), random.randrange(-5, 50), random.randrange(0, 4)])
        color = random.choice([random.randrange(256), random.getrandbits(32)])
        yield case(x, foot, height, color, left, top, right, tops)
