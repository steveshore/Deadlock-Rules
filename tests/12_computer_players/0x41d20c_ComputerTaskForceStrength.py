# Formula of 0x41d20c ComputerTaskForceStrength, from
# rewrite\pseudocode\12_computer_players\0x41d20c_ComputerTaskForceStrength.md
# Stubbed on both sides, answers built from their arguments (the same as in 0x41d281): StrengthOfMapUnit
# 0x4239ff from the unit address, StrengthOfNewUnitOfType 0x423a76 from the player and the unit type.
# The memset 0x45f34c of the 0x5c-byte local record (never read) only writes the stack and is left out.
# Argument 2 may be a Python list [value] when a calling formula passes its own local (the exe's stack slot).
ADDRESS = 0x41d20c
KEEP = 24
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
    member_strength = 0                                                      # 0x41d218
    wanted_strength = 0                                                      # 0x41d21a-0x41d21c
    # 0x41d21f-0x41d22c memset of local_0x60 (0x5c bytes): stack only, never read
    slot = 0                                                                 # 0x41d22f
    while True:
        if m.u32(task_force + 0x44 + slot * 4) != 0:                         # 0x41d231-0x41d236
            member_strength = i32(member_strength + m.call(0x4239ff, m.u32(task_force + 0x44 + slot * 4),
                                                           site=0x41d23e))   # 0x41d238-0x41d243
        elif m.i16(task_force + 0x24 + slot * 2) < 0:                        # 0x41d245-0x41d24b
            wanted_class = 0 - m.i16(task_force + 0x24 + slot * 2)           # 0x41d24d-0x41d252
            wanted_strength = i32(wanted_strength + m.call(0x423a76, m.i16(task_force + 0xa),
                                                           m.u32(u32(WANTED_TYPES + wanted_class * 4)),
                                                           site=0x41d260))   # 0x41d254-0x41d265
        slot = slot + 1                                                      # 0x41d268
        if not slot < 16:                                                    # 0x41d269-0x41d26c
            break
    store(m, wanted_strength_out, wanted_strength)                           # 0x41d26e-0x41d274
    return member_strength                                                   # 0x41d276


def make_case(random, player, members):
    """members: [(slot, word, has a unit pointer)]"""
    fields = [[0xa, 'i16', player]]
    records = {}
    for slot, word, has_unit in members:
        fields.append([0x24 + 2 * slot, 'i16', word])
        if has_unit:
            name = 'unit%d' % slot
            records[name] = {'size': 0x5c, 'fields': [[0x6, 'i8', random.randrange(30)]]}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    records = dict([('task_force', {'size': 0x84, 'fields': fields}), ('out', {'size': 4})] + list(records.items()))
    return {'arguments': {'task_force': {'record': 'task_force'}, 'wanted_strength_out': {'record': 'out'}},
            'records': records}


def cases(random, runs):
    c = make_case(random, 2, [])
    c['note'] = 'an empty task force: 0 and 0'
    yield c
    c = make_case(random, 3, [(0, 4, True), (1, -4, False), (2, -9, False), (3, -1, True)])
    c['note'] = 'members, wanted classes 4 and 9, a pointer in a wanted slot (the pointer counts)'
    yield c
    c = make_case(random, -1, [(15, -2, False)])
    c['note'] = 'player -1, slot 15'
    yield c
    for _ in range(runs):
        members = []
        for s in random.sample(range(16), random.randrange(0, 10)):
            word = random.choice([random.randrange(1, 400), -random.randrange(1, 10), 0])
            members.append((s, word, word > 0 or random.random() < 0.2))
        yield make_case(random, random.randrange(7), members)
