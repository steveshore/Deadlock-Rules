# Formula of 0x4285cf BuildingCanUpgrade, from
# rewrite\pseudocode\06_buildings\0x4285cf_BuildingCanUpgrade.md
# (written in session 175 lot L as a callee of 0x42864f and 0x429ad6, both reached from 0x42a312)
ADDRESS = 0x4285cf
KEEP = 30
BUILDING_SIZE = 0x30
TECHNOLOGY_KNOWN = 0x498be4          # technology table + 0: i16 known-by-player bits, 40-byte records


def formula(m, building):
    kind = m.i8(building + 0x4)                                          # 0x4285d7
    next_kind = kind + 1                                                 # 0x4285db
    number = m.i16(building + 0x8)                                       # 0x4285de
    owner = m.i8(0x4f243e + number * 0x6ce)                              # 0x4285e2-0x4285e8
    if owner == -1:                                                      # 0x4285f0-0x4285f3
        return 0
    if kind >= 34:                                                       # 0x4285f5-0x4285f8
        return 0
    if m.i8(building + 0x5) == 14:                                       # 0x4285fa-0x428601
        return 0
    if m.u8(0x4979ab + kind * 40) != m.u8(0x4979ab + next_kind * 40):   # 0x428603-0x428617
        return 0
    technology = m.i8(0x4979c9 + next_kind * 40)                         # 0x428619-0x42861c
    if technology != 0:                                                  # 0x428624-0x428626
        player_bit = 1 << (owner & 31)                                   # 0x428628-0x42862f
        if player_bit & u32(m.i16(TECHNOLOGY_KNOWN + technology * 40)) == 0:    # 0x428631-0x42863e
            return 0
    return 1                                                             # 0x428640-0x428645


def case(random, kind, family, number, owner, known):
    globals_ = [[0x4f243e + number * 0x6ce, 'i8', owner]]
    if 0 <= kind + 1 < 40:
        technology = [0, 0, 0, 0, 0, 2, 26, 0, 7, 28, 0, 1, 13, 0, 11, 18, 23, 0, 10, 24, 0, 0, 0, 0, 6, 0, 17,
                      0, 0, 14, 27, 9, 22, 0, 0, 0, 0, 0, 0, 0][kind + 1]
        if technology:
            globals_.append([TECHNOLOGY_KNOWN + technology * 40, 'i16', known])
    return {'arguments': {'building': {'record': 'building'}},
            'records': {'building': {'size': BUILDING_SIZE, 'fields': [
                [4, 'i8', kind], [5, 'i8', family], [8, 'i16', number]]}},
            'globals': globals_,
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for kind in range(-2, 36):
        for owner in (-1, 0, 3):
            for known in (0, 0x7f, -1):
                c = case(random, kind, 2, 4, owner, known)
                c['note'] = 'type %d, owner %d, known bits 0x%x' % (kind, owner, known & 0xffff)
                yield c
    for owner in (15, 16, 20, 31, 32, 127, -128):
        for known in (-0x8000, 0x7fff, -1):
            c = case(random, 4, 1, 4, owner, known)
            c['note'] = 'farm, owner %d (bit above 15), known bits 0x%x (sign-extended)' % (owner, known & 0xffff)
            yield c
    c = case(random, 13, 14, 4, 0, -1)
    c['note'] = 'family 14 (defenses) in the record'
    yield c
    for _ in range(runs):
        yield case(random, random.randrange(-1, 36), random.choice([1, 2, 3, 4, 14, random.randrange(-5, 20)]),
                   random.randrange(0, 60), random.choice([-1, random.randrange(0, 7), random.randrange(-128, 128)]),
                   sx16(random.getrandbits(16)))
