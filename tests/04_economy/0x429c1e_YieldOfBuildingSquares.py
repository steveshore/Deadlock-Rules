# Formula of 0x429c1e YieldOfBuildingSquares, from
# rewrite\pseudocode\04_economy\0x429c1e_YieldOfBuildingSquares.md
# (written in session 175 lot L as a callee of 0x429d62 BarOutputsOfBuilding and 0x42a21d)
ADDRESS = 0x429c1e
KEEP = 40
FAST_PRODUCTION = 0x47fb54
TERRITORY_SIZE = 0x6ce
VALUE_OFFSET = {15: 6, 12: 8, 13: 0xa, 3: 0xc, 4: 0xe}       # energy, food, wood, iron, endurium
BONUS_OF_BAR = {15: 2, 12: 1, 13: 3, 3: 4, 4: 6}


def formula(m, territory, anchor, bar, output, size):
    total = 0                                                        # 0x429c2d-0x429c2f sum
    count = 2                                                        # 0x429c32
    y = m.i8(anchor + 1)                                             # 0x429c39
    while y > i32(m.i8(anchor + 1) - size):                          # 0x429c21-0x429c29 row_test
        x = m.i8(anchor + 0)                                         # 0x429c42
        while x < i32(m.i8(anchor + 0) + size):                      # 0x429d13-0x429d1a column_test
            square = u32(i32((y * 6 + x) * 32) + territory + 0x140)  # 0x429c4a-0x429c59
            if u32(bar) <= 15 and u32(bar) in VALUE_OFFSET:          # 0x429c62-0x429c72 the switch
                total = i32(total + m.i16(square + VALUE_OFFSET[u32(bar)]))      # 0x429ca1 and the like
                if m.i8(square + 4) == BONUS_OF_BAR[u32(bar)]:                   # 0x429ca8 and the like
                    count = i32(count + 1)
            else:
                total = 100                                          # 0x429d08 other: set, not added
                count = i32(count + 1)                               # 0x429d0f
            x = i32(x + 1)                                           # 0x429d12
        y = i32(y - 1)                                               # 0x429d20
    if m.u32(FAST_PRODUCTION) != 0:                                  # 0x429d2f-0x429d3d
        output = i32(output * 2)
    product = i32(i32(output * count) * total)                       # 0x429d40-0x429d46
    divisor = i32(i32(size * size) * 20000)                          # 0x429d49-0x429d54
    return quotient(product, divisor)                                # 0x429d56-0x429d57


def case(random, square, bar, output, size, values, bonuses, fast):
    fields = [[0x140, 'i8', [k % 6 for k in range(36)], 32], [0x141, 'i8', [k // 6 for k in range(36)], 32],
              [0x144, 'i8', bonuses, 32]]
    for b, offset in VALUE_OFFSET.items():
        fields.append([0x140 + offset, 'i16', values[b], 32])
    # squares above row 0 (rows -1) and right of column 5 are read from the record's other bytes (left 0)
    c = {'arguments': {'territory': {'record': 'territory'},
                       'anchor': {'record': 'territory', 'offset': 0x140 + square * 32},
                       'bar': bar, 'output': output, 'size': size},
         'records': {'pad': {'size': 0x100}, 'territory': {'size': TERRITORY_SIZE, 'fields': fields}},
         'second_seed': random.getrandbits(64)}
    if fast is not None:
        c['globals'] = [[FAST_PRODUCTION, 'u32', fast]]
    return c


def random_values(random, big):
    if big:
        return {b: [sx16(random.getrandbits(16)) for _ in range(36)] for b in VALUE_OFFSET}
    return {b: [random.randrange(0, 40) for _ in range(36)] for b in VALUE_OFFSET}


def cases(random, runs):
    for bar in (3, 4, 12, 13, 15, 0, 5, 16, 17, -1):
        for size in (1, 2):
            for square in (0, 5, 30, 35, 14):
                c = case(random, square, bar, 100, size, random_values(random, False),
                         [random.choice([0, 1, 2, 3, 4, 6]) for _ in range(36)], None)
                c['note'] = 'bar %d, size %d, anchor square %d' % (bar, size, square)
                yield c
    for output in (0, -1, 0x7fffffff, -0x80000000, 1000000):
        for fast in (0, 1):
            c = case(random, 20, 12, output, 2, random_values(random, True), [1] * 36, fast)
            c['note'] = 'output %d, Fast Production %d, large square values (32-bit wraps)' % (output, fast)
            yield c
    c = case(random, 20, 13, 100, 2, {b: [32767] * 36 for b in VALUE_OFFSET}, [3] * 36, 1)
    c['note'] = 'every value 32767, every square a wood bonus'
    yield c
    for _ in range(runs):
        yield case(random, random.randrange(36), random.choice([3, 4, 12, 13, 15, 3, 4, 12, 13, 15, random.randrange(-2, 20)]),
                   random.choice([100, random.randrange(-50, 3000), i32(random.getrandbits(32))]),
                   random.choice([1, 2]), random_values(random, random.random() < 0.3),
                   [random.choice([0, 0, 1, 2, 3, 4, 6, random.randrange(-128, 128)]) for _ in range(36)],
                   random.choice([None, 0, 1]))
