# Formula of 0x429ad6 BuildingBarKindsSet, from
# rewrite\pseudocode\02_turn_flow\0x429ad6_BuildingBarKindsSet.md
# (written in session 175 lot L as a callee of 0x42a312); 0x4285cf BuildingCanUpgrade runs as its formula file.
ADDRESS = 0x429ad6
KEEP = 40
BUILDING_SIZE = 0x30
KNOWN_OF_KIND = {4: 0x498e3c, 6: 0x498c5c, 9: 0x498c84, 10: 0x498f2c, 16: 0x498dec}


def formula(m, player, building):
    owner_bit = 1 << (m.u8(player + 0) & 31)                             # 0x429ae3-0x429aea
    if m.u16(building + 0x14) != 0:                                      # 0x429aec-0x429af1
        m.set_u8(building + 0x1e, 2)                                     # 0x429af3
        m.set_u8(building + 0x19, 100)                                   # 0x429af7
        for bar in range(1, 5):                                          # 0x429afb-0x429b0e
            m.set_u8(building + 0x1e + bar, 0)
            m.set_u8(building + 0x19 + bar, 0)
        return None
    first_shown = -1                                                     # 0x429b15
    if m.call(0x4285cf, building, site=0x429b19) != 0:                   # 0x429b18-0x429b20
        m.set_u8(building + 0x1e, 0x11)                                  # 0x429b22
        first_shown = 0                                                  # 0x429b26
    else:
        m.set_u8(building + 0x1e, 0)                                     # 0x429b2a
        m.set_u8(building + 0x19, 0)                                     # 0x429b2e
    total = m.i8(building + 0x19)                                        # 0x429b37-0x429b3b sum
    for bar in range(1, 5):                                              # 0x429b32, 0x429bf4-0x429bf8
        kind = m.i8(0x4979bc + m.i8(building + 4) * 40 + bar)            # 0x429b3e-0x429b4c
        if kind in KNOWN_OF_KIND and m.i16(KNOWN_OF_KIND[kind]) & owner_bit == 0:   # sign-extended (movsx) ; 0x429b50-0x429bd4
            kind = 0
        m.set_u8(building + 0x1e + bar, kind)                            # 0x429bd6
        if kind != 0:                                                    # 0x429bda-0x429bdc
            total = total + m.i8(building + 0x19 + bar)                  # 0x429bde-0x429be3
            if first_shown == -1:                                        # 0x429be6-0x429bed
                first_shown = bar
        else:
            m.set_u8(building + 0x19 + bar, 0)                           # 0x429bef
    if first_shown != -1:                                                # 0x429bfe-0x429c01
        m.set_u8(building + 0x19 + first_shown, m.u8(building + 0x19 + first_shown) + (100 - (total & 0xff)))   # 0x429c03-0x429c0c
    else:
        m.set_u8(building + 0x19, m.u8(building + 0x19) + (100 - (total & 0xff)))                               # 0x429c0e-0x429c13
    return None


def case(random, number, kind, labor, shares, owner, known):
    globals_ = [[address, 'u16', known[k]] for k, address in enumerate(KNOWN_OF_KIND.values())]
    globals_.append([0x4f243e + 11 * 0x6ce, 'i8', owner])
    globals_ += [[0x498be4 + t * 40, 'i16', known[t % 5]] for t in (1, 2, 6, 7, 11, 13, 18, 23, 26, 28)]
    return {'arguments': {'player': {'record': 'player'}, 'building': {'record': 'building'}},
            'records': {'player': {'size': 0x10, 'fields': [[0, 'u8', number]]},
                        'building': {'size': BUILDING_SIZE, 'fields': [
                            [4, 'i8', kind], [8, 'i16', 11], [0x14, 'u16', labor], [0x19, 'i8', shares, 1],
                            [0x1e, 'u8', [random.randrange(256) for _ in range(5)], 1]]}},
            'globals': globals_,
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for kind in range(1, 35):
        for known in ([0] * 5, [0xffff] * 5):
            for labor in (0, 1):
                c = case(random, 2, kind, labor, [30, 30, 30, 30, 30], 2, known)
                c['note'] = 'type %d, technologies %s, labor left %d' % (kind, 'known' if known[0] else 'unknown', labor)
                yield c
    for shares in ([0] * 5, [127] * 5, [-128] * 5, [100, 0, 0, 0, 0], [-1, 101, 0, 0, 0]):
        for kind in (13, 20, 28, 4):
            c = case(random, 5, kind, 0, shares, 5, [0xffff] * 5)
            c['note'] = 'type %d, shares %s (8-bit wrap of the rest)' % (kind, shares)
            yield c
    for number in (15, 32, 47):
        c = case(random, number, 13, 0, [10] * 5, 3, [0x8000, 0x7fff, 0xffff, 0x1, 0x10])
        c['note'] = 'player number %d (bit taken modulo 32)' % number
        yield c
    for _ in range(runs):
        # player numbers whose bit (number modulo 32) is below 16; 16 to 31 come last (the finding below)
        number = random.choice([random.randrange(7), random.choice([k for k in range(256) if k & 31 < 16])])
        yield case(random, number, random.randrange(-1, 36),
                   random.choice([0, 0, 0, random.randrange(65536)]),
                   [random.choice([0, 25, 50, 100, random.randrange(-128, 128)]) for _ in range(5)],
                   random.randrange(-1, 7), [random.getrandbits(16) for _ in range(5)])
    # Player numbers 16 to 31 (modulo 32): the code reads the five known-by fields with movsx (0x429b8d,
    # 0x429b9c, 0x429bab, 0x429bba, 0x429bc9), so bit 15 of the field answers for bits 16 to 31; the
    # pseudocode reads them as u16 (lines 68 to 72). The game's player numbers are 0 to 6.
    for number in (16, 31, 255):
        c = case(random, number, 13, 0, [10] * 5, 3, [0x8000, 0x7fff, 0xffff, 0x1, 0x10])
        c['note'] = 'player number %d (bit 16 to 31: the known-by fields sign-extended)' % number
        yield c
