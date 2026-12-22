# Formula of 0x423eab MoveDelayOfBattleUnit, from
# rewrite\pseudocode\09_battles\0x423eab_MoveDelayOfBattleUnit.md
# Its callee 0x424132 runs as its own formula file.
ADDRESS = 0x423eab
KEEP = 40
UNIT_SIZE = 0x38
UNIT_TABLE = 0x498540                # 24-byte records by unit type
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_TABLE = 0x4b8600                # i16, working race table: row r at + 14 x r, word per race


def formula(m, unit):
    base_delay = m.i8(u32(0x498555 + m.u32(unit + 0x4) * 24))               # 0x423eb5-0x423ebb unit table byte 21
    owner = m.u8(unit + 0x18)                                                # 0x423ec3-0x423ec5
    race = m.i8(PLAYER_RACE + owner * 0x25e)                                 # 0x423ec8-0x423ece
    move_delay = i32(base_delay + m.i16(u32(0x4b8830 + race * 2)))           # 0x423ed6-0x423ee0 race table row 40
    if m.call(0x424132, unit, site=0x423ee4) != 0:                           # 0x423ee3-0x423eeb Juggernaut
        move_delay = quotient(move_delay, 2)                                 # 0x423eed-0x423ef8 idiv
    least = 0                                                                # 0x423efb-0x423efd
    if least > move_delay:                                                   # 0x423f00-0x423f0d signed
        move_delay = least
    return move_delay                                                        # 0x423f10


def case(random, unit_type, order=0, owner=0, race=0, table=None, rows=None):
    g = [[PLAYER_RACE + owner * 0x25e, 'i8', race]]
    for byte, value in (table or {}).items():
        g.append([u32(UNIT_TABLE + unit_type * 24 + byte), 'i8', value])
    for row, value in (rows or {}).items():
        g.append([u32(RACE_TABLE + row * 14 + race * 2), 'i16', value])
    return {'arguments': {'unit': {'record': 'unit'}},
            'records': {'unit': {'size': UNIT_SIZE, 'fields': [
                [0x4, 'u32', unit_type], [0x9, 'u8', order], [0x18, 'u8', owner]]}},
            'globals': g}


def cases(random, runs):
    for unit_type in range(25):
        for race in (0, 4):
            c = case(random, unit_type, 0, race, race)
            c['note'] = 'unit type %d, race %d, the exe\'s own tables' % (unit_type, race)
            yield c
    for delay, change in ((0, 0), (1, 0), (-1, 0), (3, 0), (-3, 0), (5, -2), (-128, -32768), (127, 32767),
                          (0, -1), (2, -5)):
        for switch in (0, 1):
            c = case(random, 0, 2, 0, 0, {11: 1, 21: delay}, {28: switch, 40: change})
            c['note'] = 'move delay %d, race change %d, Juggernaut switch %d (halving rounds toward zero, at least 0)' % (delay, change, switch)
            yield c
    for order in (0, 1, 3):
        c = case(random, 0, order, 0, 0, {11: 1, 21: 9}, {28: 1, 40: 0})
        c['note'] = 'battle order %d: no Juggernaut' % order
        yield c
    for unit_type in (0xffffffff, 25):
        c = case(random, unit_type)
        c['note'] = 'unit type %d, which no caller passes' % i32(unit_type)
        yield c
    c = case(random, 0, 0, 255, -128, {}, {40: 7})
    c['note'] = 'owner 255, race -128'
    yield c
    for _ in range(runs):
        race = random.randrange(-1, 8)
        table = {}
        if random.random() < 0.5:
            table[21] = random.choice([random.randrange(0, 20), sx8(random.getrandbits(8))])
        if random.random() < 0.4:
            table[11] = random.choice([1, random.randrange(-2, 13)])
        rows = {r: random.choice([0, random.randrange(-5, 12), sx16(random.getrandbits(16))])
                for r in (28, 40) if random.random() < 0.6}
        yield case(random, random.randrange(25), random.choice([0, 2, 2, random.randrange(256)]),
                   random.choice([random.randrange(8), random.randrange(256)]), race, table, rows)
