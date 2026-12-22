# Formula of 0x423fdc BaseHitChanceOfBattleUnit, from
# rewrite\pseudocode\09_battles\0x423fdc_BaseHitChanceOfBattleUnit.md
# Its callees 0x424132 and 0x4239d9 run as their own formula files.
ADDRESS = 0x423fdc
KEEP = 40
UNIT_SIZE = 0x38
UNIT_TABLE = 0x498540                # 24-byte records by unit type
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_TABLE = 0x4b8600                # i16, working race table: row r at + 14 x r, word per race


def formula(m, unit):
    if m.call(0x424132, unit, site=0x423fe4) != 0:                           # 0x423fe3-0x423feb Juggernaut
        return 100                                                           # 0x423fed-0x423ff2
    rank = m.call(0x4239d9, m.i16(unit + 0xa), site=0x423ff9)                # 0x423ff4-0x423ff9
    chance = i32((rank << 4) - rank)                                         # 0x423ffe-0x424003
    owner = m.u8(unit + 0x18)                                                # 0x424005-0x424007
    race = m.i8(PLAYER_RACE + owner * 0x25e)                                 # 0x42400a-0x424010
    chance = i32(chance + m.i16(u32(0x4b8822 + race * 2)))                   # 0x424018-0x424020 race table row 39
    return i32(chance + 50)                                                  # 0x424022


def case(random, unit_type, order=0, owner=0, race=0, experience=0, table=None, rows=None):
    g = [[PLAYER_RACE + owner * 0x25e, 'i8', race]]
    for byte, value in (table or {}).items():
        g.append([u32(UNIT_TABLE + unit_type * 24 + byte), 'i8', value])
    for row, value in (rows or {}).items():
        g.append([u32(RACE_TABLE + row * 14 + race * 2), 'i16', value])
    return {'arguments': {'unit': {'record': 'unit'}},
            'records': {'unit': {'size': UNIT_SIZE, 'fields': [
                [0x4, 'u32', unit_type], [0x9, 'u8', order], [0xa, 'i16', experience], [0x18, 'u8', owner]]}},
            'globals': g}


def cases(random, runs):
    for experience in (-32768, -1, 0, 99, 100, 101, 400, 401, 32767):
        for change in (0, -50, 7):
            c = case(random, 0, 0, 2, 2, experience, rows={39: change})
            c['note'] = 'experience %d, race change %d' % (experience, change)
            yield c
    for change in (-32768, 32767):
        c = case(random, 0, 0, 2, 2, 401, rows={39: change})
        c['note'] = 'race change %d' % change
        yield c
    for switch in (1, -1, 0):
        c = case(random, 0, 2, 0, 0, 500, {11: 1}, {28: switch, 39: 3})
        c['note'] = 'infantry on the Juggernaut order, switch %d' % switch
        yield c
    for unit_type in range(25):
        c = case(random, unit_type, 2, 6, 6, 150)
        c['note'] = 'unit type %d on the Juggernaut order, the exe\'s own tables' % unit_type
        yield c
    for race in range(7):
        c = case(random, 0, 0, race, race, 250)
        c['note'] = 'race %d with the exe\'s own race table row 39' % race
        yield c
    c = case(random, 0, 0, 255, -128, 0, rows={39: 4})
    c['note'] = 'owner 255, race -128'
    yield c
    for _ in range(runs):
        race = random.randrange(-1, 8)
        table = {11: random.choice([1, random.randrange(-2, 13)])} if random.random() < 0.4 else {}
        rows = {r: random.choice([0, random.randrange(-20, 20), sx16(random.getrandbits(16))])
                for r in (28, 39) if random.random() < 0.6}
        yield case(random, random.randrange(25), random.choice([0, 2, 2, random.randrange(256)]),
                   random.choice([random.randrange(8), random.randrange(256)]), race,
                   random.choice([random.randrange(-10, 600), sx16(random.getrandbits(16))]), table, rows)
