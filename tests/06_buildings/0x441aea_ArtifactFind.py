# Formula of 0x441aea ArtifactFind, from rewrite\pseudocode\06_buildings\0x441aea_ArtifactFind.md
# EventMessagePostWithLogValues 0x437118 is stubbed on both sides (answers 0; its calls and arguments are
# compared). RandomBelowLimit 0x440678 and TechnologyLearn 0x44de3b (with its callees 0x44dd0e and the
# version limits routine the cases put in 0x479338) run as their own formula files.
ADDRESS = 0x441aea
KEEP = 40
STUBS = {0x437118: 0}
TECHNOLOGIES = 0x498be4                 # 36 records of 40 bytes: + 0 known-by bits, + 0x1c level
TECHNOLOGY_NAME = 0x498bf8              # ptr, technology record + 0x14
LIMITS_POINTER = 0x479338
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
TERRITORY_SIZE = 0x30


def formula(m, territory):
    owner = m.i8(territory + 0x20)                                               # 0x441af6-0x441afa
    owner_bit = u32(1 << (owner & 31))                                           # 0x441afd-0x441b05
    unknown_left = i32(m.call(0x440678, 6, 0x47fe0e, site=0x441b0e) + 1)        # 0x441b07-0x441b14
    latest_known_level = 0                                                       # 0x441b17
    gift = 0                                                                     # 0x441b19-0x441b1b
    technology = 1                                                               # 0x441b1e
    while True:
        record = TECHNOLOGIES + technology * 40                                  # 0x441b23-0x441b2b
        if u32(m.i16(record + 0)) & owner_bit != 0:                              # 0x441b31-0x441b36
            latest_known_level = m.i16(record + 0x1c)                            # 0x441b38-0x441b3c
        else:
            unknown_left = i32(unknown_left - 1)                                 # 0x441b3e
            if not unknown_left > 0:                                             # 0x441b41-0x441b46
                if m.i16(record + 0x1c) <= latest_known_level + 2:               # 0x441b48-0x441b51
                    gift = technology                                            # 0x441b89 take_this
                    break                                                        # 0x441b8c
                # 0x441b53: go to back_test
                while record > TECHNOLOGIES:                                     # 0x441b7f-0x441b85 (unsigned)
                    if (u32(m.i16(record + 0)) & owner_bit) == 0 and \
                            m.i16(record + 0x1c) <= latest_known_level + 2:      # 0x441b55-0x441b65
                        gift = quotient(record - TECHNOLOGIES, 40)               # 0x441b67-0x441b77
                        break                                                    # 0x441b7a
                    record = record - 40                                         # 0x441b7c
                break                                                            # 0x441b87 / 0x441b7a: found
        technology = technology + 1                                              # 0x441b8e
        if not technology < 36:                                                  # 0x441b8f-0x441b92
            break
    if gift == 0:                                                                # 0x441b94-0x441b98
        return None
    m.call(0x437118, owner, 60, territory, m.u32(TECHNOLOGY_NAME + gift * 40), 0, 0, gift, 0,
           site=0x441bb8)                                                        # 0x441b9a-0x441bb8
    m.call(0x44de3b, owner, TECHNOLOGIES + gift * 40, site=0x441bd0)             # 0x441bbd-0x441bd0
    m.set_u32(territory + 0x1c, m.u32(territory + 0x1c) & 0xffffffef)            # 0x441bd5-0x441bd8
    return None


def case(random, owner, known=None, levels=None, full=True, flags=0x10, races=None):
    """known: {technology: bits}; levels: {technology: level}."""
    g = [[LIMITS_POINTER, 'u32', 0x42fdf4 if full else 0x42fd99]]
    for t, bits in (known or {}).items():
        g.append([TECHNOLOGIES + t * 40, 'i16', bits])
    for t, level in (levels or {}).items():
        g.append([TECHNOLOGIES + t * 40 + 0x1c, 'i16', level])
    for p, race in enumerate(races if races is not None else range(7)):
        g.append([PLAYER_RACE + p * 0x25e, 'i8', race])
    return {'arguments': {'territory': {'record': 'territory'}},
            'records': {'territory': {'size': TERRITORY_SIZE, 'fields': [[0x1c, 'u32', flags], [0x20, 'i8', owner]]}},
            'globals': g, 'second_seed': random.getrandbits(64)}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    # each edge setting is run with 6 seeds, so the draw n (1 to 6) varies
    def six(note, *args, **kwargs):
        for k in range(6):
            yield noted(case(random, *args, **kwargs), '%s (seed %d of 6)' % (note, k + 1))

    all_known = {t: 0x7f for t in range(1, 36)}
    yield from six('owner 2 knows nothing, the exe\'s levels', 2)
    yield from six('owner 2 knows every technology 1 to 35: nothing found, the flag stays', 2, known=all_known)
    k = dict(all_known)
    k[30] = 0x7b
    k[31] = 0x7b
    yield from six('only 30 and 31 unknown: fewer than n for n above 2', 2, known=k)
    yield from six('nothing known, every level 9: none qualifies (L + 2 = 2)', 2, levels={t: 9 for t in range(36)})
    lv = {t: 9 for t in range(36)}
    lv[1] = 0
    lv[2] = 2
    yield from six('nothing known, levels 0, 2, then 9: the backward search finds 2 or 1', 2, levels=lv)
    kn = {t: 0x4 for t in range(1, 20)}
    lv = {t: (t // 3) for t in range(36)}
    yield from six('1 to 19 known, levels t / 3: L is the level of 19', 2, known=kn, levels=lv)
    kn = {t: (0x4 if t % 2 else 0) for t in range(1, 36)}
    lv = {t: (t if t % 2 else 30) for t in range(36)}
    yield from six('odd ones known, even ones of level 30', 2, known=kn, levels=lv)
    lv = {t: -0x8000 for t in range(36)}
    yield from six('every level -32768', 2, levels=lv)
    yield from six('nothing known, limited version limits', 2, full=False)
    yield from six('owner -1: bit 31, a negative known word counts as known', -1,
                   known={t: (-0x8000 if t % 3 else 0x7fff) for t in range(1, 36)})
    yield from six('owner 20: bit 20, sign extension of the known words', 20,
                   known={t: (-1 if t < 10 else 0) for t in range(1, 36)})
    yield from six('owner 0, flags all set', 0, flags=0xffffffff)
    yield from six('owner 6, flags 0 (the routine does not check the flag)', 6, flags=0)
    for _ in range(runs):
        owner = random.choice([random.randrange(7), random.randrange(7), random.randrange(-1, 8), random.randrange(-128, 128)])
        bit = 1 << (owner & 31)
        density = random.random()
        known = {t: random.choice([sx16(bit), sx16(bit | random.getrandbits(7)), sx16(random.getrandbits(16))])
                 if random.random() < density else random.choice([0, 0, sx16(random.getrandbits(16) & ~bit)])
                 for t in range(1, 36)}
        levels = {}
        if random.random() < 0.6:
            levels = {t: random.choice([random.randrange(0, 12), random.randrange(0, 12), sx16(random.getrandbits(16))])
                      for t in random.sample(range(36), random.randrange(0, 36))}
        races = [random.randrange(7) for _ in range(7)]
        yield case(random, owner, known, levels, random.random() < 0.7,
                   random.choice([0x10, 0x10, random.getrandbits(32)]), races)
