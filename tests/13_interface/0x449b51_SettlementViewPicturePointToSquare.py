# Formula of 0x449b51 SettlementViewPicturePointToSquare, from
# rewrite\pseudocode\13_interface\0x449b51_SettlementViewPicturePointToSquare.md
# (a callee of 0x449bd3, lot G). The two outputs are a record of two 32-bit places.
ADDRESS = 0x449b51
KEEP = 40


def formula(m, point_x, point_y, square_x_out, square_y_out):
    half_x = quotient(point_x, 2)                                     # 0x449b5c-0x449b62 sar 1, carry back when negative
    total = i32(half_x + point_y + 0x3e8)                             # 0x449b65-0x449b67
    square_x = i32(quotient(total, 0x32) - 0x14)                      # 0x449b6c-0x449b74
    m.set_u32(square_x_out, square_x)                                 # 0x449b77-0x449b7a
    difference = i32(point_y + 0x3e8)                                 # 0x449b7c
    half_x = quotient(point_x, 2)                                     # 0x449b82-0x449b86
    difference = i32(difference - half_x)                             # 0x449b89
    square_y = i32(quotient(difference, 0x32) - 0x14)                 # 0x449b8b-0x449b93
    m.set_u32(square_y_out, square_y)                                 # 0x449b96-0x449b99
    return None


def case(x, y):
    return {'arguments': {'point_x': x, 'point_y': y, 'square_x_out': {'record': 'out'},
                          'square_y_out': {'record': 'out', 'offset': 4}},
            'records': {'out': {'size': 8, 'fields': [[0, 'u32', 0xdeadbeef], [4, 'u32', 0xfeedface]]}}}


def cases(random, runs):
    for x, y in ((0, 0), (-1, 0), (1, 0), (-2, -1000), (-3, -1000), (0, -1001), (0, -1050), (0, -999), (100, 0),
                 (-100, 0), (49, 25), (50, 25), (-50, 480), (0x7fffffff, 0), (-0x80000000, 0), (0, 0x7fffffff),
                 (0, -0x80000000), (0x7ffffffe, 0x7ffffc17)):
        c = case(x, y)
        c['note'] = 'point (%d, %d): halving and division toward zero, sums that wrap' % (x, y)
        yield c
    for _ in range(runs):
        yield case(random.choice([random.randrange(-700, 900), i32(random.getrandbits(32))]),
                   random.choice([random.randrange(-600, 700), i32(random.getrandbits(32))]))
