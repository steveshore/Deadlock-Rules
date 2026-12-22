# Formula of 0x42e55a BattleUnitFaceTargetCell, from
# rewrite\pseudocode\09_battles\0x42e55a_BattleUnitFaceTargetCell.md
ADDRESS = 0x42e55a
KEEP = 40
BATTLE_UNIT_SIZE = 0x38


def formula(m, unit, target_column, target_row):
    # target_row = argument 3, target_column = argument 2, unit = argument 1   0x42e55f-0x42e565
    heading = 0                                                              # 0x42e568
    if target_column > m.i8(unit + 0x19):                                    # 0x42e56a-0x42e570
        heading = 2                                                          # 0x42e572
    elif target_column < m.i8(unit + 0x19):                                  # 0x42e579-0x42e581
        heading = 8
    if target_row > m.i8(unit + 0x1a):                                       # 0x42e586-0x42e58c
        heading = heading | 4                                                # 0x42e58e
    elif target_row < m.i8(unit + 0x1a):                                     # 0x42e593-0x42e59b
        heading = heading | 1
    if heading != 0:                                                         # 0x42e59e-0x42e5a2
        m.set_u8(unit + 0x1d, heading & 0xff)
    return None                                                              # 0x42e5a5-0x42e5a8


def case(random, column, row, target_column, target_row, heading=None):
    return {'arguments': {'unit': {'record': 'unit'}, 'target_column': target_column, 'target_row': target_row},
            'records': {'unit': {'size': BATTLE_UNIT_SIZE, 'fields': [
                [0x19, 'u8', column & 0xff], [0x1a, 'u8', row & 0xff],
                [0x1d, 'u8', random.randrange(256) if heading is None else heading]]}}}


def cases(random, runs):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            c = case(random, 10, 10, 10 + dx, 10 + dy, heading=0x5a)
            c['note'] = 'target at (%d, %d) from the unit, heading 0x5a before' % (dx, dy)
            yield c
    c = case(random, -1, -128, 0x7fffffff, -0x80000000)
    c['note'] = 'unit column -1, row -128 (sign-extended); target column largest, row smallest'
    yield c
    c = case(random, 127, 127, 127, 127)
    c['note'] = 'unit and target at (127, 127): heading kept'
    yield c
    c = case(random, 200, 200, 0, 0)
    c['note'] = 'unit bytes 200 (-56): the target 0 is east and south'
    yield c
    for _ in range(runs):
        column, row = random.randrange(-3, 30), random.randrange(-3, 21)
        yield case(random, column, row,
                   random.choice([column, column + random.randrange(-3, 4), i32(random.getrandbits(32))]),
                   random.choice([row, row + random.randrange(-3, 4), i32(random.getrandbits(32))]))
