# Formula of 0x42b768 BattleIsMissileOnly, from
# rewrite\pseudocode\09_battles\0x42b768_BattleIsMissileOnly.md
ADDRESS = 0x42b768
KEEP = 40
UNIT_SIZE = 0x38
BATTLE_SIZE = 0x68
CURRENT_BATTLE = 0x4d10c4
UNIT_TABLE_CLASS = 0x49854b          # i8, unit table byte 11 class (24-byte records from 0x498540)
WARHEADS = (16, 17, 18)              # the unit types of class 9 in the exe's table


def formula(m):
    all_warheads = 1                                                         # 0x42b76a
    defender_has_unit = 0                                                    # 0x42b76f
    unit = m.u32(m.u32(CURRENT_BATTLE) + 0x58)                               # 0x42b771-0x42b776
    while unit != 0:                                                         # 0x42b779-0x42b77b, 0x42b7b5-0x42b7b7
        if m.i8(u32(UNIT_TABLE_CLASS + m.u32(unit + 0x4) * 24)) != 9:        # 0x42b77d-0x42b790
            all_warheads = 0
        side = m.u8(unit + 0x18)                                             # 0x42b792-0x42b794
        if side == m.i16(m.u32(CURRENT_BATTLE) + 0x6):                       # 0x42b797-0x42b7ad
            defender_has_unit = 1
        unit = m.u32(unit + 0x30)                                            # 0x42b7b2
    if all_warheads == 0 and defender_has_unit != 0:                         # 0x42b7b9-0x42b7bf
        return 0                                                             # 0x42b7c1-0x42b7c3
    return 1                                                                 # 0x42b7c5


def case(random, defending, units):
    """units: [(type, side)] in list order."""
    records = {'battle': {'size': BATTLE_SIZE, 'fields': [
        [0x6, 'i16', defending], [0x58, 'ptr', {'record': 'u0'} if units else 0]]}}
    for k, (unit_type, side) in enumerate(units):
        records['u%d' % k] = {'size': UNIT_SIZE, 'fields': [
            [0x4, 'u32', unit_type], [0x18, 'u8', side],
            [0x30, 'ptr', {'record': 'u%d' % (k + 1)} if k + 1 < len(units) else 0]]}
    return {'records': records, 'globals': [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}]]}


def cases(random, runs):
    for unit_type in range(25):
        for side in (2, 5):
            c = case(random, 2, [(unit_type, side)])
            c['note'] = 'one unit of type %d on side %d, defender 2' % (unit_type, side)
            yield c
    for units, note in (([], 'empty battle list'),
                        ([(16, 2), (17, 2), (18, 3)], 'only warheads, some defending'),
                        ([(1, 3), (16, 4)], 'no unit on the defending side'),
                        ([(1, 3), (16, 2)], 'a defending warhead and an attacking infantry'),
                        ([(0xffffffff, 2), (25, 2)], 'unit types -1 and 25, which no caller passes')):
        c = case(random, 2, units)
        c['note'] = 'defender 2: ' + note
        yield c
    for defending, side in ((-1, 255), (255, 255), (-1, 0), (0, 0), (0x100, 0), (7, 7), (-32768, 0)):
        c = case(random, defending, [(1, side)])
        c['note'] = 'defending player %d, side %d (the side is zero-extended, the player sign-extended)' % (defending, side)
        yield c
    for _ in range(runs):
        n = random.randrange(0, 7)
        defending = random.choice([random.randrange(8), random.randrange(8), sx16(random.getrandbits(16))])
        units = [(random.choice([random.randrange(25), random.choice(WARHEADS), random.choice(WARHEADS)]),
                  random.choice([random.randrange(8), defending & 0xff, random.randrange(256)])) for _ in range(n)]
        yield case(random, defending, units)
