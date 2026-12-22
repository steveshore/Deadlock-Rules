# Formula of 0x41e69e ComputerPlayerMissileBaseTerritoriesCount, from
# rewrite\pseudocode\12_computer_players\0x41e69e_ComputerPlayerMissileBaseTerritoriesCount.md
# BuildingOfFamilyFind 0x428d62 runs as the exe's own code and as its formula file.
ADDRESS = 0x41e69e
KEEP = 24
COLONY_RING = 0x4b4d60          # the colony's territory list ring, first entry (game memory)
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x40
ENTRY_SIZE = 8


def formula(m, player, entry):
    # argument 1 (the player number) is never read
    first_entry = entry                                                      # 0x41e6a5-0x41e6a8
    count = 0                                                                # 0x41e6ab
    while True:
        territory = m.u32(entry + 0)                                         # 0x41e6ad
        if m.call(0x428d62, territory, 10, 0, site=0x41e6b4) != -1:          # 0x41e6af-0x41e6ba
            count = count + 1                                                # 0x41e6bc
        entry = m.u32(entry + 4)                                             # 0x41e6bd
        if entry == first_entry:                                             # 0x41e6c0-0x41e6c3
            break
    return count                                                             # 0x41e6c5


def ring_case(random, territories, in_game_memory=False, order=None, player=None):
    """territories: per territory a list of (square, family) buildings. The ring lists them in `order`
    (indexes, repeats allowed). in_game_memory: the first entry is 0x4b4d60, the others are records."""
    order = list(range(len(territories))) if order is None else order
    records, globals_ = {}, []
    for t, buildings in enumerate(territories):
        fields = []
        for k, (square, family) in enumerate(buildings):
            name = 'building%d_%d' % (t, k)
            records[name] = {'size': BUILDING_SIZE, 'fields': [[0x5, 'i8', family]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        records['territory%d' % t] = {'size': TERRITORY_SIZE, 'fields': fields}
    names = ['entry%d' % k for k in range(len(order))]
    places = [COLONY_RING if (k == 0 and in_game_memory) else {'record': names[k]} for k in range(len(order))]
    for k, t in enumerate(order):
        following = places[(k + 1) % len(order)]
        if k == 0 and in_game_memory:
            globals_ += [[COLONY_RING, 'ptr', {'record': 'territory%d' % t}], [COLONY_RING + 4, 'ptr', following]]
        else:
            records[names[k]] = {'size': ENTRY_SIZE, 'fields': [[0, 'ptr', {'record': 'territory%d' % t}],
                                                                [4, 'ptr', following]]}
    first = places[0]
    return {'arguments': {'player': random.randrange(7) if player is None else player, 'list': first},
            'records': records, 'globals': globals_}


def random_buildings(random):
    return [(random.randrange(36), random.choice([10, 10, 9, 4, 13, 0, -1, random.randrange(-128, 128)]))
            for _ in range(random.choice([0, 0, 1, 2, 4]))]


def cases(random, runs):
    c = ring_case(random, [[]])
    c['note'] = 'one territory, no building, the entry points to itself'
    yield c
    c = ring_case(random, [[(0, 10)]])
    c['note'] = 'one territory with a Missile Base on square 0'
    yield c
    c = ring_case(random, [[(35, 10)]], in_game_memory=True)
    c['note'] = 'the ring at 0x4b4d60, a Missile Base on square 35'
    yield c
    c = ring_case(random, [[(3, 10), (7, 10)], [(1, 9)], [(5, 10)]])
    c['note'] = 'two Missile Bases in one territory count once; three territories, count 2'
    yield c
    c = ring_case(random, [[(3, 10)]], order=[0, 0, 0])
    c['note'] = 'the same territory listed three times: counted three times'
    yield c
    c = ring_case(random, [[(3, -118)], [(2, 10)]])
    c['note'] = 'family byte 0x8a (-118) is not 10: count 1'
    yield c
    c = ring_case(random, [[(4, 10)]], player=-1)
    c['note'] = 'player -1: never read'
    yield c
    for _ in range(runs):
        n = random.randrange(1, 7)
        territories = [random_buildings(random) for _ in range(n)]
        order = list(range(n))
        random.shuffle(order)
        yield ring_case(random, territories, in_game_memory=random.random() < 0.4, order=order)
