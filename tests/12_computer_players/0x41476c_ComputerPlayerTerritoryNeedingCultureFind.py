# Formula of 0x41476c ComputerPlayerTerritoryNeedingCultureFind, from
# rewrite\pseudocode\12_computer_players\0x41476c_ComputerPlayerTerritoryNeedingCultureFind.md
# No callees. The ring nodes, territories and buildings of a case are heap records; the first node is the
# argument (callers pass 0x4b4d60; the cases also pass a record).
ADDRESS = 0x41476c
KEEP = 30

PLAYER_RACE = 0x4ed50e                  # i8, player records + 2 (0x25e bytes each)
RIOT_THRESHOLD = 0x4b8726               # u16 per race, race table row 21
TERRITORY_SIZE = 0x154 + 36 * 32


def formula(m, player, node):
    node = u32(node)                                                         # 0x414772
    first = node                                                             # 0x414775
    race = m.i8(u32(PLAYER_RACE + player * 0x25e))                           # 0x414778-0x41477f
    if m.u16(u32(RIOT_THRESHOLD + race * 2)) == 0:                           # 0x414787-0x414790
        return 0
    while True:
        territory = m.u32(node)                                              # 0x414792
        if m.i8(u32(territory + 0x27)) < 100:                                # 0x414794-0x41479b
            found = 0                                                        # 0x41479d
            square = 0                                                       # 0x41479f
            while True:
                building = m.u32(u32(territory + 0x154 + square * 32))       # 0x4147a1-0x4147a6
                if (building != 0 and m.u16(u32(building + 0x14)) == 0
                        and m.i8(u32(building + 0x5)) == 6):                 # 0x4147ad-0x4147bf
                    found = 1                                                # 0x4147c1
                    break                                                    # 0x4147c6
                square = square + 1                                          # 0x4147c8
                if not square < 36:                                          # 0x4147c9-0x4147cc
                    break
            if found == 0:                                                   # 0x4147ce-0x4147d4
                return territory
        node = m.u32(u32(node + 0x4))                                        # 0x4147d6
        if not node != first:                                                # 0x4147d9-0x4147dc
            break
    return 0                                                                 # 0x4147de


# ---------------------------------------------------------------- cases

def ring_case(random, player, race, threshold, territories, use_global=False):
    """territories: list of (morale, [(square, labor_left, family)]) in ring order."""
    g = [[PLAYER_RACE + player * 0x25e, 'i8', race], [RIOT_THRESHOLD + race * 2, 'u16', threshold]]
    records = {}
    n = len(territories)
    for k, (morale, buildings) in enumerate(territories):
        fields = [[0x27, 'i8', morale]]
        for j, (square, labor, family) in enumerate(buildings):
            name = 'b%d_%d' % (k, j)
            records[name] = {'size': 0x18, 'fields': [[0x5, 'i8', family], [0x14, 'u16', labor]]}
            fields.append([0x154 + square * 32, 'ptr', {'record': name}])
        records['t%d' % k] = {'size': TERRITORY_SIZE, 'fields': fields}
    if use_global:
        first = 0x4b4d60
        g.append([first, 'ptr', {'record': 't0'}])
        g.append([first + 4, 'ptr', {'record': 'n1'}] if n > 1 else [first + 4, 'u32', first])
        for k in range(1, n):
            nxt = {'record': 'n%d' % (k + 1)} if k + 1 < n else None
            records['n%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 't%d' % k}],
                                                        [4, 'ptr', nxt] if nxt else [4, 'u32', first]]}
        argument = first
    else:
        for k in range(n):
            records['n%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 't%d' % k}],
                                                        [4, 'ptr', {'record': 'n%d' % ((k + 1) % n)}]]}
        argument = {'record': 'n0'}
    return {'arguments': {'player': player, 'list': argument}, 'globals': g, 'records': records}


def noted(c, note):
    c['note'] = note
    return c


def random_territory(random):
    morale = random.choice([0, 50, 99, 100, 127, -1, -128, random.randrange(-128, 128)])
    buildings = []
    for _ in range(random.choice([0, 0, 1, 2, 3])):
        buildings.append((random.randrange(36), random.choice([0, 0, 1, 0xffff]), random.choice([6, 6, 5, 7, 0, -6])))
    return (morale, buildings)


def cases(random, runs):
    yield noted(ring_case(random, 2, 3, 0, [(0, [])]), 'riot threshold 0: 0 at once')
    yield noted(ring_case(random, 2, 3, 1, [(0, [])]), 'one territory, morale 0, no buildings: found')
    yield noted(ring_case(random, 2, 3, 1, [(99, [])]), 'morale 99: below 100, found')
    yield noted(ring_case(random, 2, 3, 1, [(100, [])]), 'morale 100: not below, 0')
    yield noted(ring_case(random, 2, 3, 1, [(-128, [])]), 'morale -128 (signed): found')
    yield noted(ring_case(random, 2, 3, 1, [(10, [(35, 0, 6)])]), 'a finished culture building on square 35: not needing')
    yield noted(ring_case(random, 2, 3, 1, [(10, [(0, 0, 6)])]), 'a finished culture building on square 0: not needing')
    yield noted(ring_case(random, 2, 3, 1, [(10, [(7, 1, 6)])]), 'culture building under construction: needing')
    yield noted(ring_case(random, 2, 3, 1, [(10, [(7, 0, 5)])]), 'a finished building of family 5: needing')
    yield noted(ring_case(random, 2, 3, 1, [(100, []), (10, [(3, 0, 6)]), (20, [])]),
                'third territory of the ring needs culture')
    yield noted(ring_case(random, 2, 3, 1, [(100, []), (10, [(3, 0, 6)]), (120, [])]),
                'no territory of three needs culture: 0 after one turn of the ring')
    yield noted(ring_case(random, 5, -2, 7, [(100, []), (20, [])], use_global=True),
                'race -2 (signed), the ring from 0x4b4d60: second territory')
    for _ in range(runs):
        n = random.randrange(1, 6)
        player = random.randrange(7)
        race = random.choice([random.randrange(7), random.randrange(-3, 10)])
        yield ring_case(random, player, race, random.choice([0, 1, 1, 30, 0xffff]),
                        [random_territory(random) for _ in range(n)], use_global=random.random() < 0.3)
