# Formula of 0x429057 BuildingFootprintMark, from
# rewrite\pseudocode\12_computer_players\0x429057_BuildingFootprintMark.md
# (written in session 175 lot L as a callee of 0x42a312)
ADDRESS = 0x429057
KEEP = 30
TERRITORY_SIZE = 0x6ce


def formula(m, territory, building, square, size):
    base = u32(territory + i32(square * 32))
    m.set_u32(u32(base + 0x154), building)                               # 0x429061-0x429069
    if size == 2:                                                        # 0x429070-0x429074
        m.set_u16(u32(base + 0x142), m.u16(u32(base + 0x142)) | 0x1000)  # 0x429076-0x42907b
        m.set_u16(u32(base + 0x162), m.u16(u32(base + 0x162)) | 0x2000)  # 0x429085-0x42908a
        m.set_u16(u32(base + 0x82), m.u16(u32(base + 0x82)) | 0x4000)    # 0x429094-0x429099
        m.set_u16(u32(base + 0xa2), m.u16(u32(base + 0xa2)) | 0x8000)    # 0x4290a3-0x4290a8
        m.set_u8(u32(base + 0x170), 0)                                   # 0x4290b2-0x4290b7
        m.set_u8(u32(base + 0xb0), m.u8(u32(base + 0xb0)) & 0xfb)        # 0x4290bf-0x4290c4
        m.set_u8(u32(base + 0x150), m.u8(u32(base + 0x150)) & 0xfd)      # 0x4290cc-0x4290d7
    else:
        m.set_u16(u32(base + 0x142), m.u16(u32(base + 0x142)) | 0x4000)  # 0x4290d9-0x4290dc
    return None


def case(random, square, size):
    return {'arguments': {'territory': {'record': 'territory'}, 'building': random.getrandbits(32),
                          'square': square, 'size': size},
            'records': {'pad': {'size': 0x100}, 'territory': {'size': TERRITORY_SIZE, 'fields': [
                [0x142, 'u16', [random.getrandbits(16) for _ in range(36)], 32],
                [0x150, 'u8', [random.getrandbits(8) for _ in range(36)], 32]]}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for size in (0, 1, 2, 3, -2):
        for square in (0, 5, 6, 30, 35, 17):
            c = case(random, square, size)
            c['note'] = 'square %d, size %d' % (square, size)
            yield c
    for _ in range(runs):
        yield case(random, random.randrange(36), random.choice([1, 2, 2]))
