# Formula of 0x417628 ComputerPlayerFinishedBuildingOfTypeFind, from
# rewrite\pseudocode\12_computer_players\0x417628_ComputerPlayerFinishedBuildingOfTypeFind.md
# (written in session 180 lot C as a callee of 0x417800 ComputerPlayerOpeningScriptRun)
# territory_out is a heap record here; a calling formula may pass a scratch address for its stack local.
ADDRESS = 0x417628
KEEP = 20


def formula(m, type, list, territory_out):
    node = list                                                              # 0x417631
    first_node = node                                                        # 0x417634
    while True:
        m.set_u32(territory_out, m.u32(node + 0))                            # 0x417637-0x417639
        for square in range(36):                                             # 0x41763b, 0x417660-0x417663
            building = m.u32(u32(m.u32(territory_out) + square * 32 + 0x154))   # 0x41763d-0x417644
            if building != 0:                                                # 0x41764b-0x41764d
                if m.i8(building + 4) == type:                               # 0x41764f-0x417656
                    if m.u16(building + 0x14) == 0:                          # 0x417658-0x41765d
                        return building
        node = m.u32(node + 4)                                               # 0x417665
        if node == first_node:                                               # 0x417668-0x41766b
            break
    return 0                                                                 # 0x41766d


def world(random, kind, territories, start=0):
    """territories: per territory a list of (square, type, labor)."""
    records = {}
    n = len(territories)
    for k in range(n):
        records['node%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 'territory%d' % k}],
                                                      [4, 'ptr', {'record': 'node%d' % ((k + 1) % n)}]]}
    for k, buildings in enumerate(territories):
        fields = []
        for j, (square, t, labor) in enumerate(buildings):
            name = 'building%d_%d' % (k, j)
            records[name] = {'size': 0x20, 'fields': [[4, 'i8', t], [0x14, 'u16', labor]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        records['territory%d' % k] = {'size': 0x600, 'fields': fields}
    records['out'] = {'size': 4, 'fields': [[0, 'u32', 0x12345678]]}
    return {'arguments': {'type': kind, 'list': {'record': 'node%d' % start}, 'territory_out': {'record': 'out'}},
            'records': records}


def cases(random, runs):
    for kind, territories, start, note in (
            (10, [[]], 0, 'none: the out place keeps the last territory searched'),
            (10, [[(3, 10, 0)]], 0, 'finished, square 3'),
            (10, [[(3, 10, 50)]], 0, 'unfinished: not found'),
            (10, [[(3, 4, 0)], [(0, 10, 0)], [(35, 10, 0)]], 0, 'the second territory'),
            (10, [[(3, 4, 0)], [(0, 10, 0)], [(35, 10, 0)]], 2, 'started at the third node'),
            (-1, [[(3, -1, 0)]], 0, 'type -1'),
            (255, [[(3, -1, 0)]], 0, 'type 255 does not match the signed byte -1'),
            (10, [[(9, 10, 0), (2, 10, 0)]], 0, 'square order: square 2 first'),
            (10, [[(2, 10, 1), (9, 10, 0)]], 0, 'an unfinished one passed over for a finished one'),
            (10, [[(2, 10, 0xffff)]], 0, 'labor left 0xffff: unfinished')):
        c = world(random, kind, territories, start)
        c['note'] = note
        yield c
    for _ in range(runs):
        n = random.randrange(1, 5)
        territories = [[(s, random.choice([1, 4, 10, 13, 22, random.randrange(-128, 128)]), random.choice([0, 0, 30]))
                        for s in random.sample(range(36), random.randrange(0, 6))] for _ in range(n)]
        yield world(random, random.choice([1, 4, 10, 13, 22, random.randrange(40)]), territories, random.randrange(n))
