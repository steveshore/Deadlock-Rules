# Formula of 0x42f361 TerritorySquaresBuildingTypeAndRaceRefresh, from
# rewrite\pseudocode\13_interface\0x42f361_TerritorySquaresBuildingTypeAndRaceRefresh.md
# Callee of the main battle set-up 0x42f3cd (lot B, session 180); no callees of its own.
ADDRESS = 0x42f361
KEEP = 20

BUILDING_SIZE_TABLE = 0x4979ad      # i8, building table byte 9 size (40-byte records from 0x4979a4)


def formula(m, territory):
    square_number = 0                                                  # 0x42f369
    while True:                                                        # tested at the end of each pass
        square = territory + 0x140 + square_number * 32                # 0x42f36b-0x42f372
        if m.u32(square + 0x14) != 0:                                  # 0x42f377-0x42f37b
            building = m.u32(square + 0x14)                            # 0x42f37d
            size = m.i8(BUILDING_SIZE_TABLE + m.i8(building + 0x4) * 40)   # 0x42f380-0x42f387
            if size - 1 == 0:                                          # 0x42f38f-0x42f390
                building_again = m.u32(square + 0x14)                  # 0x42f392
                m.set_u8(square + 0x18, m.u8(building_again + 0x4))    # 0x42f395-0x42f398
                m.set_u8(square + 0x19, m.u8(building_again + 0x6))    # 0x42f39b-0x42f3a1
        else:
            if (m.u8(square + 0x3) & 0x80) != 0:                       # 0x42f3a3-0x42f3a7
                anchor_building = m.u32(square + 0xb4)                 # 0x42f3a9
                m.set_u8(square + 0x18, m.u8(anchor_building + 0x4))   # 0x42f3af-0x42f3b2
                m.set_u8(square + 0x19, m.u8(anchor_building + 0x6))   # 0x42f3b5-0x42f3bb
            else:
                m.set_u8(square + 0x18, 0)                             # 0x42f3bd
        square_number = square_number + 1                              # 0x42f3c1
        if not square_number < 36:                                     # 0x42f3c2-0x42f3c5
            break
    return None


def squares_case(random, buildings):
    """buildings: {square: (type, race byte)}; a 2 x 2 type (size not 1) also marks square - 5's bit 0x80
    (the top-right square) when the square is not on the top row (the anchor is square + 5 of that square)."""
    records = {'territory': {'size': 0x6ce, 'fields': []}}
    fields = records['territory']['fields']
    for square in range(36):
        base = 0x140 + square * 32
        fields.append([base + 0x18, 'u8', random.choice([0, 0x55, random.randrange(256)])])
        fields.append([base + 0x19, 'u8', random.choice([0, 0x66, random.randrange(256)])])
        fields.append([base + 0x3, 'u8', random.choice([0, 0, 0, 0x7f, random.randrange(256) & 0x7f])])
    for square, (kind, race) in buildings.items():
        name = 'b%d' % square
        records[name] = {'size': 0x114, 'fields': [[0x4, 'i8', kind], [0x6, 'u8', race]]}
        fields.append([0x140 + square * 32 + 0x14, 'ptr', {'record': name}])
    return records


def cases(random, runs):
    def case(buildings, marks=(), note=None):
        records = squares_case(random, buildings)
        for square in marks:
            records['territory']['fields'].append([0x140 + square * 32 + 0x3, 'u8', 0x80 | random.randrange(0x80)])
        c = {'records': records, 'arguments': {'territory': {'record': 'territory'}}}
        if note:
            c['note'] = note
        return c
    yield case({}, note='no buildings: every + 0x18 set to 0')
    yield case({0: (8, 3)}, note='one building in square 0')
    yield case({35: (4, 0xff)}, note='one building in the last square, race byte 0xff')
    yield case({10: (1, 2)}, marks=(5,), note='a building whose type is 2 x 2 or not, with the top-right mark on square 5')
    yield case({}, marks=(0, 30), note='top-right mark on squares 0 and 30 with no building at squares 5 and 35: the building pointer 0 is read, a fault on both sides')
    yield case({5: (8, 1), 7: (9, 4)}, marks=(2, 7), note='marks on square 2 (anchor square 7) and on square 7, which has its own building: its building branch')
    for _ in range(runs):
        buildings = {s: (random.randrange(0, 40), random.randrange(256))
                     for s in random.sample(range(36), random.randrange(0, 10))}
        marks = [s for s in range(31) if s + 5 in buildings and random.random() < 0.5]
        yield case(buildings, marks)
