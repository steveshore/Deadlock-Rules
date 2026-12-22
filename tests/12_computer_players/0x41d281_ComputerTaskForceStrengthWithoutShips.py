# Formula of 0x41d281 ComputerTaskForceStrengthWithoutShips, from
# rewrite\pseudocode\12_computer_players\0x41d281_ComputerTaskForceStrengthWithoutShips.md
# Stubbed on both sides, answers built from their arguments: StrengthOfMapUnit 0x4239ff (119 bytes, four
# callees) from the unit address, StrengthOfNewUnitOfType 0x423a76 (it builds a unit and calls 0x4239ff) from
# the player and the unit type. The memset 0x45f34c of the 92-byte local buffer (never read) only writes the
# stack, so the formula leaves it out.
# Argument 2 may be a Python list [value] when a calling formula passes its own local (the exe's stack slot).
ADDRESS = 0x41d281
KEEP = 24
MOVE_TYPE = 0x498551            # unit table byte 17 (1 ground, 2 sea, 3 air), 24-byte records
WANTED_TYPES = 0x476b08         # u32 unit type per wanted class


def strength_of_map_unit(arguments):
    return ((arguments[0] >> 2) * 2654435761 >> 13) % 400 + 1


def strength_of_new_unit(arguments):
    return ((arguments[0] & 0xff) * 37 + (arguments[1] & 0xff) * 11) % 300 + 10


STUBS = {0x4239ff: strength_of_map_unit, 0x423a76: strength_of_new_unit}


def store(m, out, value):
    if isinstance(out, list):
        out[0] = i32(value)
    else:
        m.set_u32(out, value)


def formula(m, task_force, wanted_strength_out):
    member_strength = 0                                                      # 0x41d28d
    wanted_strength = 0                                                      # 0x41d28f-0x41d291
    # 0x41d294-0x41d2a1 memset of local_0x60 (0x5c bytes): stack only, never read
    slot = 0                                                                 # 0x41d2a4
    while True:
        member = m.u32(task_force + 0x44 + slot * 4)                         # 0x41d2a6-0x41d2ab
        if member != 0 and m.i8(u32(MOVE_TYPE + m.i8(member + 0x6) * 24)) != 2:   # 0x41d2ad-0x41d2c3
            member_strength = i32(member_strength + m.call(0x4239ff, member, site=0x41d2c9))   # 0x41d2c5-0x41d2ce
        elif m.i16(task_force + 0x24 + slot * 2) < 0:                        # 0x41d2d2-0x41d2d8
            wanted_type = m.u32(u32(WANTED_TYPES + (0 - m.i16(task_force + 0x24 + slot * 2)) * 4))   # 0x41d2da-0x41d2e1
            if m.i8(u32(MOVE_TYPE + wanted_type * 24)) != 2:                 # 0x41d2e8-0x41d2f6
                wanted_strength = i32(wanted_strength + m.call(
                    0x423a76, m.i16(task_force + 0xa),
                    m.u32(u32(WANTED_TYPES + (0 - m.i16(task_force + 0x24 + slot * 2)) * 4)), site=0x41d30b))   # 0x41d2f8-0x41d310
        slot = slot + 1                                                      # 0x41d313
        if not slot < 16:                                                    # 0x41d314-0x41d317
            break
    store(m, wanted_strength_out, wanted_strength)                           # 0x41d319-0x41d31f
    return member_strength                                                   # 0x41d321


def make_case(random, player, members):
    """members: [(slot, word, unit type or None for no pointer)]"""
    fields = [[0xa, 'i16', player]]
    records = {}
    for slot, word, unit_type in members:
        fields.append([0x24 + 2 * slot, 'i16', word])
        if unit_type is not None:
            name = 'unit%d' % slot
            records[name] = {'size': 0x5c, 'fields': [[0x6, 'i8', unit_type]]}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    records = dict([('task_force', {'size': 0x84, 'fields': fields}), ('out', {'size': 4})] + list(records.items()))
    return {'arguments': {'task_force': {'record': 'task_force'}, 'wanted_strength': {'record': 'out'}},
            'records': records}


def cases(random, runs):
    c = make_case(random, 2, [])
    c['note'] = 'an empty task force: 0 and 0'
    yield c
    c = make_case(random, 2, [(0, 4, 12), (1, -4, None), (2, -1, None), (3, -3, None)])
    c['note'] = 'a ship member and wanted classes 4 (type 13, sea), 1 (ground) and 3 (air)'
    yield c
    c = make_case(random, 5, [(0, -1, 12), (1, 0, 1), (15, 9, 9)])
    c['note'] = 'a ship pointer in a wanted slot: the word counts'
    yield c
    c = make_case(random, -1, [(4, -2, None)])
    c['note'] = 'player -1'
    yield c
    for _ in range(runs):
        members = []
        for s in random.sample(range(16), random.randrange(0, 10)):
            word = random.choice([random.randrange(1, 400), -random.randrange(1, 10), 0])
            members.append((s, word, None if word <= 0 and random.random() < 0.7 else
                            random.choice([1, 5, 9, 12, 13, 14, 23, random.randrange(30)])))
        yield make_case(random, random.randrange(7), members)
