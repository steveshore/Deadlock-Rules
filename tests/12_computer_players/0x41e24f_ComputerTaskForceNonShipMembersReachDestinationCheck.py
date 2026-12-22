# Formula of 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck, from
# rewrite\pseudocode\12_computer_players\0x41e24f_ComputerTaskForceNonShipMembersReachDestinationCheck.md
# UnitCanMoveToTerritory 0x41e1c4 (139 bytes, a route search 0x422f9c under it) is stubbed on both sides:
# its answer is built from its two arguments (unit, destination), 0 for about one pair in four, the same
# answer as in the 0x41c4b0 and 0x4505c0 files.
ADDRESS = 0x41e24f
KEEP = 24
MOVE_TYPE = 0x498551            # unit table byte 17, 24-byte records


def can_move_answer(arguments):
    """Stub of UnitCanMoveToTerritory 0x41e1c4(unit, destination): 1 or 0 from the two addresses."""
    unit, destination = arguments[0], arguments[1]
    return 0 if ((unit >> 4) * 3 + destination // 0x6ce) % 4 == 0 else 1


STUBS = {0x41e1c4: can_move_answer}


def formula(m, task_force):
    if m.u32(task_force + 0x10) == 0:                                        # 0x41e257-0x41e25b
        return 0                                                             # 0x41e2a0
    slot = 0                                                                 # 0x41e25d
    while True:
        if m.i16(task_force + 0x24 + slot * 2) > 0:                          # 0x41e25f-0x41e265
            unit = m.u32(task_force + 0x44 + slot * 4)                       # 0x41e267
            if m.i8(u32(MOVE_TYPE + m.i8(unit + 0x6) * 24)) != 2:            # 0x41e26b-0x41e27d
                if m.call(0x41e1c4, unit, m.u32(task_force + 0x10), site=0x41e28a) == 0:   # 0x41e27f-0x41e291
                    return 0
        slot = slot + 1                                                      # 0x41e293
        if not slot < 16:                                                    # 0x41e294-0x41e297
            break
    return 1                                                                 # 0x41e299-0x41e29e


def make_case(random, destination, members):
    """members: [(slot, word, unit type)]; each unit a record of its own."""
    fields = [[0x10, 'u32', destination]]
    records = {}
    for slot, word, unit_type in members:
        name = 'unit%d' % slot
        records[name] = {'size': 0x5c, 'fields': [[0x6, 'i8', unit_type]]}
        fields.append([0x24 + 2 * slot, 'i16', word])
        fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    return {'arguments': {'task_force': {'record': 'task_force'}},
            'records': dict([('task_force', {'size': 0x84, 'fields': fields})] + list(records.items()))}


def cases(random, runs):
    c = make_case(random, 0, [(0, 5, 1)])
    c['note'] = 'no destination: 0'
    yield c
    c = make_case(random, 0x4f241e + 5 * 0x6ce, [])
    c['note'] = 'no member: 1'
    yield c
    c = make_case(random, 0x4f241e + 5 * 0x6ce, [(0, 5, 12), (3, 7, 13), (15, 1, 14)])
    c['note'] = 'only ships (move type 2): 1'
    yield c
    c = make_case(random, 0x4f241e + 5 * 0x6ce, [(0, -3, 1), (1, 0, 1)])
    c['note'] = 'member words -3 and 0 are not members'
    yield c
    for _ in range(runs):
        members = [(s, random.choice([random.randrange(1, 400), -random.randrange(1, 10), 0]),
                    random.choice([1, 5, 9, 12, 13, 23, random.randrange(30)]))
                   for s in random.sample(range(16), random.randrange(0, 8))]
        yield make_case(random, random.choice([0, 0x4f241e + random.randrange(112) * 0x6ce,
                                               0x4f241e + random.randrange(112) * 0x6ce]), members)
