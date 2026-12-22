# Formula of 0x42e1b5 BattleWarheadFlightStep, from
# rewrite\pseudocode\09_battles\0x42e1b5_BattleWarheadFlightStep.md
ADDRESS = 0x42e1b5
KEEP = 40
BATTLE = 0x4d10c4               # ptr, current battle record
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 (24-byte records); 9 warhead
POOL = 0x4bfdd4                 # battle unit pool start (only its address is used)
BATTLE_UNIT_SIZE = 0x38


def formula(m, warhead, heading_column, heading_row):
    # arguments 2 and 3 are not read                                         0x42e1b9
    m.set_u8(warhead + 0x19, (m.u8(warhead + 0x19) - 1) & 0xff)             # 0x42e1bc
    battle = m.u32(BATTLE)                                                   # 0x42e1bf
    other = m.u32(battle + 0x58)                                             # 0x42e1c4
    while other != 0:                                                        # 0x42e1c7-0x42e1c9, 0x42e230-0x42e232
        if warhead == other:                                                 # 0x42e1cb-0x42e1cd
            return None
        if m.u8(other + 0x17) != 0:                                          # 0x42e1cf-0x42e1d3
            type_row = u32(m.u32(other + 4) * 3)                             # 0x42e1d5-0x42e1d8
            unit_class = m.i8(u32(UNIT_CLASS + type_row * 8))                # 0x42e1db
            if (unit_class == 9 and m.u8(other + 0x19) == m.u8(warhead + 0x19)
                    and m.u8(other + 0x1a) == m.u8(warhead + 0x1a)):         # 0x42e1e3-0x42e1fe
                slot = quotient(i32(warhead - POOL), 0x38)                   # 0x42e200-0x42e20e
                if (slot & 1) != 0:                                          # 0x42e210-0x42e212
                    if m.i8(warhead + 0x1a) > 0:                             # 0x42e214-0x42e218
                        m.set_u8(warhead + 0x1a, (m.u8(warhead + 0x1a) - 1) & 0xff)   # 0x42e21a
                    return None                                              # 0x42e21d
                else:
                    if m.i8(warhead + 0x1a) < 18:                            # 0x42e21f-0x42e226
                        m.set_u8(warhead + 0x1a, (m.u8(warhead + 0x1a) + 1) & 0xff)   # 0x42e228
                    return None                                              # 0x42e22b
        other = m.u32(other + 0x30)                                          # 0x42e22d
    return None                                                              # 0x42e234-0x42e236


def case(random, column, row, others=(), position=None, padding=0):
    """others: (type, alive, column, row) battle units; the warhead goes into the list at `position`
    (None: not in it). padding: 16-byte blocks before the warhead record, which change its slot number."""
    records = {}
    if padding:
        records['padding'] = {'size': 16 * padding, 'fields': []}
    records['warhead'] = {'size': BATTLE_UNIT_SIZE, 'fields': [
        [0x4, 'u32', random.choice([16, 17, 18])], [0x17, 'u8', 1], [0x19, 'u8', column & 0xff],
        [0x1a, 'u8', row & 0xff]]}
    records['battle'] = {'size': 0x68, 'fields': []}
    names = ['o%d' % k for k in range(len(others))]
    for name, (unit_type, alive, x, y) in zip(names, others):
        records[name] = {'size': BATTLE_UNIT_SIZE, 'fields': [
            [0x4, 'u32', unit_type], [0x17, 'u8', alive], [0x19, 'u8', x & 0xff], [0x1a, 'u8', y & 0xff]]}
    order = list(names)
    if position is not None:
        order.insert(min(position, len(order)), 'warhead')
    for k, name in enumerate(order):
        if k + 1 < len(order):
            records[name]['fields'].append([0x30, 'ptr', {'record': order[k + 1]}])
    if order:
        records['battle']['fields'].append([0x58, 'ptr', {'record': order[0]}])
    return {'arguments': {'warhead': {'record': 'warhead'}, 'heading_column': random.getrandbits(32),
                          'heading_row': random.getrandbits(32)},
            'globals': [[BATTLE, 'ptr', {'record': 'battle'}]],
            'records': records}


def cases(random, runs):
    for padding in range(8):
        for row in (0, 1, 9, 17, 18, 19, -1):
            c = case(random, 10, row, others=[(16, 1, 9, row)], position=1, padding=padding)
            c['note'] = 'a living warhead in the cell it enters, row %d, padding %d (slot parity)' % (row, padding)
            yield c
    c = case(random, 10, 5, others=[(16, 1, 9, 5)], position=0)
    c['note'] = 'the other warhead is after it in the list: not looked at'
    yield c
    c = case(random, 10, 5, others=[(16, 1, 9, 5)], position=None)
    c['note'] = 'the warhead is not in the list'
    yield c
    c = case(random, 10, 5, others=[(16, 0, 9, 5)], position=1)
    c['note'] = 'the other warhead is not alive'
    yield c
    c = case(random, 10, 5, others=[(9, 1, 9, 5)], position=1)
    c['note'] = 'an aircraft (class 3) in the cell: no sidestep'
    yield c
    c = case(random, 10, 5, others=[(17, 1, 9, 6), (18, 1, 9, 5), (16, 1, 9, 5)], position=3)
    c['note'] = 'two warheads in the cell: one sidestep'
    yield c
    c = case(random, 0, 5, others=[(16, 1, 255, 5)], position=1)
    c['note'] = 'column 0 wraps to 255 (-1), a warhead there'
    yield c
    c = case(random, 10, 5, others=[], position=0)
    c['note'] = 'alone in the list'
    yield c
    c = case(random, 10, 5, others=[], position=None)
    c['note'] = 'empty list'
    yield c
    for _ in range(runs):
        column, row = random.randrange(0, 30), random.randrange(-1, 20)
        others = []
        for _ in range(random.randrange(0, 5)):
            others.append((random.choice([16, 17, 18, random.randrange(26)]), random.choice([0, 1, 1]),
                           random.choice([column - 1, random.randrange(27)]),
                           random.choice([row, row, random.randrange(19)])))
        position = random.choice([None, random.randrange(len(others) + 1), len(others), len(others)])
        yield case(random, column, row, others=others, position=position, padding=random.randrange(8))
