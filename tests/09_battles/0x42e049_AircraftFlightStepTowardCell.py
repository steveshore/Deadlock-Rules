# Formula of 0x42e049 AircraftFlightStepTowardCell, from
# rewrite\pseudocode\09_battles\0x42e049_AircraftFlightStepTowardCell.md
ADDRESS = 0x42e049
KEEP = 40
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 (24-byte records); 9 warhead
TURN_TABLE = 0x47901d           # u8, 13 x 13 [heading][direction mask]
VEER_TABLE = 0x479010           # u8, 13 by heading
MOVEMENT_TYPE = 0x4d186c        # u32, movement type of the unit acting
BATTLE = 0x4d10c4               # ptr, current battle record
BATTLE_UNIT_SIZE = 0x38
BATTLE_RECORD_SIZE = 0x68


def formula(m, unit, target_column, target_row):
    # target_row = argument 3, target_column = argument 2, unit = argument 1   0x42e051-0x42e057
    if target_column > 0x15:                                                 # 0x42e05a-0x42e05f
        target_column = 9
    if target_row > 0x12:                                                    # 0x42e064-0x42e069
        target_row = 9
    delta_column = i32(target_column - m.i8(unit + 0x19))                    # 0x42e06e-0x42e074
    delta_row = i32(target_row - m.i8(unit + 0x1a))                          # 0x42e076-0x42e07c
    unit_type = m.u32(unit + 0x4)                                            # 0x42e07e
    if m.i8(u32(UNIT_CLASS + unit_type * 24)) == 9:                          # 0x42e081-0x42e097
        delta_row = 0                                                        # 0x42e099
    direction = 0                                                            # 0x42e09b-0x42e09d
    if delta_column > 0:                                                     # 0x42e0a0-0x42e0a2
        direction = 2                                                        # 0x42e0a4-0x42e0ab
    elif delta_column < 0:                                                   # 0x42e0ad-0x42e0b1
        direction = 8
    if delta_row < 0:                                                        # 0x42e0b8-0x42e0ba
        direction = direction | 1                                            # 0x42e0bc-0x42e0c0
    elif delta_row > 0:                                                      # 0x42e0c2-0x42e0c6
        direction = direction | 4
    distance = i32(abs(delta_column))                                        # 0x42e0ca-0x42e0d5
    distance = i32(distance + i32(abs(delta_row)) - 1)                       # 0x42e0d7-0x42e0e4
    if distance > 0:                                                         # 0x42e0e5
        m.set_u8(unit + 0x1d, m.u8(TURN_TABLE + m.u8(unit + 0x1d) * 13 + direction))   # 0x42e0e7-0x42e0fa
    if m.u32(MOVEMENT_TYPE) == 3:                                            # 0x42e0fd-0x42e104
        other = m.u32(m.u32(BATTLE) + 0x58)                                  # 0x42e106-0x42e10b
        while other != 0:                                                    # 0x42e10e-0x42e110, 0x42e14f-0x42e151
            if other == unit:                                                # 0x42e112-0x42e114
                break
            if (m.u8(other + 0x17) != 0 and m.u32(other + 0x4) == m.u32(unit + 0x4)
                    and m.u8(other + 0x1b) == m.u8(unit + 0x19) and m.u8(other + 0x1c) == m.u8(unit + 0x1a)
                    and m.u8(other + 0x1d) == m.u8(unit + 0x1d)):            # 0x42e116-0x42e13a
                m.set_u8(unit + 0x1d, m.u8(VEER_TABLE + m.u8(unit + 0x1d)))  # 0x42e13c-0x42e147
                break                                                        # 0x42e14a
            other = m.u32(other + 0x30)                                      # 0x42e14c
    # move:
    if (m.u8(unit + 0x1d) & 2) != 0:                                         # 0x42e153-0x42e157
        m.set_u8(unit + 0x19, (m.u8(unit + 0x19) + 1) & 0xff)                # 0x42e159-0x42e15c
    elif (m.u8(unit + 0x1d) & 8) != 0:                                       # 0x42e15e-0x42e164
        m.set_u8(unit + 0x19, (m.u8(unit + 0x19) - 1) & 0xff)
    if (m.u8(unit + 0x1d) & 1) != 0:                                         # 0x42e167-0x42e16b
        m.set_u8(unit + 0x1a, (m.u8(unit + 0x1a) - 1) & 0xff)                # 0x42e16d-0x42e170
    elif (m.u8(unit + 0x1d) & 4) != 0:                                       # 0x42e172-0x42e178
        m.set_u8(unit + 0x1a, (m.u8(unit + 0x1a) + 1) & 0xff)
    unit_type = m.u32(unit + 0x4)                                            # 0x42e17b
    if m.i8(u32(UNIT_CLASS + unit_type * 24)) == 9:                          # 0x42e17e-0x42e194
        if m.i8(unit + 0x1a) < 0:                                            # 0x42e196-0x42e19c
            m.set_u8(unit + 0x1a, 0)
        if m.i8(unit + 0x1a) > 0x12:                                         # 0x42e1a0-0x42e1a9
            m.set_u8(unit + 0x1a, 0x12)
    return None                                                              # 0x42e1ad-0x42e1b2


HEADINGS = (1, 2, 4, 8, 3, 6, 12, 9)


def case(random, unit, target, movement=3, others=(), position=None):
    """unit: (type, column, row, heading). others: list of (type, alive, previous column, previous row,
    heading) battle units; the unit goes into the list at `position` (None: not in the list)."""
    records = {'battle': {'size': BATTLE_RECORD_SIZE, 'fields': []}}
    names = ['o%d' % k for k in range(len(others))]
    order = list(names)
    if position is not None:
        order.insert(min(position, len(order)), 'unit')
    for name, (unit_type, alive, previous_column, previous_row, heading) in zip(names, others):
        records[name] = {'size': BATTLE_UNIT_SIZE, 'fields': [
            [0x4, 'u32', unit_type], [0x17, 'u8', alive], [0x1b, 'u8', previous_column],
            [0x1c, 'u8', previous_row], [0x1d, 'u8', heading],
            [0x19, 'u8', random.randrange(27)], [0x1a, 'u8', random.randrange(18)]]}
    unit_type, column, row, heading = unit
    records['unit'] = {'size': BATTLE_UNIT_SIZE, 'fields': [
        [0x4, 'u32', unit_type], [0x17, 'u8', 1], [0x19, 'u8', column], [0x1a, 'u8', row],
        [0x1b, 'u8', random.randrange(256)], [0x1c, 'u8', random.randrange(256)], [0x1d, 'u8', heading]]}
    for k, name in enumerate(order):
        if k + 1 < len(order):
            records[name]['fields'].append([0x30, 'ptr', {'record': order[k + 1]}])
    if order:
        records['battle']['fields'].append([0x58, 'ptr', {'record': order[0]}])
    return {'arguments': {'unit': {'record': 'unit'}, 'target_column': target[0], 'target_row': target[1]},
            'globals': [[MOVEMENT_TYPE, 'u32', movement], [BATTLE, 'ptr', {'record': 'battle'}]],
            'records': records}


def cases(random, runs):
    # unit type 9 is a warhead (class 9) in the exe's table? the class byte decides; types 0 to 24 are all tried below
    for target, note in (((21, 5), 'target column 21 kept'), ((22, 5), 'target column 22: steers for 9'),
                         ((0xffffffff, 5), 'target column -1: steers for 9'), ((5, 18), 'target row 18 kept'),
                         ((5, 19), 'target row 19: steers for 9'), ((5, 0xfffffffe), 'target row -2: steers for 9')):
        c = case(random, (1, 10, 10, 2), target)
        c['note'] = note
        yield c
    for target, note in (((10, 10), 'target the own cell: no turn'), ((11, 10), 'target one east: no turn'),
                         ((10, 9), 'target one north: no turn'), ((11, 11), 'target one diagonal: turns'),
                         ((12, 10), 'target two east: turns')):
        for heading in (1, 6, 0, 13, 255):
            c = case(random, (1, 10, 10, heading), target)
            c['note'] = '%s, heading %d' % (note, heading)
            yield c
    for unit_type in range(26):
        c = case(random, (unit_type, 3, 0, 1), (20, 0), movement=3)
        c['note'] = 'unit type %d heading north at row 0 (warhead class: row kept within 0 to 18)' % unit_type
        yield c
        c = case(random, (unit_type, 3, 18, 4), (20, 18), movement=3)
        c['note'] = 'unit type %d heading south at row 18' % unit_type
        yield c
    # veer: an earlier living unit of the same type whose previous cell is this cell with the same heading
    c = case(random, (1, 10, 10, 2), (20, 10), others=[(1, 1, 10, 10, 2)], position=1)
    c['note'] = 'a unit before it left this cell with the same heading: veers'
    yield c
    c = case(random, (1, 10, 10, 2), (20, 10), others=[(1, 1, 10, 10, 2)], position=0)
    c['note'] = 'the matching unit is after it in the list: no veer'
    yield c
    c = case(random, (1, 10, 10, 2), (20, 10), others=[(1, 1, 10, 10, 2)], position=None)
    c['note'] = 'the unit is not in the list: all units are looked at'
    yield c
    c = case(random, (1, 10, 10, 2), (20, 10), others=[(1, 0, 10, 10, 2)], position=1)
    c['note'] = 'the matching unit is not alive'
    yield c
    c = case(random, (1, 10, 10, 2), (20, 10), others=[(2, 1, 10, 10, 2)], position=1)
    c['note'] = 'the matching unit has another type'
    yield c
    c = case(random, (1, 10, 10, 2), (20, 10), others=[(1, 1, 10, 10, 2)], position=1, movement=1)
    c['note'] = 'movement type 1: no veer check'
    yield c
    c = case(random, (1, 10, 10, 2), (20, 10), others=[(1, 1, 10, 10, 2), (1, 1, 10, 10, 2)], position=2)
    c['note'] = 'two matching units: veers once'
    yield c
    c = case(random, (1, 0, 0, 9), (0, 0), others=[])
    c['note'] = 'heading 9 at the corner: column and row wrap to 255'
    yield c
    c = case(random, (1, 255, 255, 6), (0, 0), others=[])
    c['note'] = 'column and row 255 (-1)'
    yield c
    for _ in range(runs):
        unit_type = random.randrange(25)
        column, row = random.randrange(-2, 28) & 0xff, random.randrange(-2, 20) & 0xff
        heading = random.choice(HEADINGS + (0, random.randrange(13)))
        target = (random.choice([random.randrange(27), random.randrange(22), random.getrandbits(32)]),
                  random.choice([random.randrange(19), random.randrange(19), random.getrandbits(32)]))
        others = []
        for _ in range(random.randrange(0, 5)):
            others.append((random.choice([unit_type, unit_type, random.randrange(25)]), random.choice([0, 1, 1]),
                           random.choice([column, column, random.randrange(27)]),
                           random.choice([row, row, random.randrange(18)]),
                           random.choice(HEADINGS + (0,))))
        position = random.choice([None, random.randrange(len(others) + 1), len(others)])
        yield case(random, (unit_type, column, row, heading), target,
                   movement=random.choice([3, 3, 3, 1, 2]), others=others, position=position)
