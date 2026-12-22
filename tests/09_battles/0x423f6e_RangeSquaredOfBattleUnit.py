# Formula of 0x423f6e RangeSquaredOfBattleUnit, from
# rewrite\pseudocode\09_battles\0x423f6e_RangeSquaredOfBattleUnit.md
# Its callees 0x424132, 0x42408a and 0x42402a run as their own formula files.
ADDRESS = 0x423f6e
KEEP = 40
UNIT_SIZE = 0x38
UNIT_TABLE = 0x498540                # 24-byte records by unit type
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_TABLE = 0x4b8600                # i16, working race table: row r at + 14 x r, word per race


def formula(m, unit):
    if m.call(0x424132, unit, site=0x423f79) != 0:                           # 0x423f78-0x423f80 Juggernaut
        return 2                                                             # 0x423f82-0x423f87
    range_ = m.call(0x42408a, unit, site=0x423f8a)                           # 0x423f89-0x423f8f Mind Control
    if range_ == 0:                                                          # 0x423f92-0x423f96
        range_ = m.i8(u32(0x498557 + m.u32(unit + 0x4) * 24))                # 0x423f98-0x423fa6 unit table byte 23
    if m.call(0x42402a, unit, site=0x423faa) != 0:                           # 0x423fa9-0x423fb1 Mind Blast
        range_ = i32(range_ * range_)                                        # 0x423fb3-0x423fb9 imul
    lowest = 2                                                               # 0x423fbc
    if lowest > range_:                                                      # 0x423fc3-0x423fd0 signed
        range_ = lowest
    return range_                                                            # 0x423fd3


def case(random, unit_type, order=0, owner=0, race=0, target_type=None, table=None, rows=None):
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
        c['note'] = 'unit type %d with the exe\'s own range' % unit_type
        yield c
    for target_type in range(25):
        c = case(random, 15, 0, 2, 2, target_type, rows={25: 3, 26: 9})
        c['note'] = 'Command Corps with Mind Blast 3 and Mind Control 9 aiming at type %d' % target_type
        yield c
    for mind_control, mind_blast in ((0, 0), (9, 0), (0, 3), (9, 3), (-1, 0), (0, -1), (-300, 1), (32767, 1),
                                     (-32768, 1)):
        for table_range in (-128, -1, 0, 1, 2, 5, 127):
            c = case(random, 15, 0, 1, 1, 1, {23: table_range}, {25: mind_blast, 26: mind_control})
            c['note'] = 'range %d, Mind Control %d, Mind Blast %d' % (table_range, mind_control, mind_blast)
            yield c
    for switch in (1, -1, 0):
        c = case(random, 0, 2, 0, 0, None, {11: 1, 23: 9}, {28: switch})
        c['note'] = 'infantry on the Juggernaut order, switch %d' % switch
        yield c
    c = case(random, 15, 0, 0, 0, None, {23: 1}, {25: 3, 26: 9})
    c['note'] = 'Command Corps with no target'
    yield c
    for unit_type in (0xffffffff, 25):
        c = case(random, unit_type)
        c['note'] = 'unit type %d, which no caller passes' % i32(unit_type)
        yield c
    for _ in range(runs):
        race = random.randrange(-1, 8)
        unit_type = random.choice([15, 15, random.randrange(25)])
        table = {23: random.choice([random.randrange(0, 12), sx8(random.getrandbits(8))])} if random.random() < 0.6 else {}
        if random.random() < 0.3:
            table[11] = random.choice([1, random.randrange(-2, 13)])
        rows = {r: random.choice([0, random.randrange(1, 12), sx16(random.getrandbits(16))])
                for r in (25, 26, 28) if random.random() < 0.7}
        yield case(random, unit_type, random.choice([0, 2, random.randrange(256)]),
                   random.choice([random.randrange(8), random.randrange(256)]), race,
                   random.randrange(25) if random.random() < 0.85 else None, table, rows)
