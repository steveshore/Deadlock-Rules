# Formula of 0x450af4 ComputerTaskForceAttackMembersOrdersSetAndCount, from
# rewrite\pseudocode\12_computer_players\0x450af4_ComputerTaskForceAttackMembersOrdersSetAndCount.md
# Stubbed on both sides (calls and arguments compared, they answer nothing): SendUnitOrdersAndName 0x4463e1
# (a send routine) and ComputerTaskForceAttackPlatformsTakeOver 0x45020c (230 bytes; it ends a Platform task
# force and adds its units, 0x41cf43 and 0x41c110).
ADDRESS = 0x450af4
KEEP = 24
STUBS = {0x4463e1: None, 0x45020c: None}


def formula(m, task_force):
    filled_slots = 0                                                         # 0x450afd
    slot = 0                                                                 # 0x450aff
    while True:
        if m.i16(task_force + 0x24 + slot * 2) > 0:                          # 0x450b01-0x450b07
            filled_slots = filled_slots + 1                                  # 0x450b09
            unit = m.u32(task_force + 0x44 + slot * 4)                       # 0x450b0a
            if m.i8(unit + 0x6) == 12:                                       # 0x450b0e-0x450b15
                carries_a_unit = 0                                           # 0x450b17
                cargo_slot = 0                                               # 0x450b19
                while True:
                    transport = m.u32(task_force + 0x44 + slot * 4)          # 0x450b1b
                    if m.u32(transport + 0x48 + cargo_slot * 4) != 0:        # 0x450b1f-0x450b26
                        carries_a_unit = 1
                    cargo_slot = cargo_slot + 1                              # 0x450b2b
                    if not cargo_slot < 3:                                   # 0x450b2c-0x450b2f
                        break
                if carries_a_unit == 0:                                      # 0x450b31-0x450b33
                    transport = m.u32(task_force + 0x44 + slot * 4)          # 0x450b35
                    m.set_u16(transport + 0x36, 0)                           # 0x450b39
                    m.set_u32(task_force + 0x44 + slot * 4, 0)               # 0x450b3f-0x450b41
                    m.set_u16(task_force + 0x24 + slot * 2, 0)               # 0x450b45-0x450b4c
            else:
                m.set_u8(m.u32(task_force + 0x44 + slot * 4) + 0x24, 0)      # 0x450b4e-0x450b52
                m.set_u8(m.u32(task_force + 0x44 + slot * 4) + 0x26, 100)    # 0x450b56-0x450b5a
                m.call(0x4463e1, m.u32(task_force + 0x44 + slot * 4), 0, site=0x450b64)   # 0x450b5e-0x450b64
        slot = slot + 1                                                      # 0x450b69
        if not slot < 16:                                                    # 0x450b6a-0x450b6d
            break
    m.call(0x45020c, task_force, site=0x450b70)                              # 0x450b6f-0x450b70
    return filled_slots                                                      # 0x450b75


def make_case(random, members):
    """members: [(slot, word, unit type, cargo [3 flags])]"""
    fields = []
    records = {}
    for slot, word, unit_type, cargo in members:
        fields.append([0x24 + 2 * slot, 'i16', word])
        if word > 0 or random.random() < 0.3:
            name = 'unit%d' % slot
            f = [[0x6, 'i8', unit_type], [0x36, 'u16', random.randrange(1, 9)], [0x24, 'u8', random.randrange(4)],
                 [0x26, 'u8', random.randrange(101)]]
            f += [[0x48 + 4 * k, 'u32', 0x20300000 + k] for k, on in enumerate(cargo) if on]
            records[name] = {'size': 0x5c, 'fields': f}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    return {'arguments': {'task_force': {'record': 'task_force'}},
            'records': dict([('task_force', {'size': 0x84, 'fields': fields})] + list(records.items()))}


def cases(random, runs):
    c = make_case(random, [])
    c['note'] = 'no member: 0'
    yield c
    c = make_case(random, [(0, 3, 12, [0, 0, 0]), (1, 4, 12, [0, 0, 1]), (2, 5, 12, [1, 0, 0]), (3, 6, 1, [0, 0, 0]),
                           (4, -4, 12, [0, 0, 0]), (15, 7, 9, [0, 0, 0])])
    c['note'] = 'an empty Sea Transport leaves, loaded ones stay, others get orders; a wanted slot is not counted'
    yield c
    for _ in range(runs):
        yield make_case(random, [(s, random.choice([random.randrange(1, 400), random.randrange(1, 400), -random.randrange(1, 10), 0]),
                                  random.choice([12, 12, 1, 5, 9, random.randrange(30)]),
                                  [random.random() < 0.3 for _ in range(3)])
                                 for s in random.sample(range(16), random.randrange(0, 12))])
