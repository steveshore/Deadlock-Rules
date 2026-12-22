# Formula of 0x450ccc ComputerTaskForceSuicideAction, from
# rewrite\pseudocode\12_computer_players\0x450ccc_ComputerTaskForceSuicideAction.md
# Run as the exe's own code and as their formula files: FirstGeneratorNext 0x440696,
# ComputerTaskForceAttackCommittedBattleOrdersSet 0x450634 (with 0x450353 and 0x422ff1),
# ComputerTaskForceStrike 0x4505c0 (with 0x41e24f and 0x41c4b0).
# Stubbed on both sides (calls and arguments logged and compared, answers built from the arguments):
# - ComputerTaskForceAttackTargetChoose 0x4506ff (810 bytes, many callees): target_answer; its second
#   argument is the address of a stack local (ANY);
# - SendUnitOrdersAndName 0x4463e1 (a send routine): answers nothing;
# - UnitCanMoveToTerritory 0x41e1c4 (can_move_answer), UnitMoveTowardDestination 0x412293 (move_answer),
#   ComputerPlayerAircraftRefuelSiteRequest 0x41bccf (answers nothing).
ADDRESS = 0x450ccc
KEEP = 20
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x5c
TASK_FORCES = 0x4b6904
TERRITORIES = 0x4f241e
PLAYER_TYPE = 0x4ed50d
PLAYER_RACE = 0x4ed50e
BERSERK_SWITCH = 0x4b877a
JUGGERNAUT_SWITCH = 0x4b8788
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


def target_answer(arguments):
    """Stub of ComputerTaskForceAttackTargetChoose 0x4506ff(task force, out): a territory or 0 from the
    task force's address."""
    key = arguments[0] >> 2
    return 0 if key % 4 == 0 else TERRITORIES + (key % 9 + 1) * 0x6ce


STUBS = {0x4506ff: target_answer, 0x4463e1: None, 0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None}


def formula(m, task_force):
    m.set_u32(task_force + 0x14, m.i32(task_force + 0x14) - 1)               # 0x450cd4
    if m.i32(task_force + 0x14) >= 0:                                        # 0x450cd7
        draw = m.call(0x440696, site=0x450cd9)                               # 0x450cd9
        if (draw & 3) == 0:                                                  # 0x450cde-0x450ce0
            target = m.call(0x4506ff, task_force, ANY, site=0x450ce7)        # 0x450ce2-0x450ce7
            m.set_u32(task_force + 0x10, target)                             # 0x450cec-0x450cef
    else:
        m.call(0x450634, task_force, site=0x450cf2)                          # 0x450cf1-0x450cf2
        m.call(0x4505c0, task_force, 0, site=0x450cfa)                       # 0x450cf7-0x450cfa
    return None                                                              # 0x450cff-0x450d02


def unit_fields(random, player):
    return [[0x6, 'i8', random.randrange(32)],
            [0x7, 'i8', random.choice([0, 1, 1, 1, 2, 3, 4, 5])],
            [0x8, 'i8', player],
            [0x24, 'u8', random.randrange(4)],
            [0x25, 'i8', random.choice([0, 0, 1, 4, 6, 7, 13, 16, 19, 20])],
            [0x26, 'u8', random.randrange(256)],
            [0x40, 'u32', TERRITORIES + random.randrange(1, 80) * 0x6ce],
            [0x48, 'u32', random.choice([0, 0, 0x20100000])]]


def case(random, countdown, words, units, player=2, where=None, pad=0, lock=-1, flags=0):
    """where: None for a record in the heap (after `pad` bytes), else its index in the player's table."""
    fields = [[0x0, 'u32', 14], [0x8, 'i16', random.choice([-1, random.randrange(7)])], [0xa, 'i16', player],
              [0x10, 'u32', random.choice([0, TERRITORIES + random.randrange(1, 80) * 0x6ce])],
              [0x14, 'i32', countdown], [0x18, 'u32', random.choice([0, 1])]]
    records = {}
    if pad:
        records['pad'] = {'size': pad, 'fields': []}
    for slot in range(16):
        fields.append([0x24 + 2 * slot, 'i16', words[slot]])
        if units[slot] is not None:
            name = 'unit%d' % units[slot]
            if name not in records:
                records[name] = {'size': UNIT_SIZE, 'fields': unit_fields(random, player)}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    globals_ = []
    for p in range(7):
        globals_ += [[PLAYER_TYPE + p * 0x25e, 'i8', random.choice([0, 3, 3, 4])],
                     [PLAYER_RACE + p * 0x25e, 'i8', random.randrange(7)],
                     [BERSERK_SWITCH + 2 * p, 'u16', random.choice([0, 1])],
                     [JUGGERNAUT_SWITCH + 2 * p, 'u16', random.choice([0, 0, 1])],
                     [CITY_CENTER_COUNTS + 4 * p, 'i32', random.randrange(0, 16)]]
    globals_ += [[STRIKE_LOCK, 'i8', lock], [COMPUTER_FLAGS, 'u8', flags], [VICTORY_TARGET, 'i32', 15]]
    if where is None:
        records['task_force'] = {'size': TASK_FORCE_SIZE, 'fields': fields}
        argument = {'record': 'task_force'}
    else:
        argument = TASK_FORCES + player * 0x420 + where * 0x84
        globals_ += [[argument + f[0], f[1], f[2]] for f in fields]
    return {'arguments': {'task_force': argument}, 'records': records, 'globals': globals_,
            'first_seed': random.getrandbits(32)}


def members(random):
    units = [random.randrange(16) if random.random() < 0.6 else None for _ in range(16)]
    words = [random.randrange(1, 400) if (u is not None and random.random() < 0.9) else
             random.choice([0, -random.randrange(1, 11)]) for u in units]
    return words, units


def cases(random, runs):
    for countdown in (0, 1, 2, -1, -5, 0x7fffffff, -0x80000000, -0x7fffffff):
        words, units = members(random)
        c = case(random, countdown, words, units)
        c['note'] = 'countdown %d before the call' % countdown
        yield c
    for where in range(8):
        c = case(random, 3, [0] * 16, [None] * 16, player=where % 7, where=where)
        c['note'] = 'countdown 3, the record at index %d of player %d (the target stub answers by address)' % (where, where % 7)
        yield c
    for lock, flags in ((-1, 0), (-1, 0x40), (3, 0), (2, 0x40)):
        words, units = members(random)
        c = case(random, 0, words, units, lock=lock, flags=flags)
        c['note'] = 'countdown 0: strikes, lock %d, flags 0x%x' % (lock, flags)
        yield c
    c = case(random, 0, [0] * 16, [None] * 16)
    c['note'] = 'countdown 0, no member'
    yield c
    for _ in range(runs):
        words, units = members(random)
        yield case(random, random.choice([0, 0, 1, 2, random.randrange(-3, 12)]), words, units,
                   player=random.randrange(7), where=random.choice([None, None, random.randrange(8)]),
                   pad=random.randrange(0, 0x60, 0x10), lock=random.choice([-1, -1, random.randrange(7)]),
                   flags=random.choice([0, 0x40]))
