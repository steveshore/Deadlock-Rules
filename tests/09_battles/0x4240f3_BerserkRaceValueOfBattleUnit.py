# Formula of 0x4240f3 BerserkRaceValueOfBattleUnit, from
# rewrite\pseudocode\09_battles\0x4240f3_BerserkRaceValueOfBattleUnit.md
ADDRESS = 0x4240f3
KEEP = 40
UNIT_SIZE = 0x38
UNIT_TABLE_CLASS = 0x49854b          # i8, unit table byte 11 class (24-byte records from 0x498540)
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_ROW = 0x4b877a                  # i16, race table row 27 Berserk switch, word per race


def formula(m, unit):
    if m.u8(unit + 0x9) != 1:                                                # 0x4240f9-0x4240fd battle order not Berserk
        return 0                                                             # 0x42412c
    if m.i8(u32(UNIT_TABLE_CLASS + m.u32(unit + 0x4) * 24)) != 1:            # 0x4240ff-0x42410e not infantry
        return 0
    owner = m.u8(unit + 0x18)                                                # 0x424110
    race = m.i8(PLAYER_RACE + owner * 0x25e)                                 # 0x424114-0x42411a
    value = m.i16(u32(RACE_ROW + race * 2))                                  # 0x424122
    return value                                                             # 0x42412a


def case(random, unit_type, order, owner, race, value):
    c = {'arguments': {'unit': {'record': 'unit'}},
         'records': {'unit': {'size': UNIT_SIZE, 'fields': [
             [0x4, 'u32', unit_type], [0x9, 'u8', order], [0x18, 'u8', owner]]}},
         'globals': [[PLAYER_RACE + owner * 0x25e, 'i8', race]]}
    if value is not None:
        c['globals'].append([u32(RACE_ROW + race * 2), 'i16', value])
    return c


def cases(random, runs):
    for unit_type in range(25):
        c = case(random, unit_type, 1, 0, 0, 1)
        c['note'] = 'Berserk order, unit type %d (the exe\'s class table)' % unit_type
        yield c
    for order in (0, 2, 3, 4, 5, 255):
        c = case(random, 0, order, 0, 0, 1)
        c['note'] = 'battle order %d, infantry' % order
        yield c
    for race in range(7):
        c = case(random, 0, 1, race, race, None)
        c['note'] = 'race %d with the exe\'s own race table row 27' % race
        yield c
    for race, value in ((-1, 5), (-128, -1), (127, -32768), (3, 32767), (0, 0)):
        c = case(random, 0, 1, 255, race, value)
        c['note'] = 'owner 255, race %d, value %d (sign extension)' % (race, value)
        yield c
    for unit_type in (0xffffffff, 25, 26):
        c = case(random, unit_type, 1, 0, 0, 7)
        c['note'] = 'unit type %d, which no caller passes (reads the neighbouring table bytes)' % i32(unit_type)
        yield c
    for _ in range(runs):
        yield case(random, random.randrange(25), random.choice([1, 1, random.randrange(6), random.randrange(256)]),
                   random.choice([random.randrange(8), random.randrange(256)]), random.randrange(-2, 14),
                   random.choice([None, random.randrange(-3, 12), sx16(random.getrandbits(16))]))
