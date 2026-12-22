# Formula of 0x43ff99 DefectionTargetTerritory, from rewrite\pseudocode\05_colonists\0x43ff99_DefectionTargetTerritory.md
# ReachableTerritoriesSearch 0x422f48 is stubbed (answer 0, its result is not used; calls and arguments compared):
# it reaches the route search 0x4229fb over every territory. The cases set the reached marks (+ 0x1c) and the
# route costs (+ 0x662) the search would leave, in the territory records of the exe's table (0x4f241e).
ADDRESS = 0x43ff99
KEEP = 40
STUBS = {0x422f48: 0}
TERRITORIES = 0x4f241e                  # territory records, 0x6ce bytes each
TERRITORY_COUNT = 0x47fb68              # i16


def formula(m, territory):
    best = 0                                                         # 0x43ffa2
    if m.i8(territory + 0x20) + 1 != 0:                              # 0x43ffa4-0x43ffa9
        best_cost = 1000                                             # 0x43ffaf
        reached_mask = u32(0x1000 << (m.u8(territory + 0x20) & 31))  # 0x43ffb4-0x43ffbc
        m.call(0x422f48, territory, 500, 3, m.i8(territory + 0x20), reached_mask, site=0x43ffcc)  # 0x43ffbe-0x43ffcc
        candidate = 0x4f2aec                                         # 0x43ffd1-0x43ffd6
        while candidate <= u32(TERRITORIES + i32(m.i16(TERRITORY_COUNT) * 0x6ce)):   # 0x440025-0x44003a (unsigned)
            if m.u8(candidate + 0x20) != m.u8(territory + 0x20):     # 0x43ffd8-0x43ffde
                if m.i8(candidate + 0x20) + 1 != 0:                  # 0x43ffe0-0x43ffe5
                    if m.u8(candidate + 0x7e) != 0:                  # 0x43ffe7-0x43ffeb
                        if m.u8(candidate + 0x1d) & 1 == 0:          # 0x43ffed-0x43fff1
                            if u32(0x1000 << (m.u8(territory + 0x20) & 31)) & m.u32(candidate + 0x1c) != 0:   # 0x43fff3-0x440000
                                cost = m.i16(u32(candidate + 0x662 + m.i8(territory + 0x20) * 2))
                                if cost < best_cost:                 # 0x440002-0x440010
                                    best_cost = cost                 # 0x440012-0x440016
                                    best = candidate                 # 0x44001e
            candidate = candidate + 0x6ce                            # 0x440020
    return best                                                      # 0x44003c


def territory_fields(base, owner, in_use, flags, marks, costs):
    """Globals of one territory record at base: owner, in-use byte, + 0x1c marks (flags << 8 joined in), costs {player: cost}."""
    g = [[base + 0x20, 'i8', owner], [base + 0x7e, 'u8', in_use], [base + 0x1c, 'u32', marks | (flags << 8)]]
    g += [[base + 0x662 + p * 2, 'i16', c] for p, c in costs.items()]
    return g


def world(random, owner, count, candidates):
    """candidates: [(index, owner, in_use, unusable, reached, cost)] in the exe's table; the leaving territory is
    record 'territory' in the heap. count is the territory count."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    for index, o, in_use, unusable, reached, cost in candidates:
        marks = random.getrandbits(32) & ~0x100 & ~(0x1000 << (owner & 31))
        if reached:
            marks |= 0x1000 << (owner & 31)
        g += territory_fields(TERRITORIES + index * 0x6ce, o, in_use, 1 if unusable else 0, marks,
                              {owner: cost} if 0 <= owner < 7 else {})
    return {'arguments': {'territory': {'record': 'territory'}},
            'records': {'territory': {'size': 0x6ce, 'fields': [[0x20, 'i8', owner]]}},
            'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def random_candidate(random, owner, count):
    return (random.randrange(0, max(1, min(count, 111)) + 1), random.choice([owner, -1, random.randrange(7), random.randrange(7)]),
            random.choice([0, 1, 1, 1, random.randrange(256)]), random.random() < 0.15, random.random() < 0.7,
            random.choice([random.randrange(0, 1200), 999, 1000, random.randrange(-50, 50), sx16(random.getrandbits(16))]))


def cases(random, runs):
    yield noted(world(random, -1, 40, [(3, 2, 1, False, True, 5)]), 'no owner: 0, no search')
    yield noted(world(random, 2, 40, []), 'nobody reached: 0')
    yield noted(world(random, 2, 40, [(3, 4, 1, False, True, 999)]), 'cost 999: chosen')
    yield noted(world(random, 2, 40, [(3, 4, 1, False, True, 1000)]), 'cost 1000: not below 1,000')
    yield noted(world(random, 2, 40, [(3, 4, 1, False, True, -5)]), 'negative cost: chosen')
    yield noted(world(random, 2, 40, [(3, 2, 1, False, True, 5)]), 'same owner: no')
    yield noted(world(random, 2, 40, [(3, -1, 1, False, True, 5)]), 'no owner: no')
    yield noted(world(random, 2, 40, [(3, 4, 0, False, True, 5)]), 'not in use: no')
    yield noted(world(random, 2, 40, [(3, 4, 1, True, True, 5)]), 'unusable slot: no')
    yield noted(world(random, 2, 40, [(3, 4, 1, False, False, 5)]), 'not reached: no')
    yield noted(world(random, 2, 40, [(3, 4, 1, False, True, 50), (7, 5, 1, False, True, 50)]), 'a tie: the earlier one')
    yield noted(world(random, 2, 40, [(9, 4, 1, False, True, 70), (7, 5, 1, False, True, 50)]), 'the lower cost wins')
    yield noted(world(random, 2, 40, [(0, 4, 1, False, True, 5)]), 'record 0 is never looked at')
    yield noted(world(random, 2, 6, [(6, 4, 1, False, True, 5)]), 'the record numbered the count is the last looked at')
    yield noted(world(random, 2, 6, [(7, 4, 1, False, True, 5)]), 'the record after the count is not looked at')
    yield noted(world(random, 2, 0, [(1, 4, 1, False, True, 5)]), 'count 0: no record')
    yield noted(world(random, 2, -1, [(1, 4, 1, False, True, 5)]), 'count -1: no record')
    yield noted(world(random, 6, 111, [(111, 0, 1, False, True, 5)]), 'owner 6, record 111')
    yield noted(world(random, 0, 111, [(1, 6, 1, False, True, 5)]), 'owner 0')
    for owner in (7, 20, 27, 31, 100, -2, -128):
        yield noted(world(random, owner, 20, [(4, 3, 1, False, True, 10)]), 'owner %d: the shift uses its low 5 bits' % owner)
    for _ in range(runs):
        owner = random.choice([random.randrange(7)] * 6 + [-1, random.randrange(-128, 128)])
        count = random.choice([random.randrange(1, 112), 111, 40, random.randrange(-3, 3)])
        yield world(random, owner, count, [random_candidate(random, owner, count) for _ in range(random.randrange(0, 12))])
