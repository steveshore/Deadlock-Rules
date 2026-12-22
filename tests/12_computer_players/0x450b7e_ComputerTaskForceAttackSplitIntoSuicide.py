# Formula of 0x450b7e ComputerTaskForceAttackSplitIntoSuicide, from
# rewrite\pseudocode\12_computer_players\0x450b7e_ComputerTaskForceAttackSplitIntoSuicide.md
# ComputerTaskForceFill 0x41c2f8 (440 bytes, 8 callees), reached through ComputerTaskForceCreate 0x41cec4,
# is stubbed on both sides: the call and its argument (the new Suicide record) are logged and compared,
# it answers nothing (Returns none). FirstGeneratorNext 0x440696, ComputerTaskForceCreate 0x41cec4, its slot
# claim 0x41bf98, ComputerTaskForceEnd 0x41cf43 and the C runtime memset 0x45f34c run as the exe's own code
# and as their formula files. The new Suicide records are therefore cleared and unfilled: the inner search
# always finds a free slot (its no-free-slot exit is not reached by these cases).
ADDRESS = 0x450b7e
KEEP = 40
STUBS = {0x41c2f8: None}
TASK_FORCES = 0x4b6904          # 7 players x 8 records of 0x84 bytes
TEMPLATES = 0x476b30            # 16 32-bit class numbers per kind
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x38


def formula(m, task_force):
    if m.u32(task_force + 0x20) == 0:                                        # 0x450b8a-0x450b8e
        draw = m.call(0x440696, site=0x450b90)                               # FirstGeneratorNext
        m.set_u32(task_force + 0x20, (draw & 7) + 3)                         # 0x450b95-0x450b9b
        return 0                                                             # 0x450b9e, 0x450cc1
    m.set_u32(task_force + 0x20, m.u32(task_force + 0x20) - 1)               # 0x450ba3
    if m.u32(task_force + 0x20) != 0:                                        # 0x450ba6
        return 0                                                             # 0x450cc1
    first_suicide = m.call(0x41cec4, m.i16(task_force + 0xa), m.i16(task_force + 0xc), m.i16(task_force + 0x8),
                           m.u32(task_force + 0x10), 14, m.i16(task_force + 0xe), site=0x450bc5)   # 0x450bac-0x450bca
    second_suicide = m.call(0x41cec4, m.i16(task_force + 0xa), m.i16(task_force + 0xc), m.i16(task_force + 0x8),
                            m.u32(task_force + 0x10), 14, m.i16(task_force + 0xe), site=0x450be6)  # 0x450bcd-0x450beb
    if first_suicide == 0 or second_suicide == 0:                            # 0x450bee-0x450bf8
        if first_suicide != 0:                                               # 0x450bfa-0x450c03
            m.call(0x41cf43, first_suicide, site=0x450c03)
        if second_suicide != 0:                                              # 0x450c08-0x450c11
            m.call(0x41cf43, second_suicide, site=0x450c11)
        return 0                                                             # 0x450c16-0x450c18
    slot = 0                                                                 # 0x450c1d
    while True:
        if slot & 1:                                                         # 0x450c25
            target = first_suicide                                           # 0x450c27-0x450c2a
        else:
            target = second_suicide                                          # 0x450c2c
        if m.u32(task_force + slot * 4 + 0x44) != 0:                         # 0x450c2f-0x450c34
            target_slot = 0                                                  # 0x450c36
            while True:
                if m.u32(target + target_slot * 4 + 0x44) == 0:              # 0x450c3d
                    m.set_u16(target + target_slot * 2 + 0x24, m.u16(task_force + slot * 2 + 0x24))   # 0x450c3f-0x450c44
                    m.set_u32(target + target_slot * 4 + 0x44, m.u32(task_force + slot * 4 + 0x44))   # 0x450c49-0x450c4d
                    player_task_forces = u32(TASK_FORCES + m.i16(task_force + 0xa) * 0x420)         # 0x450c51-0x450c5b
                    task_force_number = quotient(i32(target - player_task_forces), 0x84)            # 0x450c61-0x450c70
                    m.set_u16(m.u32(target + target_slot * 4 + 0x44) + 0x36, task_force_number + 1)  # 0x450c71-0x450c76
                    template = u32(TEMPLATES + m.u32(task_force) * 64)                               # 0x450c7a-0x450c7f
                    m.set_u16(task_force + slot * 2 + 0x24, 0 - m.u16(template + slot * 4))          # 0x450c84-0x450c8b
                    m.set_u32(task_force + slot * 4 + 0x44, 0)                                       # 0x450c90-0x450c92
                    break                                                    # 0x450c96 go to next_slot
                target_slot += 1                                             # 0x450c98
                if not target_slot < 16:                                     # 0x450c99-0x450c9c
                    break
        slot += 1                                                            # 0x450c9e
        if not slot < 16:                                                    # 0x450c9f-0x450ca2
            break
    m.set_u32(first_suicide + 0x14, 0)                                       # 0x450ca8-0x450cad
    m.set_u32(second_suicide + 0x14, 1)                                      # 0x450cb0-0x450cb3
    return 1                                                                 # 0x450cba-0x450cbf


def case(random, countdown, player, slot_weights, weight=10, kind=3, members=None, where=None,
         table_members=0):
    """members: 16 entries, None for an empty slot (pointer 0, random member word), else a unit number.
    where: None for a task force record in the heap, else the player's slot it stands in (game memory)."""
    if members is None:
        members = [random.randrange(16) if random.random() < 0.6 else None for _ in range(16)]
    globals_, records = [], {}
    for slot, slot_weight in enumerate(slot_weights):
        base = TASK_FORCES + player * 0x420 + slot * 0x84
        globals_.append([base + 0x0, 'u32', random.randrange(1, 15)])
        globals_.append([base + 0xe, 'i16', slot_weight])
        for k in range(table_members):
            name = 'old%d_%d' % (slot, k)
            records[name] = {'size': UNIT_SIZE, 'fields': [[0x36, 'u16', slot + 1]]}
            globals_.append([base + 0x44 + 4 * random.randrange(16), 'ptr', {'record': name}])
    fields = [[0x0, 'u32', kind], [0x8, 'i16', random.choice([-1, random.randrange(7)])], [0xa, 'i16', player],
              [0xc, 'i16', random.choice([-1, random.randrange(200)])], [0xe, 'i16', weight],
              [0x10, 'u32', random.choice([0, random.getrandbits(32)])], [0x20, 'u32', countdown]]
    for slot, unit in enumerate(members):
        word = random.randrange(1, 400) if unit is not None else random.choice([0, -random.randrange(1, 11)])
        fields.append([0x24 + 2 * slot, 'i16', word])
        if unit is not None:
            name = 'unit%d' % unit
            if name not in records:
                records[name] = {'size': UNIT_SIZE, 'fields': [[0x0, 'u16', random.randrange(1, 400)],
                                                               [0x36, 'u16', random.randrange(9)]]}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    if where is None:
        records = dict([('task_force', {'size': TASK_FORCE_SIZE, 'fields': fields})] + list(records.items()))
        argument = {'record': 'task_force'}
    else:
        argument = TASK_FORCES + player * 0x420 + where * 0x84
        globals_ = [g for g in globals_ if not argument <= g[0] < argument + TASK_FORCE_SIZE]
        globals_ += [[argument + f[0], f[1], f[2]] for f in fields]
    return {'arguments': {'task_force': argument}, 'globals': globals_, 'records': records,
            'first_seed': random.getrandbits(32)}


def cases(random, runs):
    free = [0, 20, 20, 0, 20, 20, 20, 20]
    for countdown in (0, 0, 0, 2, 3, 10, 0xffffffff):
        c = case(random, countdown, 2, free)
        c['note'] = 'countdown %d' % countdown
        yield c
    for kind in (3, 9, 0, 14):
        c = case(random, 1, 2, free, kind=kind, members=list(range(16)))
        c['note'] = 'countdown 1, kind %d, all 16 slots filled: split' % kind
        yield c
    c = case(random, 1, 0, free, members=[None] * 16)
    c['note'] = 'split with no members'
    yield c
    c = case(random, 1, 6, free, members=[5] + [None] * 14 + [7])
    c['note'] = 'player 6, only slots 0 and 15'
    yield c
    c = case(random, 1, 4, free, members=[3, 3, None, 3] + [None] * 12)
    c['note'] = 'the same unit in three slots'
    yield c
    c = case(random, 1, 3, [20] * 8, table_members=1)
    c['note'] = 'every slot above the weight: both creates fail, nothing ends'
    yield c
    c = case(random, 1, 3, [20, 20, 20, 5, 20, 20, 20, 20], table_members=1)
    c['note'] = 'one slot at or below the weight: the second create claims the first one again (same record)'
    yield c
    c = case(random, 1, 1, [0, 0, 20, 20, 20, 20, 20, 20], table_members=2)
    c['note'] = 'slots 0 and 1 claimed, their old members ended'
    yield c
    c = case(random, 1, 1, [20, 20, 20, 20, 20, 20, 20, 0], where=7, weight=10, members=list(range(16)))
    c['note'] = 'the task force itself in slot 7 of the table, with weight 10 (not the lowest)'
    yield c
    c = case(random, 1, 1, [20, 20, 20, 20, 20, 20, 20, 20], where=2, weight=10, members=list(range(16)))
    c['note'] = 'the task force itself is the only slot at or below the weight: claimed (cleared) twice'
    yield c
    c = case(random, 1, 5, [20, 20, 20, 20, 20, 20, 20, 20], where=4, weight=10, members=list(range(16)))
    c['note'] = 'player 5, the task force itself claimed'
    yield c
    c = case(random, 1, 2, [-32768, 0, 0, 0, 0, 0, 0, 0], weight=-32768)
    c['note'] = 'weight -32768: only slot 0 qualifies'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        countdown = random.choice([0, 1, 1, 1, 2, random.randrange(3, 12), random.getrandbits(32)])
        weights = [random.choice([0, random.randrange(-2, 30)]) for _ in range(8)]
        where = random.choice([None, None, None, random.randrange(8)])
        yield case(random, countdown, player, weights, weight=random.randrange(-2, 25),
                   kind=random.choice([3, 3, 9, 9, random.randrange(15)]), where=where,
                   table_members=random.randrange(3))
