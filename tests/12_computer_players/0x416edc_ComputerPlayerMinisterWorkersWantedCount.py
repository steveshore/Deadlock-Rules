# Formula of 0x416edc ComputerPlayerMinisterWorkersWantedCount, from
# rewrite\pseudocode\12_computer_players\0x416edc_ComputerPlayerMinisterWorkersWantedCount.md
# (written in session 180 lot C as a callee of 0x416fcd LaborMinisterFreeWorkersShareOut)
# Callees run as their formula files: the C runtime memset 0x45f34c, WorkerLimitOfBuilding 0x4280c8.
# Argument 3 (wanted) is a heap record here; a calling formula passes a scratch address for its stack array.
ADDRESS = 0x416edc
KEEP = 30
LEFTOVER_FLAGS = 0x4b51f0               # u16 per minister slot 0 to 5


def formula(m, player, list, wanted):
    node = list                                                              # 0x416ee5
    first_node = node                                                        # 0x416ee8
    m.call(0x45f34c, wanted, 0, 0x18, site=0x416ef2)                         # 0x416eeb-0x416ef7
    while True:
        territory = m.u32(node)                                              # 0x416efa-0x416efc
        for square in range(36):                                             # 0x416eff, 0x416f94-0x416f97
            building = m.u32(u32(territory + 0x154 + square * 32))           # 0x416f01-0x416f09
            if building != 0 and m.i8(building + 0x5) != 13 and m.i8(building + 0xe) >= 0 and m.i8(building + 0xe) < 6:   # 0x416f10-0x416f2a
                minister = m.i8(building + 0xe)                              # 0x416f6b, 0x416f89
                place = u32(wanted + minister * 4)
                if m.u16(building + 0x14) == 0:                              # 0x416f2c-0x416f31
                    limit = m.call(0x4280c8, building, site=0x416f7e)        # 0x416f7d-0x416f7e
                    m.set_u32(place, i32(m.i32(place) + limit - m.i8(building + 0x18)))   # 0x416f83-0x416f90
                elif m.i16(building + 0x14) <= 10:                           # 0x416f33-0x416f38
                    pass                                                     # 0x416f77-0x416f7b (adds 0)
                else:
                    site_need = quotient(m.i16(building + 0x14) + 24, 25)    # 0x416f3a-0x416f49
                    four = 4                                                 # 0x416f4c
                    wanted_here = four if four < site_need else site_need    # 0x416f53-0x416f63
                    m.set_u32(place, i32(m.i32(place) + wanted_here - m.i8(building + 0x18)))   # 0x416f65-0x416f75
        node = m.u32(node + 0x4)                                             # 0x416f9d
        if node == first_node:                                               # 0x416fa0-0x416fa3
            break
    for slot in range(6):                                                    # 0x416fa9, 0x416fbf-0x416fc2
        if m.u16(LEFTOVER_FLAGS + slot * 2) != 0:                            # 0x416fab-0x416fb4
            m.set_u32(u32(wanted + slot * 4), 0)                             # 0x416fb6-0x416fbb
    return None


def world(random, territories, flags, start=0):
    """territories: per territory a list of (square, type, flags, family, minister, labor, workers)."""
    records = {}
    n = len(territories)
    for k in range(n):
        records['node%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 'territory%d' % k}],
                                                      [4, 'ptr', {'record': 'node%d' % ((k + 1) % n)}]]}
    for k, buildings in enumerate(territories):
        fields = []
        for j, (square, kind, bits, family, minister, labor, workers) in enumerate(buildings):
            name = 'building%d_%d' % (k, j)
            records[name] = {'size': 0x30, 'fields': [[2, 'u8', bits], [4, 'i8', kind], [5, 'i8', family],
                                                      [8, 'i16', random.randrange(1, 40)], [0xe, 'i8', minister],
                                                      [0x14, 'u16', labor], [0x18, 'i8', workers]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        records['territory%d' % k] = {'size': 0x600, 'fields': fields}
    records['wanted'] = {'size': 0x18, 'fields': [[0, 'u32', [0x5a5a5a5a] * 6, 4]]}
    return {'arguments': {'player': random.randrange(7), 'list': {'record': 'node%d' % start}, 'wanted': {'record': 'wanted'}},
            'records': records, 'globals': [[LEFTOVER_FLAGS + 2 * s, 'u16', f] for s, f in enumerate(flags)]}


def random_building(random, square):
    return (square, random.choice([4, 7, 10, 13, 20, 33, random.randrange(1, 35)]), random.choice([6, 6, 2, 4, 0]),
            random.choice([1, 2, 3, 13, 4]), random.choice([0, 1, 2, 3, 4, 5, 5, -1, 6, random.randrange(-128, 128)]),
            random.choice([0, 0, 0, 5, 10, 11, 100, 0xffff, 0x8000, random.randrange(65536)]),
            random.choice([0, 1, 3, 10, -2, random.randrange(-128, 128)]))


def cases(random, runs):
    none = [0] * 6
    c = world(random, [[]], none)
    c['note'] = 'no buildings: all six cleared to 0'
    yield c
    for labor in (0, 1, 10, 11, 75, 76, 100, 0x7fff, 0x8000, 0xffff):
        c = world(random, [[(3, 4, 6, 1, 2, labor, 1)]], none)
        c['note'] = 'one building of minister 2, labor left %d' % labor
        yield c
    for minister in (-1, 0, 5, 6, 127):
        c = world(random, [[(0, 7, 6, 2, minister, 0, 0)]], none)
        c['note'] = 'owning minister %d' % minister
        yield c
    c = world(random, [[(0, 1, 6, 13, 1, 0, 3)]], none)
    c['note'] = 'housing (family 13) is never counted'
    yield c
    c = world(random, [[(0, 4, 6, 1, 1, 0, 0), (1, 4, 6, 1, 3, 200, 1)], [(35, 7, 6, 2, 1, 50, 5)]], [0, 1, 0, 0, 0, 1])
    c['note'] = 'two territories; slots 1 and 5 flagged: cleared at the end'
    yield c
    for _ in range(runs):
        n = random.randrange(1, 5)
        territories = [[random_building(random, s) for s in random.sample(range(36), random.randrange(0, 6))] for _ in range(n)]
        flags = [random.choice([0, 0, 0, 1, 0x100, random.getrandbits(16)]) for _ in range(6)]
        yield world(random, territories, flags, start=random.randrange(n))
