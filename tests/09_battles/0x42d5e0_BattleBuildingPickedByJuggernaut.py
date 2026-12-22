# Formula of 0x42d5e0 BattleBuildingPickedByJuggernaut, from
# rewrite\pseudocode\09_battles\0x42d5e0_BattleBuildingPickedByJuggernaut.md
# Its callee 0x424132 JuggernautRaceValueOfBattleUnit runs as its own formula file.
ADDRESS = 0x42d5e0
KEEP = 40
UNIT_SIZE = 0x38
BATTLE_SIZE = 0x68
BUILDING_SIZE = 0x14
CURRENT_BATTLE = 0x4d10c4
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
JUGGERNAUT_ROW = 0x4b8788            # i16, race table row 28 Juggernaut switch, word per race
INFANTRY = (1, 2, 3, 4, 22)          # the unit types of class 1 in the exe's table


def formula(m, building):
    unit = m.u32(m.u32(CURRENT_BATTLE) + 0x58)                               # 0x42d5e8-0x42d5ed
    while unit != 0:                                                         # 0x42d5f0-0x42d5f2, 0x42d60d-0x42d60f
        if m.u32(unit + 0x2c) == building and m.call(0x424132, unit, site=0x42d5fa) != 0:   # 0x42d5f4-0x42d601
            return 1                                                         # 0x42d603-0x42d608
        unit = m.u32(unit + 0x30)                                            # 0x42d60a
    return 0                                                                 # 0x42d611


def case(random, units, races, switches, asked='building'):
    """units: [(type, order, owner, building aim)] in list order; aim is 'building', 'other' or 0.
    races: {owner: race}; switches: {race: row 28 value}."""
    records = {'battle': {'size': BATTLE_SIZE, 'fields': [[0x58, 'ptr', {'record': 'u0'} if units else 0]]},
               'building': {'size': BUILDING_SIZE, 'fields': [[0x4, 'i16', 1]]},
               'other': {'size': BUILDING_SIZE, 'fields': [[0x4, 'i16', 2]]}}
    for k, (unit_type, order, owner, aim) in enumerate(units):
        records['u%d' % k] = {'size': UNIT_SIZE, 'fields': [
            [0x4, 'u32', unit_type], [0x9, 'u8', order], [0x18, 'u8', owner],
            [0x2c, 'ptr', {'record': aim} if aim else 0],
            [0x30, 'ptr', {'record': 'u%d' % (k + 1)} if k + 1 < len(units) else 0]]}
    g = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}]]
    for owner, race in races.items():
        g.append([PLAYER_RACE + owner * 0x25e, 'i8', race])
    for race, value in switches.items():
        g.append([u32(JUGGERNAUT_ROW + race * 2), 'i16', value])
    return {'arguments': {'building': {'record': asked} if asked else 0}, 'records': records, 'globals': g}


def cases(random, runs):
    tarth = {3: 5}
    on = {5: 1}
    c = case(random, [], tarth, on)
    c['note'] = 'empty battle list'
    yield c
    for unit_type in range(25):
        c = case(random, [(unit_type, 2, 3, 'building')], tarth, on)
        c['note'] = 'unit type %d on the Juggernaut order aims at the building' % unit_type
        yield c
    for order in (0, 1, 3, 4, 255):
        c = case(random, [(1, order, 3, 'building')], tarth, on)
        c['note'] = 'infantry on battle order %d aims at the building' % order
        yield c
    for value in (0, 1, -1, -32768):
        c = case(random, [(1, 2, 3, 'building')], tarth, {5: value})
        c['note'] = 'Juggernaut switch %d' % value
        yield c
    c = case(random, [(1, 2, 3, 'other'), (1, 2, 3, 0), (1, 0, 3, 'building'), (1, 2, 3, 'building')], tarth, on)
    c['note'] = 'the Juggernaut aiming at the building is last on the list'
    yield c
    c = case(random, [(1, 2, 3, 0), (2, 2, 3, 0)], tarth, on, asked=0)
    c['note'] = 'asked about building 0: a Juggernaut with no building target counts'
    yield c
    c = case(random, [(1, 2, 255, 'building')], {255: -1}, {-1: 1})
    c['note'] = 'owner 255, race -1'
    yield c
    for _ in range(runs):
        n = random.randrange(0, 7)
        units = [(random.choice([random.randrange(25), random.choice(INFANTRY)]),
                  random.choice([2, 2, 0, 1, random.randrange(256)]), random.randrange(8),
                  random.choice(['building', 'building', 'other', 0])) for _ in range(n)]
        races = {o: random.randrange(7) for o in range(8) if random.random() < 0.8}
        switches = {r: random.choice([0, 1, sx16(random.getrandbits(16))]) for r in range(7) if random.random() < 0.6}
        yield case(random, units, races, switches, random.choice(['building', 'building', 'other']))
