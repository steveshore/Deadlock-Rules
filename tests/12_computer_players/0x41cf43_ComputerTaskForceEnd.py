# Formula of 0x41cf43 ComputerTaskForceEnd, from
# rewrite\pseudocode\12_computer_players\0x41cf43_ComputerTaskForceEnd.md
# The C runtime memset 0x45f34c runs as the exe's own code; the formula writes its bytes directly (memset below).
ADDRESS = 0x41cf43
KEEP = 30
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x38


def memset(m, address, value, count):
    """The C runtime memset 0x45f34c: count bytes of value from address."""
    for k in range(count):
        m.set_u8(u32(address + k), value)


def formula(m, task_force):
    slot = 0                                                         # 0x41cf49
    while True:
        member = m.u32(u32(task_force + 0x44 + slot * 4))            # 0x41cf4b-0x41cf50
        if member != 0:
            m.set_u16(u32(member + 0x36), 0)                         # 0x41cf52-0x41cf56
        slot += 1                                                    # 0x41cf5c
        if not slot < 16:                                            # 0x41cf5d-0x41cf60
            break
    memset(m, task_force, 0, 0x84)                                   # 0x41cf62-0x41cf6f
    return None


def case(random, members, unit_count=16):
    """members: 16 entries, None for an empty slot, else the number of a unit record."""
    records = {'task_force': {'size': TASK_FORCE_SIZE, 'fields': [
        [0x0, 'bytes', ''.join('%02x' % random.randrange(256) for _ in range(0x44))]]}}
    fields = records['task_force']['fields']
    for k in range(unit_count):
        records['unit%d' % k] = {'size': UNIT_SIZE, 'fields': [[0x34, 'u32', random.getrandbits(32)],
                                                               [0x36, 'u16', random.randrange(1, 9)]]}
    for slot, unit in enumerate(members):
        if unit is not None:
            fields.append([0x44 + slot * 4, 'ptr', {'record': 'unit%d' % unit}])
    return {'arguments': {'task_force': {'record': 'task_force'}}, 'records': records}


def cases(random, runs):
    c = case(random, [None] * 16)
    c['note'] = 'no members'
    yield c
    c = case(random, list(range(16)))
    c['note'] = 'all 16 slots filled'
    yield c
    c = case(random, [0] + [None] * 15)
    c['note'] = 'only the first slot'
    yield c
    c = case(random, [None] * 15 + [15])
    c['note'] = 'only the last slot'
    yield c
    c = case(random, [3, 3, None, 3] + [None] * 12)
    c['note'] = 'the same unit in three slots'
    yield c
    for _ in range(runs):
        yield case(random, [random.randrange(16) if random.random() < 0.4 else None for _ in range(16)])
