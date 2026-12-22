# Formula of 0x42f9eb BattleEndCheckWithTickLimit, from
# rewrite\pseudocode\09_battles\0x42f9eb_BattleEndCheckWithTickLimit.md
# BattleIsSkipped 0x42b7cd and BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e3da run as the exe's own code
# and as their formula files (and 0x42e3da's callees as theirs).
# Stubbed on both sides, the boundary stubs of 0x42e3da's formula file (calls and arguments logged and compared):
#   SpriteFreeWithAttachedSprites 0x421841 and SoundEffectJuggernautLoopStop 0x452995: answer None;
#   RouteSearchToTarget 0x422f9c: None; TerritoryHasRoomForUnitType 0x422521: (0, 1, 1, territory address)
#   [unit type % 4]; UnitBoardSeaTransport 0x42243d: 0; UnitListValidateAll 0x422029 and
#   DebugLogMessageWrite 0x430287: 0.
ADDRESS = 0x42f9eb
KEEP = 20
STUBS = {0x421841: None,
         0x452995: None,
         0x422f9c: None,
         0x422521: lambda a: (0, 1, 1, a[0])[a[1] % 4],
         0x42243d: 0,
         0x422029: 0,
         0x430287: 0}
TICK = 0x4bfdc0                 # u32, battle tick
END_TICK = 0x4bfdc4             # i32, end tick (-1 while both sides stand)
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
BATTLE = 0x4d10c4               # ptr, current battle record
REPLAY = 0x478f44               # u32, watched battle replay flag
PLAYER_RACE = 0x4ed50e          # i8, player records + 2 race (0x25e-byte records)
RACE_JUGGERNAUT = 0x4b8788      # i16, race table row 28 Juggernaut switch, word per race
TERRITORIES = 0x4f241e          # territory records, 0x6ce bytes each
TERRITORY_SIZE = 0x6ce
BATTLE_UNIT_SIZE = 0x38
MAP_UNIT_SIZE = 0x60
WARHEADS = (16, 17, 18)


def formula(m):
    if m.u32(TICK) > 0x2ee:                                                  # 0x42f9ef-0x42f9f9 unsigned
        return 1                                                             # 0x42f9fb
    if m.u32(TICK) == 0x2ee:                                                 # 0x42fa03-0x42fa0d tick 750
        if m.call(0x42b7cd, site=0x42fa0f) == 0:                             # 0x42fa0f-0x42fa16 BattleIsSkipped
            unit = m.u32(m.u32(BATTLE) + 0x58)                               # 0x42fa18-0x42fa1d
            while unit != 0:                                                 # 0x42fa20-0x42fa22, 0x42fa48-0x42fa4a
                side = m.u8(unit + 0x18)                                     # 0x42fa24-0x42fa26
                is_attacker = 1 if side == m.i16(m.u32(BATTLE) + 0x8) else 0   # 0x42fa29-0x42fa38
                if is_attacker != 0:                                         # 0x42fa3b-0x42fa3d
                    m.call(0x42e3da, unit, site=0x42fa40)                    # 0x42fa3f-0x42fa40
                unit = m.u32(unit + 0x30)                                    # 0x42fa45
            m.set_u32(ATTACKERS_ALIVE, 0)                                    # 0x42fa4c-0x42fa4e
        m.set_u32(TICK, m.u32(TICK) + 1)                                     # 0x42fa53
        return 1                                                             # 0x42fa59
    if m.call(0x42b7cd, site=0x42fa61) == 0:                                 # 0x42fa61-0x42fa68
        return 0                                                             # 0x42fa6a
    if m.u32(END_TICK) == 0xffffffff:                                        # 0x42fa6f-0x42fa76
        m.set_u32(END_TICK, m.u32(TICK) + 20)                                # 0x42fa78-0x42fa80
    return 1 if m.u32(TICK) >= m.u32(END_TICK) else 0                        # 0x42fa85-0x42fa93 unsigned


def case(random, tick, end_tick, defenders, attackers, attacking, units, replay=0):
    """units: [dict(side, type, alive, order, retreat, move)] in list order; move=True gives the unit a map unit
    whose retreat territory is its owner's own land with a route cost of 1."""
    records = {'battle': {'size': 0x68, 'fields': [
        [0x8, 'i16', attacking], [0x58, 'ptr', {'record': 'u0'} if units else 0]]}}
    g = [[TICK, 'u32', tick], [END_TICK, 'u32', end_tick], [DEFENDERS_ALIVE, 'u32', defenders],
         [ATTACKERS_ALIVE, 'u32', attackers], [BATTLE, 'ptr', {'record': 'battle'}], [REPLAY, 'u32', replay]]
    races = set()
    for k, u in enumerate(units):
        side = u['side']
        fields = [[0x4, 'u32', u['type']], [0x9, 'u8', u.get('order', 0)], [0x14, 'i16', u.get('retreat', -1)],
                  [0x17, 'u8', u.get('alive', 1)], [0x18, 'u8', side],
                  [0x19, 'u8', random.randrange(27)], [0x1a, 'u8', random.randrange(18)],
                  [0x1b, 'u8', random.randrange(27)], [0x1c, 'u8', random.randrange(18)],
                  [0x24, 'u32', random.getrandbits(32)],
                  [0x30, 'ptr', {'record': 'u%d' % (k + 1)} if k + 1 < len(units) else 0]]
        if side not in races:
            races.add(side)
            race = random.randrange(7)
            g += [[PLAYER_RACE + side * 0x25e, 'i8', race],
                  [RACE_JUGGERNAUT + race * 2, 'i16', random.choice([0, 1])]]
        if u.get('move'):
            retreat = u['retreat']
            fields.append([0x0, 'ptr', {'record': 'm%d' % k}])
            records['h%d' % k] = {'size': TERRITORY_SIZE, 'fields': [
                [0x20, 'u8', side], [0x21, 'u8', 1], [0x76, 'ptr', {'record': 'm%d' % k}]]}
            records['m%d' % k] = {'size': MAP_UNIT_SIZE, 'fields': [
                [0x0, 'u16', random.randrange(1, 400)], [0x6, 'i8', u['type']], [0x8, 'i8', side],
                [0xa, 'u8', random.randrange(256)], [0x38, 'u32', random.getrandbits(32)],
                [0x3c, 'ptr', {'record': 'h%d' % k}], [0x40, 'u32', random.getrandbits(32)],
                [0x44, 'u32', random.getrandbits(32)]]}
            t = TERRITORIES + retreat * TERRITORY_SIZE
            g += [[t + 0x20, 'u8', side], [t + 0x21, 'u8', 1], [t + 0x662 + side * 2, 'i16', 1]]
        records['u%d' % k] = {'size': BATTLE_UNIT_SIZE, 'fields': fields}
    return {'records': records, 'globals': g}


def two_sides(random, moves=False):
    units = [dict(side=1, type=1), dict(side=2, type=5), dict(side=1, type=16, order=2),
             dict(side=2, type=1, alive=0), dict(side=1, type=1, alive=0)]
    if moves:
        units[0].update(retreat=10, move=True)
        units[2].update(retreat=11, move=True)
    return units


def cases(random, runs):
    for tick in (0, 1, 749, 750, 751, 0x7fffffff, 0x80000000, 0xffffffff):
        for defenders, attackers in ((3, 2), (3, 0), (0, 2), (0, 0)):
            c = case(random, tick, 0xffffffff, defenders, attackers, 1, two_sides(random), replay=1)
            c['note'] = 'tick %d, defenders alive %d, attackers alive %d, end tick not set (replay)' % (tick, defenders, attackers)
            yield c
    for tick, end_tick in ((0, 20), (5, 25), (25, 25), (26, 25), (24, 25), (100, 0), (0, 0x7fffffff), (100, 0xfffffffe)):
        c = case(random, tick, end_tick, 3, 0, 1, two_sides(random))
        c['note'] = 'a side gone: tick %d, end tick %d' % (tick, i32(end_tick))
        yield c
    c = case(random, 0xffffffec, 0xffffffff, 3, 0, 1, two_sides(random))
    c['note'] = 'a side gone at tick 0xffffffec, which no caller reaches (the end tick wraps to 0)'
    yield c
    c = case(random, 750, 0xffffffff, 3, 2, 1, two_sides(random))
    c['note'] = 'tick 750, both stand, live run: attackers leave, retreat territory -1'
    yield c
    c = case(random, 750, 0xffffffff, 3, 2, 1, two_sides(random, moves=True))
    c['note'] = 'tick 750, both stand, live run: two attackers move to their retreat territories'
    yield c
    c = case(random, 750, 0xffffffff, 3, 2, 1, [])
    c['note'] = 'tick 750, both stand, empty battle list'
    yield c
    for attacking, side in ((-1, 255), (255, 255), (0x100, 0)):
        c = case(random, 750, 0xffffffff, 3, 2, attacking, [dict(side=side, type=1), dict(side=0, type=2)], replay=1)
        c['note'] = 'tick 750, attacking player %d, side %d' % (attacking, side)
        yield c
    c = case(random, 750, 0xffffffff, 0, 2, 1, [dict(side=1, type=16), dict(side=1, type=1)], replay=1)
    c['note'] = 'tick 750, no defenders, a living warhead: attackers leave'
    yield c
    for _ in range(runs):
        n = random.randrange(0, 6)
        attacking = random.randrange(4)
        replay = random.choice([0, 1])
        units = []
        for k in range(n):
            u = dict(side=random.randrange(4), type=random.choice([random.randrange(25), random.choice(WARHEADS)]),
                     alive=random.choice([0, 1, 1, 0xff]), order=random.choice([0, 2, 2, 1]))
            if replay == 0 and random.random() < 0.4:
                u.update(retreat=20 + k, move=True)
            units.append(u)
        tick = random.choice([750, 750, 749, 751, random.randrange(0, 760), random.getrandbits(32)])
        end_tick = random.choice([0xffffffff, 0xffffffff, tick + random.randrange(-3, 25), random.randrange(0, 800)])
        yield case(random, tick, u32(end_tick), random.choice([0, 1, 3]), random.choice([0, 1, 4]),
                   attacking, units, replay)
