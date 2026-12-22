# Formula of 0x41c4b0 ComputerTaskForceMembersMove, from
# rewrite\pseudocode\12_computer_players\0x41c4b0_ComputerTaskForceMembersMove.md
# Stubbed on both sides (calls and arguments logged and compared, answers built from the arguments):
# - UnitCanMoveToTerritory 0x41e1c4 (it runs the recursive route search 0x422f9c): can_move_answer;
# - UnitMoveTowardDestination 0x412293 (411 bytes, many callees): move_answer;
# - ComputerPlayerAircraftRefuelSiteRequest 0x41bccf (710 bytes): answers nothing.
ADDRESS = 0x41c4b0
KEEP = 24
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x5c
TERRITORIES = 0x4f241e
PLAYER_TYPE = 0x4ed50d          # player records + 1, 0x25e bytes each


def can_move_answer(arguments):
    """Stub of UnitCanMoveToTerritory 0x41e1c4(unit, destination): 1 or 0 from the two addresses."""
    unit, destination = arguments[0], arguments[1]
    return 0 if ((unit >> 4) * 3 + destination // 0x6ce) % 4 == 0 else 1


def move_answer(arguments):
    """Stub of UnitMoveTowardDestination 0x412293(unit, destination, route mode): 1 moved or 0."""
    unit, destination, route_mode = arguments[0], arguments[1], arguments[2]
    return 0 if ((unit >> 4) + destination // 0x6ce + route_mode) % 3 == 0 else 1


STUBS = {0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None}


def formula(m, task_force, route_flag, filter_mode):
    if m.u32(task_force + 0x10) != 0:                                        # 0x41c4b9-0x41c4bd
        slot = 0                                                             # 0x41c4c3
        while True:
            unit = m.u32(task_force + 0x44 + slot * 4)                       # 0x41c4c5
            if unit != 0:                                                    # 0x41c4c9-0x41c4cb
                if (m.u32(unit + 0x48) != 0 and m.i8(unit + 0x7) != 4
                        and m.i8(u32(PLAYER_TYPE + m.i8(unit + 0x8) * 0x25e)) >= 3):     # 0x41c4d1-0x41c4f5
                    can_move = 1 if m.call(0x41e1c4, unit, m.u32(task_force + 0x10), site=0x41c4fb) != 0 else 0
                else:
                    can_move = 1                                             # 0x41c508
                mode = filter_mode                                           # 0x41c50d
                if (mode == 0 or (mode == 1 and m.i8(unit + 0x7) in (4, 5, 3))
                        or (mode == 2 and m.i8(unit + 0x7) not in (4, 5, 3))):  # 0x41c511-0x41c553
                    if can_move != 0:                                        # 0x41c555-0x41c557
                        flag = 1 if route_flag == 1 else 0                   # 0x41c559-0x41c560
                        moved = m.call(0x412293, unit, m.u32(task_force + 0x10), flag, site=0x41c568)
                        if (moved == 0 and m.i8(unit + 0x7) == 3
                                and m.i8(u32(PLAYER_TYPE + m.i8(unit + 0x8) * 0x25e)) >= 3):   # 0x41c56d-0x41c58f
                            m.call(0x41bccf, m.i8(unit + 0x8), m.u32(unit + 0x40), m.u32(task_force + 0x10),
                                   m.i8(unit + 0x6), site=0x41c5a1)          # 0x41c591-0x41c5a1
            slot = slot + 1                                                  # 0x41c5a6
            if not slot < 16:                                                # 0x41c5a7-0x41c5aa
                break
    return None


def unit_fields(random, unit_class=None, owner=None, carried=None):
    return [[0x6, 'i8', random.randrange(32)],
            [0x7, 'i8', random.choice([0, 1, 2, 3, 3, 4, 5, 6]) if unit_class is None else unit_class],
            [0x8, 'i8', random.randrange(7) if owner is None else owner],
            [0x40, 'u32', TERRITORIES + random.randrange(1, 80) * 0x6ce],
            [0x48, 'u32', (random.choice([0, 0, 0x20100000]) if carried is None else carried)]]


def case(random, destination, units, route_flag=0, filter_mode=0, player_types=None, unit_records=None, pad=0):
    fields = [[0x10, 'u32', destination]]
    records = {'task_force': {'size': TASK_FORCE_SIZE, 'fields': fields}}
    if pad:
        records['pad'] = {'size': pad, 'fields': []}
    for slot in range(16):
        if units[slot] is not None:
            name = 'unit%d' % units[slot]
            if name not in records:
                records[name] = {'size': UNIT_SIZE,
                                 'fields': (unit_records or {}).get(units[slot]) or unit_fields(random)}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    player_types = player_types or [random.choice([0, 1, 2, 3, 3, 4]) for _ in range(7)]
    globals_ = [[PLAYER_TYPE + p * 0x25e, 'i8', player_types[p]] for p in range(7)]
    return {'arguments': {'task_force': {'record': 'task_force'}, 'route_flag': route_flag, 'filter_mode': filter_mode},
            'records': records, 'globals': globals_}


def territory(n):
    return TERRITORIES + n * 0x6ce


def cases(random, runs):
    all_units = list(range(16))
    c = case(random, 0, all_units)
    c['note'] = 'no destination: nothing moves'
    yield c
    c = case(random, territory(4), [None] * 16)
    c['note'] = 'no member'
    yield c
    for mode in (0, 1, 2, 3, -1):
        for flag in (0, 1, 2, -1):
            c = case(random, territory(6), all_units, route_flag=flag, filter_mode=mode)
            c['note'] = 'filter mode %d, route flag %d' % (mode, flag)
            yield c
    for unit_class in (3, 4, 5, 1):
        records = {u: unit_fields(random, unit_class=unit_class, carried=0x20100000) for u in all_units}
        c = case(random, territory(9), all_units, unit_records=records, player_types=[3] * 7)
        c['note'] = 'class %d, every unit carried, computer colonies' % unit_class
        yield c
        records = {u: unit_fields(random, unit_class=unit_class, carried=0) for u in all_units}
        c = case(random, territory(9), all_units, unit_records=records, player_types=[0] * 7)
        c['note'] = 'class %d, no unit carried, human colonies' % unit_class
        yield c
    records = {u: unit_fields(random, unit_class=3, owner=-1, carried=0x20100000) for u in all_units}
    c = case(random, territory(2), all_units, unit_records=records)
    c['note'] = 'aircraft of owner -1 (the player record before player 0)'
    yield c
    for _ in range(runs):
        units = [random.randrange(16) if random.random() < 0.6 else None for _ in range(16)]
        yield case(random, random.choice([0, territory(random.randrange(1, 80)), territory(random.randrange(1, 80))]),
                   units, route_flag=random.choice([0, 1, 1, random.randrange(-2, 4)]),
                   filter_mode=random.choice([0, 0, 1, 2, random.randrange(-2, 5)]), pad=random.randrange(0, 0x60, 0x10))
