# Formula of 0x44ddb9 ResearchAutomaticPick, from rewrite\pseudocode\07_research\0x44ddb9_ResearchAutomaticPick.md
# The call through the version limits pointer 0x479338 runs the formula file of the routine it holds:
# VersionLimitFullGame 0x42fdf4 or VersionLimitLimitedVersion 0x42fd99 (the cases set one of the two).
ADDRESS = 0x44ddb9
KEEP = 40
LIMITS_POINTER = 0x479338
TECHNOLOGY_VISIBLE = 0x498be6           # i16, technology table + 2 visible-to-player bits, 40-byte records
TECHNOLOGY_LEVEL = 0x498c00             # i16, technology table + 0x1c level
TIME_DILATION_KNOWN_BY = 0x49915c       # i16, technology 35 + 0
LEVELS = [0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5,
          6, 6, 6, 7, 8]                # the exe's levels of technologies 0 to 35


def formula(m, player, unused):
    # argument 2 is read into eax and overwritten at 0x44ddce
    player_bit = u32(1 << (m.u8(player + 0) & 31))                   # 0x44ddc5-0x44ddcc
    technology = 1                                                   # 0x44ddce-0x44ddd3
    while technology < 0x24:                                         # 0x44ddd5-0x44ddd8, 0x44de0e-0x44de11
        if u32(m.i16(TECHNOLOGY_VISIBLE + technology * 40)) & player_bit != 0:    # 0x44ddda-0x44dde7
            if m.i8(player + 1) >= 3 or \
                    m.call(m.u32(LIMITS_POINTER), 3, site=0x44ddf4) > m.i16(TECHNOLOGY_LEVEL + technology * 40):   # 0x44dde9-0x44de07
                return technology                                    # 0x44de09-0x44de0b
        technology = technology + 1                                  # 0x44de0d
    if m.call(m.u32(LIMITS_POINTER), 3, site=0x44de15) == 10 and \
            u32(m.i16(TIME_DILATION_KNOWN_BY)) & player_bit == 0:    # 0x44de13-0x44de29
        return 0x23                                                  # 0x44de2b-0x44de30
    return 0                                                         # 0x44de32


def case(random, number, kind, visible, full=True, time_dilation=0, levels=None):
    """visible: {technology: visible-to-player bits}; levels: {technology: level} over the exe's levels."""
    g = [[LIMITS_POINTER, 'u32', 0x42fdf4 if full else 0x42fd99], [TIME_DILATION_KNOWN_BY, 'i16', time_dilation]]
    g += [[TECHNOLOGY_VISIBLE + t * 40, 'i16', bits] for t, bits in visible.items()]
    g += [[TECHNOLOGY_LEVEL + t * 40, 'i16', level] for t, level in (levels or {}).items()]
    return {'arguments': {'player': {'record': 'player'}, 'unused': random.choice([0, random.getrandbits(32)])},
            'records': {'player': {'size': 0x10, 'fields': [[0, 'u8', number], [1, 'i8', kind]]}},
            'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    for full in (True, False):
        game = 'full game' if full else 'limited version'
        for kind in (0, 2, 3, 5):
            yield noted(case(random, 2, kind, {}, full), '%s, player type %d: nothing visible' % (game, kind))
            yield noted(case(random, 2, kind, {}, full, time_dilation=1 << 2),
                        '%s, player type %d: nothing visible, Time Dilation known' % (game, kind))
            yield noted(case(random, 2, kind, {7: 1 << 2, 20: 1 << 2}, full),
                        '%s, player type %d: technologies 7 (level 2) and 20 (level 4) visible' % (game, kind))
            yield noted(case(random, 2, kind, {34: 1 << 2, 35: 1 << 2}, full),
                        '%s, player type %d: technologies 34 (level 7) and 35 (level 8) visible' % (game, kind))
        yield noted(case(random, 2, 0, {13: 1 << 2}, full, levels={13: 3}), '%s: technology 13 at level 3' % game)
        yield noted(case(random, 2, 0, {13: 1 << 2}, full, levels={13: 2}), '%s: technology 13 at level 2' % game)
        yield noted(case(random, 2, 0, {13: 1 << 2}, full, levels={13: 10}), '%s: technology 13 at level 10' % game)
        yield noted(case(random, 2, 0, {13: 1 << 2}, full, levels={13: 9}), '%s: technology 13 at level 9' % game)
        yield noted(case(random, 2, 0, {13: 1 << 2}, full, levels={13: -1}), '%s: technology 13 at level -1' % game)
    yield noted(case(random, 2, 0, {0: 1 << 2}), 'only technology 0 (Nothing) visible: not looked at')
    yield noted(case(random, 2, 0, {36: 1 << 2}), 'only technology 36 visible: not looked at')
    yield noted(case(random, 2, 0, {1: 1 << 3}), 'technology 1 visible to another player only')
    yield noted(case(random, 20, 0, {9: -0x8000}), 'player number 20, visible word 0x8000: the sign extension gives bit 20')
    yield noted(case(random, 34, 0, {9: 1 << 2}), 'player number 34: the shift count is taken mod 32 (bit 2)')
    yield noted(case(random, 255, 0, {}, time_dilation=-0x8000),
                'player number 255: Time Dilation known through the sign extension of bit 15')
    yield noted(case(random, 2, -1, {5: 1 << 2}, levels={5: 10}), 'player type -1 is a human player')
    yield noted(case(random, 2, 127, {5: 1 << 2}, levels={5: 10}), 'player type 127 is a computer player')
    for _ in range(runs):
        number = random.choice([random.randrange(7), random.randrange(7), random.randrange(256)])
        bit = 1 << (number & 31) if number & 31 < 16 else 0x8000
        visible = {}
        for t in random.sample(range(0, 37), random.choice([0, 1, 2, 5, 20])):
            visible[t] = random.choice([sx16(bit), sx16(random.getrandbits(16)), 0])
        levels = {t: random.choice([LEVELS[t], random.randrange(0, 12), sx16(random.getrandbits(16))])
                  for t in random.sample(range(1, 36), random.randrange(4))}
        yield case(random, number, random.choice([0, 1, 2, 3, 4, random.randrange(-128, 128)]), visible,
                   full=random.random() < 0.6, time_dilation=random.choice([0, sx16(bit), sx16(random.getrandbits(16))]),
                   levels=levels)
