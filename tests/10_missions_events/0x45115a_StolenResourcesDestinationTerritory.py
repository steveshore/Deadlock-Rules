# Formula of 0x45115a StolenResourcesDestinationTerritory, from
# rewrite\pseudocode\10_missions_events\0x45115a_StolenResourcesDestinationTerritory.md
# Stubbed on both sides: 0x422f48 ReachableTerritoriesSearch (the route search through 0x422f15 Route; it writes the
# reached flags and route costs). The stub answers 0 and writes nothing, so the flags (+ 0x1c) and the route costs
# (+ 0x662 + 2 x player) are the case's; its call and arguments (start, 100, 3, player, 0x1000 << player) are compared.
ADDRESS = 0x45115a
KEEP = 24
STUBS = {0x422f48: 0}
TERRITORIES = 0x4f241e
TERRITORY_COUNT = 0x47fb68


def formula(m, player, target):
    nearest_number = -1                                              # 0x451163
    lowest_cost = 1000                                               # 0x451166
    reached_bit = u32(0x1000 << (player & 31))                       # 0x45116b-0x451172
    m.call(0x422f48, target, 100, 3, player, reached_bit, site=0x45117d)     # 0x451174-0x45117d (stubbed)
    territory = 0x4f2aec                                             # 0x451182 territory record 1
    while territory <= u32(TERRITORIES + m.i16(TERRITORY_COUNT) * 0x6ce):    # 0x4511bc-0x4511d1 (unsigned)
        bit = u32(0x1000 << (player & 31))                           # 0x451189-0x451190
        if bit & m.u32(territory + 0x1c) != 0:                       # 0x451192-0x451195
            if player == m.i8(territory + 0x20):                     # 0x451197-0x45119d
                if lowest_cost > m.i16(territory + 0x662 + player * 2):  # 0x45119f-0x4511a9 (signed)
                    lowest_cost = m.i16(territory + 0x662 + player * 2)  # 0x4511ab
                    nearest_number = m.i16(territory + 0x1a)         # 0x4511b3
        territory = territory + 0x6ce                                # 0x4511b7
    return nearest_number                                            # 0x4511d3


def territory_globals(n, flags, owner, player, cost, number=None):
    base = TERRITORIES + n * 0x6ce
    g = [[base + 0x1c, 'u32', flags], [base + 0x20, 'i8', owner], [base + 0x1a, 'i16', n if number is None else number]]
    if -128 <= player < 128 and cost is not None:
        g.append([base + 0x662 + player * 2, 'i16', cost])
    return g


def case(random, player, count, territories, target=None):
    """territories: {n: (reached, owner, cost)}"""
    g = [[TERRITORY_COUNT, 'i16', count]]
    for n, (reached, owner, cost) in territories.items():
        flags = random.getrandbits(32) & ~u32(0x1000 << (player & 31))
        if reached:
            flags |= u32(0x1000 << (player & 31))
        g += territory_globals(n, flags, owner, player, cost)
    return {'arguments': {'player': player, 'target': TERRITORIES + 5 * 0x6ce if target is None else target}, 'globals': g}


def cases(random, runs):
    edges = [
        ('count 0: none', 2, 0, {1: (True, 2, 5)}),
        ('count 1: territory 1 only', 2, 1, {1: (True, 2, 5), 2: (True, 2, 1)}),
        ('territory 0 is never looked at', 2, 3, {0: (True, 2, 0), 1: (False, 2, 1)}),
        ('the lowest cost of three', 2, 6, {1: (True, 2, 50), 3: (True, 2, 20), 5: (True, 2, 30)}),
        ('a tie: the lower number', 2, 6, {2: (True, 2, 20), 4: (True, 2, 20)}),
        ('reached but another owner', 2, 6, {2: (True, 3, 1), 4: (True, -1, 1)}),
        ('own but not reached', 2, 6, {2: (False, 2, 1)}),
        ('cost 1000: not below the start', 2, 6, {2: (True, 2, 1000)}),
        ('cost 999', 2, 6, {2: (True, 2, 999)}),
        ('negative cost', 2, 6, {2: (True, 2, 50), 3: (True, 2, -5)}),
        ('player 0, territory at the count', 0, 4, {4: (True, 0, 3)}),
        ('player 6', 6, 4, {1: (True, 6, 3), 3: (True, 6, 2)}),
        ('player 20: bit 0x1000 << 20 wraps', 20, 4, {1: (True, 20, 3)}),
        ('count -1', 2, -1, {1: (True, 2, 3)}),
    ]
    for note, player, count, territories in edges:
        c = case(random, player, count, territories)
        c['note'] = note
        yield c
    for _ in range(runs):
        player = random.randrange(0, 7)
        count = random.randrange(0, 15)
        territories = {n: (random.random() < 0.6, random.choice([player, player, -1, random.randrange(0, 7)]),
                           random.choice([random.randrange(0, 120), random.randrange(0, 1100), sx16(random.getrandbits(16))]))
                       for n in random.sample(range(0, 16), random.randrange(0, 10))}
        yield case(random, player, count, territories, target=random.choice([None, TERRITORIES + random.randrange(16) * 0x6ce]))
