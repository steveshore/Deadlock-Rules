# Formula of 0x41e4e3 ComputerTaskForceReserveAndDefendAction, from
# rewrite\pseudocode\12_computer_players\0x41e4e3_ComputerTaskForceReserveAndDefendAction.md
# Run as the exe's own code and as their formula files: FirstGeneratorNext 0x440696,
# ComputerTaskForceOfKindFind 0x41d0f1, ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f,
# ComputerTaskForceMembersMove 0x41c4b0.
# Stubbed on both sides (calls and arguments logged and compared, answers built from the arguments):
# - ReachableTerritoriesSearch 0x422f48 (it runs the recursive route search 0x4229fb, 631 bytes): answers
#   nothing and sets no flag, so the case's territory flag bits (+0x1c) stand for the search's result;
# - UnitCanMoveToTerritory 0x41e1c4 (can_move_answer), UnitMoveTowardDestination 0x412293 (move_answer),
#   ComputerPlayerAircraftRefuelSiteRequest 0x41bccf (answers nothing).
# The shift 0x1000 << owner is the machine's: the count is the owner word's low 5 bits (shl with cl).
ADDRESS = 0x41e4e3
KEEP = 16
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x5c
TASK_FORCES = 0x4b6904
TERRITORY_COUNT = 0x47fb68
TERRITORIES = 0x4f241e
FIRST_TERRITORY = 0x4f2aec
UNIT_MOVE_POINTS = 0x498550     # unit table byte 16, 24-byte records
UNIT_MOVE_TYPE = 0x498551       # unit table byte 17
PLAYER_TYPE = 0x4ed50d


def can_move_answer(arguments):
    """Stub of UnitCanMoveToTerritory 0x41e1c4(unit, destination): 1 or 0 from the two addresses."""
    unit, destination = arguments[0], arguments[1]
    return 0 if ((unit >> 4) * 3 + destination // 0x6ce) % 4 == 0 else 1


def move_answer(arguments):
    """Stub of UnitMoveTowardDestination 0x412293(unit, destination, route mode): 1 moved or 0."""
    unit, destination, route_mode = arguments[0], arguments[1], arguments[2]
    return 0 if ((unit >> 4) + destination // 0x6ce + route_mode) % 3 == 0 else 1


STUBS = {0x422f48: None, 0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None}


def formula(m, task_force):
    destination = 0                                                          # 0x41e4ef-0x41e4f1
    best_score = 0                                                           # 0x41e4f4-0x41e4f6
    slot = 0                                                                 # 0x41e4f9
    while True:
        first_member = m.u32(task_force + 0x44 + slot * 4)                   # 0x41e4fb-0x41e4ff
        if first_member != 0:                                                # 0x41e502-0x41e504
            member_type = m.i8(first_member + 0x6)                           # 0x41e50a-0x41e50d
            reach_flag = u32(0x1000 << (m.u16(task_force + 0xa) & 31))       # 0x41e511-0x41e51a
            m.call(0x422f48, m.u32(first_member + 0x38), m.i8(u32(UNIT_MOVE_POINTS + member_type * 24)),
                   m.i8(u32(UNIT_MOVE_TYPE + member_type * 24)), m.i8(first_member + 0x8), reach_flag,
                   site=0x41e543)                                            # 0x41e51c-0x41e543
            helped = m.call(0x41d0f1, m.i16(task_force + 0xa), 14, site=0x41e54f)        # 0x41e548-0x41e554
            if helped == 0:                                                  # 0x41e556-0x41e558
                helped = m.call(0x41d0f1, m.i16(task_force + 0xa), 3, site=0x41e561)     # 0x41e55a-0x41e566
                if helped == 0:                                              # 0x41e568-0x41e56a
                    helped = m.call(0x41d0f1, m.i16(task_force + 0xa), 9, site=0x41e573)  # 0x41e56c-0x41e578
            if helped != 0 and m.u32(helped + 0x18) == 1:                    # 0x41e57a-0x41e582
                destination = m.u32(helped + 0x10)                           # 0x41e584-0x41e587
                m.set_u32(task_force + 0x10, destination)                    # 0x41e58a
                if m.call(0x41e24f, task_force, site=0x41e58e) == 0:         # 0x41e58d-0x41e595
                    destination = 0                                          # 0x41e597-0x41e599
            if destination == 0:                                             # 0x41e59c-0x41e5a0
                territory = FIRST_TERRITORY                                  # 0x41e5a6-0x41e5ab
                while territory <= u32(TERRITORIES + m.i16(TERRITORY_COUNT) * 0x6ce):   # 0x41e65e-0x41e673
                    score = 0                                                # 0x41e5b0
                    reach_flag = u32(0x1000 << (m.u16(task_force + 0xa) & 31))   # 0x41e5b2-0x41e5bb
                    if (reach_flag & m.u32(territory + 0x1c)) != 0:          # 0x41e5bd-0x41e5c0
                        if m.i8(territory + 0x20) == m.i16(task_force + 0xa):    # 0x41e5c6-0x41e5d0
                            random_number = m.call(0x440696, site=0x41e5d2)  # 0x41e5d2
                            score = score + random_number % 50 + 50          # 0x41e5d7-0x41e5e5
                            if i32(m.u32(territory + 0x61a) + m.u32(territory + 0x60e)) < m.i32(territory + 0x650):   # 0x41e5e7-0x41e5f9
                                random_number = m.call(0x440696, site=0x41e5fb)  # 0x41e5fb
                                score = score + random_number % 75 + 50      # 0x41e600-0x41e60e
                        else:
                            member_territory = m.u32(first_member + 0x38)    # 0x41e612-0x41e615
                            if (m.i8(member_territory + 0x20) == m.i16(task_force + 0xa)
                                    and m.u16(member_territory + 0x30) != 0
                                    and m.i8(territory + 0x20) + 1 == 0):    # 0x41e618-0x41e636
                                random_number = m.call(0x440696, site=0x41e638)  # 0x41e638
                                score = score + random_number % 50 + 50      # 0x41e63d-0x41e64b
                    if score > best_score:                                   # 0x41e64d-0x41e650
                        best_score = score                                   # 0x41e652
                        destination = territory                              # 0x41e655
                    territory = u32(territory + 0x6ce)                       # 0x41e658
            m.set_u32(task_force + 0x10, destination)                        # 0x41e679-0x41e67c
            m.call(0x41c4b0, task_force, 0, 0, site=0x41e684)                # 0x41e67f-0x41e684
            return None                                                      # 0x41e689
        slot = slot + 1                                                      # 0x41e68b
        if not slot < 16:                                                    # 0x41e68c-0x41e68f
            break
    return None


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def case(random, player, count, territories, units, words, table, where=None, pad=0, owner_word=None):
    """territories: {n: dict of fields}; units: 16 unit numbers or None, each unit a dict of fields;
    table: 8 (kind, committed, destination) of the player's task-force records."""
    owner_word = player if owner_word is None else owner_word
    fields = [[0x0, 'u32', random.choice([10, 11])], [0xa, 'i16', owner_word],
              [0x10, 'u32', random.choice([0, territory_address(random.randrange(1, 40))])]]
    records = {}
    if pad:
        records['pad'] = {'size': pad, 'fields': []}
    for slot in range(16):
        fields.append([0x24 + 2 * slot, 'i16', words[slot]])
        if units[slot] is not None:
            number, unit = units[slot]
            name = 'unit%d' % number
            if name not in records:
                records[name] = {'size': UNIT_SIZE, 'fields': [
                    [0x6, 'i8', unit['type']], [0x7, 'i8', unit['class']], [0x8, 'i8', unit['owner']],
                    [0x38, 'u32', unit['start']], [0x40, 'u32', unit['start']], [0x48, 'u32', unit['carried']]]}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    globals_ = [[TERRITORY_COUNT, 'i16', count]]
    globals_ += [[PLAYER_TYPE + p * 0x25e, 'i8', random.choice([0, 3, 3, 4])] for p in range(7)]
    table_player = player if 0 <= player < 7 else 0
    for index, (kind, committed, aim) in enumerate(table):
        base = TASK_FORCES + table_player * 0x420 + index * 0x84
        if where is not None and index == where:
            continue
        globals_ += [[base, 'u32', kind], [base + 0x10, 'u32', aim], [base + 0x18, 'u32', committed]]
    for n, t in sorted(territories.items()):
        base = territory_address(n)
        globals_ += [[base + 0x1c, 'u32', t['flags']], [base + 0x20, 'i8', t['owner']], [base + 0x30, 'u16', t['population']],
                     [base + 0x60e, 'u32', t['defense']], [base + 0x61a, 'u32', t['own']], [base + 0x650, 'u32', t['other']]]
    if where is None:
        records['task_force'] = {'size': TASK_FORCE_SIZE, 'fields': fields}
        argument = {'record': 'task_force'}
    else:
        argument = TASK_FORCES + table_player * 0x420 + where * 0x84
        globals_ += [[argument + f[0], f[1], f[2]] for f in fields]
    return {'arguments': {'task_force': argument}, 'records': records, 'globals': globals_,
            'first_seed': random.getrandbits(32)}


def random_territories(random, player, count, reach=0.6):
    out = {}
    for n in range(1, count + 1):
        flags = random.getrandbits(32) & ~(0x1000 << player) & 0xffffffff
        if random.random() < reach:
            flags |= 0x1000 << player
        strength = random.choice([0, 10, 100, 1000, 0x7fffffff, random.randrange(0, 5000)])
        out[n] = {'flags': flags, 'owner': random.choice([player, player, -1, -1, random.randrange(7)]),
                  'population': random.choice([0, 0, random.randrange(1, 3000), 0x8000]),
                  'defense': random.choice([0, strength, random.randrange(0, 3000)]),
                  'own': random.choice([0, strength, random.randrange(0, 3000)]),
                  'other': random.choice([0, strength, random.randrange(0, 6000), -5])}
    return out


def random_units(random, player, count, density=0.5):
    numbers = {}
    units = []
    for slot in range(16):
        if random.random() < density:
            number = random.randrange(10)
            if number not in numbers:
                numbers[number] = {'type': random.randrange(32), 'class': random.choice([0, 1, 1, 2, 3, 4, 5]),
                                   'owner': player, 'start': territory_address(random.randrange(1, max(2, count + 1))),
                                   'carried': random.choice([0, 0, 0x20100000])}
            units.append((number, numbers[number]))
        else:
            units.append(None)
    words = [random.randrange(1, 400) if (u is not None and random.random() < 0.9) else
             random.choice([0, -random.randrange(1, 11)]) for u in units]
    return units, words


def random_table(random, count, kinds=None):
    kinds = kinds or [random.choice([0, 0, 3, 9, 14, 10, 11, random.randrange(15)]) for _ in range(8)]
    return [(k, random.choice([0, 1, 1, 2]), random.choice([0, territory_address(random.randrange(1, max(2, count + 1)))]))
            for k in kinds]


def cases(random, runs):
    player = 2
    territories = random_territories(random, player, 8)
    c = case(random, player, 8, territories, [None] * 16, [0] * 16, random_table(random, 8))
    c['note'] = 'no member: nothing at all'
    yield c
    for kinds, label in (([14, 3, 9, 0, 0, 0, 0, 0], 'Suicide first'), ([0, 3, 9, 0, 0, 0, 0, 0], 'Attack first'),
                         ([0, 0, 9, 0, 0, 0, 0, 0], 'Ghosts only'), ([0] * 8, 'no helped task force')):
        for committed in (1, 0, 2):
            units, words = random_units(random, player, 8, density=0.7)
            table = [(k, committed, territory_address(5)) for k in kinds]
            c = case(random, player, 8, random_territories(random, player, 8), units, words, table)
            c['note'] = '%s, committed word %d' % (label, committed)
            yield c
    units, words = random_units(random, player, 8, density=0.7)
    c = case(random, player, 8, random_territories(random, player, 8), units, words, [(14, 1, 0)] + [(3, 1, territory_address(4))] * 7)
    c['note'] = 'committed Suicide with no destination: scores (the Attack one is not looked at)'
    yield c
    for count, label in ((0, 'no territory walked'), (1, 'territory 1 only'),
                         (-1, 'the end is below territory 1: no territory walked'),
                         (-32768, 'the end wraps to a high address (unsigned compare): the walk runs out of the machine, a fault on both sides')):
        units, words = random_units(random, player, 3, density=0.7)
        c = case(random, player, count, random_territories(random, player, max(count, 0)), units, words, random_table(random, 3, [0] * 8))
        c['note'] = 'territory count %d: %s' % (count, label)
        yield c
    units, words = random_units(random, player, 6, density=0.7)
    ties = {n: {'flags': 0x1000 << player, 'owner': player, 'population': 0, 'defense': 0, 'own': 0, 'other': 0}
            for n in range(1, 7)}
    c = case(random, player, 6, ties, units, words, random_table(random, 6, [0] * 8))
    c['note'] = 'six own territories reached, own strength not below: one draw each'
    yield c
    weak = {n: {'flags': 0x1000 << player, 'owner': player, 'population': 0, 'defense': 0x7fffffff, 'own': 1,
                'other': n} for n in range(1, 7)}
    c = case(random, player, 6, weak, units, words, random_table(random, 6, [0] * 8))
    c['note'] = 'own strength 0x7fffffff + 1 wraps negative: below, two draws each'
    yield c
    home = {1: {'flags': 0, 'owner': player, 'population': 5, 'defense': 0, 'own': 0, 'other': 0}}
    home.update({n: {'flags': 0x1000 << player, 'owner': -1, 'population': 0, 'defense': 0, 'own': 0, 'other': 0}
                 for n in range(2, 7)})
    start_units = [(1, {'type': 3, 'class': 1, 'owner': player, 'start': territory_address(1), 'carried': 0})] * 2 + [None] * 14
    c = case(random, player, 6, home, start_units, [1, 1] + [0] * 14, random_table(random, 6, [0] * 8))
    c['note'] = 'first member in a populated own territory: unowned reached ones draw'
    yield c
    home[1]['population'] = 0
    c = case(random, player, 6, home, start_units, [1, 1] + [0] * 14, random_table(random, 6, [0] * 8))
    c['note'] = 'first member in an empty own territory: no draw, destination 0'
    yield c
    c = case(random, player, 6, home, start_units, [1, 1] + [0] * 14, random_table(random, 6, [0] * 8), owner_word=player + 32)
    c['note'] = 'owner word 34: shift count 34 & 31 = 2, owner compares fail'
    yield c
    for where in (0, 7):
        units, words = random_units(random, 5, 6, density=0.7)
        c = case(random, 5, 6, random_territories(random, 5, 6), units, words, random_table(random, 6), where=where)
        c['note'] = 'the task force itself at index %d of player 5' % where
        yield c
    for _ in range(runs):
        player = random.randrange(7)
        count = random.choice([random.randrange(1, 12), random.randrange(1, 12), random.randrange(12, 30)])
        units, words = random_units(random, player, count, density=random.choice([0.1, 0.5, 0.9]))
        yield case(random, player, count, random_territories(random, player, count, reach=random.choice([0.2, 0.6, 1.0])),
                   units, words, random_table(random, count), where=random.choice([None, None, None, random.randrange(8)]),
                   pad=random.randrange(0, 0x60, 0x10))
