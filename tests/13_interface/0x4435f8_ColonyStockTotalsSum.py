# Formula of 0x4435f8 ColonyStockTotalsSum, from
# rewrite\pseudocode\13_interface\0x4435f8_ColonyStockTotalsSum.md
# (written in session 180 lot C as a callee of 0x412aa2 ComputerPlayerBudgetAllocate)
# Callee run as its formula file: the memset 0x45f34c. The totals are a heap record here; a calling formula passes
# a scratch address for its stack array.
ADDRESS = 0x4435f8
KEEP = 20
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # 0x6ce bytes each


def formula(m, colony, totals):
    m.call(0x45f34c, totals, 0, 0x2c, site=0x443605)                         # 0x443600-0x44360a
    territory_number = 1                                                     # 0x44360d
    while territory_number <= m.i16(TERRITORY_COUNT):                        # 0x443612, 0x443639-0x443642
        territory = u32(TERRITORIES + i32(territory_number * 0x6ce))         # 0x443614-0x44361a
        if m.i8(territory + 0x20) == colony:                                 # 0x443620-0x443627
            for resource in range(11):                                       # 0x443629, 0x443633-0x443636
                stock = m.i32(territory + 0x3a + resource * 4)               # 0x44362b
                place = u32(totals + resource * 4)
                m.set_u32(place, u32(m.i32(place) + stock))                  # 0x44362f
        territory_number = territory_number + 1                              # 0x443638
    return None


def case(random, colony, count, owners, stocks):
    g = [[TERRITORY_COUNT, 'i16', count]]
    for n, owner in owners.items():
        base = TERRITORIES + 0x6ce * n
        g.append([base + 0x20, 'i8', owner])
        g += [[base + 0x3a + 4 * r, 'i32', v] for r, v in enumerate(stocks[n])]
    return {'arguments': {'colony': colony, 'totals': {'record': 'totals'}}, 'globals': g,
            'records': {'totals': {'size': 0x30, 'fields': [[0, 'u32', [0x77777777] * 12, 4]]}}}


def random_stocks(random):
    return [random.choice([0, 10, 500, 100000, random.randrange(-1000, 100000), i32(random.getrandbits(32))]) for _ in range(11)]


def cases(random, runs):
    c = case(random, 2, 0, {}, {})
    c['note'] = 'territory count 0: the totals cleared only'
    yield c
    c = case(random, 2, -3, {1: 2}, {1: random_stocks(random)})
    c['note'] = 'territory count negative: nothing summed'
    yield c
    c = case(random, 2, 3, {1: 2, 2: 3, 3: 2}, {k: random_stocks(random) for k in (1, 2, 3)})
    c['note'] = 'territories 1 and 3 of colony 2 summed (wraps), 2 not'
    yield c
    c = case(random, -1, 2, {1: -1, 2: 0}, {1: [5] * 11, 2: [7] * 11})
    c['note'] = 'colony -1: matches an owner -1'
    yield c
    c = case(random, 0, 1, {1: 0, 2: 0}, {1: [0x7fffffff] * 11, 2: [1] * 11})
    c['note'] = 'territory 2 beyond the count 1: not summed'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 12)
        owners = {n: random.choice([0, 1, 2, 3, -1, random.randrange(7)]) for n in range(1, count + 2)}
        yield case(random, random.randrange(7), count, owners, {n: random_stocks(random) for n in owners})
