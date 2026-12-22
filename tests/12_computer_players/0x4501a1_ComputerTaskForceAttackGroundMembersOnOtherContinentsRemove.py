# Formula of 0x4501a1 ComputerTaskForceAttackGroundMembersOnOtherContinentsRemove, from
# rewrite\pseudocode\12_computer_players\0x4501a1_ComputerTaskForceAttackGroundMembersOnOtherContinentsRemove.md
ADDRESS = 0x4501a1
KEEP = 24
MOVE_TYPE = 0x498551            # unit table byte 17 (1 ground, 2 sea, 3 air), 24-byte records
TERRITORIES = 0x4f241e


def formula(m, task_force):
    slot = 0                                                                 # 0x4501a8
    while True:
        if m.i16(task_force + 0x24 + slot * 2) > 0:                          # 0x4501aa-0x4501b0
            unit = m.u32(task_force + 0x44 + slot * 4)                       # 0x4501b2
            if m.i8(u32(MOVE_TYPE + m.i8(unit + 6) * 24)) == 1:              # 0x4501b6-0x4501c6
                if m.u32(task_force + 0x10) != 0:                            # 0x4501c8-0x4501cc
                    if m.u8(m.u32(unit + 0x3c) + 0x22) != m.u8(m.u32(task_force + 0x10) + 0x22):   # 0x4501ce-0x4501de
                        if m.u32(unit + 0x48) == 0:                          # 0x4501e0-0x4501e8
                            m.set_u16(unit + 0x36, 0)                        # 0x4501ea-0x4501ee
                            m.set_u32(task_force + 0x44 + slot * 4, 0)       # 0x4501f4-0x4501f6
                            m.set_u16(task_force + 0x24 + slot * 2, 0)       # 0x4501fa
        slot = slot + 1                                                      # 0x450201
        if not slot < 16:                                                    # 0x450202-0x450205
            break


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def make_case(random, destination, members, continents):
    """members: [(slot, word, unit type, territory n, carried)]; continents: {n: continent}."""
    fields = [[0x10, 'u32', territory_address(destination) if destination is not None else 0]]
    records = {}
    for slot, word, unit_type, n, carried in members:
        name = 'unit%d' % slot
        records[name] = {'size': 0x5c, 'fields': [[0x6, 'i8', unit_type], [0x3c, 'u32', territory_address(n)],
                                                  [0x48, 'u32', 0x20300000 if carried else 0],
                                                  [0x36, 'u16', random.randrange(1, 9)]]}
        fields.append([0x24 + 2 * slot, 'i16', word])
        fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    return {'arguments': {'task_force': {'record': 'task_force'}},
            'records': dict([('task_force', {'size': 0x84, 'fields': fields})] + list(records.items())),
            'globals': [[territory_address(n) + 0x22, 'u8', c] for n, c in continents.items()]}


def cases(random, runs):
    cont = {1: 0, 2: 0, 3: 1, 4: 2}
    c = make_case(random, None, [(0, 5, 1, 3, False)], cont)
    c['note'] = 'no destination: nothing'
    yield c
    c = make_case(random, 1, [(0, 5, 1, 3, False), (1, 6, 1, 2, False), (2, 7, 9, 3, False), (3, 8, 12, 4, False),
                              (4, 9, 1, 4, True), (5, -1, 1, 3, False), (15, 2, 23, 4, False)], cont)
    c['note'] = 'ground members on other continents leave (not a carried one, not air or sea, not a wanted slot)'
    yield c
    for _ in range(runs):
        members = [(s, random.choice([random.randrange(1, 400), random.randrange(1, 400), -random.randrange(1, 10), 0]),
                    random.choice([1, 2, 9, 12, 13, 23, random.randrange(30)]), random.randrange(1, 6), random.random() < 0.2)
                   for s in random.sample(range(16), random.randrange(0, 9))]
        yield make_case(random, random.choice([None, random.randrange(1, 6), random.randrange(1, 6)]), members,
                        {n: random.randrange(3) for n in range(1, 6)})
