# Formula of 0x443d36 ShippingRouteSearch, from rewrite\pseudocode\04_economy\0x443d36_ShippingRouteSearch.md
# Recursive: each step runs this formula again (m.call), as the exe calls itself.
ADDRESS = 0x443d36
KEEP = 16
TERRITORIES = 0x4f241e
FOUND = 0x5728bc


def formula(m, territory, destination, step, player, tier):
    m.set_u32(territory + 0x1c, m.u32(territory + 0x1c) | u32(0x1000 << (player & 31)))   # 0x443d43-0x443d4d
    m.set_u16(u32(territory + player * 2 + 0x662), step & 0xffff)            # 0x443d50-0x443d5a
    step = i32(step + 1)                                                     # 0x443d62
    if territory == destination or m.u32(FOUND) != 0:                        # 0x443d65-0x443d74
        m.set_u32(FOUND, 1)                                                  # 0x443d76
        return                                                               # 0x443d80
    group = 0                                                                # 0x443d85-0x443d87
    while True:
        bits = m.i16(territory + group * 2 + 0x5c0)                          # 0x443d8a-0x443d90
        bit = 0                                                              # 0x443d98
        while bits != 0 and bit < 16:                                        # 0x443e0b-0x443e13 (tested first)
            if bits & 1 != 0:                                                # 0x443d9c-0x443da1
                next_territory = u32(TERRITORIES + (group * 16 + bit) * 0x6ce)   # 0x443da3-0x443db1
                if (m.u16(u32(next_territory + player * 2 + 0x662)) == 0
                        and m.u8(next_territory + 0x1d) & 1 == 0):           # 0x443db7-0x443dc9
                    if m.u8(next_territory + 0x21) != 0 or tier >= 2:        # 0x443dcb-0x443dd4
                        owner = m.i8(next_territory + 0x20)
                        if owner == player:                                  # 0x443dd6-0x443ddd
                            go = True
                        elif owner == -1 or next_territory == destination:   # 0x443ddf-0x443de9 open
                            go = not tier < 1                                # 0x443df2-0x443df5
                        elif tier < 3:                                       # 0x443deb-0x443dee
                            go = False
                        else:
                            go = True                                        # 0x443df0
                        if go:
                            m.call(0x443d36, next_territory, destination, step, player, tier, site=0x443dfd)   # 0x443df7-0x443e02
            bit = bit + 1                                                    # 0x443e07
            bits = bits >> 1                                                 # 0x443e08 (sar: the sign bit is copied)
        group = group + 1                                                    # 0x443e15
        if not group < 7:                                                    # 0x443e18-0x443e1c
            break


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def make_case(random, start, destination, step, player, tier, territories, found=0):
    """territories: {n: (neighbours, owner, terrain, unused flag, step mark of the player, flags)}"""
    g = [[FOUND, 'u32', found]]
    for n, (neighbours, owner, terrain, unused, mark, flags) in sorted(territories.items()):
        a = territory_address(n)
        words = [0] * 7
        for x in neighbours:
            words[x // 16] |= 1 << (x % 16)
        for w, bits in enumerate(words):
            if bits:
                g.append([a + 0x5c0 + 2 * w, 'u16', bits])
        g.append([a + 0x1c, 'u32', flags | (0x100 if unused else 0)])
        g.append([a + 0x20, 'i8', owner])
        g.append([a + 0x21, 'u8', terrain])
        if mark:
            g.append([a + 0x662 + 2 * player, 'u16', mark])
    return {'arguments': {'territory': territory_address(start), 'destination': territory_address(destination),
                          'step': step, 'player': player, 'tier': tier}, 'globals': g}


def random_map(random, player, size):
    names = random.sample(range(112), size)
    out = {}
    for n in names:
        neighbours = random.sample(names, random.randrange(0, min(5, size + 1)))
        out[n] = (neighbours, random.choice([player, player, -1, -1, random.randrange(7)]),
                  random.choice([0, 1, 1, 2]), random.random() < 0.1, random.choice([0] * 6 + [random.randrange(1, 9)]),
                  random.choice([0, random.getrandbits(32)]))
    return names, out


def cases(random, runs):
    line = {n: ([n - 1, n + 1], -1, 1, False, 0, 0) for n in range(1, 11)}
    line[0] = ([1], 2, 1, False, 0, 0)
    for tier in (0, 1, 2, 3):
        c = make_case(random, 0, 10, 0, 2, tier, line)
        c['note'] = 'a line of unowned land, tier %d' % tier
        yield c
    c = make_case(random, 0, 0, 0, 2, 1, line)
    c['note'] = 'the start is the destination'
    yield c
    c = make_case(random, 0, 10, 0, 2, 1, line, found=1)
    c['note'] = 'the found flag is already set'
    yield c
    sea = dict(line)
    sea[5] = ([4, 6], -1, 0, False, 0, 0)
    for tier in (1, 2):
        c = make_case(random, 0, 10, 1, 2, tier, sea)
        c['note'] = 'an ocean on the way, tier %d' % tier
        yield c
    other = dict(line)
    other[5] = ([4, 6], 4, 1, False, 0, 0)
    for tier in (2, 3):
        c = make_case(random, 0, 10, 0, 2, tier, other)
        c['note'] = 'another colony on the way, tier %d' % tier
        yield c
    c = make_case(random, 0, 10, 0, 2, 1, {0: ([16, 31, 111], 2, 1, False, 0, 0), 16: ([], -1, 1, False, 0, 0),
                                           31: ([10], -1, 1, False, 0, 0), 10: ([], 3, 1, False, 0, 0),
                                           111: ([], -1, 1, True, 0, 0)})
    c['note'] = 'bit 15 of a word (territory 31), the destination owned by another colony, an unused territory'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        names, territories = random_map(random, player, random.randrange(2, 16))
        yield make_case(random, names[0], random.choice(names), random.choice([0, 1, random.randrange(100)]),
                        player, random.choice([0, 1, 2, 3, random.randrange(-1, 5)]), territories,
                        found=random.choice([0, 0, 0, 0, 1]))
