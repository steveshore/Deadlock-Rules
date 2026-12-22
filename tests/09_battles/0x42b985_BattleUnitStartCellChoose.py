# Formula of 0x42b985 BattleUnitStartCellChoose, from
# rewrite\pseudocode\09_battles\0x42b985_BattleUnitStartCellChoose.md
# BattleCellMoveCost 0x42dd0c runs as the exe's own code and as its formula file. No stubs.
# The start cell lists, the strip table and the ground cost table are the exe's own data; the cases mark
# cells of the battle field (27 x 18 at 0x4d10cc) as taken (bit 1, cost 0x8000; bit 0, cost 50; or cell type 6,
# ground cost 20) to make the walk go on.
ADDRESS = 0x42b985
KEEP = 40
BATTLE = 0x4d10c4               # ptr, current battle record
ATTACKERS_ALIVE = 0x4bfdcc      # u32, attackers added so far
DEFENDERS_ALIVE = 0x4bfdd0      # u32, defenders added so far
MOVEMENT_TYPE = 0x4d186c        # u32, movement type of the unit acting
ATTACKER_MOVING = 0x478f48      # u32, attacker-moving flag
FIELD = 0x4d10cc                # u8, battle field cells (27 x 18)
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 (24-byte records)
UNIT_MOVE_TYPE = 0x498551       # i8, unit table byte 17 (24-byte records)
BATTLE_UNIT_SIZE = 0x38

# the exe's start cell lists (read from DEADLOCK.exe), used by the cases only to pick cells to take
LISTS = {
    'land attackers': (
        [21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 23, 23, 23, 23, 23, 23, 23,
         23, 23, 23, 24, 24, 24, 24, 24, 24, 21, 21, 22, 22, 25, 25, 25, 25, 25, 25, 23, 23, 26, 26, 26, 26, 26, 26],
        [11, 10, 12, 9, 13, 8, 14, 7, 15, 6, 11, 10, 12, 9, 13, 8, 14, 7, 15, 6, 11, 10, 12, 9, 13, 8, 14, 7, 15, 6,
         11, 10, 12, 9, 13, 14, 16, 17, 16, 17, 11, 10, 12, 9, 13, 14, 16, 17, 11, 10, 12, 9, 13, 14]),
    'land defenders': (
        [15, 15, 15, 15, 15, 15, 15, 14, 14, 14, 14, 14, 14, 14, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 13, 13,
         13, 13, 13, 13, 13, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 12, 12, 12, 12, 12, 12, 12, 13, 13, 13, 13,
         13, 13, 13, 13, 13, 13, 13, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12],
        None),
    'sea attackers': (
        [14, 14, 14, 14, 14, 14, 14, 15, 15, 15, 15, 15, 15, 15, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 16, 16,
         16, 16, 16, 16, 16, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 17, 17, 17, 17, 17, 17, 17, 16, 16, 16, 16,
         16, 16, 16, 16, 16, 16, 16, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17],
        None),
    'sea defenders': (
        [3, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2,
         2, 2, 2, 2, 2, 2, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        None)}
DEFENDER_ROWS = [9, 8, 10, 7, 11, 6, 12, 9, 8, 10, 7, 11, 6, 12, 5, 13, 4, 14, 3, 15, 2, 16, 1, 17, 0, 9, 8, 10, 7,
                 11, 6, 12, 5, 13, 4, 14, 3, 15, 2, 16, 1, 17, 0, 9, 8, 10, 7, 11, 6, 12, 5, 13, 4, 14, 3, 15, 2, 16,
                 1, 17, 0, 5, 13, 4, 14, 3, 15, 2, 16, 1, 17, 0]


def formula(m, unit):
    unit_type = m.u32(unit + 0x4)                                            # 0x42b991-0x42b994
    if m.i8(u32(UNIT_CLASS + unit_type * 24)) == 9:                          # 0x42b997-0x42b9aa
        m.set_u8(unit + 0xc, 0x7f)                                           # 0x42b9ac
        m.set_u8(unit + 0xd, 9)                                              # 0x42b9b0
        return None                                                          # 0x42b9b4
    battle = m.u32(BATTLE)
    if m.u8(battle + 0xb) != 0:                                              # 0x42b9b9-0x42b9c2
        if m.u8(unit + 0x18) == m.i16(m.u32(BATTLE) + 0x8):                  # 0x42b9c4-0x42b9dd
            column_table, row_table, list_length = 0x47914c, 0x479182, 0x36  # 0x42b9df-0x42b9f2
        else:
            column_table, row_table, list_length = 0x4791b8, 0x479200, 0x48  # 0x42b9f4-0x42ba07
    else:
        if m.u8(unit + 0x18) == m.i16(m.u32(BATTLE) + 0x8):                  # 0x42ba09-0x42ba22
            column_table, row_table, list_length = 0x479248, 0x479200, 0x48  # 0x42ba24-0x42ba37
        else:
            column_table, row_table, list_length = 0x479290, 0x479200, 0x48  # 0x42ba39-0x42ba47
    m.set_u32(MOVEMENT_TYPE, m.i8(u32(UNIT_MOVE_TYPE + m.u32(unit + 0x4) * 24)))   # 0x42ba4c-0x42ba5a
    if m.u32(MOVEMENT_TYPE) == 3:                                            # 0x42ba5f-0x42ba68
        m.set_u32(MOVEMENT_TYPE, 1)
    m.set_u32(ATTACKER_MOVING, 0)                                            # 0x42ba72-0x42ba74
    if m.u8(unit + 0x18) == m.i16(m.u32(BATTLE) + 0x8):                      # 0x42ba79-0x42ba92
        place = m.i32(ATTACKERS_ALIVE)                                       # 0x42ba94-0x42ba9a
    else:
        place = m.i32(DEFENDERS_ALIVE)                                       # 0x42ba9c
    number_part = remainder(m.u16(m.u32(unit + 0)), 4)                       # 0x42baa2-0x42bab2
    place = i32(place + number_part)                                         # 0x42bab3
    while list_length > place:                                               # 0x42bab5-0x42bab7, 0x42bad4-0x42bad6
        cost = m.call(0x42dd0c, m.u8(u32(column_table + place)), m.u8(u32(row_table + place)),
                      site=0x42bac4)                                         # 0x42bab9-0x42bac9
        if u32(cost) < 0x13:                                                 # 0x42bace-0x42bad1
            break
        place = i32(place + 1)                                               # 0x42bad3
    if list_length <= place:                                                 # 0x42bad8-0x42bada
        if m.u8(unit + 0x18) == m.i16(m.u32(BATTLE) + 0x8):                  # 0x42badc-0x42baf5
            place = m.u32(ATTACKERS_ALIVE) % list_length                     # 0x42baf7-0x42bb02
        else:
            place = m.u32(DEFENDERS_ALIVE) % list_length                     # 0x42bb04-0x42bb0d
    m.set_u8(unit + 0xc, m.u8(u32(column_table + place)))                    # 0x42bb0f-0x42bb15
    m.set_u8(unit + 0xd, m.u8(u32(row_table + place)))                       # 0x42bb18-0x42bb1e
    if m.i8(u32(UNIT_CLASS + m.u32(unit + 0x4) * 24)) == 3:                  # 0x42bb21-0x42bb32
        if m.u8(m.u32(BATTLE) + 0xb) != 0:                                   # 0x42bb34-0x42bb3d
            if m.u8(unit + 0x18) == m.i16(m.u32(BATTLE) + 0x8):              # 0x42bb3f-0x42bb58
                m.set_u8(unit + 0xc, (m.u8(unit + 0xc) + 5) & 0xff)          # 0x42bb5a
    return None                                                              # 0x42bb5e-0x42bb64


def list_cells(settlement, attacker):
    key = ('land ' if settlement else 'sea ') + ('attackers' if attacker else 'defenders')
    columns, rows = LISTS[key]
    return columns, rows if rows is not None else DEFENDER_ROWS


def case(random, unit_type, side, attacking, settlement, attackers, defenders, number, taken=(), taken_byte=None,
         extra_cells=()):
    """taken: places in the unit's list whose cells are marked taken (with taken_byte or a random blocking byte)."""
    g = [[BATTLE, 'ptr', {'record': 'battle'}], [ATTACKERS_ALIVE, 'u32', attackers],
         [DEFENDERS_ALIVE, 'u32', defenders],
         [MOVEMENT_TYPE, 'u32', random.getrandbits(32)], [ATTACKER_MOVING, 'u32', random.choice([0, 1])]]
    columns, rows = list_cells(settlement, (side & 0xff) == attacking)
    cells = {}
    for place in taken:
        if 0 <= place < len(columns):
            byte = taken_byte if taken_byte is not None else random.choice([0x02, 0x01, 0x60, 0x03, 0x61])
            cells[FIELD + rows[place] * 27 + columns[place]] = byte
    for address, byte in extra_cells:
        cells[address] = byte
    g += [[a, 'u8', b] for a, b in sorted(cells.items())]
    records = {'battle': {'size': 0x68, 'fields': [[0x8, 'i16', attacking], [0xb, 'u8', settlement]]},
               'map_unit': {'size': 0x60, 'fields': [[0x0, 'u16', number]]},
               'unit': {'size': BATTLE_UNIT_SIZE, 'fields': [
                   [0x0, 'ptr', {'record': 'map_unit'}], [0x4, 'u32', unit_type], [0xc, 'u8', random.randrange(256)],
                   [0xd, 'u8', random.randrange(256)], [0x18, 'u8', side]]}}
    return {'arguments': {'unit': {'record': 'unit'}}, 'globals': g, 'records': records}


def cases(random, runs):
    for unit_type in (16, 17, 18):
        c = case(random, unit_type, 1, 1, 1, 3, 4, 7)
        c['note'] = 'warhead type %d: column 127, row 9' % unit_type
        yield c
    for settlement in (1, 0, 0xff):
        for side, attacking, who in ((1, 1, 'attacker'), (2, 1, 'defender'), (0xff, -1, 'side 255, attacking -1: defender (zero-extended)'),
                                     (0, 0, 'side 0 attacker'), (0x7, 0x107, 'attacking 0x107: defender')):
            c = case(random, 1, side, attacking, settlement, 5, 9, 2)
            c['note'] = 'settlement flag %d, %s, infantry, free cell' % (settlement, who)
            yield c
    for unit_type in range(26):
        c = case(random, unit_type, 1, 1, 1, 2, 3, 1)
        c['note'] = 'unit type %d, settlement field attacker (aircraft shift 5 columns)' % unit_type
        yield c
        c = case(random, unit_type, 2, 1, 0, 2, 3, 1)
        c['note'] = 'unit type %d, open field defender' % unit_type
        yield c
    for number in (0, 1, 2, 3, 4, 0x7fff, 0x8000, 0xffff):
        c = case(random, 1, 1, 1, 1, 0, 0, number)
        c['note'] = 'unit number %d: remainder 4' % number
        yield c
    for count in (52, 53, 54, 55, 70, 71, 72, 0x7fffffff - 3):
        for settlement in (1, 0):
            c = case(random, 1, 1, 1, settlement, count, 0, 0)
            c['note'] = 'attackers added %d, settlement %d: near or past the list end' % (count, settlement)
            yield c
            c = case(random, 1, 2, 1, settlement, 0, count, 0)
            c['note'] = 'defenders added %d, settlement %d' % (count, settlement)
            yield c
    for byte, what in ((0x02, 'bit 1: 0x8000'), (0x01, 'bit 0: 50'), (0x60, 'cell type 6: ground cost 20'),
                       (0x50, 'cell type 5: ground cost 10 (free)'), (0x64, 'bit 2: cost 1'), (0x30, 'type 3: 8')):
        c = case(random, 1, 1, 1, 1, 0, 0, 0, taken=range(0, 3), taken_byte=byte)
        c['note'] = 'first three cells marked 0x%02x (%s)' % (byte, what)
        yield c
    c = case(random, 1, 1, 1, 1, 10, 0, 1, taken=range(11, 54), taken_byte=0x02)
    c['note'] = 'every attacker cell from place 11 taken: list runs out, place = 10 remainder 54'
    yield c
    c = case(random, 1, 2, 1, 1, 0, 100, 3, taken=range(0, 72), taken_byte=0x01)
    c['note'] = 'defenders added 100: list runs out at once, place = 100 remainder 72'
    yield c
    c = case(random, 12, 2, 1, 0, 0, 5, 0, taken=range(5, 72), taken_byte=0x60)
    c['note'] = 'ship (sea cost), open field defender: land cells cost 50, list runs out'
    yield c
    c = case(random, 12, 2, 1, 0, 0, 5, 0, taken=range(5, 9), taken_byte=0x60)
    c['note'] = 'ship, cell type 6 (water) cells cost 1'
    yield c
    c = case(random, 9, 1, 1, 1, 30, 0, 1, taken=range(31, 40), taken_byte=0x02)
    c['note'] = 'aircraft attacker tested as ground; shift 5 columns'
    yield c
    c = case(random, 0, 1, 1, 1, 0, 0, 0)
    c['note'] = 'unit type 0 (movement type 0): every cost 50, list runs out'
    yield c
    for _ in range(runs):
        side = random.randrange(8)
        attacking = random.choice([side, side, random.randrange(8), -1])
        settlement = random.choice([0, 1, 1, random.randrange(256)])
        unit_type = random.choice([random.randrange(26), random.randrange(26), 1, 9, 12])
        attackers = random.choice([random.randrange(60), random.randrange(80), random.randrange(200)])
        defenders = random.choice([random.randrange(60), random.randrange(80), random.randrange(200)])
        number = random.randrange(0x10000)
        own = attackers if (side & 0xff) == attacking else defenders
        start = own + (number % 4)
        taken = [p for p in range(start, start + random.randrange(0, 30)) if random.random() < 0.8]
        extra = [(FIELD + random.randrange(27 * 18), random.randrange(256)) for _ in range(random.randrange(4))]
        yield case(random, unit_type, side, attacking, settlement, attackers, defenders, number, taken=taken,
                   extra_cells=extra)
