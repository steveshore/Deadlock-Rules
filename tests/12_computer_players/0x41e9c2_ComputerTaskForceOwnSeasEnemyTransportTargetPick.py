# Formula of 0x41e9c2 ComputerTaskForceOwnSeasEnemyTransportTargetPick, from
# rewrite\pseudocode\12_computer_players\0x41e9c2_ComputerTaskForceOwnSeasEnemyTransportTargetPick.md
# Not stubbed: TerritoryWherePlayerSeesUnit 0x41ff97 (and its UnitIsOnCovertMission 0x422ff1) and
# FirstGeneratorNext 0x440696 run their own formula files.
ADDRESS = 0x41e9c2
KEEP = 26
UNITS = 0x56545e                        # 560 unit records of 0x5c bytes, to 0x571d9e
UNITS_END = 0x571d9e
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
UNIT_SIZE = 0x5c


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def formula(m, task_force, enemy, lead):
    unit = UNITS                                                             # 0x41e9cd
    while UNITS_END > unit:                                                  # 0x41eadc-0x41eae4 (tested first)
        if sx8(m.i8(unit + 0x8)) == enemy:                                   # 0x41e9d9-0x41e9e3
            player = sx16(m.i16(task_force + 0xa))                           # 0x41e9e9-0x41e9ec
            seen_territory = m.call(0x41ff97, unit, player, site=0x41e9f4)   # 0x41e9f0-0x41e9f9
            if seen_territory != 0 and m.u8(seen_territory + 0x21) == 0:     # 0x41e9fc-0x41ea0b
                same_continent = True
                if sx8(m.i8(lead + 0x7)) != 3:                               # 0x41ea14-0x41ea1b
                    lead_start_territory = m.u32(lead + 0x38)                # 0x41ea1d-0x41ea20
                    lead_continent = m.u8(lead_start_territory + 0x22)       # 0x41ea23
                    same_continent = lead_continent == m.u8(seen_territory + 0x22)   # 0x41ea26-0x41ea2c
                if same_continent:
                    m.set_u32(seen_territory + 0x1c, m.u32(seen_territory + 0x1c) | 0x400)   # 0x41ea32-0x41ea35
                    if sx8(m.i8(unit + 0x7)) == 4:                           # 0x41ea3c-0x41ea46
                        candidates = []                                      # 0x41ea4c-0x41ea4e
                        if m.u8(seen_territory + 0x1d) & 2 == 0:             # 0x41ea51-0x41ea58
                            candidates.append(seen_territory)                # 0x41ea5a-0x41ea67
                        word_index = 0                                       # 0x41ea6a
                        while True:
                            neighbour_bits = m.u16(seen_territory + 0x5c0 + word_index * 2)   # 0x41ea6c-0x41ea6f
                            bit_index = 0                                    # 0x41ea77
                            while neighbour_bits != 0 and bit_index < 16:    # 0x41eaaf-0x41eab7 (tested first)
                                if neighbour_bits & 0xff & 1 != 0:           # 0x41ea7b-0x41ea7d
                                    neighbour = u32(word_index << 4)         # 0x41ea7f-0x41ea81
                                    neighbour = u32(neighbour + bit_index)   # 0x41ea84
                                    neighbour = u32(neighbour * 0x6ce)       # 0x41ea86
                                    neighbour = u32(neighbour + TERRITORIES)  # 0x41ea8c
                                    if m.u8(neighbour + 0x21) == 0 and m.u8(neighbour + 0x1d) & 2 == 0:   # 0x41ea92-0x41ea9c
                                        candidates.append(neighbour)         # 0x41ea9e-0x41eaa8
                                bit_index = bit_index + 1                    # 0x41eaab
                                neighbour_bits = (sx16(neighbour_bits) >> 1) & 0xffff   # 0x41eaac (sar)
                            word_index = word_index + 1                      # 0x41eab9
                            if not word_index < 7:                           # 0x41eaba-0x41eabd
                                break
                        if len(candidates) > 0:                              # 0x41eabf-0x41eac3
                            draw = m.call(0x440696, site=0x41eac5)           # 0x41eac5
                            pick = draw % len(candidates)                    # 0x41eaca-0x41eacc (unsigned)
                            return candidates[pick]                          # 0x41eacf-0x41ead6
        unit = unit + 0x5c                                                   # 0x41ead8
    return 0                                                                 # 0x41eaea


def put(g, address, kind, value):
    if value != 0:              # the unit and territory areas start as 0 in the exe (past the file's DATA bytes)
        g.append([address, kind, value])


def make_case(random, viewer, enemy, lead_class, lead_start, units, territories):
    """units: {record index: (type, class, owner, mission, start n, current n)};
    territories: {n: (flags, terrain, continent, [7 neighbour words], [8 seen levels])}."""
    g = []
    for k, (unit_type, unit_class, owner, mission, start, current) in sorted(units.items()):
        a = UNITS + k * UNIT_SIZE
        put(g, a + 0x6, 'u8', unit_type)
        put(g, a + 0x7, 'i8', unit_class)
        put(g, a + 0x8, 'i8', owner)
        put(g, a + 0x25, 'i8', mission)
        put(g, a + 0x38, 'u32', territory_address(start))
        put(g, a + 0x3c, 'u32', territory_address(current))
    for n, (flags, terrain, continent, words, seen) in sorted(territories.items()):
        a = territory_address(n)
        put(g, a + 0x1c, 'u32', flags)
        put(g, a + 0x21, 'u8', terrain)
        put(g, a + 0x22, 'u8', continent)
        for w, bits in enumerate(words):
            put(g, a + 0x5c0 + 2 * w, 'u16', bits)
        put(g, a + 0x66 + viewer, 'i8', seen[viewer])     # only the viewer's seen level is read
    return {'arguments': {'task_force': {'record': 'task_force'}, 'enemy': enemy, 'lead': {'record': 'lead'}},
            'globals': g,
            'records': {'task_force': {'size': 0x84, 'fields': [[0x8, 'i16', enemy], [0xa, 'i16', viewer]]},
                        'lead': {'size': UNIT_SIZE, 'fields': [[0x7, 'i8', lead_class], [0x38, 'u32', territory_address(lead_start)]]}},
            'first_seed': random.getrandbits(32)}


def bits_of(ns):
    words = [0] * 7
    for n in ns:
        words[n // 16] |= 1 << (n % 16)
    return words


def territory(flags=0, terrain=0, continent=0, neighbours=(), seen=(4,) * 8):
    return (flags, terrain, continent, bits_of(neighbours), list(seen))


def cases(random, runs):
    c = make_case(random, 0, 1, 5, 0, {}, {})
    c['note'] = 'no unit records in use, enemy 1'
    yield c
    c = make_case(random, 1, 0, 5, 0, {}, {0: territory()})
    c['note'] = 'enemy 0: every empty record is the enemy\'s and gives no territory'
    yield c
    base = {0: territory(continent=2), 5: territory(continent=2, neighbours=(6, 7, 111)),
            6: territory(terrain=1, continent=2), 7: territory(flags=0x200, continent=2), 111: territory(continent=2)}
    c = make_case(random, 1, 2, 5, 0, {3: (10, 4, 2, 0, 5, 5)}, base)
    c['note'] = 'one enemy Sea Transport at sea: itself and the ocean neighbour 111 are candidates'
    yield c
    c = make_case(random, 1, 2, 5, 0, {559: (10, 4, 2, 0, 5, 5)}, base)
    c['note'] = 'the transport is the last unit record (559)'
    yield c
    t = dict(base)
    t[5] = territory(flags=0x200, continent=2, neighbours=(6, 7))
    c = make_case(random, 1, 2, 5, 0, {3: (10, 4, 2, 0, 5, 5), 9: (10, 4, 2, 0, 0, 0)}, t)
    c['note'] = 'the first transport gives no candidate (all flagged or land); the walk goes on to the next'
    yield c
    c = make_case(random, 1, 2, 5, 0, {3: (10, 5, 2, 0, 5, 5)}, base)
    c['note'] = 'a warship: the territory is marked 0x400, no pick'
    yield c
    t = dict(base)
    t[5] = territory(continent=3, neighbours=(6,))
    c = make_case(random, 1, 2, 5, 0, {3: (10, 4, 2, 0, 5, 5)}, t)
    c['note'] = 'transport on another continent than the lead\'s start'
    yield c
    c = make_case(random, 1, 2, 3, 0, {3: (10, 4, 2, 0, 5, 5)}, t)
    c['note'] = 'transport on another continent, the lead is an aircraft (class 3)'
    yield c
    t = dict(base)
    t[5] = territory(continent=2, neighbours=(6,), seen=(1,) * 8)
    c = make_case(random, 1, 2, 5, 0, {3: (10, 4, 2, 0, 5, 5)}, t)
    c['note'] = 'the viewer sees the transport\'s territory at level 1 only'
    yield c
    c = make_case(random, 1, 2, 5, 0, {3: (10, 4, 2, 1, 5, 5)}, base)
    c['note'] = 'the transport is on a covert mission (1)'
    yield c
    c = make_case(random, 2, 2, 5, 0, {3: (10, 4, 2, 0, 9, 5)}, base)
    c['note'] = 'enemy equals the viewer: the current territory is used'
    yield c
    t = dict(base)
    t[5] = territory(terrain=2, continent=2, neighbours=(6,))
    c = make_case(random, 1, 2, 5, 0, {3: (10, 4, 2, 0, 5, 5)}, t)
    c['note'] = 'the transport is on land'
    yield c
    # the candidate list holds 112 entries (ebp - 0x1cc to ebp - 0xc); a 113th would be written over the
    # count at ebp - 0xc (the exe then faults), which no map can give, so the largest case is 112
    t = {0: territory(continent=2), 20: (0, 0, 2, [0xffff, 0xffef] + [0xffff] * 5, [4] * 8)}
    c = make_case(random, 1, 2, 5, 0, {3: (10, 4, 2, 0, 20, 20)}, t)
    c['note'] = 'every neighbour bit set but its own (111 neighbours, all ocean): 112 candidates, the list full'
    yield c
    t = {0: territory(continent=2), 20: (0, 0, 2, [0x8000, 0x8001, 0, 0, 0, 0, 0x4000], [4] * 8)}
    c = make_case(random, 1, 2, 5, 0, {3: (10, 4, 2, 0, 20, 20)}, t)
    c['note'] = 'neighbour words with bit 15 set (the shift is signed)'
    yield c
    for _ in range(runs):
        viewer = random.randrange(7)
        enemy = random.choice([random.randrange(7), random.randrange(7), random.randrange(-1, 8)])
        names = random.sample(range(112), random.randrange(2, 10))
        territories = {}
        for n in names:
            neighbours = [x for x in random.sample(range(112), random.randrange(0, 8))]
            territories[n] = territory(flags=random.choice([0, 0, 0x200, 0x400, random.getrandbits(32)]),
                                       terrain=random.choice([0, 0, 0, 1, 2, random.randrange(256)]),
                                       continent=random.choice([0, 1, 2, random.randrange(32)]),
                                       neighbours=neighbours,
                                       seen=[random.choice([0, 1, 2, 3, 4, 4]) for _ in range(8)])
        units = {}
        for k in random.sample(range(560), random.randrange(0, 12)):
            units[k] = (random.choice([0, random.randrange(1, 25), random.randrange(1, 25)]),
                        random.choice([4, 4, 4, 5, 1, 3, random.randrange(-2, 12)]),
                        random.choice([enemy, enemy, viewer, random.randrange(-1, 8)]),
                        random.choice([0, 0, 0, random.randrange(0, 8)]),
                        random.choice(names), random.choice(names))
        yield make_case(random, viewer, enemy, random.choice([3, 4, 5, 1, random.randrange(-1, 10)]),
                        random.choice(names), units, territories)
