# Formula of 0x42aa11 VideoDiplomacyClipPickLeastPlayed, from
# rewrite\pseudocode\15_sound_video\0x42aa11_VideoDiplomacyClipPickLeastPlayed.md
# When every clip of the range has a play count above 10,000 the search at 0x42aa88-0x42aa99 never ends
# (the exe hits the block limit); such ranges are not among the cases.
ADDRESS = 0x42aa11
KEEP = 40
PLAYER_RACE = 0x4ed50e                  # i8, player records of 0x25e bytes
RANGE_FIRST = 0x47853c                  # i32, 56 bytes a situation, 8 a race
RANGE_LAST = 0x478540
CLIP_TABLE = 0x4a7724                   # i16 play count, 8-byte records
# the exe's ranges (first, last) for situations 35 to 38 and races 0 to 6
EXE_RANGES = {35: [(86, 105), (260, 279), (435, 454), (609, 628), (783, 801), (959, 978), (1134, 1153)],
              36: [(106, 125), (280, 301), (455, 474), (629, 648), (803, 821), (979, 999), (1155, 1175)],
              37: [(126, 145), (302, 321), (475, 494), (649, 668), (823, 842), (1000, 1019), (1176, 1194)],
              38: [(147, 166), (322, 341), (495, 515), (669, 689), (844, 861), (1020, 1040), (1195, 1215)]}


def formula(m, player, situation):
    race = m.i8(u32(PLAYER_RACE + player * 0x25e))                       # 0x42aa1b-0x42aa22
    first_clip = m.i32(u32(RANGE_FIRST + situation * 56 + race * 8))     # 0x42aa2a-0x42aa38
    last_clip = m.i32(u32(RANGE_LAST + situation * 56 + race * 8))       # 0x42aa3b-0x42aa49
    clip_count = u32(last_clip - first_clip + 1)                         # 0x42aa4c-0x42aa51
    lowest_count = 10000                                                 # 0x42aa54
    clip = first_clip                                                    # 0x42aa59
    if last_clip >= clip:                                                # 0x42aa5b-0x42aa5d
        while True:
            if lowest_count > m.i16(u32(CLIP_TABLE + clip * 8)):         # 0x42aa5f-0x42aa69
                lowest_count = m.i16(u32(CLIP_TABLE + clip * 8))         # 0x42aa6b
            clip = clip + 1                                              # 0x42aa73
            if not last_clip >= clip:                                    # 0x42aa74-0x42aa76
                break
    draw = m.call(0x440696, site=0x42aa78)                               # FirstGeneratorNext
    clip = i32(first_clip + (u32(draw) % clip_count))                    # 0x42aa7d-0x42aa84
    while lowest_count < m.i16(u32(CLIP_TABLE + clip * 8)):              # test_clip 0x42aa8f-0x42aa99
        clip = clip + 1                                                  # next_clip 0x42aa88
        if last_clip < clip:                                             # 0x42aa89-0x42aa8d
            clip = first_clip
    return clip


def case(random, player, race, situation, counts=None, first=None, last=None):
    g = [[PLAYER_RACE + player * 0x25e, 'i8', race]]
    if first is not None:
        g += [[RANGE_FIRST + situation * 56 + race * 8, 'i32', first], [RANGE_LAST + situation * 56 + race * 8, 'i32', last]]
    else:
        first, last = EXE_RANGES[situation][race]
    if counts is not None:
        for k, v in enumerate(counts):
            g.append([CLIP_TABLE + (first + k) * 8, 'i16', v])
    return {'arguments': {'player': player, 'situation': situation}, 'globals': g,
            'first_seed': random.getrandbits(32)}


def size(situation, race):
    first, last = EXE_RANGES[situation][race]
    return last - first + 1


def cases(random, runs):
    for situation in (35, 36, 37, 38):
        for race in range(7):
            c = case(random, race, race, situation)
            c['note'] = 'situation %d, race %d, the exe play counts (all 0)' % (situation, race)
            yield c
    n = size(35, 2)
    for k in (0, n // 2, n - 1):
        counts = [5] * n
        counts[k] = 4
        c = case(random, 1, 2, 35, counts)
        c['note'] = 'one least-played clip at place %d of %d' % (k, n)
        yield c
    c = case(random, 1, 2, 36, [10000] * size(36, 2))
    c['note'] = 'every count 10,000: the lowest stays 10,000'
    yield c
    counts = [10001] * size(37, 2)
    counts[-1] = 10000
    c = case(random, 1, 2, 37, counts)
    c['note'] = 'all counts above 10,000 but the last one at 10,000'
    yield c
    counts = [7] * size(38, 3)
    counts[3] = -32768
    c = case(random, 4, 3, 38, counts)
    c['note'] = 'a negative play count is the lowest'
    yield c
    counts = [32767] * size(38, 3)
    counts[0] = 3
    counts[-1] = 3
    c = case(random, 4, 3, 38, counts)
    c['note'] = 'the first and last clips least played: the walk wraps round'
    yield c
    c = case(random, 0, 0, 35, [9], first=50, last=50)
    c['note'] = 'a range of one clip'
    yield c
    c = case(random, 0, 0, 35, [], first=51, last=50)
    c['note'] = 'an empty range (last = first - 1): clip count 0, division by zero'
    yield c
    for _ in range(runs):
        situation = random.randrange(35, 39)
        race = random.randrange(7)
        n = size(situation, race)
        style = random.randrange(4)
        if style == 0:
            counts = [random.randrange(0, 4) for _ in range(n)]
        elif style == 1:
            counts = [random.randrange(-5, 20000) for _ in range(n)]
            counts[random.randrange(n)] = random.randrange(-5, 10001)
        elif style == 2:
            counts = [random.choice([0, 1]) for _ in range(n)]
        else:
            counts = [random.randrange(-32768, 32768) for _ in range(n)]
            counts[random.randrange(n)] = random.randrange(-32768, 10001)
        yield case(random, random.randrange(7), race, situation, counts)
