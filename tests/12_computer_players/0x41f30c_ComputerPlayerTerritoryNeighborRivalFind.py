# Formula of 0x41f30c ComputerPlayerTerritoryNeighborRivalFind, from
# rewrite\pseudocode\12_computer_players\0x41f30c_ComputerPlayerTerritoryNeighborRivalFind.md
ADDRESS = 0x41f30c
KEEP = 30
TERRITORIES = 0x4f241e                  # territory records, 0x6ce bytes each
TERRITORY_SIZE = 0x6ce


def formula(m, player, territory):
    word_index = 0                                                   # 0x41f311
    while True:
        bits = m.i16(u32(territory + 0x5c0 + word_index * 2))        # 0x41f313-0x41f316
        bit_index = 0                                                # 0x41f31e
        while bits != 0 and bit_index < 16:                          # 0x41f320, 0x41f35d-0x41f365
            if bits & 1 != 0:                                        # 0x41f322-0x41f324
                neighbour = u32(TERRITORIES + ((word_index << 4) + bit_index) * 0x6ce)   # 0x41f326-0x41f333
                if m.i8(neighbour + 0x20) != -1:                     # 0x41f339-0x41f33e
                    if m.i8(neighbour + 0x20) != player:             # 0x41f340-0x41f347
                        if m.u8(u32(neighbour + 0x66 + player)) != 0:     # 0x41f349-0x41f351
                            return m.i8(neighbour + 0x20)            # 0x41f353-0x41f357
            bit_index += 1                                           # 0x41f359
            bits = sx16(bits >> 1)                                   # 0x41f35a (16-bit sar)
        word_index += 1                                              # 0x41f367
        if not word_index < 7:                                       # 0x41f368-0x41f36b
            break
    return -1                                                        # 0x41f36d


def case(random, player, words, owners, seen):
    """words: 7 neighbour words; owners and seen: {territory number: owner}, {territory number: 7 seen bytes}."""
    g = []
    for n, owner in owners.items():
        g.append([TERRITORIES + n * TERRITORY_SIZE + 0x20, 'i8', owner])
    for n, levels in seen.items():
        g.append([TERRITORIES + n * TERRITORY_SIZE + 0x66, 'bytes', bytes(levels).hex()])
    return {'arguments': {'player': player, 'territory': {'record': 'territory'}},
            'globals': g,
            'records': {'territory': {'size': TERRITORY_SIZE, 'fields': [[0x5c0, 'u16', words, 2]]}}}


def random_case(random, player, count, density):
    words = [0] * 7
    for n in range(count):
        if random.random() < density:
            words[n >> 4] |= 1 << (n & 15)
    owners = {n: random.choice([-1, -1, player, random.randrange(7), random.randrange(-128, 128)]) for n in range(count)}
    seen = {n: [random.choice([0, 0, 1, random.randrange(256)]) for _ in range(7)] for n in range(count)}
    return case(random, player, words, owners, seen)


def cases(random, runs):
    c = case(random, 2, [0] * 7, {}, {})
    c['note'] = 'no neighbours'
    yield c
    c = case(random, 2, [0, 0, 0, 0, 0, 0, 1 << 15], {111: 4}, {111: [1] * 7})
    c['note'] = 'only territory 111 (word 6, bit 15), owned by 4, seen'
    yield c
    c = case(random, 2, [0x8000, 0, 0, 0, 0, 0, 0], {15: 4}, {15: [0, 0, 0, 0, 0, 0, 0]})
    c['note'] = 'territory 15 (bit 15: the word stays negative under sar), owner 4 not seen'
    yield c
    c = case(random, 2, [0x8000 | 0x10, 0, 0, 0, 0, 0, 0], {4: -1, 15: 5}, {4: [1] * 7, 15: [0, 0, 1, 0, 0, 0, 0]})
    c['note'] = 'unowned territory 4 skipped, territory 15 owned by 5 and seen'
    yield c
    c = case(random, 3, [0xffff] * 7, {n: 3 for n in range(112)}, {n: [1] * 7 for n in range(0, 112, 5)})
    c['note'] = 'every neighbour owned by the player himself'
    yield c
    c = case(random, 0, [0b110, 0, 0, 0, 0, 0, 0], {1: 6, 2: 5}, {1: [0] * 7, 2: [9, 0, 0, 0, 0, 0, 0]})
    c['note'] = 'territory 1 not seen, territory 2 seen: owner 5'
    yield c
    c = case(random, 1, [0b10, 0, 0, 0, 0, 0, 0], {1: -128}, {1: [0, 1, 0, 0, 0, 0, 0]})
    c['note'] = 'owner byte -128 (not -1): counts as another player'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        yield random_case(random, player, random.choice([8, 16, 24, 40, 112]), random.choice([0.05, 0.2, 0.5]))
