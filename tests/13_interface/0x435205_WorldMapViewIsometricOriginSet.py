# Formula of 0x435205 WorldMapViewIsometricOriginSet, from the draft pseudocode
# rewrite\pseudocode\13_interface\0x435205_WorldMapViewIsometricOriginSet.md (Status drafted: the arguments are
# named 1 and 2 by the harness, from the draft Arguments cell)
ADDRESS = 0x435205
KEEP = 30
LOWEST_X, HIGHEST_X, LOWEST_Y, HIGHEST_Y = 0x4d1e48, 0x4d1e4c, 0x4d1e50, 0x4d1e54   # i32 limits
ORIGIN_X, ORIGIN_Y = 0x47a70c, 0x47a710                                            # u32 isometric origin


def formula(m, x, y):
    x, y = i32(x), i32(y)
    if x <= m.i32(LOWEST_X):                 # 0x435208-0x43521f: the larger of argument 1 and the lowest x
        x = m.i32(LOWEST_X)
    if x >= m.i32(HIGHEST_X):                # 0x435222-0x435239: then the smaller of it and the highest x
        x = m.i32(HIGHEST_X)
    if y <= m.i32(LOWEST_Y):                 # 0x43523c-0x435253
        y = m.i32(LOWEST_Y)
    if y >= m.i32(HIGHEST_Y):                # 0x435256-0x43526d
        y = m.i32(HIGHEST_Y)
    m.set_u32(ORIGIN_X, x)                   # 0x435270-0x435273
    m.set_u32(ORIGIN_Y, y)                   # 0x435278-0x43527b
    return None


def case(random, x, y, limits):
    return {'arguments': {'1': x, '2': y},
            'globals': [[a, 'i32', v] for a, v in zip((LOWEST_X, HIGHEST_X, LOWEST_Y, HIGHEST_Y), limits)]}


def cases(random, runs):
    limits = (-20, 30, 0, 40)
    for x, y in ((-20, 0), (-21, -1), (-19, 1), (30, 40), (31, 41), (29, 39), (5, 5),
                 (0x7fffffff, 0x7fffffff), (-0x80000000, -0x80000000)):
        c = case(random, x, y, limits)
        c['note'] = 'origin (%d, %d) against the limits %s' % (x, y, limits)
        yield c
    c = case(random, 5, 5, (10, 0, 10, 0))
    c['note'] = 'lowest above highest: the highest wins'
    yield c
    c = case(random, 5, 5, (0, 0, 0, 0))
    c['note'] = 'all limits 0'
    yield c
    for _ in range(runs):
        lo_x, lo_y = random.randrange(-60, 10), random.randrange(-10, 20)
        yield case(random, random.randrange(-80, 80), random.randrange(-30, 90),
                   (lo_x, lo_x + random.randrange(-5, 70), lo_y, lo_y + random.randrange(-5, 70)))
