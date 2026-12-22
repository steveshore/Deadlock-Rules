# Formula of 0x428d62 BuildingOfFamilyFind, from rewrite\pseudocode\06_buildings\0x428d62_BuildingOfFamilyFind.md
ADDRESS = 0x428d62
KEEP = 30
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x40


def formula(m, territory, family, first_square):
    square = first_square                                            # 0x428d6c
    while square < 36:                                               # 0x428d6f-0x428d72, 0x428d8d-0x428d90
        building = m.u32(territory + 0x154 + square * 32)            # 0x428d74-0x428d79
        if building != 0 and sx8(m.i8(building + 0x5)) == family:    # 0x428d80-0x428d8a
            return square
        square = square + 1                                          # 0x428d8c
    return -1                                                        # 0x428d92


def case(families, anchors, family, first_square):
    """families: the family byte of each of 8 building records; anchors: 36 indexes into them, or None."""
    # squares with no building are left 0 (record bytes not named are 0)
    fields = [[0x154 + 32 * square, 'u32', {'record': 'building%d' % k}] for square, k in enumerate(anchors) if k is not None]
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': fields}}
    used = {k for k in anchors if k is not None}
    for k, f in enumerate(families):
        if k not in used:
            continue
        records['building%d' % k] = {'size': BUILDING_SIZE, 'fields': [[0x5, 'i8', f]]}
    return {'arguments': {'territory': {'record': 'territory'}, 'family': family, 'first_square': first_square},
            'records': records}


def cases(random, runs):
    families = [4, 7, 8, 9, 10, 13, -1, 0]
    c = case(families, [None] * 36, 4, 0)
    c['note'] = 'empty territory'
    yield c
    one = [None] * 36
    one[0] = 0
    for first in (0, 1):
        c = case(families, one, 4, first)
        c['note'] = 'family 4 on square 0, first square %d' % first
        yield c
    last = [None] * 36
    last[35] = 1
    for first in (0, 35):
        c = case(families, last, 7, first)
        c['note'] = 'family 7 on square 35, first square %d' % first
        yield c
    c = case(families, last, 7, 36)
    c['note'] = 'first square 36: the loop does not run'
    yield c
    c = case(families, [6] * 36, -1, 0)
    c['note'] = 'family -1 (byte 0xff) asked and present (sign extension)'
    yield c
    c = case(families, [6] * 36, 255, 0)
    c['note'] = 'family 255 asked: the byte 0xff reads as -1, so no match'
    yield c
    c = case(families, [7] * 36, 0, 0)
    c['note'] = 'family 0 on every square'
    yield c
    c = case(families, [k % 8 for k in range(36)], 13, -5)
    c['note'] = 'negative first square -5 (reads the bytes before the squares)'
    yield c
    for _ in range(runs):
        fams = [random.choice([4, 7, 8, 9, 10, 13, 0, -1, random.randrange(-128, 128)]) for _ in range(8)]
        density = random.choice([0.0, 0.1, 0.3, 0.8, 1.0])
        anchors = [random.randrange(8) if random.random() < density else None for _ in range(36)]
        yield case(fams, anchors, random.choice(fams + [random.randrange(-3, 16)]), random.choice([0, 0, random.randrange(36), 36]))
