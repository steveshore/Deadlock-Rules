# Formula of 0x423f19 FireDelayOfBattleUnit, from
# rewrite\pseudocode\09_battles\0x423f19_FireDelayOfBattleUnit.md
# Its callees 0x42408a and 0x42402a run as their own formula files.
ADDRESS = 0x423f19
KEEP = 40
UNIT_SIZE = 0x38
UNIT_TABLE = 0x498540                # 24-byte records by unit type
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_TABLE = 0x4b8600                # i16, working race table: row r at + 14 x r, word per race


def formula(m, unit):
    unit_type = m.u32(unit + 0x4)                                            # 0x423f23
    delay = m.i8(u32(0x498556 + unit_type * 24))                             # 0x423f26-0x423f31 unit table byte 22
    if (m.call(0x42408a, unit, site=0x423f35) != 0 or                        # 0x423f34-0x423f3d Mind Control
            m.call(0x42402a, unit, site=0x423f3f) != 0):                     # 0x423f3e-0x423f46 Mind Blast
        delay = i32(delay + delay)                                           # 0x423f48-0x423f4d
    lowest = 0                                                               # 0x423f50-0x423f52
    if lowest > delay:                                                       # 0x423f55-0x423f62 signed
        delay = lowest
    return delay                                                             # 0x423f65


def case(random, unit_type, owner=0, race=0, target_type=None, table=None, rows=None, order=0):
    fields = [[0x4, 'u32', unit_type], [0x9, 'u8', order], [0x18, 'u8', owner]]
    records = {'unit': {'size': UNIT_SIZE, 'fields': fields}}
    if target_type is not None:
        fields.append([0x28, 'ptr', {'record': 'target'}])
        records['target'] = {'size': UNIT_SIZE, 'fields': [[0x4, 'u32', target_type]]}
    g = [[PLAYER_RACE + owner * 0x25e, 'i8', race]]
    for byte, value in (table or {}).items():
        g.append([u32(UNIT_TABLE + unit_type * 24 + byte), 'i8', value])
    for row, value in (rows or {}).items():
        g.append([u32(RACE_TABLE + row * 14 + race * 2), 'i16', value])
    return {'arguments': {'unit': {'record': 'unit'}}, 'records': records, 'globals': g}


def cases(random, runs):
    for unit_type in range(25):
        c = case(random, unit_type)
        c['note'] = 'unit type %d with the exe\'s own fire delay' % unit_type
        yield c
    for target_type in range(25):
        c = case(random, 15, 2, 2, target_type, rows={25: 3, 26: 9})
        c['note'] = 'Command Corps with Mind Blast 3 and Mind Control 9 aiming at type %d' % target_type
        yield c
    for mind_control, mind_blast in ((0, 0), (9, 0), (0, 3), (9, 3), (-1, 0), (0, -1)):
        for delay in (-128, -1, 0, 1, 63, 64, 127):
            c = case(random, 15, 1, 1, 1, table={22: delay}, rows={25: mind_blast, 26: mind_control})
            c['note'] = 'fire delay %d, Mind Control %d, Mind Blast %d' % (delay, mind_control, mind_blast)
            yield c
    c = case(random, 15, table={22: 10}, rows={25: 3, 26: 9})
    c['note'] = 'Command Corps with no target'
    yield c
    for unit_type in (0xffffffff, 25):
        c = case(random, unit_type)
        c['note'] = 'unit type %d, which no caller passes' % i32(unit_type)
        yield c
    for _ in range(runs):
        race = random.randrange(-1, 8)
        unit_type = random.choice([15, 15, random.randrange(25)])
        table = {22: random.choice([random.randrange(0, 20), sx8(random.getrandbits(8))])} if random.random() < 0.6 else {}
        rows = {r: random.choice([0, random.randrange(1, 12), sx16(random.getrandbits(16))])
                for r in (25, 26) if random.random() < 0.7}
        yield case(random, unit_type, random.choice([random.randrange(8), random.randrange(256)]), race,
                   random.randrange(25) if random.random() < 0.85 else None, table, rows)
