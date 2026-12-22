# Formula of 0x450fc8 TechnologyToStealPick, from
# rewrite\pseudocode\10_missions_events\0x450fc8_TechnologyToStealPick.md
ADDRESS = 0x450fc8
KEEP = 40
TECHNOLOGY_KNOWN_BY = 0x498be4          # i16, technology table + 0 known-by-player bits, 40-byte records


def formula(m, thief_player, victim_player):
    victim_bit = u32(1 << (victim_player & 31))                      # 0x450fce-0x450fd6
    thief_bit = u32(1 << (thief_player & 31))                        # 0x450fd8-0x450fe0
    start = m.call(0x440678, 36, 0x4a7290, site=0x450fe9)            # RandomBelowLimit(36, "Steal Tech") 0x450fe2-0x450fee
    technology = start                                               # 0x450ff0
    while True:
        if u32(m.i16(TECHNOLOGY_KNOWN_BY + technology * 40)) & victim_bit != 0:     # 0x450ff2-0x450fff
            if u32(m.i16(TECHNOLOGY_KNOWN_BY + technology * 40)) & thief_bit == 0:  # 0x451001-0x45100e
                return technology
        technology = technology + 1                                  # 0x451010
        if technology >= 36:                                         # 0x451011-0x451016
            technology = 0
        if not start != technology:                                  # 0x451018-0x45101a
            break
    return 0                                                         # 0x45101c


def case(random, thief, victim, known):
    """known: {technology: known-by bits} for technologies 0 to 35 (the others keep the exe's 0)."""
    return {'arguments': {'thief_player': thief, 'victim_player': victim},
            'globals': [[TECHNOLOGY_KNOWN_BY + t * 40, 'i16', bits] for t, bits in known.items()],
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = case(random, 1, 2, {})
    c['note'] = 'nothing known by anyone (the exe image)'
    yield c
    c = case(random, 1, 2, {t: 0b110 for t in range(36)})
    c['note'] = 'both know every technology'
    yield c
    c = case(random, 1, 2, {t: 0b100 for t in range(36)})
    c['note'] = 'the victim alone knows every technology, Nothing (0) included'
    yield c
    c = case(random, 1, 2, {0: 0b100})
    c['note'] = 'the victim alone knows technology 0 (Nothing): 0 can be returned as found'
    yield c
    c = case(random, 1, 2, {35: 0b100})
    c['note'] = 'the victim alone knows Time Dilation (35)'
    yield c
    c = case(random, 1, 2, {17: 0b100})
    c['note'] = 'the victim alone knows technology 17'
    yield c
    c = case(random, 3, 3, {t: 0b1000 for t in range(36)})
    c['note'] = 'thief and victim the same player'
    yield c
    c = case(random, 1, 20, {9: -0x8000})
    c['note'] = 'victim 20: the known-by word 0x8000 is sign-extended into bit 20'
    yield c
    c = case(random, 20, 2, {9: -0x8000 | 0b100, 10: 0b100})
    c['note'] = 'thief 20: the word with bit 15 reads as known by the thief'
    yield c
    c = case(random, 33, 34, {12: 0b100})
    c['note'] = 'thief 33, victim 34: the shift counts are taken mod 32 (bits 1 and 2)'
    yield c
    c = case(random, -1, 2, {12: 0b100, 13: -0x8000 | 0b100})
    c['note'] = 'thief -1: bit 31'
    yield c
    for _ in range(runs):
        thief = random.choice([random.randrange(7), random.randrange(7), random.randrange(-40, 40)])
        victim = random.choice([random.randrange(7), random.randrange(7), random.randrange(-40, 40)])
        density = random.choice([0.0, 0.05, 0.2, 0.6, 1.0])
        known = {t: sx16(random.getrandbits(16)) if random.random() < density else
                 random.choice([0, sx16(1 << (thief & 15)), sx16(random.getrandbits(16) & ~(1 << (victim & 15)))])
                 for t in range(36)}
        yield case(random, thief, victim, known)
