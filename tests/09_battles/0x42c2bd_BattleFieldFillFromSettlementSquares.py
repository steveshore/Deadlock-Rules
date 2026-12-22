# Formula of 0x42c2bd BattleFieldFillFromSettlementSquares, from
# rewrite\pseudocode\09_battles\0x42c2bd_BattleFieldFillFromSettlementSquares.md
# The C runtime memory fill 0x45f34c runs as the exe's own code and as its formula file. No stubs.
# The cases cover the whole field (both 27 x 18 layers are cleared in every run).
ADDRESS = 0x42c2bd
KEEP = 20
REPLAY = 0x478f44               # u32, watched battle replay flag
BATTLE = 0x4d10c4               # ptr, current battle record
FIELD = 0x4d10cc                # u8, battle field cells (27 x 18)
SECOND_LAYER = 0x4d12b2         # u8, second battle field layer (27 x 18)


def orb(m, address, value):
    m.set_u8(address, m.u8(address) | (value & 0xff))


def formula(m, squares):
    m.call(0x45f34c, FIELD, 0, 0x1e6, site=0x42c2d4)                         # 0x42c2c8-0x42c2d9
    m.call(0x45f34c, SECOND_LAYER, 0, 0x1e6, site=0x42c2e8)                  # 0x42c2dc-0x42c2ed
    square_number = 0                                                        # 0x42c2f0-0x42c2f2
    while True:
        column = 3 * remainder(square_number, 6)                             # 0x42c2f5-0x42c300
        row = 3 * quotient(square_number, 6)                                 # 0x42c303-0x42c30e
        square_type = m.i16(u32(squares + square_number * 32 + 2))           # 0x42c311-0x42c31a
        if square_type == 0xfff:                                             # 0x42c31f-0x42c325
            square_type = 6                                                  # 0x42c327-0x42c32c
        else:
            square_type = square_type & 0xf                                  # 0x42c32e-0x42c330
        high = (square_type << 4) & 0xff
        for dr in range(3):                                                  # 0x42c333-0x42c4b0, nine cells
            for dc in range(3):
                orb(m, u32(FIELD + 27 * (row + dr) + column + dc), high)
        if m.u32(REPLAY) == 0:                                               # 0x42c4b2-0x42c4b9
            m.set_u16(m.u32(BATTLE) + 0x10 + square_number * 2,
                      m.i8(u32(squares + square_number * 32 + 0x10)) & 0xffff)   # 0x42c4bb-0x42c4d2
        road_links = m.u16(m.u32(BATTLE) + 0x10 + square_number * 2)         # 0x42c4d7-0x42c4e0
        if road_links != 0 and road_links != 2 and road_links != 4:          # 0x42c4e5-0x42c4f4
            orb(m, u32(FIELD + 27 * row + column), 4)                        # 0x42c4f6-0x42c50e
        if (road_links & 0xff & 4) != 0:                                     # 0x42c512-0x42c515
            orb(m, u32(FIELD + 27 * (row + 1) + column), 4)                  # 0x42c517-0x42c532
            orb(m, u32(FIELD + 27 * (row + 2) + column), 4)                  # 0x42c536-0x42c557
        if road_links == 1:                                                  # 0x42c55b-0x42c55f
            orb(m, u32(FIELD + 27 * (row + 1) + column), 4)                  # 0x42c561-0x42c588
        if (road_links & 0xff & 2) != 0:                                     # 0x42c58c-0x42c58f
            orb(m, u32(FIELD + 27 * row + column + 1), 4)                    # 0x42c591-0x42c5b8
            orb(m, u32(FIELD + 27 * row + column + 2), 4)                    # 0x42c5bc-0x42c5e3
        if road_links == 8:                                                  # 0x42c5e7-0x42c5eb
            orb(m, u32(FIELD + 27 * row + column + 1), 4)                    # 0x42c5ed-0x42c611
        square_number = square_number + 1                                    # 0x42c615
        if not square_number < 36:                                           # 0x42c618-0x42c61c
            break
    return None                                                              # 0x42c622-0x42c627


def case(random, types, links, replay=0, stored=None, junk_field=0):
    """types, links: 36 values each (square + 2 i16 type, square + 0x10 i8 road links); stored: 36 u16 values
    already in the battle record (+ 0x10)."""
    square_fields = [[0x2, 'i16', types, 32], [0x10, 'i8', links, 32]]
    battle_fields = []
    if stored is not None:
        battle_fields.append([0x10, 'u16', stored, 2])
    g = [[REPLAY, 'u32', replay], [BATTLE, 'ptr', {'record': 'battle'}]]
    for _ in range(junk_field):
        g.append([FIELD + random.randrange(0x1e6 * 2), 'u8', random.randrange(1, 256)])
    return {'arguments': {'squares': {'record': 'squares'}}, 'globals': g,
            'records': {'squares': {'size': 36 * 32, 'fields': square_fields},
                        'battle': {'size': 0x68, 'fields': battle_fields}}}


def cases(random, runs):
    c = case(random, [0] * 36, [0] * 36, junk_field=20)
    c['note'] = 'all squares type 0, no roads; field held old bytes (cleared)'
    yield c
    c = case(random, [0xfff] * 36, [0] * 36)
    c['note'] = 'all water (0xfff gives 6)'
    yield c
    c = case(random, [k % 16 for k in range(36)], [0] * 36)
    c['note'] = 'types 0 to 15'
    yield c
    c = case(random, [0x1ff, 0xff0, 0x7fff, -1, -0x8000, 0xffe, 0x1000, 0x0fff, 0x10, 0x1f] + [3] * 26, [0] * 36)
    c['note'] = 'types with high bits: low 4 bits kept; -1 gives 15; 0xffe is not water'
    yield c
    values = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 16, -1, -128, 127, 0x44, 0x22, 0x18, 0x0c, 0x41, 0x48,
              -2, -4, -8, 0x20, 0x40, 0x7f, 0x11, 0x13, 0x0a, 0x06, 0x05, 0x09]
    c = case(random, [random.randrange(16) for _ in range(36)], values)
    c['note'] = 'road links byte values 0 to 16, negative and high bits, one per square'
    yield c
    c = case(random, [random.randrange(16) for _ in range(36)], list(reversed(values)))
    c['note'] = 'the same road values on the other squares'
    yield c
    stored = [0, 1, 2, 4, 8, 0x100, 0x102, 0x104, 0x108, 0x101, 0xff00, 0xffff, 6, 10, 3, 5, 9, 12] * 2
    c = case(random, [random.randrange(16) for _ in range(36)], [random.randrange(-128, 128) for _ in range(36)],
             replay=1, stored=stored)
    c['note'] = 'replay: the road links stored in the battle record are used (16-bit compares, high bytes set)'
    yield c
    c = case(random, [random.randrange(16) for _ in range(36)], [random.randrange(-128, 128) for _ in range(36)],
             replay=0x80000000, stored=[random.randrange(0x10000) for _ in range(36)])
    c['note'] = 'replay flag 0x80000000 (not 0): stored values used'
    yield c
    c = case(random, [random.randrange(16) for _ in range(36)], [random.choice([1, 2, 4, 8]) for _ in range(36)],
             stored=[random.randrange(0x10000) for _ in range(36)])
    c['note'] = 'not a replay: the stored values are overwritten'
    yield c
    for _ in range(runs):
        types = [random.choice([0xfff, random.randrange(16), random.randrange(-0x8000, 0x8000)]) for _ in range(36)]
        links = [random.choice([0, 0, 1, 2, 4, 8, random.randrange(16), random.randrange(-128, 128)]) for _ in range(36)]
        replay = random.choice([0, 0, 1])
        stored = None
        if random.random() < 0.5:
            stored = [random.choice([0, 1, 2, 4, 8, random.randrange(16), random.randrange(0x10000)]) for _ in range(36)]
        yield case(random, types, links, replay=replay, stored=stored, junk_field=random.randrange(4))
