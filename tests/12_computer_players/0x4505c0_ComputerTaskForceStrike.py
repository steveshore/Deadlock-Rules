# Formula of 0x4505c0 ComputerTaskForceStrike, from
# rewrite\pseudocode\12_computer_players\0x4505c0_ComputerTaskForceStrike.md
# ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f and ComputerTaskForceMembersMove 0x41c4b0
# run as the exe's own code and as their formula files. Their large callees are stubbed on both sides
# (calls and arguments logged and compared, answers built from the arguments):
# UnitCanMoveToTerritory 0x41e1c4 (can_move_answer), UnitMoveTowardDestination 0x412293 (move_answer),
# ComputerPlayerAircraftRefuelSiteRequest 0x41bccf (answers nothing).
ADDRESS = 0x4505c0
KEEP = 24
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x5c
TERRITORIES = 0x4f241e
PLAYER_TYPE = 0x4ed50d
STRIKE_LOCK = 0x57e4a8
COMPUTER_FLAGS = 0x47fb5c
CITY_CENTER_COUNTS = 0x57e854
VICTORY_TARGET = 0x57e870


def can_move_answer(arguments):
    """Stub of UnitCanMoveToTerritory 0x41e1c4(unit, destination): 1 or 0 from the two addresses."""
    unit, destination = arguments[0], arguments[1]
    return 0 if ((unit >> 4) * 3 + destination // 0x6ce) % 4 == 0 else 1


def move_answer(arguments):
    """Stub of UnitMoveTowardDestination 0x412293(unit, destination, route mode): 1 moved or 0."""
    unit, destination, route_mode = arguments[0], arguments[1], arguments[2]
    return 0 if ((unit >> 4) + destination // 0x6ce + route_mode) % 3 == 0 else 1


STUBS = {0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None}


def formula(m, task_force, route_flag):
    if m.u32(task_force + 0x10) == 0:                                        # 0x4505c7-0x4505cb
        return None
    if m.call(0x41e24f, task_force, site=0x4505ce) != 0 and m.i8(STRIKE_LOCK) + 1 == 0:   # 0x4505cd-0x4505df
        m.set_u32(task_force + 0x18, 1)                                      # 0x4505e1
        m.call(0x41c4b0, task_force, 0, 0, site=0x4505ed)                    # 0x4505e8-0x4505ed
        if (m.u8(COMPUTER_FLAGS) & 0x40) == 0:                               # 0x4505f2-0x4505f9
            if m.i16(task_force + 0x8) < 0:                                  # 0x4505fb-0x450600
                return None
            if m.i32(u32(CITY_CENTER_COUNTS + 4 * m.i16(task_force + 0x8))) < i32(m.i32(VICTORY_TARGET) - 2):   # 0x450602-0x450618
                return None
        m.set_u8(STRIKE_LOCK, m.u8(task_force + 0xa))                        # 0x45061a-0x45061d
        return None                                                          # 0x450622
    m.call(0x41c4b0, task_force, route_flag, 0, site=0x45062a)               # 0x450624-0x45062a
    return None


def unit_fields(random):
    return [[0x6, 'i8', random.randrange(32)],
            [0x7, 'i8', random.choice([0, 1, 2, 3, 3, 4, 5, 6])],
            [0x8, 'i8', random.randrange(7)],
            [0x40, 'u32', TERRITORIES + random.randrange(1, 80) * 0x6ce],
            [0x48, 'u32', random.choice([0, 0, 0x20100000])]]


def case(random, destination, words, units, enemy=1, player=2, lock=-1, flags=0, counts=None, target=15,
         route_flag=0, pad=0):
    fields = [[0x8, 'i16', enemy], [0xa, 'i16', player], [0x10, 'u32', destination],
              [0x18, 'u32', random.choice([0, 0, 1, random.getrandbits(32)])]]
    records = {'task_force': {'size': TASK_FORCE_SIZE, 'fields': fields}}
    if pad:
        records['pad'] = {'size': pad, 'fields': []}
    for slot in range(16):
        fields.append([0x24 + 2 * slot, 'i16', words[slot]])
        if units[slot] is not None:
            name = 'unit%d' % units[slot]
            if name not in records:
                records[name] = {'size': UNIT_SIZE, 'fields': unit_fields(random)}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    counts = counts or [random.randrange(0, 20) for _ in range(7)]
    globals_ = [[PLAYER_TYPE + p * 0x25e, 'i8', random.choice([0, 1, 3, 3, 4])] for p in range(7)]
    globals_ += [[STRIKE_LOCK, 'i8', lock], [COMPUTER_FLAGS, 'u8', flags], [VICTORY_TARGET, 'i32', target]]
    globals_ += [[CITY_CENTER_COUNTS + 4 * p, 'i32', counts[p]] for p in range(7)]
    return {'arguments': {'task_force': {'record': 'task_force'}, 'route_flag': route_flag},
            'records': records, 'globals': globals_}


def territory(n):
    return TERRITORIES + n * 0x6ce


def members(random):
    units = [random.randrange(16) if random.random() < 0.6 else None for _ in range(16)]
    words = [random.randrange(1, 400) if (u is not None and random.random() < 0.9) else
             random.choice([0, -random.randrange(1, 11)]) for u in units]
    return words, units


def cases(random, runs):
    none_words, none_units = [0] * 16, [None] * 16
    c = case(random, 0, none_words, none_units)
    c['note'] = 'no destination: nothing'
    yield c
    for lock in (-1, 0, 3, 6, -2):
        c = case(random, territory(4), none_words, none_units, lock=lock)
        c['note'] = 'no member (the check gives 1), strike lock %d' % lock
        yield c
    for flags in (0, 0x40, 0xbf, 0xff):
        for enemy, count, target in ((-1, 0, 15), (0, 13, 15), (0, 12, 15), (6, 20, 15), (3, 0, 2), (3, -1, 1),
                                     (2, 0x7fffffff, -0x80000000), (2, -0x80000000, -0x7fffffff)):
            counts = [0] * 7
            counts[enemy if enemy >= 0 else 0] = count
            c = case(random, territory(4), none_words, none_units, enemy=enemy, flags=flags, counts=counts, target=target)
            c['note'] = 'flags 0x%x, enemy %d with %d City Centers, target %d' % (flags, enemy, count, target)
            yield c
    for flag in (0, 1, 2, -1):
        words, units = members(random)
        c = case(random, territory(8), words, units, lock=4, route_flag=flag)
        c['note'] = 'the lock held by player 4: just moves with route flag %d' % flag
        yield c
    c = case(random, territory(8), [1] * 16, list(range(16)), player=0x1ff)
    c['note'] = 'player word 0x1ff: its low byte becomes the lock'
    yield c
    for _ in range(runs):
        words, units = members(random)
        yield case(random, random.choice([0, territory(random.randrange(1, 80)), territory(random.randrange(1, 80))]),
                   words, units, enemy=random.choice([-1, random.randrange(7), random.randrange(7)]),
                   player=random.randrange(7), lock=random.choice([-1, -1, -1, random.randrange(7)]),
                   flags=random.choice([0, 0, 0x40, random.getrandbits(8)]), target=random.choice([15, 15, random.randrange(0, 30)]),
                   route_flag=random.choice([0, 1, random.randrange(-1, 3)]), pad=random.randrange(0, 0x60, 0x10))
