# Formula of 0x42a21d BestSquareForUpgradedBuilding, from
# rewrite\pseudocode\06_buildings\0x42a21d_BestSquareForUpgradedBuilding.md
# (written in session 175 lot L as a callee of 0x42a312); 0x429c1e YieldOfBuildingSquares runs as its formula file.
ADDRESS = 0x42a21d
KEEP = 30
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x30


def formula(m, territory, building):
    best_square = m.i8(building + 0x7)                                   # 0x42a229-0x42a22d
    best_yield = 0                                                       # 0x42a230-0x42a232
    family = m.u8(building + 0x5)                                        # 0x42a235-0x42a238
    second_bar = 0
    if family == 1:                                                      # 0x42a23b-0x42a23d
        first_bar, second_bar = 12, 13                                   # 0x42a259-0x42a267
    elif family == 2:                                                    # 0x42a23f-0x42a241
        first_bar, second_bar = 3, 4                                     # 0x42a249-0x42a257
    elif family == 3:                                                    # 0x42a243-0x42a245
        first_bar, second_bar = 15, 0                                    # 0x42a269-0x42a275
    else:
        first_bar = 0                                                    # 0x42a247, 0x42a277-0x42a279
    if first_bar != 0:                                                   # 0x42a27c-0x42a280
        for row in range(2):                                             # 0x42a286, 0x42a2fd-0x42a304
            for column in range(2):                                      # 0x42a290, 0x42a2f4-0x42a2fb
                square = m.i8(building + 0x7) + column - row * 6         # 0x42a292-0x42a2a3
                record = u32(territory + 0x140 + square * 32)
                value = m.call(0x429c1e, territory, record, first_bar, 100, 1, site=0x42a2bd)      # 0x42a2a5-0x42a2c2
                if second_bar != 0:                                      # 0x42a2c4-0x42a2c8
                    value = i32(value + m.call(0x429c1e, territory, record, second_bar, 100, 1, site=0x42a2e2))
                if value > best_yield:                                   # 0x42a2e9-0x42a2ec
                    best_square = square                                 # 0x42a2ee
                    best_yield = value                                   # 0x42a2f1
    return best_square                                                   # 0x42a306


def case(random, family, anchor, big=False, bonus=True):
    fields = [[0x140, 'i8', [k % 6 for k in range(36)], 32], [0x141, 'i8', [k // 6 for k in range(36)], 32]]
    if bonus:
        fields.append([0x144, 'i8', [random.choice([0, 1, 2, 3, 4, 6]) for _ in range(36)], 32])
    for offset in (6, 8, 0xa, 0xc, 0xe):
        fields.append([0x140 + offset, 'i16', [sx16(random.getrandbits(16)) if big else random.choice([0, 0, random.randrange(0, 10)])
                                              for _ in range(36)], 32])
    return {'arguments': {'territory': {'record': 'territory'}, 'building': {'record': 'building'}},
            'records': {'pad': {'size': 0x100}, 'territory': {'size': TERRITORY_SIZE, 'fields': fields},
                        'building': {'size': BUILDING_SIZE, 'fields': [[5, 'u8', family], [7, 'i8', anchor]]}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for family in (0, 1, 2, 3, 4, 9, 255):
        for anchor in (6, 11, 30, 35, 20):
            c = case(random, family, anchor)
            c['note'] = 'family %d, anchor square %d' % (family, anchor)
            yield c
    for family in (1, 2, 3):
        c = {'arguments': {'territory': {'record': 'territory'}, 'building': {'record': 'building'}},
             'records': {'pad': {'size': 0x100}, 'territory': {'size': TERRITORY_SIZE},
                         'building': {'size': BUILDING_SIZE, 'fields': [[5, 'u8', family], [7, 'i8', 14]]}},
             'second_seed': random.getrandbits(64), 'note': 'family %d, every yield 0: the anchor stays' % family}
        yield c
        c = case(random, family, 14, big=True)
        c['note'] = 'family %d, large square values (negative yields)' % family
        yield c
    for _ in range(runs):
        yield case(random, random.choice([1, 2, 3, 1, 2, 3, random.randrange(256)]), random.randrange(6, 36),
                   big=random.random() < 0.3, bonus=random.random() < 0.7)
