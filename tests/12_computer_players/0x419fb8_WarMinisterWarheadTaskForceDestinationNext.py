# Formula of 0x419fb8 WarMinisterWarheadTaskForceDestinationNext, from
# rewrite\pseudocode\12_computer_players\0x419fb8_WarMinisterWarheadTaskForceDestinationNext.md
ADDRESS = 0x419fb8
KEEP = 26
CURSORS = 0x4b68e8                      # ptr per player
TASK_FORCES = 0x4b6904                  # 0x420 bytes per player, 8 records of 0x84 bytes
UNIT_SIZE = 0x5c


def formula(m, player):
    cursors = CURSORS                                                        # 0x419fc0
    task_forces = TASK_FORCES                                                # 0x419fc5
    end_of_player = u32(player * 0x420 + (task_forces + 0x420))              # 0x419fca-0x419fd6
    if end_of_player <= m.u32(cursors + player * 4):                         # 0x419fd8-0x419fdb
        m.set_u32(cursors + player * 4, player * 0x420 + (task_forces + 0x39c))   # 0x419fdd-0x419feb
        return 0                                                             # 0x419fee-0x419ff0
    while True:
        record = m.u32(cursors + player * 4)                                 # 0x419ff2
        if m.i16(record + 0xe) > 0:                                          # 0x419ff5-0x419ffa
            record = m.u32(cursors + player * 4)                             # 0x419ffc
            if m.u32(record + 0x10) != 0:                                    # 0x419fff-0x41a003
                slot = 0                                                     # 0x41a005
                while True:
                    record = m.u32(cursors + player * 4)                     # 0x41a007
                    if m.i16(record + 0x24 + slot * 2) == -9:                # 0x41a00a-0x41a010
                        return found(m, cursors, player)
                    record = m.u32(cursors + player * 4)                     # 0x41a012
                    if m.u32(record + 0x44 + slot * 4) != 0:                 # 0x41a015-0x41a01a
                        record = m.u32(cursors + player * 4)                 # 0x41a01c
                        member = m.u32(record + 0x44 + slot * 4)             # 0x41a01f
                        member_class = sx8(m.i8(member + 7))                 # 0x41a023
                        if member_class == 9:                                # 0x41a027-0x41a02a
                            return found(m, cursors, player)
                    slot = slot + 1                                          # 0x41a03d
                    if not slot < 16:                                        # 0x41a03e-0x41a041
                        break
        m.set_u32(cursors + player * 4, m.u32(cursors + player * 4) + 0x84)  # 0x41a043
        if not u32(player * 0x420 + (task_forces + 0x420)) > m.u32(cursors + player * 4):   # 0x41a04a-0x41a05b
            break
    m.set_u32(cursors + player * 4, player * 0x420 + (task_forces + 0x39c))   # 0x41a05d-0x41a06b
    return 0                                                                 # 0x41a06e


def found(m, cursors, player):
    destination = m.u32(m.u32(cursors + player * 4) + 0x10)                  # 0x41a02c-0x41a02f
    m.set_u32(cursors + player * 4, m.u32(cursors + player * 4) + 0x84)      # 0x41a032
    return destination                                                       # 0x41a039-0x41a03b


def record_globals(player, k, weight, destination, words, members):
    """Globals of task-force record k of the player; members are unit-record indexes or None."""
    base = TASK_FORCES + player * 0x420 + k * 0x84
    out = [[base + 0xe, 'i16', weight], [base + 0x10, 'u32', destination]]
    out += [[base + 0x24 + 2 * s, 'i16', w] for s, w in enumerate(words)]
    out += [[base + 0x44 + 4 * s, 'u32', {'record': 'unit%d' % u} if u is not None else 0] for s, u in enumerate(members)]
    return out


def case(player, cursor, forces, classes):
    """forces: 8 tuples (weight, destination, 16 words, 16 members) for the player's records."""
    g = [[CURSORS + 4 * player, 'u32', cursor]]
    for k, f in enumerate(forces):
        g += record_globals(player, k, *f)
    # the task-force area starts as 0 in the exe (past the file's DATA bytes), so zero values are not named
    g = [e for e in g if e[2] != 0]
    records = {'unit%d' % k: {'size': UNIT_SIZE, 'fields': [[7, 'i8', c]]} for k, c in enumerate(classes)}
    return {'arguments': {'player': player}, 'globals': g, 'records': records}


EMPTY = (0, 0, [0] * 16, [None] * 16)


def first(player, k=0):
    return TASK_FORCES + player * 0x420 + k * 0x84


def cases(random, runs):
    classes = [9, 1, 3, -9, 0]
    c = case(0, first(0), [EMPTY] * 8, classes)
    c['note'] = 'player 0: no task force'
    yield c
    want = (1, 0x20001000, [0] * 15 + [-9], [None] * 16)
    c = case(1, first(1), [EMPTY] * 7 + [want], classes)
    c['note'] = 'player 1: only the last record wants a warhead (slot 15)'
    yield c
    c = case(1, first(1, 7), [EMPTY] * 7 + [want], classes)
    c['note'] = 'cursor on the last record, which wants a warhead'
    yield c
    c = case(1, first(1, 8), [EMPTY] * 7 + [want], classes)
    c['note'] = 'cursor just past the last record'
    yield c
    c = case(1, 0xffffffff, [EMPTY] * 7 + [want], classes)
    c['note'] = 'cursor 0xffffffff'
    yield c
    c = case(2, first(2, 0) - 0x84, [want] + [EMPTY] * 7, classes)
    c['note'] = 'cursor on the previous player\'s last record'
    yield c
    holds = (5, 0x20002000, [0] * 16, [None] * 3 + [0] + [None] * 12)
    c = case(3, first(3), [EMPTY, holds] + [EMPTY] * 6, classes)
    c['note'] = 'player 3: record 1 holds a warhead in slot 3'
    yield c
    for weight in (-1, 0, 1, 32767, -32768):
        c = case(4, first(4), [(weight, 0x20003000, [-9] * 16, [None] * 16)] + [EMPTY] * 7, classes)
        c['note'] = 'weight %d' % weight
        yield c
    c = case(5, first(5), [(1, 0, [-9] * 16, [0] * 16)] + [EMPTY] * 7, classes)
    c['note'] = 'no destination'
    yield c
    c = case(6, first(6), [(1, 0x20004000, [9, -8, -10] + [0] * 13, [1, 2, 3, 4] + [None] * 12)] + [want] * 7, classes)
    c['note'] = 'player 6: word 9 and members of classes 1, 3, -9, 0 do not count; the next record wants one'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        classes = [random.choice([9, 9, 1, 2, 3, 4, 5, 6, 7, 8, random.randrange(-128, 128)]) for _ in range(6)]
        forces = []
        for k in range(8):
            if random.random() < 0.3:
                forces.append(EMPTY)
                continue
            words = [random.choice([0, 0, 0, -9, random.randrange(-12, 12)]) if random.random() < 0.3 else 0 for _ in range(16)]
            members = [random.randrange(6) if random.random() < 0.15 else None for _ in range(16)]
            forces.append((random.choice([0, 1, 1, 3, -1, sx16(random.getrandbits(16))]),
                           random.choice([0, random.getrandbits(32), 0x20000000 + random.randrange(0x1000)]), words, members))
        cursor = random.choice([first(player), first(player), first(player, random.randrange(9)), first(player, 8) + random.randrange(0, 0x100)])
        yield case(player, cursor, forces, classes)
