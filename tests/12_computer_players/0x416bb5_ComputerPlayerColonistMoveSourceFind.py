# Formula of 0x416bb5 ComputerPlayerColonistMoveSourceFind, from
# rewrite\pseudocode\12_computer_players\0x416bb5_ComputerPlayerColonistMoveSourceFind.md
# (written in session 180 lot C as a callee of 0x416c7c and 0x417800)
# Callee run as its formula file: IdleWorkersInTerritory 0x42868d.
ADDRESS = 0x416bb5
KEEP = 30
TREASURY = 0x4ed518                     # i32, player records + 0xc


def formula(m, player, destination, list):
    node = list                                                              # 0x416bbb
    first_node = node                                                        # 0x416bbe
    while True:
        source = m.u32(node)                                                 # 0x416bc0
        if m.i16(source + 0x30) > 300:                                       # 0x416bc2-0x416bc8
            if m.i16(destination + 0x30) < 400 or m.i32(u32(TREASURY + i32(player * 0x25e))) > 400:   # 0x416bcd-0x416be7
                if (m.u8(source + 0x1c) & 0x20) == 0:                        # 0x416be9-0x416bed
                    idle = m.call(0x42868d, source, site=0x416bf0)           # 0x416bef-0x416bf0
                    if idle > 0:                                             # 0x416bf5-0x416bf7
                        return source                                        # 0x416bf9-0x416bfb
        node = m.u32(node + 0x4)                                             # 0x416bfd
        if node == first_node:                                               # 0x416c00-0x416c02
            break
    return 0                                                                 # 0x416c04


def world(random, player, territories, destination, treasury, start=0):
    """territories: (population, flags, housing workers or None); destination: its population, or an index
    of a listed territory when given as ('listed', k)."""
    records = {}
    n = len(territories)
    for k in range(n):
        records['node%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 'territory%d' % k}],
                                                      [4, 'ptr', {'record': 'node%d' % ((k + 1) % n)}]]}
    for k, (population, flags, workers) in enumerate(territories):
        fields = [[0x30, 'i16', population], [0x1c, 'u8', flags]]
        if workers is not None:
            records['housing%d' % k] = {'size': 0x20, 'fields': [[5, 'i8', 13], [0x18, 'i8', workers]]}
            fields.append([0x154 + 32 * random.randrange(36), 'ptr', {'record': 'housing%d' % k}])
        records['territory%d' % k] = {'size': 0x600, 'fields': fields}
    if isinstance(destination, tuple):
        target = {'record': 'territory%d' % destination[1]}
    else:
        records['destination'] = {'size': 0x40, 'fields': [[0x30, 'i16', destination]]}
        target = {'record': 'destination'}
    return {'arguments': {'player': player, 'destination': target, 'list': {'record': 'node%d' % start}},
            'records': records, 'globals': [[TREASURY + 0x25e * player, 'i32', treasury]]}


def cases(random, runs):
    edges = [
        ([(301, 0, 5)], 0, 0, 'population 301, destination 0, idle 5: the source'),
        ([(300, 0, 5)], 0, 0, 'population 300: not above 300'),
        ([(301, 0x20, 5)], 0, 0, 'plague: not a source'),
        ([(301, 0xdf, 5)], 0, 0, 'every flag but plague'),
        ([(301, 0, 0)], 0, 0, 'no idle workers'),
        ([(301, 0, -3)], 0, 0, 'idle negative'),
        ([(301, 0, None)], 0, 0, 'no housing'),
        ([(500, 0, 5)], 400, 400, 'destination 400 and treasury 400: no source'),
        ([(500, 0, 5)], 400, 401, 'destination 400, treasury 401: the source'),
        ([(500, 0, 5)], 399, -5, 'destination 399: the source whatever the treasury'),
        ([(500, 0, 0), (301, 0, 0), (900, 0, 1)], 0, 0, 'the third listed territory'),
        ([(32767, 0, 1)], -32768, 0, 'population limits'),
    ]
    for territories, destination, treasury, note in edges:
        c = world(random, random.randrange(7), territories, destination, treasury)
        c['note'] = note
        yield c
    c = world(random, 2, [(900, 0, 4), (500, 0, 5)], ('listed', 0), 0, start=0)
    c['note'] = 'the destination is the first listed territory (population 900, treasury 0): no source'
    yield c
    for _ in range(runs):
        n = random.randrange(1, 6)
        territories = [(random.choice([0, 300, 301, 500, 1000, random.randrange(-32768, 32768)]),
                        random.choice([0, 0, 0x20, random.getrandbits(8)]),
                        random.choice([None, 0, 1, 10, random.randrange(-128, 128)])) for _ in range(n)]
        destination = random.choice([0, 399, 400, 1000, random.randrange(-32768, 32768), ('listed', random.randrange(n))])
        treasury = random.choice([0, 400, 401, 10000, i32(random.getrandbits(32))])
        yield world(random, random.randrange(7), territories, destination, treasury, start=random.randrange(n))
