# Formula of 0x42e3da BattleUnitLeaveFieldAndMoveToRetreatTerritory, from
# rewrite\pseudocode\09_battles\0x42e3da_BattleUnitLeaveFieldAndMoveToRetreatTerritory.md
# Stubbed on both sides (calls and arguments logged and compared):
#   SpriteFreeWithAttachedSprites 0x421841 and SoundEffectJuggernautLoopStop 0x452995 (view and sound): answer None.
#   The stubs of UnitMoveToTerritory's formula file (0x422886), which runs as the exe's own code and as its formula:
#     RouteSearchToTarget 0x422f9c: None; TerritoryHasRoomForUnitType 0x422521: (0, 1, 1, territory address)
#     [unit type % 4]; UnitBoardSeaTransport 0x42243d: 0; UnitListValidateAll 0x422029 and DebugLogMessageWrite
#     0x430287: 0.
# JuggernautRaceValueOfBattleUnit 0x424132, UnitMoveToTerritory 0x422886, UnitListMoveUnit 0x422318,
# TransportCargoMoveWithTransport 0x4224ef and UnitLeaveShip 0x4224a2 run as the exe's own code and as their
# formula files.
ADDRESS = 0x42e3da
KEEP = 40
STUBS = {0x421841: None,
         0x452995: None,
         0x422f9c: None,
         0x422521: lambda a: (0, 1, 1, a[0])[a[1] % 4],
         0x42243d: 0,
         0x422029: 0,
         0x430287: 0}
BATTLE = 0x4d10c4               # ptr, current battle record
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
FIELD = 0x4d10cc                # u8, battle field cells (27 x 18)
UNIT_MOVE_TYPE = 0x498551       # i8, unit table byte 17 (24-byte records)
REPLAY = 0x478f44               # u32, watched battle replay flag
TERRITORIES = 0x4f241e          # territory records, 0x6ce bytes each
TERRITORY_SIZE = 0x6ce
PLAYER_RACE = 0x4ed50e          # i8, player records + 2 race (0x25e-byte records)
RACE_JUGGERNAUT = 0x4b8788      # i16, race table row 28 Juggernaut switch, word per race
BATTLE_UNIT_SIZE = 0x38
MAP_UNIT_SIZE = 0x60


def formula(m, unit):
    m.set_u8(unit + 0x17, 0)                                                 # 0x42e3e1
    m.set_u8(unit + 0x19, 0x7f)                                              # 0x42e3e5
    m.set_u8(unit + 0x1a, 0x7f)                                              # 0x42e3e9
    side = m.u8(unit + 0x18)                                                 # 0x42e3ed-0x42e3ef
    battle = m.u32(BATTLE)                                                   # 0x42e3f2
    is_attacker = 1 if side == m.i16(battle + 0x8) else 0                    # 0x42e3f8-0x42e401
    if is_attacker != 0:                                                     # 0x42e404-0x42e406
        m.set_u32(ATTACKERS_ALIVE, m.u32(ATTACKERS_ALIVE) - 1)               # 0x42e408-0x42e40e
    else:
        m.set_u32(DEFENDERS_ALIVE, m.u32(DEFENDERS_ALIVE) - 1)               # 0x42e410
    previous_row = m.i8(unit + 0x1c)                                         # 0x42e416
    previous_column = m.i8(unit + 0x1b)                                      # 0x42e41a
    cell = u32(FIELD + previous_row * 27 + previous_column)
    m.set_u8(cell, m.u8(cell) & 0xfe)                                        # 0x42e41e-0x42e429
    move_type = m.i8(u32(UNIT_MOVE_TYPE + m.u32(unit + 0x4) * 24))           # 0x42e42d-0x42e433
    if move_type == 2:                                                       # 0x42e43b-0x42e43e
        row = m.i8(unit + 0x1a)                                              # 0x42e440
        column = m.i8(unit + 0x19)                                           # 0x42e444
        cell = u32(FIELD + row * 27 + column)
        m.set_u8(cell, m.u8(cell) & 0xfe)                                    # 0x42e448-0x42e453
    if m.u32(REPLAY) != 0:                                                   # 0x42e457-0x42e45e
        m.call(0x421841, m.u32(unit + 0x24), site=0x42e463)                  # SpriteFreeWithAttachedSprites (stub)
        if m.call(0x424132, unit, site=0x42e469) != 0:                       # JuggernautRaceValueOfBattleUnit 0x42e468-0x42e470
            m.call(0x452995, unit, site=0x42e473)                            # SoundEffectJuggernautLoopStop (stub)
        return None                                                          # 0x42e478
    if m.u16(unit + 0x14) == 0xffff:                                         # 0x42e47a-0x42e47f
        return None
    if m.u32(unit + 0x0) == 0:                                               # 0x42e481-0x42e484
        return None
    map_unit = m.u32(unit + 0x0)                                             # 0x42e486
    m.set_u8(map_unit + 0xa, 0x7f)                                           # 0x42e488
    m.set_u32(m.u32(unit + 0x0) + 0x44, 0)                                   # 0x42e48c-0x42e490
    retreat_territory = u32(TERRITORIES + m.i16(unit + 0x14) * 0x6ce)        # 0x42e495-0x42e49f
    if m.call(0x422886, m.u32(unit + 0x0), retreat_territory, 0, site=0x42e4aa) == 0:   # UnitMoveToTerritory 0x42e4a5-0x42e4af
        m.set_u8(unit + 0x19, 0x7e)                                          # 0x42e4b1
    return None                                                              # 0x42e4b5-0x42e4b7


def case(random, side, attacking, unit_type, previous, replay=0, retreat=-1, map_unit=True, order=0,
         owner=None, here_owner=None, there_owner=None, terrain=1, route_cost=1, race_value=None,
         previous_byte=None, ship_byte=None, mission=0):
    records = {'battle': {'size': 0x68, 'fields': [[0x8, 'i16', attacking]]}}
    fields = [[0x4, 'u32', unit_type], [0x9, 'u8', order], [0x14, 'i16', retreat], [0x17, 'u8', 1],
              [0x18, 'u8', side], [0x19, 'u8', random.randrange(27)], [0x1a, 'u8', random.randrange(18)],
              [0x1b, 'u8', previous[0] & 0xff], [0x1c, 'u8', previous[1] & 0xff],
              [0x24, 'u32', random.getrandbits(32)]]
    g = [[BATTLE, 'ptr', {'record': 'battle'}], [REPLAY, 'u32', replay],
         [ATTACKERS_ALIVE, 'u32', random.choice([0, 1, 5, random.getrandbits(32)])],
         [DEFENDERS_ALIVE, 'u32', random.choice([0, 1, 5, random.getrandbits(32)])]]
    if previous_byte is not None and u32(FIELD + sx8(previous[1] & 0xff) * 27 + sx8(previous[0] & 0xff)) >= FIELD:
        # (a byte before the field would overwrite the battle record pointer 0x4d10c4 the case sets)
        g.append([u32(FIELD + sx8(previous[1] & 0xff) * 27 + sx8(previous[0] & 0xff)), 'u8', previous_byte])
    if ship_byte is not None:
        g.append([FIELD + 127 * 27 + 127, 'u8', ship_byte])
    if race_value is not None:
        race = random.randrange(7)
        g += [[PLAYER_RACE + side * 0x25e, 'i8', race], [RACE_JUGGERNAUT + race * 2, 'i16', race_value]]
    if map_unit:
        owner = side if owner is None else owner
        here_owner = owner if here_owner is None else here_owner
        there_owner = owner if there_owner is None else there_owner
        fields.append([0x0, 'ptr', {'record': 'map_unit'}])
        records['here'] = {'size': TERRITORY_SIZE, 'fields': [
            [0x20, 'u8', here_owner], [0x21, 'u8', random.choice([0, 1])],
            [0x76 if here_owner == owner else 0x7a, 'ptr', {'record': 'map_unit'}]]}
        records['map_unit'] = {'size': MAP_UNIT_SIZE, 'fields': [
            [0x0, 'u16', random.randrange(1, 400)], [0x6, 'i8', random.randrange(25) if unit_type is None else unit_type],
            [0x8, 'i8', owner], [0xa, 'u8', random.randrange(256)], [0x25, 'i8', mission],
            [0x38, 'u32', random.getrandbits(32)], [0x3c, 'ptr', {'record': 'here'}],
            [0x40, 'u32', random.getrandbits(32)], [0x44, 'u32', random.getrandbits(32)]]}
        if retreat != -1:
            t = u32(TERRITORIES + retreat * TERRITORY_SIZE)
            g += [[t + 0x20, 'u8', there_owner], [t + 0x21, 'u8', terrain],
                  [t + 0x662 + sx8(owner & 0xff) * 2, 'i16', route_cost]]
    records['unit'] = {'size': BATTLE_UNIT_SIZE, 'fields': fields}
    return {'arguments': {'unit': {'record': 'unit'}}, 'globals': g, 'records': records}


def cases(random, runs):
    for side, attacking, note in ((1, 1, 'attacker'), (2, 1, 'defender'), (255, -1, 'side 255, attacking -1: defender (zero-extended)'),
                                  (0, 0, 'side 0 attacker')):
        c = case(random, side, attacking, 1, (5, 6), previous_byte=0x23)
        c['note'] = note + ', no retreat territory'
        yield c
    for unit_type in range(26):
        c = case(random, 1, 2, unit_type, (3, 4), previous_byte=0xff, ship_byte=0x37)
        c['note'] = 'unit type %d (ships also clear the byte of cell 127, 127)' % unit_type
        yield c
    c = case(random, 1, 2, 1, (-1, -1), previous_byte=0x11)
    c['note'] = 'previous cell (-1, -1): the byte before the field'
    yield c
    c = case(random, 1, 2, 1, (127, 127), previous_byte=0x11)
    c['note'] = 'previous cell (127, 127)'
    yield c
    # watched replay
    for order, unit_type, race_value, note in ((2, 1, 1, 'Juggernaut order, infantry, race value 1: loop stopped'),
                                               (2, 1, 0, 'Juggernaut order, race value 0'),
                                               (0, 1, 1, 'order 0'), (2, 9, 1, 'Juggernaut order, aircraft')):
        c = case(random, 1, 2, unit_type, (5, 5), replay=1, retreat=3, order=order, race_value=race_value)
        c['note'] = 'watched replay: ' + note
        yield c
    c = case(random, 1, 2, 1, (5, 5), replay=0x80000000, retreat=3)
    c['note'] = 'replay flag 0x80000000'
    yield c
    # live run with a retreat territory
    c = case(random, 1, 1, 4, (5, 5), retreat=-1)
    c['note'] = 'retreat territory -1: no move'
    yield c
    c = case(random, 1, 1, 4, (5, 5), retreat=10, map_unit=False)
    c['note'] = 'no map unit (a fortification): no move'
    yield c
    for retreat in (0, 1, 57, -2, 0x7fff // 0x100):
        c = case(random, 1, 1, 4, (5, 5), retreat=retreat, route_cost=1)
        c['note'] = 'ground unit retreats to territory %d (its own)' % retreat
        yield c
    for cost, note in ((4, 'cost equal to the move points'), (5, 'cost above the move points: refused, column 126'),
                       (1000, 'no route: refused')):
        c = case(random, 1, 1, 4, (5, 5), retreat=12, route_cost=cost, there_owner=3)
        c['note'] = 'ground unit into another\'s land, ' + note
        yield c
    for unit_type in (0, 1, 2, 3):
        c = case(random, 2, 1, unit_type, (5, 5), retreat=20)
        c['note'] = 'into its own territory, unit type %d (the room stub answers by type %% 4)' % unit_type
        yield c
    c = case(random, 2, 1, 6, (5, 5), retreat=20, there_owner=4, terrain=1)
    c['note'] = 'ship into land not its own: refused'
    yield c
    c = case(random, 2, 1, 12, (5, 5), retreat=20, terrain=0)
    c['note'] = 'Sea Transport with no cargo into its own ocean'
    yield c
    c = case(random, 2, 1, 4, (5, 5), retreat=20, mission=10, there_owner=3)
    c['note'] = 'mission 10 cleared on the move'
    yield c
    for _ in range(runs):
        side = random.randrange(7)
        attacking = random.choice([side, random.randrange(7), -1])
        unit_type = random.randrange(25)
        retreat = random.choice([-1, random.randrange(0, 100), random.randrange(0, 100), -2])
        replay = random.choice([0, 0, 0, 1])
        yield case(random, side, attacking, unit_type,
                   (random.randrange(-1, 28), random.randrange(-1, 19)), replay=replay, retreat=retreat,
                   map_unit=random.random() < 0.85, order=random.choice([0, 2, 2, random.randrange(20)]),
                   here_owner=random.choice([None, random.randrange(8)]),
                   there_owner=random.choice([None, None, random.randrange(8)]),
                   terrain=random.choice([0, 1, 1, 2]), route_cost=random.choice([0, 1, 2, 3, 5, 9, 1000]),
                   race_value=random.choice([None, 0, 1]), previous_byte=random.choice([None, random.randrange(256)]),
                   ship_byte=random.choice([None, random.randrange(256)]),
                   mission=random.choice([0, 10, 12, random.randrange(20)]))
