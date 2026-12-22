# Formula of 0x41e15a ComputerTaskForceTerritoryInOrNextToLandGroupTest, from
# rewrite\pseudocode\12_computer_players\0x41e15a_ComputerTaskForceTerritoryInOrNextToLandGroupTest.md
ADDRESS = 0x41e15a
KEEP = 24
REGION_BITS = 0x4bb95a          # region records + 0x22 (0x6a bytes each)


def formula(m, territory, land_group):
    if land_group == -1:                                                     # 0x41e164-0x41e167
        return 0                                                             # 0x41e169-0x41e16b
    if land_group == m.i8(territory + 0x5d8):                                # 0x41e16d-0x41e176
        return 1                                                             # 0x41e178-0x41e17d
    number = m.i16(territory + 0x1a)
    word_index = quotient(number, 16)                                        # 0x41e17f-0x41e18a (rounds toward zero)
    bit_index = remainder(number, 16)                                        # 0x41e18d-0x41e19d (sign of the dividend)
    bit = i32(1 << (bit_index & 31))                                         # 0x41e19e-0x41e1a3 (low byte as shift count)
    result = 1                                                               # 0x41e1a5
    mask_word = m.i16(u32(REGION_BITS + land_group * 0x6a + word_index * 2))  # 0x41e1aa-0x41e1b4
    if mask_word & bit == 0:                                                 # 0x41e1b8-0x41e1bc
        result = result - 1
    return result                                                            # 0x41e1bd


def case(random, land_group, own_group, number, words):
    g = []
    if 0 <= land_group < 32:
        for w, bits in enumerate(words):
            g.append([REGION_BITS + land_group * 0x6a + 2 * w, 'u16', bits])
    return {'arguments': {'territory': {'record': 'territory'}, 'land_group': land_group},
            'records': {'territory': {'size': 0x6ce, 'fields': [[0x5d8, 'i8', own_group], [0x1a, 'i16', number]]}},
            'globals': g}


def cases(random, runs):
    c = case(random, -1, -1, 3, [0xffff] * 7)
    c['note'] = 'land group -1: 0 even when the own group is -1'
    yield c
    c = case(random, 4, 4, 3, [0] * 7)
    c['note'] = 'own land group: 1'
    yield c
    for number in (0, 15, 16, 111, 17):
        words = [0] * 7
        words[number // 16] = 1 << (number % 16)
        c = case(random, 5, 2, number, words)
        c['note'] = 'territory %d borders the group' % number
        yield c
    c = case(random, 5, 2, 31, [0, 0x7fff, 0, 0, 0, 0, 0])
    c['note'] = 'territory 31: bit 15 clear'
    yield c
    c = case(random, 5, 2, 31, [0, 0x8000, 0, 0, 0, 0, 0])
    c['note'] = 'territory 31: bit 15 set (sign bit of the word)'
    yield c
    for _ in range(runs):
        yield case(random, random.choice([-1, random.randrange(32), random.randrange(32)]),
                   random.choice([-1, random.randrange(32)]), random.randrange(112),
                   [random.getrandbits(16) if random.random() < 0.5 else 0 for _ in range(7)])
