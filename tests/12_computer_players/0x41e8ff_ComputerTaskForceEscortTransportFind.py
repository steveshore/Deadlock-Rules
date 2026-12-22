# Formula of 0x41e8ff ComputerTaskForceEscortTransportFind, from
# rewrite\pseudocode\12_computer_players\0x41e8ff_ComputerTaskForceEscortTransportFind.md
ADDRESS = 0x41e8ff
KEEP = 20
UNITS = 0x56545e                # 560 unit records of 0x5c bytes
UNITS_END = 0x571d9e
TERRITORIES = 0x4f241e


def escort_candidate(m, unit, lead):
    if m.i8(unit + 0x6) == 12 and m.u8(unit + 0x8) == m.u8(lead + 0x8):
        if (m.u8(m.u32(unit + 0x3c) + 0x22) == m.u8(m.u32(lead + 0x3c) + 0x22)
                or m.i8(lead + 0x7) == 3):
            if m.u16(unit + 0x36) != 0:
                return True
    return False


def formula(m, task_force, lead):
    if m.u32(task_force + 0x1c) != 0:                                        # 0x41e909-0x41e90d
        unit = m.u32(task_force + 0x1c)                                      # 0x41e90f
        if escort_candidate(m, unit, lead):                                  # 0x41e912-0x41e93f
            return unit
    unit = UNITS                                                             # 0x41e941
    while unit < UNITS_END:                                                  # 0x41e97a-0x41e97f (tested first)
        if escort_candidate(m, unit, lead):                                  # 0x41e948-0x41e975
            return unit
        unit = unit + 0x5c                                                   # 0x41e977
    return 0                                                                 # 0x41e981


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def make_case(random, lead, last, units, continents):
    """lead: (owner, class, territory n); last: unit index or None; units: {index: (type, owner, territory n,
    task force number)}; continents: {n: continent}."""
    g = []
    for k, (unit_type, owner, n, number) in units.items():
        a = UNITS + k * 0x5c
        g += [[a + 0x6, 'i8', unit_type], [a + 0x8, 'u8', owner], [a + 0x3c, 'u32', territory_address(n)],
              [a + 0x36, 'u16', number]]
    for n, cont in continents.items():
        g.append([territory_address(n) + 0x22, 'u8', cont])
    tf = [[0x1c, 'u32', UNITS + last * 0x5c]] if last is not None else []
    return {'arguments': {'task_force': {'record': 'task_force'}, 'lead': {'record': 'lead'}},
            'records': {'task_force': {'size': 0x84, 'fields': tf},
                        'lead': {'size': 0x5c, 'fields': [[0x8, 'u8', lead[0]], [0x7, 'i8', lead[1]],
                                                          [0x3c, 'u32', territory_address(lead[2])]]}},
            'globals': g}


def cases(random, runs):
    cont = {1: 0, 2: 0, 3: 1}
    c = make_case(random, (2, 1, 1), None, {}, cont)
    c['note'] = 'no Sea Transport: 0'
    yield c
    c = make_case(random, (2, 1, 1), 7, {7: (12, 2, 2, 3), 3: (12, 2, 2, 1)}, cont)
    c['note'] = 'the one escorted last time is kept (not the first in the table)'
    yield c
    c = make_case(random, (2, 1, 1), 7, {7: (12, 2, 3, 3), 3: (12, 2, 2, 1)}, cont)
    c['note'] = 'the one escorted last time is on another continent: the table is searched'
    yield c
    c = make_case(random, (2, 3, 1), None, {9: (12, 2, 3, 3)}, cont)
    c['note'] = 'another continent, the lead is an aircraft (class 3)'
    yield c
    c = make_case(random, (2, 1, 1), None, {9: (12, 2, 2, 0), 559: (12, 2, 1, 2)}, cont)
    c['note'] = 'the first transport is in no task force; the last record (559) is found'
    yield c
    c = make_case(random, (2, 1, 1), None, {9: (12, 3, 2, 1), 10: (11, 2, 2, 1)}, cont)
    c['note'] = 'another owner, another type: 0'
    yield c
    for _ in range(runs):
        names = random.sample(range(112), 5)
        continents = {n: random.randrange(4) for n in names}
        units = {k: (random.choice([12, 12, 11, random.randrange(30)]), random.choice([2, 2, random.randrange(7)]),
                     random.choice(names), random.choice([0, random.randrange(1, 9)]))
                 for k in random.sample(range(560), random.randrange(0, 8))}
        last = random.choice([None, random.choice(list(units) or [None])])
        if last is not None and units[last][0] != 12 and random.random() < 0.5:
            last = None
        yield make_case(random, (2, random.choice([1, 3, 5]), random.choice(names)), last, units, continents)
