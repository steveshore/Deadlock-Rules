# Formula of 0x44de3b TechnologyLearn, from rewrite\pseudocode\07_research\0x44de3b_TechnologyLearn.md
# The calls through the version limits pointer 0x479338 run the formula file of the routine it holds
# (VersionLimitFullGame 0x42fdf4 or VersionLimitLimitedVersion 0x42fd99, set by the cases);
# PlayersWithTwoLevelTechnologyView 0x44dd0e runs as its own formula file.
ADDRESS = 0x44de3b
KEEP = 40
LIMITS_POINTER = 0x479338
TECHNOLOGIES = 0x498be4                 # 36 records of 40 bytes: + 0 known-by, + 2 visible-to, + 0x1c level, + 0x20 leads-to x 4
TIME_DILATION_KNOWN_BY = 0x49915c
TIME_DILATION_VISIBLE = 0x49915e
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
RACE_ROW_49 = 0x4b88ae                  # u16 per race: two-level technology view; 0 in the exe image


def formula(m, player, technology):
    bit = u32(1 << (player & 31))                                    # 0x44de47-0x44de4c
    learned = technology                                             # 0x44de4e
    m.set_u16(learned + 0, m.u16(learned + 0) | (bit & 0xffff))      # 0x44de51
    m.set_u16(learned + 0x2, m.u16(learned + 0x2) & (~bit & 0xffff))     # 0x44de54-0x44de5c
    slot = 0                                                         # 0x44de60-0x44de62
    while True:
        child = TECHNOLOGIES + m.i16(technology + 0x20 + slot * 2) * 40  # 0x44de65-0x44de7c
        if u32(m.i16(child + 0)) & bit == 0:                         # 0x44de7f-0x44de87
            level_limit = m.call(m.u32(LIMITS_POINTER), 3, site=0x44de8b)    # 0x44de89-0x44de8b
            if level_limit > m.i16(child + 0x1c):                    # 0x44de91-0x44de9a (signed)
                m.set_u16(child + 0x2, m.u16(child + 0x2) | (bit & 0xffff))  # 0x44de9c-0x44de9f
        if m.call(0x44dd0e, site=0x44dea3) & bit != 0:               # 0x44dea3-0x44deaa
            grandslot = 0                                            # 0x44deac
            while True:
                grandchild = TECHNOLOGIES + m.i16(child + 0x20 + grandslot * 2) * 40     # 0x44deae-0x44debe
                if u32(m.i16(grandchild + 0)) & bit == 0:            # 0x44dec4-0x44dec9
                    level_limit = m.call(m.u32(LIMITS_POINTER), 3, site=0x44decd)    # 0x44decb-0x44decd
                    if level_limit > m.i16(grandchild + 0x1c):       # 0x44ded3-0x44ded9 (signed)
                        m.set_u16(grandchild + 0x2, m.u16(grandchild + 0x2) | (bit & 0xffff))     # 0x44dedb
                grandslot = grandslot + 1                            # 0x44dedf
                if not grandslot < 4:                                # 0x44dedf-0x44dee3
                    break
        slot = slot + 1                                              # 0x44dee5
        if not slot < 4:                                             # 0x44dee5-0x44deec
            break
    if u32(m.i16(TIME_DILATION_KNOWN_BY)) & bit == 0:                # 0x44def2-0x44defb
        number = 1                                                   # 0x44defd
        while True:
            if u32(m.i16(TECHNOLOGIES + number * 40)) & bit == 0:    # 0x44df02-0x44df0f
                return None                                          # done
            number = number + 1                                      # 0x44df11
            if not number < 0x23:                                    # 0x44df12-0x44df15
                break
        m.set_u16(TIME_DILATION_VISIBLE, m.u16(TIME_DILATION_VISIBLE) | (bit & 0xffff))     # 0x44df17
    return None


def case(random, player, number, known=None, visible=None, levels=None, full=True, view_races=(), races=None,
         leads=None):
    """known, visible: {technology: bits}; levels: {technology: level}; leads: {technology: [4 numbers]};
    view_races: the races with row 49 set; races: the race of player slots 0 to 6 (default: slot p has race p)."""
    g = [[LIMITS_POINTER, 'u32', 0x42fdf4 if full else 0x42fd99]]
    for t, bits in (known or {}).items():
        g.append([TECHNOLOGIES + t * 40, 'i16', bits])
    for t, bits in (visible or {}).items():
        g.append([TECHNOLOGIES + t * 40 + 2, 'i16', bits])
    for t, level in (levels or {}).items():
        g.append([TECHNOLOGIES + t * 40 + 0x1c, 'i16', level])
    for t, numbers in (leads or {}).items():
        g += [[TECHNOLOGIES + t * 40 + 0x20 + 2 * k, 'i16', n] for k, n in enumerate(numbers)]
    for p, race in enumerate(races if races is not None else range(7)):
        g.append([PLAYER_RACE + p * 0x25e, 'i8', race])
    for race in view_races:
        g.append([RACE_ROW_49 + race * 2, 'u16', 1])
    return {'arguments': {'player': player, 'technology': TECHNOLOGIES + number * 40}, 'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    all_known = {t: 0x7f for t in range(1, 35)}
    for full in (True, False):
        game = 'full game' if full else 'limited version'
        yield noted(case(random, 2, 1, full=full), '%s: technology 1 (leads to 5 and 6), nothing known' % game)
        yield noted(case(random, 2, 3, full=full), '%s: technology 3 (leads to 8, 9, 10)' % game)
        yield noted(case(random, 2, 3, full=full, view_races=[2]),
                    '%s: technology 3, the player\'s race has the two-level view' % game)
        yield noted(case(random, 2, 3, known={8: 1 << 2, 17: 1 << 2}, full=full, view_races=[2]),
                    '%s: technology 3, two-level view, 8 and 17 already known' % game)
        yield noted(case(random, 2, 13, levels={19: 2, 20: 3}, full=full),
                    '%s: technology 13, leads-to levels set to 2 and 3' % game)
        yield noted(case(random, 2, 13, levels={19: 9, 20: 10}, full=full),
                    '%s: technology 13, leads-to levels set to 9 and 10' % game)
    yield noted(case(random, 2, 0), 'technology 0 (Nothing): its empty slots lead to technology 0')
    yield noted(case(random, 2, 35), 'technology 35 (Time Dilation)')
    yield noted(case(random, 2, 34, known=all_known), 'the player knows 1 to 34: Time Dilation becomes visible')
    k = dict(all_known)
    k[17] = 0x7b
    yield noted(case(random, 2, 17, known=k), 'learning 17, the last of 1 to 34: Time Dilation becomes visible')
    k = dict(all_known)
    k[33] = 0x7b
    yield noted(case(random, 2, 34, known=k), 'technology 33 not known: Time Dilation stays hidden')
    yield noted(case(random, 2, 34, known={**all_known, 35: 1 << 2}),
                'Time Dilation already known: not made visible')
    yield noted(case(random, 0, 7, visible={7: 0x7f, 13: 0x2}, known={14: 1}),
                'player 0: technology 7 visible to all; its bit is cleared, the others kept')
    yield noted(case(random, 6, 9, view_races=[6]), 'player 6, two-level view')
    yield noted(case(random, 3, 9, view_races=[2], races=[2] * 7), 'every slot of race 2 with the view')
    yield noted(case(random, 15, 5, known={13: -0x8000}), 'player 15: bit 15')
    yield noted(case(random, 20, 5, known={13: -0x8000, 14: 0x7fff}),
                'player 20: bit 20 is outside the 16-bit words; 13 reads as known through the sign extension')
    yield noted(case(random, 36, 5), 'player 36: the shift count is taken mod 32 (bit 4)')
    yield noted(case(random, -1, 5), 'player -1: bit 31')
    yield noted(case(random, 2, 5, leads={5: [-1, 36, 0, 3]}), 'leads-to numbers -1 and 36 (outside the table)')
    yield noted(case(random, 2, 5, leads={5: [5, 5, 5, 5]}, view_races=[2]), 'a technology that leads to itself')
    for _ in range(runs):
        player = random.choice([random.randrange(7), random.randrange(7), random.randrange(7), random.randrange(-64, 64)])
        bit = 1 << (player & 31)
        known = {t: random.choice([0, sx16(bit), sx16(random.getrandbits(16)), sx16(bit | random.getrandbits(7))])
                 for t in random.sample(range(36), random.randrange(0, 36))}
        if random.random() < 0.2:
            known.update({t: sx16(bit | 0x7f) for t in range(1, 35) if random.random() < 0.95})
        visible = {t: sx16(random.getrandbits(16)) for t in random.sample(range(36), random.randrange(0, 10))}
        levels = {t: random.choice([random.randrange(0, 12), sx16(random.getrandbits(16))])
                  for t in random.sample(range(36), random.randrange(0, 5))}
        leads = {}
        if random.random() < 0.2:
            leads = {t: [random.choice([0, random.randrange(36)]) for _ in range(4)]
                     for t in random.sample(range(36), random.randrange(1, 6))}
        races = [random.choice([random.randrange(7), random.randrange(-128, 128)]) for _ in range(7)]
        view_races = random.sample(sorted(set(races)), random.randrange(0, 3)) if random.random() < 0.5 else []
        yield case(random, player, random.randrange(36), known, visible, levels, random.random() < 0.6,
                   view_races, races, leads)
