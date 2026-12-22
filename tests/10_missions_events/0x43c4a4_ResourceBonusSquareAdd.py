# Formula of 0x43c4a4 ResourceBonusSquareAdd, from
# rewrite\pseudocode\10_missions_events\0x43c4a4_ResourceBonusSquareAdd.md
ADDRESS = 0x43c4a4
KEEP = 40
SQUARE_TYPE_OF_BONUS = 0x47f2ec         # i32 per resource code, 7 entries (the exe's own values are used)
TERRITORY_SIZE = 0x142 + 36 * 32        # enough of the territory record to hold its 36 square records


def formula(m, territory, resource):
    start = m.call(0x440678, 36, 0x47f3a9, site=0x43c4b7)            # RandomBelowLimit(36, "AddB")
    square = start                                                   # 0x43c4be
    needed_type = m.i32(SQUARE_TYPE_OF_BONUS + resource * 4)         # 0x43c4c0
    while True:
        if m.i16(territory + 0x142 + square * 32) & 0xfff == needed_type:    # 0x43c4c7-0x43c4dc
            if m.u8(territory + 0x144 + square * 32) == 0:                   # 0x43c4de-0x43c4eb
                m.set_u8(territory + 0x144 + square * 32, resource)          # 0x43c4ed-0x43c4f2
                return 1                                                     # 0x43c4f9-0x43c4fe
        square += 1                                                  # 0x43c500
        if square >= 36:                                             # 0x43c501-0x43c506
            square = 0
        if start == square:                                          # 0x43c508-0x43c50a
            break
    return 0                                                         # 0x43c50c


def case(random, resource, types, bonuses, high_bits=False):
    kinds = [types[square] | (random.randrange(16) << 12 if high_bits else 0) for square in range(36)]
    fields = [[0x142, 'u16', kinds, 32], [0x144, 'u8', list(bonuses), 32]]     # one value per 32-byte square record
    return {'arguments': {'territory': {'record': 'territory'}, 'resource': resource},
            'records': {'territory': {'size': TERRITORY_SIZE, 'fields': fields}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    # the exe's table 0x47f2ec asks for square types 0, 0, 1, 3, 4, 0, 2 (resource codes 0 to 6);
    # the cases use types 0 to 7
    for resource in (1, 2, 3, 4, 6):
        c = case(random, resource, [0] * 36, [0] * 36)
        c['note'] = 'resource %d: every square of type 0, no bonus' % resource
        yield c
        c = case(random, resource, list(range(8)) * 4 + [0, 1, 2, 3], [0] * 36)
        c['note'] = 'resource %d: types 0 to 7 in turn, no bonus' % resource
        yield c
        c = case(random, resource, list(range(8)) * 4 + [0, 1, 2, 3], [5] * 36)
        c['note'] = 'resource %d: every square already has a bonus' % resource
        yield c
    for resource in (0, 5):
        c = case(random, resource, list(range(8)) * 4 + [0, 1, 2, 3], [0] * 36)
        c['note'] = 'resource code %d, which no caller passes' % resource
        yield c
    for _ in range(runs):
        resource = random.choice([1, 2, 3, 4, 6])
        free = random.choice([0.0, 0.1, 0.5, 1.0])
        yield case(random, resource, [random.randrange(8) for _ in range(36)],
                   [0 if random.random() < free else random.randrange(1, 256) for _ in range(36)],
                   high_bits=random.random() < 0.5)
