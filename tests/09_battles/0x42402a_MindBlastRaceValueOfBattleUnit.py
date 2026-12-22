# Formula of 0x42402a MindBlastRaceValueOfBattleUnit, from
# rewrite\pseudocode\09_battles\0x42402a_MindBlastRaceValueOfBattleUnit.md
ADDRESS = 0x42402a
KEEP = 40
UNIT_SIZE = 0x38
UNIT_TABLE_CLASS = 0x49854b          # i8, unit table byte 11 class (24-byte records from 0x498540)
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_ROW = 0x4b875e                  # i16, race table row 25 Mind Blast, word per race


def formula(m, unit):
    if m.u32(unit + 0x4) != 15:                                              # 0x424030-0x424034
        return 0                                                             # 0x424084
    if m.u32(unit + 0x28) == 0:                                              # 0x424036-0x42403a
        return 0
    target = m.u32(unit + 0x28)                                              # 0x42403c
    if m.i8(u32(UNIT_TABLE_CLASS + m.u32(target + 0x4) * 24)) == 9:          # 0x42403f-0x424050 warhead
        return 0
    target = m.u32(unit + 0x28)                                              # 0x424052
    if m.i8(u32(UNIT_TABLE_CLASS + m.u32(target + 0x4) * 24)) == 10:         # 0x424055-0x424066 fortification
        return 0
    owner = m.u8(unit + 0x18)                                                # 0x424068
    race = m.i8(PLAYER_RACE + owner * 0x25e)                                 # 0x42406c-0x424072
    value = m.i16(u32(RACE_ROW + race * 2))                                  # 0x42407a
    return value                                                             # 0x424082


def case(random, unit_type, target_type, owner, race, value, has_target=True):
    fields = [[0x4, 'u32', unit_type], [0x18, 'u8', owner]]
    records = {'unit': {'size': UNIT_SIZE, 'fields': fields}}
    if has_target:
        fields.append([0x28, 'ptr', {'record': 'target'}])
        records['target'] = {'size': UNIT_SIZE, 'fields': [[0x4, 'u32', target_type]]}
    c = {'arguments': {'unit': {'record': 'unit'}}, 'records': records,
         'globals': [[PLAYER_RACE + owner * 0x25e, 'i8', race]]}
    if value is not None:
        c['globals'].append([u32(RACE_ROW + race * 2), 'i16', value])
    return c


def cases(random, runs):
    for target_type in range(25):
        c = case(random, 15, target_type, 6, 6, 3)
        c['note'] = 'Command Corps aiming at unit type %d (the exe\'s class table; Militia 22 counts here)' % target_type
        yield c
    for unit_type in range(25):
        if unit_type != 15:
            c = case(random, unit_type, 0, 6, 6, 3)
            c['note'] = 'unit type %d is not a Command Corps' % unit_type
            yield c
    c = case(random, 15, 0, 6, 6, 3, has_target=False)
    c['note'] = 'Command Corps with no unit target'
    yield c
    for race in range(7):
        c = case(random, 15, 1, race, race, None)
        c['note'] = 'race %d with the exe\'s own race table row 25' % race
        yield c
    for race, value in ((-1, 5), (-128, -1), (127, -32768), (3, 32767), (0, 0)):
        c = case(random, 15, 1, 255, race, value)
        c['note'] = 'owner 255, race %d, value %d (sign extension)' % (race, value)
        yield c
    for unit_type in (0xffffffff, 25):
        c = case(random, unit_type, 1, 0, 0, 7)
        c['note'] = 'unit type %d, which no caller passes' % i32(unit_type)
        yield c
    for target_type in (0xffffffff, 25, 26):
        c = case(random, 15, target_type, 0, 0, 7)
        c['note'] = 'target type %d, which no caller passes (reads the neighbouring table bytes)' % i32(target_type)
        yield c
    for _ in range(runs):
        yield case(random, random.choice([15, 15, 15, random.randrange(25)]), random.randrange(25),
                   random.choice([random.randrange(8), random.randrange(256)]), random.randrange(-2, 14),
                   random.choice([None, random.randrange(-3, 12), sx16(random.getrandbits(16))]),
                   has_target=random.random() < 0.85)
