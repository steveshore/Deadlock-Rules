# Formula of 0x41d0d0 ComputerTaskForceFirstMemberFind, from
# rewrite\pseudocode\12_computer_players\0x41d0d0_ComputerTaskForceFirstMemberFind.md
ADDRESS = 0x41d0d0
KEEP = 20


def formula(m, task_force):
    slot = 0                                                                 # 0x41d0d6
    while True:
        if m.u32(task_force + 0x44 + slot * 4) != 0:                         # 0x41d0d8-0x41d0dd
            return m.u32(task_force + 0x44 + slot * 4)                       # 0x41d0df-0x41d0e3
        slot = slot + 1                                                      # 0x41d0e5
        if not slot < 16:                                                    # 0x41d0e6-0x41d0e9
            break
    return 0                                                                 # 0x41d0eb


def case(pointers):
    fields = [[0x44 + 4 * k, 'u32', p] for k, p in enumerate(pointers) if p]
    return {'arguments': {'task_force': {'record': 'task_force'}},
            'records': {'task_force': {'size': 0x84, 'fields': fields}}}


def cases(random, runs):
    c = case([0] * 16)
    c['note'] = 'no member: 0'
    yield c
    c = case([0] * 15 + [0x20001234])
    c['note'] = 'only slot 15'
    yield c
    c = case([0xffffffff] + [5] * 15)
    c['note'] = 'slot 0, pointer 0xffffffff'
    yield c
    for _ in range(runs):
        yield case([random.choice([0, 0, 0, random.getrandbits(32)]) for _ in range(16)])
