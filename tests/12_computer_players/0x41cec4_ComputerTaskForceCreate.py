# Formula of 0x41cec4 ComputerTaskForceCreate, from
# rewrite\pseudocode\12_computer_players\0x41cec4_ComputerTaskForceCreate.md
# ComputerTaskForceFill 0x41c2f8 (440 bytes, 8 callees) is stubbed on both sides: the call and its argument
# are logged and compared, it answers nothing (Returns none). The slot claim 0x41bf98, ComputerTaskForceEnd
# 0x41cf43 and the C runtime memset 0x45f34c run as the exe's own code and as their formula files.
ADDRESS = 0x41cec4
KEEP = 30
STUBS = {0x41c2f8: None}
TASK_FORCES = 0x4b6904          # 7 players x 8 records of 0x84 bytes
UNIT_SIZE = 0x38


def formula(m, player, region, enemy, destination, kind, weight):
    slot = m.call(0x41bf98, player, weight, site=0x41ced4)                  # 0x41ced0-0x41ced4
    if slot == -1:                                                           # 0x41ced9-0x41cedc
        return 0                                                             # 0x41cf3a
    task_force = u32(TASK_FORCES + player * 0x420 + slot * 0x84)            # 0x41cede-0x41ceec
    m.call(0x45f34c, task_force, 0, 0x84, site=0x41cefa)                    # 0x41cef2-0x41ceff memset
    m.set_u16(task_force + 0x8, enemy)                                       # 0x41cf02-0x41cf06
    m.set_u32(task_force + 0x0, kind)                                        # 0x41cf0a
    m.set_u16(task_force + 0xc, region)                                      # 0x41cf0c-0x41cf10
    m.set_u32(task_force + 0x10, destination)                                # 0x41cf14-0x41cf17
    m.set_u16(task_force + 0xe, weight)                                      # 0x41cf1a-0x41cf1e
    m.set_u16(task_force + 0xa, player)                                      # 0x41cf22
    if kind != 5 and kind != 4:                                              # 0x41cf26-0x41cf2e
        m.call(0x41c2f8, task_force, site=0x41cf31)                          # ComputerTaskForceFill (stub)
    return task_force                                                        # 0x41cf36-0x41cf38


def case(random, player, region, enemy, destination, kind, weight, slot_weights, members=1):
    globals_, records = [], {}
    for slot, slot_weight in enumerate(slot_weights):
        base = TASK_FORCES + player * 0x420 + slot * 0x84
        globals_.append([base + 0x0, 'u32', random.randrange(1, 15)])
        globals_.append([base + 0xe, 'i16', slot_weight])
        globals_.append([base + 0x14, 'u32', random.getrandbits(32)])
        for k in range(members):
            name = 'unit%d_%d' % (slot, k)
            records[name] = {'size': UNIT_SIZE, 'fields': [[0x36, 'u16', slot + 1]]}
            globals_.append([base + 0x44 + 4 * random.randrange(16), 'ptr', {'record': name}])
    return {'arguments': {'player': player, 'region': region, 'enemy': enemy, 'destination': destination,
                          'kind': kind, 'weight': weight},
            'globals': globals_, 'records': records}


def cases(random, runs):
    for kind in range(1, 15):
        c = case(random, 2, 7, 3, 0x4c0000 + kind, kind, 10, [0, 5, 20, 30, 0, 0, 40, 50])
        c['note'] = 'kind %d (4 and 5 are not filled)' % kind
        yield c
    c = case(random, 0, -1, -1, 0, 3, 10, [11, 12, 13, 14, 15, 16, 17, 18])
    c['note'] = 'every slot above the weight: 0, nothing written'
    yield c
    c = case(random, 6, -1, -1, 0, 14, 10, [10] * 8)
    c['note'] = 'player 6, every slot equal to the weight: slot 0'
    yield c
    c = case(random, 1, 0x12345, -0x10001, 0xffffffff, 9, 0x18000, [0] * 8)
    c['note'] = 'region, enemy and weight above 16 bits: low words stored'
    yield c
    c = case(random, 3, 0, 0, 0, 0, -1, [0, -1, -2, -3, -2, -1, 0, 0], members=3)
    c['note'] = 'kind 0, negative weights'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        weights = [random.randrange(-2, 14) for _ in range(8)]
        yield case(random, player, random.choice([-1, random.randrange(64), i32(random.getrandbits(32))]),
                   random.choice([-1, random.randrange(7)]),
                   random.choice([0, random.getrandbits(32)]), random.randrange(0, 15),
                   random.choice([random.randrange(-1, 14), sx16(random.getrandbits(16))]),
                   weights, members=random.randrange(3))
