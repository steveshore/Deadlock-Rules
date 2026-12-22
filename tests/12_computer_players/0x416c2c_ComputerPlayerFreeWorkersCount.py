# Formula of 0x416c2c ComputerPlayerFreeWorkersCount, from
# rewrite\pseudocode\12_computer_players\0x416c2c_ComputerPlayerFreeWorkersCount.md
# (written in session 180 lot C as a callee of 0x416fcd and 0x416c7c)
# No callees. The cases build a ring of list nodes over heap territory records with buildings on some squares.
ADDRESS = 0x416c2c
KEEP = 30


def formula(m, player, list):
    node = list                                                              # 0x416c34
    first_node = node                                                        # 0x416c37
    free_workers = 0                                                         # 0x416c3a-0x416c3c
    while True:
        territory = m.u32(node + 0)                                          # 0x416c3f
        for square in range(36):                                             # 0x416c41, 0x416c64-0x416c67
            building = m.u32(u32(territory + square * 32 + 0x154))           # 0x416c43-0x416c48
            if building != 0:                                                # 0x416c4f-0x416c51
                if m.i8(building + 5) == 13:                                 # 0x416c53-0x416c5a
                    free_workers = i32(free_workers + m.i8(building + 0x18))  # 0x416c5c-0x416c60
        node = m.u32(node + 4)                                               # 0x416c69
        if node == first_node:                                               # 0x416c6c-0x416c6f
            break
    return free_workers                                                      # 0x416c71


def world(random, territories, start=0):
    """territories: per territory a list of (square, family, workers); a ring of nodes over them."""
    records = {}
    n = len(territories)
    for k in range(n):
        records['node%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 'territory%d' % k}],
                                                      [4, 'ptr', {'record': 'node%d' % ((k + 1) % n)}]]}
    for k, buildings in enumerate(territories):
        fields = []
        for j, (square, family, workers) in enumerate(buildings):
            name = 'building%d_%d' % (k, j)
            records[name] = {'size': 0x20, 'fields': [[5, 'i8', family], [0x18, 'i8', workers]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        records['territory%d' % k] = {'size': 0x600, 'fields': fields}
    return {'arguments': {'player': random.randrange(7), 'list': {'record': 'node%d' % start}}, 'records': records}


def random_buildings(random):
    squares = random.sample(range(36), random.randrange(0, 6))
    return [(s, random.choice([13, 13, 3, 1, -1, random.randrange(-128, 128)]),
             random.choice([0, 5, 20, 127, -128, random.randrange(-128, 128)])) for s in squares]


def cases(random, runs):
    c = world(random, [[]])
    c['note'] = 'one territory, no buildings: 0'
    yield c
    c = world(random, [[(0, 13, 10), (35, 13, 7), (4, 3, 50)]])
    c['note'] = 'housing on squares 0 and 35 counted, the power plant not'
    yield c
    c = world(random, [[(1, 13, -128), (2, 13, 127)], [(0, 13, -1)], [(3, 12, 9)]], start=1)
    c['note'] = 'three territories, signed workers, started at the second node'
    yield c
    for _ in range(runs):
        n = random.randrange(1, 6)
        yield world(random, [random_buildings(random) for _ in range(n)], start=random.randrange(n))
