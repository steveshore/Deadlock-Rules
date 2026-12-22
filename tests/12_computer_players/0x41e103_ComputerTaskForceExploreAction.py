# Formula of 0x41e103 ComputerTaskForceExploreAction, from
# rewrite\pseudocode\12_computer_players\0x41e103_ComputerTaskForceExploreAction.md
# FirstGeneratorNext 0x440696 and ComputerTaskForceMembersMove 0x41c4b0 run as the exe's own code and as
# their formula files. The large callees of 0x41c4b0 are stubbed on both sides (calls and arguments logged
# and compared, answers built from the arguments): UnitCanMoveToTerritory 0x41e1c4 (can_move_answer),
# UnitMoveTowardDestination 0x412293 (move_answer), ComputerPlayerAircraftRefuelSiteRequest 0x41bccf
# (answers nothing).
ADDRESS = 0x41e103
KEEP = 24
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x5c
TERRITORY_COUNT = 0x47fb68
TERRITORIES = 0x4f241e
PLAYER_TYPE = 0x4ed50d


def can_move_answer(arguments):
    """Stub of UnitCanMoveToTerritory 0x41e1c4(unit, destination): 1 or 0 from the two addresses."""
    unit, destination = arguments[0], arguments[1]
    return 0 if ((unit >> 4) * 3 + destination // 0x6ce) % 4 == 0 else 1


def move_answer(arguments):
    """Stub of UnitMoveTowardDestination 0x412293(unit, destination, route mode): 1 moved or 0."""
    unit, destination, route_mode = arguments[0], arguments[1], arguments[2]
    return 0 if ((unit >> 4) + destination // 0x6ce + route_mode) % 3 == 0 else 1


STUBS = {0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None}


def formula(m, task_force):
    draw = m.call(0x440696, site=0x41e10a)                                   # 0x41e10a
    territory_count = u32(m.i16(TERRITORY_COUNT))                            # 0x41e10f-0x41e116
    index = draw % territory_count                                           # 0x41e118-0x41e11a (unsigned)
    m.set_u32(task_force + 0x10, u32(TERRITORIES + index * 0x6ce))           # 0x41e11c-0x41e128
    m.call(0x41c4b0, task_force, 0, 0, site=0x41e130)                        # 0x41e12b-0x41e130
    return None                                                              # 0x41e135-0x41e137


def unit_fields(random):
    return [[0x6, 'i8', random.randrange(32)],
            [0x7, 'i8', random.choice([0, 1, 2, 3, 3, 4, 5, 6])],
            [0x8, 'i8', random.randrange(7)],
            [0x40, 'u32', TERRITORIES + random.randrange(1, 80) * 0x6ce],
            [0x48, 'u32', random.choice([0, 0, 0x20100000])]]


def case(random, count, units, pad=0):
    fields = [[0x0, 'u32', 2], [0xa, 'i16', random.randrange(7)],
              [0x10, 'u32', random.choice([0, TERRITORIES + random.randrange(1, 80) * 0x6ce])]]
    records = {}
    if pad:
        records['pad'] = {'size': pad, 'fields': []}
    records['task_force'] = {'size': TASK_FORCE_SIZE, 'fields': fields}
    for slot in range(16):
        if units[slot] is not None:
            name = 'unit%d' % units[slot]
            if name not in records:
                records[name] = {'size': UNIT_SIZE, 'fields': unit_fields(random)}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    globals_ = [[TERRITORY_COUNT, 'i16', count]]
    globals_ += [[PLAYER_TYPE + p * 0x25e, 'i8', random.choice([0, 1, 3, 3, 4])] for p in range(7)]
    return {'arguments': {'task_force': {'record': 'task_force'}}, 'records': records, 'globals': globals_,
            'first_seed': random.getrandbits(32)}


def some_units(random):
    return [random.randrange(16) if random.random() < 0.6 else None for _ in range(16)]


def cases(random, runs):
    c = case(random, 0, [None] * 16)
    c['note'] = 'territory count 0: division by zero'
    yield c
    for count in (1, 2, 3, 50, 99, 255, 256, 32767):
        c = case(random, count, some_units(random))
        c['note'] = 'territory count %d' % count
        yield c
    for count in (-1, -2, -32768):
        c = case(random, count, some_units(random))
        c['note'] = 'territory count %d: read signed, divided unsigned, so the draw itself is the index' % count
        yield c
    c = case(random, 60, [None] * 16)
    c['note'] = 'no member: the destination is still set'
    yield c
    c = case(random, 60, list(range(16)))
    c['note'] = 'all 16 slots filled'
    yield c
    c = case(random, 60, [5] * 16)
    c['note'] = 'the same unit in every slot'
    yield c
    for _ in range(runs):
        yield case(random, random.choice([random.randrange(1, 120), random.randrange(1, 120), sx16(random.getrandbits(16))]),
                   some_units(random), pad=random.randrange(0, 0x60, 0x10))
