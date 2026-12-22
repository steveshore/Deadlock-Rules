# Formula of 0x413ee2 ComputerPlayerUnitMissionsAssign, from
# rewrite\pseudocode\12_computer_players\0x413ee2_ComputerPlayerUnitMissionsAssign.md
# Callees that run as their own formula files: FirstGeneratorNext 0x440696, MoraleForecastOfTerritory 0x43fd2c
# (with 0x45f34c, 0x43f579, 0x43fd06, 0x43fcd5) and MissionAllowedForUnit 0x455cde (with 0x455cc5, 0x455c5c).
# Stubbed on both sides (calls and arguments compared):
#   SendUnitOrdersAndName 0x4463e1 (answer 0; a send routine: the network boundary);
#   AttackOfMapUnit 0x423b25 (answer made from the unit's address, as in 0x43fcd5's file).
# The units are records of the exe's unit table (0x56545e, 560 of 0x5c bytes), set field by field; the
# territories are heap records; the task forces are records of the exe's table at 0x4b6904.
ADDRESS = 0x413ee2
KEEP = 40


def attack_of_unit(arguments):
    return (arguments[0] >> 5) % 37 + 1


STUBS = {0x4463e1: 0, 0x423b25: attack_of_unit}
UNITS = 0x56545e
UNITS_END = 0x571d9e
UNIT_SIZE = 0x5c
TASK_FORCES = 0x4b6880                  # task-force records minus one record: + 0x420 x player + 0x84 x (number + 1)
PATROL_FLAG = 0x4b53c0                  # i8 per player
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
PLAYER_TAX_LEVEL = 0x4ed517
RACE_ROW_21 = 0x4b8726                  # u16 per race: riot threshold (0 for Cyth)
RACE_ROW_18 = 0x4b86fc
ROW_51_SHAMAN = 0x4b88ca
RACE_SPY_ABILITY = 0x4b88a0
UNCLOAKING_KNOWN_BY = 0x49910c
UNIT_MOVES = 0x498550
CULTURE_COMPONENT = 0x4dd8b0            # i32, morale component 6 as 0x43fd2c leaves it


def formula(m, player):
    task_force = 0                                                   # 0x413eec
    unit = UNITS                                                     # 0x413eee
    while True:
        if m.u16(unit + 0x36) != 0:                                  # 0x413ef8-0x413efd
            task_force = u32(TASK_FORCES + i32(m.i8(unit + 0x8) * 0x420) + i32(m.i16(unit + 0x36) * 0x84))   # 0x413eff-0x413f15
        if m.u8(unit + 0x6) != 0 and m.i8(unit + 0x8) == player and m.u8(unit + 0x25) == 0:   # 0x413f1b-0x413f35
            patrol = False
            if m.i8(m.u32(unit + 0x3c) + 0x20) == player:            # 0x413f3b-0x413f44
                if m.i8(u32(PATROL_FLAG + player)) == 2:             # 0x413f46-0x413f50
                    draw = m.call(0x440696, site=0x413f52)           # 0x413f52
                    if draw & 3 == 0:                                # 0x413f57-0x413f59
                        patrol = True
                if not patrol and m.i8(u32(PATROL_FLAG + player)) > 0:            # 0x413f5b-0x413f62
                    if m.u16(u32(RACE_ROW_21 + m.i8(u32(PLAYER_RACE + i32(player * 0x25e))) * 2)) == 0:   # 0x413f64-0x413f7b
                        patrol = True
                    else:
                        morale = i32(m.call(0x43fd2c, m.u32(unit + 0x3c), site=0x413f80))   # 0x413f7d-0x413f85
                        if morale > 90:                              # 0x413f88-0x413f8b
                            patrol = True
                        elif morale > 80 and m.i32(CULTURE_COMPONENT) > 0:     # 0x413f8d-0x413f9a
                            patrol = True
            owner_race = m.i8(u32(PLAYER_RACE + i32(m.i8(unit + 0x8) * 0x25e)))
            if patrol:
                m.set_u8(unit + 0x25, 9)                             # 0x413f9c Patrol
            elif m.u16(unit + 0x2c) != 0 and m.u32(unit + 0x3c) == m.u32(unit + 0x38):    # 0x413fa5-0x413fb2
                m.set_u8(unit + 0x25, 10)                            # 0x413fb4 Repair
            elif (m.u8(m.u32(unit + 0x3c) + 0x20) == m.u8(unit + 0x8)
                  and m.call(0x455cde, unit, 7, owner_race, site=0x413fde) != 0):      # 0x413fbd-0x413fe5
                m.set_u8(unit + 0x25, 7)                             # 0x413fe7 Shaman Dance
            elif (m.u8(m.u32(unit + 0x3c) + 0x20) == m.u8(unit + 0x8)
                  and m.call(0x455cde, unit, 11, owner_race, site=0x414011) != 0):     # 0x413ff0-0x414018
                m.set_u8(unit + 0x25, 11)                            # 0x41401a Uncloak
            else:
                to_send = False
                if (m.u8(m.u32(unit + 0x3c) + 0x20) == m.u8(unit + 0x8)
                        or m.u32(unit + 0x3c) == m.u32(unit + 0x44)):                 # 0x414020-0x414031
                    if m.u8(m.u32(unit + 0x3c) + 0x20) != m.u8(unit + 0x8):           # 0x414033-0x41403c
                        to_send = True
                    else:
                        draw = m.call(0x440696, site=0x41403e)       # 0x41403e
                        if draw & 1 != 0:                            # 0x414043-0x414045
                            to_send = True
                if not to_send:
                    if m.call(0x455cde, unit, 1, owner_race, site=0x41405d) != 0:     # 0x414047-0x414064
                        if (task_force == 0 or (m.u32(task_force + 0) != 9 and m.u32(task_force + 0) != 3
                                                and m.u32(task_force + 0) != 14)
                                or m.i32(task_force + 0x18) <= 0):   # 0x414066-0x41407d
                            m.set_u8(unit + 0x25, 1)                 # 0x41407f Spy
            m.call(0x4463e1, unit, 0, site=0x414086)                 # 0x414083-0x414086
        unit = unit + 0x5c                                           # 0x41408b
        if not unit < UNITS_END:                                     # 0x41408e-0x414094
            break
    m.set_u8(u32(PATROL_FLAG + player), 0)                           # 0x41409a
    return None


def territory_record(owner, morale=50, culture=0, tax_adjust=0):
    return {'size': 0x80, 'fields': [[0x20, 'i8', owner], [0x21, 'i8', 1], [0x26, 'i8', tax_adjust],
                                     [0x27, 'i8', morale], [0x2c, 'i16', culture], [0x30, 'i16', 500]]}


def unit_globals(index, kind, owner, mission=0, damage=0, task_force=0, start='own', current='own',
                 destination=None, moves_left=0):
    base = UNITS + index * UNIT_SIZE
    g = [[base + 6, 'i8', kind], [base + 8, 'i8', owner], [base + 0xa, 'u8', moves_left], [base + 0x25, 'u8', mission],
         [base + 0x2c, 'u16', damage], [base + 0x36, 'i16', task_force]]
    for offset, name in ((0x38, start), (0x3c, current), (0x44, destination)):
        if name:
            g.append([base + offset, 'ptr', {'record': name}])
    return g


def case(random, player, units, patrol=0, territories=None, race=None, row21=60, shaman=1, spy=1, uncloaking=0,
         task_forces=(), full_moves=None):
    """units: [dict of unit_globals arguments with 'index']; territories: {name: record}; task_forces:
    [(owner, number + 1, kind, state)]."""
    territories = territories or {'own': territory_record(player), 'foreign': territory_record((player + 1) % 7),
                                  'other': territory_record((player + 3) % 7)}
    race = player if race is None else race
    g = [[PATROL_FLAG + k, 'i8', random.choice([0, 1, 2])] for k in range(8)]
    g.append([PATROL_FLAG + player, 'i8', patrol])
    for p in range(7):
        g += [[PLAYER_RACE + p * 0x25e, 'i8', race if p == player else random.randrange(7)],
              [PLAYER_TAX_LEVEL + p * 0x25e, 'i8', random.randrange(6)]]
    for r in range(7):
        g += [[RACE_ROW_21 + r * 2, 'u16', row21 if r == race else random.choice([0, 60])],
              [RACE_ROW_18 + r * 2, 'i16', 100], [ROW_51_SHAMAN + r * 2, 'u16', shaman if r == race else random.randrange(2)],
              [RACE_SPY_ABILITY + r * 2, 'u16', spy if r == race else random.randrange(2)]]
    g.append([UNCLOAKING_KNOWN_BY, 'i16', uncloaking])
    if full_moves is not None:
        g += [[UNIT_MOVES + t * 24, 'u8', full_moves] for t in range(36)]
    for owner, number, kind, state in task_forces:
        base = TASK_FORCES + owner * 0x420 + number * 0x84
        g += [[base, 'u32', kind], [base + 0x18, 'i32', state]]
    for u in units:
        u = dict(u)
        g += unit_globals(u.pop('index'), **u)
    return {'arguments': {'player': player}, 'records': territories, 'globals': g,
            'first_seed': random.getrandbits(32), 'second_seed': random.getrandbits(64)}


def noted(c, note):
    c['note'] = note
    return c


def random_unit(random, player, index):
    owner = random.choice([player, player, player, random.randrange(7), -1])
    return {'index': index, 'kind': random.choice([0, 15, 15, 23, 11, 5, random.randrange(1, 36)]), 'owner': owner,
            'mission': random.choice([0, 0, 0, 0, 9, 12, 1]),
            'damage': random.choice([0, 0, random.randrange(1, 50)]),
            'task_force': random.choice([0, 0, random.randrange(1, 9)]),
            'start': random.choice(['own', 'foreign', 'other']), 'current': random.choice(['own', 'own', 'foreign', 'other']),
            'destination': random.choice([None, 'own', 'foreign', 'other']), 'moves_left': random.choice([0, 0, 1, 3])}


def cases(random, runs):
    P = 2
    one = lambda **k: [dict({'index': 0, 'kind': 15, 'owner': P}, **k)]
    yield noted(case(random, P, []), 'no units: only the patrol flag cleared')
    yield noted(case(random, P, one(), patrol=2), 'patrol flag 2: one draw, 1 in 4 Patrol')
    yield noted(case(random, P, one(), patrol=1, row21=0), 'patrol flag 1, riot threshold 0 (Cyth): Patrol')
    for morale, culture in ((95, 0), (85, 0), (85, 10), (70, 10)):
        t = {'own': territory_record(P, morale, culture), 'foreign': territory_record(3), 'other': territory_record(5)}
        yield noted(case(random, P, one(), patrol=1, territories=t, row21=1),
                    'patrol flag 1, morale %d, culture %d' % (morale, culture))
    yield noted(case(random, P, one(), patrol=-1), 'patrol flag -1: no Patrol')
    yield noted(case(random, P, one(damage=5, start='own', current='own')), 'damaged, still at the start: Repair')
    yield noted(case(random, P, one(damage=5, start='foreign', current='own'), shaman=0, spy=0),
                'damaged but moved: no Repair')
    yield noted(case(random, P, one(), shaman=1), 'Command Corps in its own territory, Shaman Dance allowed')
    yield noted(case(random, P, one(), shaman=0, uncloaking=1 << P), 'Shaman Dance not allowed, Uncloaking known: Uncloak')
    yield noted(case(random, P, one(kind=23), shaman=0), 'Scout in its own territory: a 1 in 2 roll for Spy')
    yield noted(case(random, P, one(kind=23, current='foreign', destination='foreign')),
                'Scout in the foreign territory held in + 0x44: no Spy')
    yield noted(case(random, P, one(kind=23, current='foreign', destination='other')), 'Scout in a foreign territory: Spy')
    yield noted(case(random, P, one(kind=5, current='foreign'), spy=0), 'a unit that may not Spy: unchanged, still sent')
    for kind in (9, 3, 14, 4):
        for state in (0, 1, -1):
            yield noted(case(random, P, one(kind=23, current='foreign', task_force=2), task_forces=[(P, 2, kind, state)]),
                        'Scout in a task force of kind %d, state %d' % (kind, state))
    yield noted(case(random, P, [{'index': 0, 'kind': 5, 'owner': 4, 'task_force': 3},
                                 {'index': 1, 'kind': 23, 'owner': P, 'current': 'foreign'}],
                     task_forces=[(4, 3, 3, 1)]), 'task force kept from the previous unit (of another colony)')
    yield noted(case(random, P, one(mission=9)), 'a unit with a mission: skipped, not sent')
    yield noted(case(random, P, one(kind=0)), 'an empty record (type 0): skipped')
    yield noted(case(random, P, one(owner=3)), 'a unit of another colony: skipped')
    yield noted(case(random, P, [{'index': 559, 'kind': 23, 'owner': P, 'current': 'foreign'}]), 'the last unit record')
    yield noted(case(random, 0, [{'index': 4, 'kind': 15, 'owner': 0}], patrol=2), 'player 0')
    yield noted(case(random, 6, [{'index': 4, 'kind': 15, 'owner': 6}], patrol=2), 'player 6')
    for _ in range(runs):
        player = random.randrange(7)
        indices = random.sample(range(0, 40), random.randrange(0, 12)) + random.sample(range(40, 560), random.randrange(0, 3))
        units = [random_unit(random, player, i) for i in indices]
        tf = [(random.randrange(7), random.randrange(1, 9), random.choice([3, 9, 14, 1, 0]), random.choice([0, 1, -1, 5]))
              for _ in range(random.randrange(0, 6))]
        t = {'own': territory_record(player, random.randrange(40, 101), random.choice([0, 0, 20])),
             'foreign': territory_record((player + random.randrange(1, 7)) % 7, random.randrange(101)),
             'other': territory_record(random.choice([-1, (player + random.randrange(1, 7)) % 7]))}
        yield case(random, player, units, patrol=random.choice([0, 1, 2, 2, -1]), territories=t,
                   row21=random.choice([0, 60, 60, 30]), shaman=random.randrange(2), spy=random.randrange(2),
                   uncloaking=random.choice([0, 0x7f, random.getrandbits(7)]), task_forces=tf,
                   full_moves=random.choice([None, 0, 3]))
