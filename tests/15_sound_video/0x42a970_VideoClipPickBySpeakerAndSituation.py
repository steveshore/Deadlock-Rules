# Formula of 0x42a970 VideoClipPickBySpeakerAndSituation, from
# rewrite\pseudocode\15_sound_video\0x42a970_VideoClipPickBySpeakerAndSituation.md
# DebugLogMessageWrite 0x430287 is stubbed on both sides: its call and argument (the text address) are compared;
# it answers 0.
ADDRESS = 0x42a970
KEEP = 40
STUBS = {0x430287: 0}
SKIRINEEN_FIRST, SKIRINEEN_LAST = 0x478dfc, 0x478e00     # i32, 8 bytes a situation
OOLAN_FIRST, OOLAN_LAST = 0x478e5c, 0x478e60             # i32, 8 bytes a situation
RACE_FIRST, RACE_LAST = 0x47853c, 0x478540               # i32, 56 bytes a situation, 8 a race
MESSAGE_RANGE_TEXT = 0x478eb8
CLIP_TABLE = 0x4a7724


def formula(m, speaker, situation, variant):
    if speaker == 7:                                                             # 0x42a97f-0x42a982
        first_clip = m.i32(u32(SKIRINEEN_FIRST + situation * 8))                 # 0x42a984
        last_clip = m.i32(u32(SKIRINEEN_LAST + situation * 8))                   # 0x42a98b-0x42a992
    elif speaker == 8:                                                           # 0x42a994-0x42a997
        first_clip = m.i32(u32(OOLAN_FIRST + situation * 8))                     # 0x42a999
        last_clip = m.i32(u32(OOLAN_LAST + situation * 8))                       # 0x42a9a0-0x42a9a7
    else:
        first_clip = m.i32(u32(RACE_FIRST + situation * 56 + speaker * 8))      # 0x42a9a9-0x42a9b7
        last_clip = m.i32(u32(RACE_LAST + situation * 56 + speaker * 8))        # 0x42a9ba-0x42a9c8
    clip_count = i32(last_clip - first_clip + 1)                                 # 0x42a9cb-0x42a9cf
    if clip_count < 1:                                                           # 0x42a9d0-0x42a9d3
        m.call(0x430287, MESSAGE_RANGE_TEXT, site=0x42a9da)                      # the debug line
        return 0                                                                 # 0x42a9df-0x42a9e1
    if variant == -1:                                                            # 0x42a9e3-0x42a9e6
        draw = m.call(0x440696, site=0x42a9e8)                                   # FirstGeneratorNext
        clip = i32(u32(draw) % clip_count + first_clip)                          # 0x42a9ed-0x42a9f5, unsigned
    else:
        clip = i32(remainder(variant, clip_count) + first_clip)                  # 0x42a9f7-0x42a9fe, signed
    return u32(CLIP_TABLE + clip * 8)                                            # 0x42aa01-0x42aa04


def case(random, speaker, situation, variant, first=None, last=None):
    g = []
    if first is not None:
        if speaker == 7:
            a, b = SKIRINEEN_FIRST + situation * 8, SKIRINEEN_LAST + situation * 8
        elif speaker == 8:
            a, b = OOLAN_FIRST + situation * 8, OOLAN_LAST + situation * 8
        else:
            a, b = RACE_FIRST + situation * 56 + speaker * 8, RACE_LAST + situation * 56 + speaker * 8
        g = [[a, 'i32', first], [b, 'i32', last]]
    return {'arguments': {'speaker': speaker, 'situation': situation, 'variant': variant}, 'globals': g,
            'first_seed': random.getrandbits(32)}


def cases(random, runs):
    for speaker in range(9):
        for variant in (-1, 0, 1, 3):
            c = case(random, speaker, 10 if speaker < 7 else 2, variant)
            c['note'] = 'speaker %d, the exe range, variant %d' % (speaker, variant)
            yield c
    for speaker, situation in ((0, 29), (3, 29), (6, 29), (2, 0), (5, 39), (7, 0), (7, 11), (8, 0), (8, 10)):
        c = case(random, speaker, situation, -1)
        c['note'] = 'speaker %d situation %d, the exe range' % (speaker, situation)
        yield c
    for speaker in (1, 7, 8):
        for first, last in ((10, 9), (10, 5), (10, 10), (0, 0), (-5, -1), (100, 0), (0x7fffffff, 0x7ffffffe)):
            c = case(random, speaker, 3, -1, first, last)
            c['note'] = 'speaker %d range %d to %d (empty below a count of 1)' % (speaker, first, last)
            yield c
    for variant in (-2, -3, -7, -100, 0x7fffffff, -0x80000000, 4, 5, 6, 100):
        c = case(random, 4, 6, variant, 20, 24)
        c['note'] = 'variant %d over a range of 5 (signed remainder)' % variant
        yield c
    c = case(random, 0, 1, -1, -0x80000000, 0x7ffffffe)
    c['note'] = 'range count 0x7fffffff: the unsigned remainder of the draw'
    yield c
    for speaker in (9, -1):
        c = case(random, speaker, 2, 0)
        c['note'] = 'speaker %d outside 0 to 8: the race table read on' % speaker
        yield c
    for _ in range(runs):
        speaker = random.randrange(9)
        situation = random.randrange(40) if speaker < 7 else random.randrange(12 if speaker == 7 else 11)
        variant = random.choice([-1, -1, -1, random.randrange(-10, 30)])
        if random.random() < 0.3:
            first = random.randrange(-50, 1300)
            yield case(random, speaker, situation, variant, first, first + random.randrange(-3, 40))
        else:
            yield case(random, speaker, situation, variant)
