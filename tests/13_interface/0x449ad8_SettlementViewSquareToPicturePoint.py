# Formula of 0x449ad8 SettlementViewSquareToPicturePoint, from
# rewrite\pseudocode\13_interface\0x449ad8_SettlementViewSquareToPicturePoint.md
# (a callee of 0x449bd3, lot G). The two outputs are a record of two 32-bit places; the grid origin
# X0 0x577f6c and Y0 0x577f70 are set by each case.
ADDRESS = 0x449ad8
KEEP = 40
GRID_X0, GRID_Y0 = 0x577f6c, 0x577f70


def formula(m, square_x, square_y, point_x_out, point_y_out):
    difference = i32(square_x - square_y)                             # 0x449ae1-0x449ae3
    total = i32(square_y + square_x)                                  # 0x449ae5-0x449ae7
    point_x = i32(difference * 0x32)                                  # 0x449ae9-0x449aec
    point_y = i32(total * 25)                                         # 0x449aee-0x449af4
    point_x = i32(point_x + m.i32(GRID_X0) - 0x32)                    # 0x449af6-0x449afc
    m.set_u32(point_x_out, point_x)                                   # 0x449aff-0x449b02
    point_y = i32(point_y + m.i32(GRID_Y0))                           # 0x449b04
    m.set_u32(point_y_out, point_y)                                   # 0x449b0a-0x449b0d
    return None


def case(i, j, x0, y0):
    return {'arguments': {'square_x': i, 'square_y': j, 'point_x_out': {'record': 'out'},
                          'point_y_out': {'record': 'out', 'offset': 4}},
            'globals': [[GRID_X0, 'i32', x0], [GRID_Y0, 'i32', y0]],
            'records': {'out': {'size': 8, 'fields': [[0, 'u32', 0xdeadbeef], [4, 'u32', 0xfeedface]]}}}


def cases(random, runs):
    for i, j, x0, y0 in ((0, 0, 0, 0), (5, 5, 320, -150), (-1, 3, 50, 0), (19, -20, 0, 0),
                         (0x7fffffff, -0x80000000, 0, 0), (0x2aaaaaab, 0, 100, 100), (0, 0, 0x7fffffff, 0x7fffffff),
                         (0, 0, -0x80000000, -0x80000000)):
        c = case(i, j, x0, y0)
        c['note'] = 'square (%d, %d), origin (%d, %d): wraps' % (i, j, x0, y0)
        yield c
    for _ in range(runs):
        yield case(random.choice([random.randrange(-25, 25), i32(random.getrandbits(32))]),
                   random.choice([random.randrange(-25, 25), i32(random.getrandbits(32))]),
                   random.randrange(-400, 800), random.randrange(-400, 800))
