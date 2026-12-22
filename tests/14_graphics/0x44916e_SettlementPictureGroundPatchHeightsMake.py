# Formula of 0x44916e SettlementPictureGroundPatchHeightsMake, from
# rewrite\pseudocode\14_graphics\0x44916e_SettlementPictureGroundPatchHeightsMake.md
# No callees, no draws. The window (49 heights, 7 a row) and the patch (100 heights) are records;
# the patch starts with junk, so every one of its 100 entries is compared.
ADDRESS = 0x44916e
KEEP = 24


def formula(m, column, row, window_heights, patch_heights, detail):
    centre_place = u32(window_heights + (row * 7 + column) * 4)          # 0x44917d-0x44918c
    centre = m.u32(centre_place)
    index = 0                                                         # 0x44918f
    while True:                                                       # 0x449191-0x449198
        m.set_u32(patch_heights + index * 4, centre)
        index += 1
        if not index < 100:
            break

    def add_band(start, stop, step, amount):
        # every amount is added as the sign-extended low byte of the quotient (sx8 of trunc8)
        index = start
        while True:                                                   # first pass always runs
            place = patch_heights + index * 4
            m.set_u32(place, m.u32(place) + sx8(amount))
            index += step
            if not index < stop:
                break

    if detail >= 2:                                                   # 0x44919a-0x44919e
        north = m.u32(u32(centre_place - 0x1c))                       # 0x4491a4-0x4491b7
        west = m.u32(u32(centre_place - 4))                           # 0x4491ba-0x4491cd
        east = m.u32(u32(centre_place + 4))                           # 0x4491d0-0x4491e3
        south = m.u32(u32(centre_place + 0x1c))                       # 0x4491e6-0x4491f9
        north_difference = i32(north - centre)                        # 0x4491fc-0x4491ff
        west_difference = i32(west - centre)                          # 0x449201-0x449204
        east_difference = i32(east - centre)                          # 0x449206-0x44920b
        south_difference = i32(south - centre)                        # 0x44920e-0x449211
        # north side: patch rows 0 to 4
        if north_difference >= 2:                                     # 0x449213-0x449216
            add_band(0, 10, 1, quotient(north_difference, 2))         # 0x449218-0x449231
        if north_difference >= 3:                                     # 0x449233-0x449236
            add_band(10, 20, 1, quotient(i32(north_difference << 2), 10))     # 0x449238-0x44925a
        if north_difference >= 4:                                     # 0x44925c-0x44925f
            add_band(20, 30, 1, quotient(i32(north_difference * 3), 10))      # 0x449261-0x449281
        if north_difference >= 5:                                     # 0x449283-0x449286
            add_band(30, 40, 1, quotient(north_difference, 5))        # 0x449288-0x4492a7
        if north_difference >= 10:                                    # 0x4492a9-0x4492ac
            add_band(40, 50, 1, quotient(north_difference, 10))       # 0x4492ae-0x4492cd
        # south side: tested on south_difference, amounts from north_difference
        if south_difference >= 10:                                    # 0x4492cf-0x4492d2
            add_band(50, 60, 1, quotient(north_difference, 10))       # 0x4492d4-0x4492f3
        if south_difference >= 5:                                     # 0x4492f5-0x4492f8
            add_band(60, 70, 1, quotient(north_difference, 5))        # 0x4492fa-0x449319
        if south_difference >= 4:                                     # 0x44931b-0x44931e
            add_band(70, 80, 1, quotient(i32(north_difference * 3), 10))      # 0x449320-0x449340
        if south_difference >= 3:                                     # 0x449342-0x449345
            add_band(80, 90, 1, quotient(i32(north_difference << 2), 10))     # 0x449347-0x449369
        if south_difference > 2:                                      # 0x44936b-0x44936e
            add_band(90, 100, 1, quotient(north_difference, 2))       # 0x449370-0x449388
        # west side: patch columns 0 to 4
        if west_difference >= 2:                                      # 0x44938a-0x44938d
            add_band(0, 100, 10, quotient(west_difference, 2))        # 0x44938f-0x4493a6
        if west_difference >= 3:                                      # 0x4493a8-0x4493ab
            add_band(1, 100, 10, quotient(i32(west_difference << 2), 10))     # 0x4493ad-0x4493cd
        if west_difference >= 4:                                      # 0x4493cf-0x4493d2
            add_band(2, 100, 10, quotient(i32(west_difference * 3), 10))      # 0x4493d4-0x4493f2
        if west_difference >= 5:                                      # 0x4493f4-0x4493f7
            add_band(3, 100, 10, quotient(west_difference, 5))        # 0x4493f9-0x449416
        if west_difference >= 10:                                     # 0x449418-0x44941b
            add_band(4, 100, 10, quotient(west_difference, 10))       # 0x44941d-0x44943a
        # east side: patch columns 5 to 9
        if east_difference >= 10:                                     # 0x44943c-0x449440
            add_band(5, 100, 10, quotient(east_difference, 10))       # 0x449442-0x449460
        if east_difference >= 5:                                      # 0x449462-0x449466
            add_band(6, 100, 10, quotient(east_difference, 5))        # 0x449468-0x449486
        if east_difference >= 4:                                      # 0x449488-0x44948c
            add_band(7, 100, 10, quotient(i32(east_difference * 3), 10))      # 0x44948e-0x4494af
        if east_difference >= 3:                                      # 0x4494b1-0x4494b5
            add_band(8, 100, 10, quotient(i32(east_difference << 2), 10))     # 0x4494b7-0x4494d8
        if east_difference >= 2:                                      # 0x4494da-0x4494de
            add_band(9, 100, 10, quotient(east_difference, 2))        # 0x4494e0-0x4494fb
    return None


def case(random, column, row, window, detail):
    junk = [random.getrandbits(32) for _ in range(100)]
    return {'arguments': {'column': column, 'row': row, 'window_heights': {'record': 'window'},
                          'patch_heights': {'record': 'patch'}, 'detail': detail},
            'records': {'window': {'size': 196, 'fields': [[0, 'u32', window, 4]]},
                        'patch': {'size': 400, 'fields': [[0, 'u32', junk, 4]]}}}


def window_with(random, column, row, centre, north, west, east, south):
    window = [8 * random.randrange(32) for _ in range(49)]
    k = row * 7 + column
    window[k], window[k - 7], window[k - 1], window[k + 1], window[k + 7] = centre, north, west, east, south
    return window


def cases(random, runs):
    # the branch boundaries: each neighbor difference -1 to 11 on its own, the others equal to the center
    for detail in (2, 4):
        for difference in (-1, 0, 1, 2, 3, 4, 5, 9, 10, 11):
            for side in range(4):
                values = [100, 100, 100, 100]
                values[side] += difference
                c = case(random, 3, 3, window_with(random, 3, 3, 100, *values), detail)
                c['note'] = 'detail %d, %s difference %d alone' % (detail, ('north', 'west', 'east', 'south')[side], difference)
                yield c
    # south tested on south_difference with north amounts (north larger, smaller, negative)
    for north, south in ((40, 2), (40, 3), (40, 4), (40, 5), (40, 10), (-40, 12), (-7, 3), (0, 20), (1, 20), (300, 300)):
        c = case(random, 2, 4, window_with(random, 2, 4, 50, 50 + north, 50, 50, 50 + south), 3)
        c['note'] = 'south difference %d takes north difference %d' % (south, north)
        yield c
    # amounts past 127 (the low byte read signed) and 32-bit wraps in << 2 and x 3
    for difference in (254, 256, 300, 640, 1270, 1290, 2560, 0x20000000, 0x2aaaaaab, 0x40000001, 0x7fffffff):
        c = case(random, 5, 5, window_with(random, 5, 5, 0, difference, difference, difference, difference), 4)
        c['note'] = 'every difference %d (low byte and wraps)' % difference
        yield c
    c = case(random, 1, 1, window_with(random, 1, 1, 0x7fffffff, 0x80000000, 0x80000005, 0x7ffffff0, 0xfffffff0), 4)
    c['note'] = 'differences that wrap past the signed limit'
    yield c
    for detail in (-1, 0, 1, 2, 3, 4, 5):
        c = case(random, 3, 2, window_with(random, 3, 2, 8, 248, 248, 248, 248), detail)
        c['note'] = 'detail %d: below 2 only the flat fill' % detail
        yield c
    for column in (1, 5):
        for row in (1, 5):
            c = case(random, column, row, [8 * random.randrange(32) for _ in range(49)], 4)
            c['note'] = 'window corner column %d row %d' % (column, row)
            yield c
    for _ in range(runs):
        column, row = random.randrange(1, 6), random.randrange(1, 6)
        if random.random() < 0.8:
            window = [8 * random.randrange(32) for _ in range(49)]     # the real range: height byte 0 to 31 x 8
        else:
            window = [random.choice([random.getrandbits(32), random.randrange(-2000, 2000) & 0xffffffff])
                      for _ in range(49)]
        yield case(random, column, row, window, random.choice([1, 2, 3, 4, 4, random.randrange(-2, 7)]))
