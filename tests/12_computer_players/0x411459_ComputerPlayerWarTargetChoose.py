# Formula of 0x411459 ComputerPlayerWarTargetChoose, from
# rewrite\pseudocode\12_computer_players\0x411459_ComputerPlayerWarTargetChoose.md
# No callees; nothing is stubbed. The ring entries are heap records (+ 0x0 territory, + 0x4 next entry);
# the territories are records of the exe's table (0x4f241e, 0x6ce bytes each).
ADDRESS = 0x411459
KEEP = 30
TERRITORIES = 0x4f241e
DIPLOMACY_ODDS = 0x4b526c               # i32, 7 x 7
COMPUTER_FLAGS = 0x47fb5c               # u8, bit 0x40: computers ally against humans
PLAYER_TYPE = 0x4ed50d                  # i8, player records + 1


def formula(m, player, first):
    first_entry = first                                                      # 0x411462-0x411465
    chosen_owner = 0                                                         # 0x411468-0x41146a
    lowest_odds = 0x7fffffff                                                 # 0x41146d
    entry = first                                                            # 0x411474
    while True:
        territory = m.u32(entry + 0x0)                                       # 0x411474-0x411479
        word_index = 0                                                       # 0x41147c
        while True:
            neighbour_bits = m.i16(u32(territory + 0x5c0 + word_index * 2))  # 0x41147e-0x411481
            bit_index = 0                                                    # 0x411489
            while neighbour_bits != 0 and bit_index < 16:                    # 0x41148b, 0x41150b-0x411513
                if neighbour_bits & 1 != 0:                                  # 0x41148d-0x41148f
                    neighbour = u32(TERRITORIES + i32((word_index * 16 + bit_index) * 0x6ce))   # 0x411491-0x41149e
                    if m.i8(neighbour + 0x20) != player:                     # 0x4114a4-0x4114ab
                        if m.i8(neighbour + 0x20) + 1 != 0:                  # 0x4114ad-0x4114b2
                            owner = m.i8(neighbour + 0x20)                   # 0x4114b4
                            if m.i32(u32(DIPLOMACY_ODDS + i32(player * 28) + owner * 4)) < lowest_odds:   # 0x4114b8-0x4114c9
                                if (m.u8(COMPUTER_FLAGS) & 0x40) == 0 or \
                                        m.i8(u32(PLAYER_TYPE + i32(m.i8(neighbour + 0x20) * 0x25e))) < 3:   # 0x4114cb-0x4114e9
                                    lowest_odds = m.i32(u32(DIPLOMACY_ODDS + i32(player * 28) + m.i8(neighbour + 0x20) * 4))   # 0x4114eb-0x4114fd
                                    chosen_owner = m.i8(neighbour + 0x20)    # 0x411500-0x411504
                bit_index = bit_index + 1                                    # 0x411507
                neighbour_bits = sx16((neighbour_bits >> 1) & 0xffff)        # 0x411508 (signed shift)
            word_index = word_index + 1                                      # 0x411519
            if not word_index < 7:                                           # 0x41151a-0x41151d
                break
        entry = m.u32(entry + 0x4)                                           # 0x411523-0x411529
        if entry == first_entry:                                             # 0x41152c-0x411532
            break
    return chosen_owner                                                      # 0x411538


def i32_bytes(values):
    return b''.join((v & 0xffffffff).to_bytes(4, 'little') for v in values).hex()


def case(random, player, ring, owners, neighbours, odds=None, flags=0, types=None):
    """ring: territory numbers of the ring entries; owners: {territory: owner};
    neighbours: {territory: [7 words]}."""
    odds = odds if odds is not None else [random.randrange(-5, 12000) for _ in range(49)]
    types = types if types is not None else [random.choice([1, 2, 3, 4, 5, 6]) for _ in range(7)]
    g = [[DIPLOMACY_ODDS, 'bytes', i32_bytes(odds)], [COMPUTER_FLAGS, 'u8', flags]]
    for p, t in enumerate(types):
        g.append([PLAYER_TYPE + 0x25e * p, 'i8', t])
    for t, owner in owners.items():
        g.append([TERRITORIES + 0x6ce * t + 0x20, 'i8', owner])
    for t, words in neighbours.items():
        g.append([TERRITORIES + 0x6ce * t + 0x5c0, 'bytes', b''.join((w & 0xffff).to_bytes(2, 'little') for w in words).hex()])
    records = {}
    for k, t in enumerate(ring):
        records['entry%d' % k] = {'size': 12, 'fields': [[0x0, 'u32', TERRITORIES + 0x6ce * t],
                                                         [0x4, 'ptr', {'record': 'entry%d' % ((k + 1) % len(ring))}]]}
    return {'arguments': {'player': player, 'list': {'record': 'entry0'}}, 'globals': g, 'records': records}


def words_of(numbers):
    words = [0] * 7
    for n in numbers:
        words[n >> 4] |= 1 << (n & 15)
    return [sx16(w) for w in words]


def cases(random, runs):
    c = case(random, 2, [1], {1: 2}, {1: [0] * 7})
    c['note'] = 'one own territory with no neighbours: 0'
    yield c
    odds = [5000] * 49
    odds[2 * 7 + 4] = 300
    odds[2 * 7 + 5] = 200
    c = case(random, 2, [1], {1: 2, 3: 4, 7: 5, 8: -1, 9: 2}, {1: words_of([3, 7, 8, 9])}, odds)
    c['note'] = 'neighbours of players 4 (odds 300) and 5 (200), unowned and own: 5'
    yield c
    for flags, types in ((0x40, [4] * 7), (0x40, [1, 1, 1, 1, 1, 2, 1]), (0xbf, [4] * 7), (0x40, [1, 1, 1, 1, 1, -1, 1])):
        c = case(random, 2, [1], {1: 2, 3: 4, 7: 5}, {1: words_of([3, 7])}, odds, flags, types)
        c['note'] = 'computer flags 0x%x, owner 5 of type %d' % (flags, types[5])
        yield c
    o = list(odds)
    o[2 * 7 + 4] = 0x7fffffff
    o[2 * 7 + 5] = 0x7fffffff
    c = case(random, 2, [1], {1: 2, 3: 4, 7: 5}, {1: words_of([3, 7])}, o)
    c['note'] = 'odds 2147483647 never count: 0'
    yield c
    o[2 * 7 + 4] = 300
    o[2 * 7 + 5] = 300
    c = case(random, 2, [1], {1: 2, 3: 4, 7: 5}, {1: words_of([3, 7])}, o)
    c['note'] = 'a tie keeps the first found (4)'
    yield c
    c = case(random, 3, [1, 2, 3], {1: 3, 2: 3, 3: 3, 20: 6, 100: 0}, {1: words_of([20]), 2: [0] * 7, 3: words_of([100])})
    c['note'] = 'a ring of three territories; neighbours 20 and 100'
    yield c
    c = case(random, 3, [1], {1: 3, 15: 1, 31: 6}, {1: [sx16(0x8000), sx16(0x8000), 0, 0, 0, 0, 0]})
    c['note'] = 'bit 15 set: the signed shift never reaches 0, the bound 16 ends the loop'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        count = random.randrange(1, 6)
        ring = random.sample(range(1, 40), count)
        owners = {t: random.choice([player, -1, random.randrange(7), random.randrange(7)]) for t in range(0, 112)}
        neighbours = {t: [sx16(random.choice([0, 0, random.getrandbits(16), 1 << random.randrange(16)])) for _ in range(7)]
                      for t in ring}
        odds = [random.choice([random.randrange(0, 12000), 0x7fffffff, -1, 5000]) for _ in range(49)]
        types = [random.choice([1, 2, 3, 4, 5, 6, -1]) for _ in range(7)]
        yield case(random, player, ring, owners, neighbours, odds, random.choice([0, 0x40, random.getrandbits(8)]), types)
