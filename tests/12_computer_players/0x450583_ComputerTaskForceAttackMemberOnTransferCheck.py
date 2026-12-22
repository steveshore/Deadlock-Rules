# Formula of 0x450583 ComputerTaskForceAttackMemberOnTransferCheck, from
# rewrite\pseudocode\12_computer_players\0x450583_ComputerTaskForceAttackMemberOnTransferCheck.md
ADDRESS = 0x450583
KEEP = 20


def formula(m, task_force):
    slot = 0                                                                 # 0x450589
    while True:
        if m.i16(task_force + 0x24 + slot * 2) > 0:                          # 0x45058b-0x450591
            mission = m.i8(m.u32(task_force + 0x44 + slot * 4) + 0x25)       # 0x450593-0x4505a4
            if mission >= 13 and mission <= 19:                              # 0x45059b-0x4505ab
                return 1                                                     # 0x4505ad-0x4505b2
        slot = slot + 1                                                      # 0x4505b4
        if not slot < 16:                                                    # 0x4505b5-0x4505b8
            break
    return 0                                                                 # 0x4505ba


def make_case(members):
    """members: [(slot, word, mission or None for no pointer)]"""
    fields, records = [], {}
    for slot, word, mission in members:
        fields.append([0x24 + 2 * slot, 'i16', word])
        if mission is not None:
            name = 'unit%d' % slot
            records[name] = {'size': 0x5c, 'fields': [[0x25, 'i8', mission]]}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    return {'arguments': {'task_force': {'record': 'task_force'}},
            'records': dict([('task_force', {'size': 0x84, 'fields': fields})] + list(records.items()))}


def cases(random, runs):
    for mission in (12, 13, 19, 20, -1, 0):
        c = make_case([(3, 5, mission)])
        c['note'] = 'one member on mission %d' % mission
        yield c
    c = make_case([(0, -5, 15), (1, 0, 15)])
    c['note'] = 'Transfer only in wanted and empty slots: 0'
    yield c
    for _ in range(runs):
        members = []
        for s in random.sample(range(16), random.randrange(0, 8)):
            word = random.choice([random.randrange(1, 400), random.randrange(1, 400), -random.randrange(1, 10), 0])
            members.append((s, word, random.choice([0, 0, 1, 12, 13, 16, 19, 20, random.randrange(-128, 128)])
                            if word > 0 or random.random() < 0.3 else None))
        yield make_case(members)
