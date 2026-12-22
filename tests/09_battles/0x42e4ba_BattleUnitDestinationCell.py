# Formula of 0x42e4ba BattleUnitDestinationCell, from
# rewrite\pseudocode\09_battles\0x42e4ba_BattleUnitDestinationCell.md
# BuildingFootprintNearestCell 0x42cefa runs as the exe's own code and as its formula file.
ADDRESS = 0x42e4ba
KEEP = 40
END_TICK = 0x4bfdc4             # i32, -1 while both sides still stand
MOVEMENT_TYPE = 0x4d186c        # u32, movement type of the unit acting
BATTLE = 0x4d10c4               # ptr, current battle record
BUILDING_TABLE_SIZE = 0x4979ad  # i8, building table byte 9 size (0x4979a4 + 40 x type)
BATTLE_UNIT_SIZE = 0x38


def formula(m, unit, column_out, row_out):
    # row_out = argument 3, column_out = argument 2, unit = argument 1      0x42e4bf-0x42e4c5
    if m.u32(unit + 0x28) != 0:                                              # 0x42e4c8-0x42e4cc
        m.set_u32(column_out, m.i8(m.u32(unit + 0x28) + 0x19))               # 0x42e4ce-0x42e4d5
        m.set_u32(row_out, m.i8(m.u32(unit + 0x28) + 0x1a))                  # 0x42e4d7-0x42e4de
        return 1                                                             # 0x42e4e0 -> found
    if m.u32(unit + 0x2c) != 0:                                              # 0x42e4e2-0x42e4e6
        m.call(0x42cefa, m.u32(unit + 0x2c), m.i8(unit + 0x19), m.i8(unit + 0x1a), column_out, row_out,
               site=0x42e4f7)                                                # BuildingFootprintNearestCell 0x42e4e8-0x42e4f7
        return 1                                                             # 0x42e4fc -> found
    if m.i32(END_TICK) == -1:                                                # 0x42e4fe-0x42e505
        m.set_u32(column_out, 9)                                             # 0x42e507
        m.set_u32(row_out, 9)                                                # 0x42e50d
        return 1                                                             # 0x42e513 -> found
    if m.u32(MOVEMENT_TYPE) != 3:                                            # 0x42e515-0x42e51c
        return 0                                                             # 0x42e54b-0x42e54d
    column = 0                                                               # 0x42e51e
    is_defender = 1 if m.u8(unit + 0x18) == m.i16(m.u32(BATTLE) + 0x6) else 0   # 0x42e520-0x42e533
    if is_defender == 0:                                                     # 0x42e536-0x42e53a
        column = column + 27
    m.set_u32(column_out, column & 0xff)                                     # 0x42e53d-0x42e541
    m.set_u32(row_out, 9)                                                    # 0x42e543
    return 1                                                                 # 0x42e549 -> found: 0x42e54f


def case(random, side=1, defending=1, target=None, building=None, end_tick=-1, movement=1, column=5, row=6):
    """target: (column, row) bytes of a unit target, or None. building: (type, left, top), or None."""
    records = {'unit': {'size': BATTLE_UNIT_SIZE, 'fields': [
                   [0x18, 'u8', side], [0x19, 'u8', column & 0xff], [0x1a, 'u8', row & 0xff]]},
               'battle': {'size': 0x68, 'fields': [[0x6, 'i16', defending]]},
               'out': {'size': 8, 'fields': [[0, 'u32', random.getrandbits(32)], [4, 'u32', random.getrandbits(32)]]}}
    if target is not None:
        records['target'] = {'size': BATTLE_UNIT_SIZE, 'fields': [[0x19, 'u8', target[0] & 0xff],
                                                                  [0x1a, 'u8', target[1] & 0xff]]}
        records['unit']['fields'].append([0x28, 'ptr', {'record': 'target'}])
    if building is not None:
        records['building'] = {'size': 0x14, 'fields': [[0x4, 'i16', building[0]], [0x6, 'u8', building[1]],
                                                        [0x7, 'u8', building[2]]]}
        records['unit']['fields'].append([0x2c, 'ptr', {'record': 'building'}])
    return {'arguments': {'unit': {'record': 'unit'}, 'column_out': {'record': 'out'},
                          'row_out': {'record': 'out', 'offset': 4}},
            'globals': [[END_TICK, 'i32', end_tick], [MOVEMENT_TYPE, 'u32', movement],
                        [BATTLE, 'ptr', {'record': 'battle'}]],
            'records': records}


def cases(random, runs):
    for target, note in (((3, 4), 'unit target at (3, 4)'), ((255, 128), 'unit target bytes 255, 128 (sign-extended)')):
        c = case(random, target=target, building=(4, 10, 10), end_tick=5, movement=3)
        c['note'] = note + ' (it wins over the building target)'
        yield c
    for column, row in ((5, 6), (20, 20), (11, 11), (-3, 30)):
        c = case(random, building=(4, 10, 10), column=column, row=row, end_tick=5)
        c['note'] = 'building target, unit at (%d, %d)' % (column, row)
        yield c
    for movement in (1, 2, 3, 0):
        c = case(random, end_tick=-1, movement=movement)
        c['note'] = 'end tick -1, movement type %d: the centre' % movement
        yield c
    for movement in (1, 2, 4):
        c = case(random, end_tick=0, movement=movement)
        c['note'] = 'end tick 0, movement type %d: no destination' % movement
        yield c
    for side, defending, note in ((1, 1, 'defender: column 0'), (1, 2, 'attacker: column 27'),
                                  (255, -1, 'side 255, defending -1: attacker (zero-extended side)'),
                                  (0, 0, 'side 0 defender')):
        c = case(random, side=side, defending=defending, end_tick=750, movement=3)
        c['note'] = 'aircraft after the end tick, ' + note
        yield c
    for _ in range(runs):
        kind = random.randrange(4)
        side = random.randrange(7)
        yield case(random, side=side, defending=random.choice([side, random.randrange(7), -1]),
                   target=(random.randrange(-2, 30), random.randrange(-2, 20)) if kind == 0 else None,
                   building=(random.randrange(35), random.randrange(27), random.randrange(18)) if kind <= 1 else None,
                   end_tick=random.choice([-1, -1, 0, 750, random.getrandbits(31)]),
                   movement=random.choice([1, 2, 3, 3, random.randrange(5)]),
                   column=random.randrange(-2, 30), row=random.randrange(-2, 20))
