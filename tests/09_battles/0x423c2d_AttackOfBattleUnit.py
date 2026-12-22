# Formula of 0x423c2d AttackOfBattleUnit, from
# rewrite\pseudocode\09_battles\0x423c2d_AttackOfBattleUnit.md
# Its callees 0x4240f3 and 0x424132 run as their own formula files.
ADDRESS = 0x423c2d
KEEP = 40
UNIT_SIZE = 0x38
UNIT_TABLE = 0x498540                # 24-byte records by unit type
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_TABLE = 0x4b8600                # i16, working race table: row r at + 14 x r, word per race
# class -> race table row address of the attack modifier (jump table 0x423c96); class 0 has none
CLASS_ROW = {7: 0x4b8742, 8: 0x4b8742, 1: 0x4b8742, 2: 0x4b8796, 3: 0x4b87b2, 4: 0x4b87ce,
             5: 0x4b87ce, 6: 0x4b8742, 9: 0x4b87ea, 10: 0x4b8806}


def formula(m, unit):
    attack = m.i8(u32(0x498553 + m.u32(unit + 0x4) * 24))                    # 0x423c38-0x423c46 unit table byte 19
    owner = m.u8(unit + 0x18)                                                # 0x423c49-0x423c4b
    race = m.i8(PLAYER_RACE + owner * 0x25e)                                 # 0x423c4e-0x423c54
    if (m.call(0x4240f3, unit, site=0x423c5d) != 0 or                        # 0x423c5c-0x423c64 Berserk
            m.call(0x424132, unit, site=0x423c67) != 0):                     # 0x423c66-0x423c6e Juggernaut
        attack = i32(attack + attack)                                        # 0x423c70-0x423c75
    klass = m.i8(u32(0x49854b + m.u32(unit + 0x4) * 24))                     # 0x423c78-0x423c7e unit table byte 11 class
    if u32(klass) <= 10:                                                     # 0x423c86-0x423c89 unsigned
        if klass in CLASS_ROW:                                               # switch 0x423c8f; case 0 adds nothing
            attack = i32(attack + m.i16(u32(CLASS_ROW[klass] + race * 2)))   # 0x423cc2-0x423d3f
    if m.u8(unit + 0x16) != 0:                                               # 0x423d42-0x423d46 unpaid flag
        attack = attack >> 1                                                 # 0x423d48 sar
    least = 1                                                                # 0x423d4b
    if least > attack:                                                       # 0x423d52-0x423d5f signed
        attack = least
    return attack                                                            # 0x423d62


def case(random, unit_type, order=0, owner=0, race=0, unpaid=0, table=None, rows=None):
    g = [[PLAYER_RACE + owner * 0x25e, 'i8', race]]
    for byte, value in (table or {}).items():
        g.append([u32(UNIT_TABLE + unit_type * 24 + byte), 'i8', value])
    for row, value in (rows or {}).items():
        g.append([u32(RACE_TABLE + row * 14 + race * 2), 'i16', value])
    return {'arguments': {'unit': {'record': 'unit'}},
            'records': {'unit': {'size': UNIT_SIZE, 'fields': [
                [0x4, 'u32', unit_type], [0x9, 'u8', order], [0x16, 'u8', unpaid], [0x18, 'u8', owner]]}},
            'globals': g}


ROWS = (23, 27, 28, 29, 31, 33, 35, 37)


def cases(random, runs):
    for unit_type in range(25):
        for unpaid in (0, 0xff):
            c = case(random, unit_type, 0, 3, 3, unpaid)
            c['note'] = 'unit type %d, unpaid %d, the exe\'s own tables' % (unit_type, unpaid)
            yield c
    for klass in list(range(-2, 13)) + [-128, 127]:
        c = case(random, 0, 0, 1, 1, 0, {11: klass, 19: 5}, {r: 10 * k for k, r in enumerate(ROWS)})
        c['note'] = 'class %d: which race row is added' % klass
        yield c
    for order in (1, 2):
        for switch in (0, 1, -1):
            c = case(random, 0, order, 0, 0, 0, {11: 1, 19: 6}, {27: switch, 28: switch, 23: 2})
            c['note'] = 'infantry, battle order %d, Berserk and Juggernaut switch %d' % (order, switch)
            yield c
    for attack, modifier, unpaid in ((-128, 0, 0), (-128, -32768, 1), (127, 32767, 1), (0, 0, 0), (1, 0, 1),
                                     (2, 0, 1), (3, 0, 1), (-3, 0, 1), (0, -1, 1), (127, 32767, 0)):
        c = case(random, 0, 2, 0, 0, unpaid, {11: 1, 19: attack}, {28: 1, 23: modifier})
        c['note'] = 'attack %d, modifier %d, unpaid %d under Juggernaut (doubling, halving, at least 1)' % (attack, modifier, unpaid)
        yield c
    for unit_type in (0xffffffff, 25):
        c = case(random, unit_type)
        c['note'] = 'unit type %d, which no caller passes' % i32(unit_type)
        yield c
    c = case(random, 0, 0, 255, -128, 0, {11: 2}, {29: 7})
    c['note'] = 'owner 255, race -128'
    yield c
    for _ in range(runs):
        race = random.randrange(-1, 8)
        table = {}
        if random.random() < 0.5:
            table[19] = random.choice([random.randrange(0, 20), sx8(random.getrandbits(8))])
        if random.random() < 0.4:
            table[11] = random.choice([1, random.randrange(-2, 13)])
        rows = {r: random.choice([0, random.randrange(-5, 12), sx16(random.getrandbits(16))])
                for r in ROWS if random.random() < 0.6}
        yield case(random, random.randrange(25), random.choice([0, 1, 2, random.randrange(256)]),
                   random.choice([random.randrange(8), random.randrange(256)]), race,
                   random.choice([0, 0, 0xff, random.randrange(256)]), table, rows)
