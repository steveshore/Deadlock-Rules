# Formula of 0x422886 UnitMoveToTerritory, from
# rewrite\pseudocode\08_units_movement\0x422886_UnitMoveToTerritory.md
# Stubbed on both sides (calls and arguments logged and compared):
#   RouteSearchToTarget 0x422f9c: reaches every territory (0x4350f5 clears flag bits in all, 0x422f15 sets every
#     route cost, 0x4229fb searches); answers nothing (Returns none). The case sets the owner's route cost at the
#     destination (+ 0x662 + 2 x owner) that the routine reads after it.
#   TerritoryHasRoomForUnitType 0x422521 (309 bytes, 4 callees): answer from its arguments, by unit type:
#     (0, 1, 1, territory address)[unit_type % 4] (0 = no room; the territory address stands for a found
#     Sea Transport, not 0).
#   UnitBoardSeaTransport 0x42243d (reaches the task-force code 0x41d65e): answers 0 (the result is not checked).
#   UnitListValidateAll 0x422029 and DebugLogMessageWrite 0x430287 (the usual boundary stubs): answer 0.
# UnitListMoveUnit 0x422318, TransportCargoMoveWithTransport 0x4224ef and UnitLeaveShip 0x4224a2 run as the
# exe's own code and as their formula files.
ADDRESS = 0x422886
KEEP = 40
STUBS = {0x422f9c: None,
         0x422521: lambda a: (0, 1, 1, a[0])[a[1] % 4],
         0x42243d: 0,
         0x422029: 0,
         0x430287: 0}
UNIT_TABLE = 0x498540           # 24-byte records; byte 16 move points, byte 17 move type
UNIT_SIZE = 0x60
TERRITORY_SIZE = 0x670


def formula(m, unit, destination, came_from):
    path_mode = m.i8(0x498551 + m.i8(unit + 0x6) * 24)                       # 0x422895-0x42289c
    if path_mode == 1:                                                       # 0x4228a4-0x4228a9
        path_mode = 5
    flag = u32(0x1000 << (m.u8(unit + 0x8) & 31))                            # 0x4228ae-0x4228b6
    m.call(0x422f9c, m.u32(unit + 0x38), destination, m.i8(0x498550 + m.i8(unit + 0x6) * 24), path_mode,
           m.i8(unit + 0x8), flag, site=0x4228d3)                            # RouteSearchToTarget (stub)
    route_cost = m.i16(destination + 0x662 + m.i8(unit + 0x8) * 2)           # 0x4228d8-0x4228e4
    current = m.u32(unit + 0x3c)                                             # 0x4228e7
    if m.u8(current + 0x20) == m.u8(unit + 0x8):                             # 0x4228ea-0x4228f0
        from_list = u32(current + 0x76)                                      # 0x4228f2-0x4228f8
    else:
        from_list = u32(current + 0x7a)                                      # 0x4228fa-0x4228fd
    if m.i8(0x498550 + m.i8(unit + 0x6) * 24) < route_cost:                  # 0x422900-0x422912
        return 0                                                             # 0x4229f0
    if m.u8(destination + 0x20) == m.u8(unit + 0x8):                         # 0x422918-0x42291e
        if m.call(0x422521, destination, m.i8(unit + 0x6), site=0x422926) == 0:   # 0x422920-0x42292d
            return 0                                                         # 0x422937-0x422939
        to_list = u32(destination + 0x76)                                    # 0x42292f-0x422935
    else:
        terrain = m.u8(destination + 0x21)
        if (terrain == 0 and path_mode == 5) or (terrain != 0 and path_mode == 2):   # 0x42293e-0x422952
            return 0                                                         # 0x422954-0x422956
        to_list = u32(destination + 0x7a)                                    # 0x42295b-0x42295e
    m.call(0x422318, unit, destination, from_list, to_list, site=0x422969)   # UnitListMoveUnit
    mission = m.i8(unit + 0x25)
    if mission == 10 or (mission == 12 and m.u8(destination + 0x20) != m.u8(unit + 0x8)):   # 0x42296e-0x422986
        m.set_u8(unit + 0x25, 0)                                             # 0x422988
    if m.i8(unit + 0x6) == 12:                                               # 0x42298c-0x422993
        m.call(0x4224ef, unit, destination, from_list, to_list, site=0x42299d)   # TransportCargoMoveWithTransport
    elif path_mode == 5:                                                     # 0x4229a4-0x4229a7
        if m.u32(unit + 0x48) != 0:                                          # 0x4229a9-0x4229ad
            m.call(0x4224a2, unit, site=0x4229b0)                            # UnitLeaveShip
        if m.u8(destination + 0x21) == 0:                                    # 0x4229b5-0x4229b9
            m.call(0x42243d, unit, site=0x4229bc)                            # UnitBoardSeaTransport (stub)
    m.set_u8(unit + 0xa, m.u8(0x498550 + m.i8(unit + 0x6) * 24) - (route_cost & 0xff))   # 0x4229c1-0x4229d2
    if came_from != 0:                                                       # 0x4229d5-0x4229d9
        m.set_u32(unit + 0x40, came_from)                                    # 0x4229db-0x4229e1
    else:
        m.set_u32(unit + 0x40, m.u32(unit + 0x3c))                           # 0x4229e3-0x4229e6
    return 1                                                                 # 0x4229e9-0x4229ee


def case(random, unit_type, owner, route_cost, here_owner, there_owner, terrain, mission=0,
         table=None, came_from=0, same=False, in_list=True, others=1, cargo=(), ship=None, to_count=1):
    """table: None for the exe's own unit table, else (move points, move type) set for the unit type.
    same: the destination is the current territory. cargo: cargo slots of a Sea Transport, each 'unit%d'
    (another unit of the current list) or None. ship: None, 'on' (the unit in a ship's slot 1) or 'off'
    (linked, but not in a slot)."""
    globals_ = []
    if table is not None:
        globals_ += [[UNIT_TABLE + unit_type * 24 + 16, 'i8', table[0]],
                     [UNIT_TABLE + unit_type * 24 + 17, 'i8', table[1]]]
    here_head = 0x76 if here_owner == owner & 0xff else 0x7a
    records = {'here': {'size': TERRITORY_SIZE, 'fields': [[0x20, 'u8', here_owner], [0x21, 'u8', random.choice([0, 1, 2])]]}}
    if not same:
        records['there'] = {'size': TERRITORY_SIZE, 'fields': [[0x20, 'u8', there_owner], [0x21, 'u8', terrain]]}
    destination = 'here' if same else 'there'
    records[destination]['fields'].append([0x662 + sx8(owner) * 2, 'i16', route_cost])
    if same:
        records['here']['fields'][0][2] = there_owner
        records['here']['fields'][1][2] = terrain
        here_head = 0x76 if there_owner == owner & 0xff else 0x7a
    # the current territory's list: the unit first (when in_list), then `others` other units
    names = (['unit'] if in_list else []) + ['unit%d' % k for k in range(others)]
    for k, name in enumerate(names):
        fields = [[0x3c, 'ptr', {'record': 'here'}]]
        if k + 1 < len(names):
            fields.append([0x54, 'ptr', {'record': names[k + 1]}])
        if k > 0:
            fields.append([0x58, 'ptr', {'record': names[k - 1]}])
        records[name] = {'size': UNIT_SIZE, 'fields': fields}
    if names:
        records['here']['fields'].append([here_head, 'ptr', {'record': names[0]}])
    if not in_list:
        records['unit'] = {'size': UNIT_SIZE, 'fields': [[0x3c, 'ptr', {'record': 'here'}]]}
    # the destination's list (joined at the head)
    if not same:
        old = ['old%d' % k for k in range(to_count)]
        for k, name in enumerate(old):
            fields = [[0x3c, 'ptr', {'record': 'there'}]]
            if k + 1 < len(old):
                fields.append([0x54, 'ptr', {'record': old[k + 1]}])
            records[name] = {'size': UNIT_SIZE, 'fields': fields}
        if old:
            records['there']['fields'].append([random.choice([0x76, 0x7a]), 'ptr', {'record': old[0]}])
    fields = records['unit']['fields']
    fields += [[0x0, 'u16', random.randrange(1, 400)], [0x6, 'i8', unit_type], [0x8, 'i8', owner],
               [0xa, 'u8', random.randrange(256)], [0x25, 'i8', mission],
               [0x38, 'u32', random.getrandbits(32)], [0x40, 'u32', random.getrandbits(32)]]
    for slot, entry in enumerate(cargo):
        if entry is not None:
            fields.append([0x48 + 4 * slot, 'ptr', {'record': entry}])
    if ship is not None:
        records['ship'] = {'size': UNIT_SIZE, 'fields': [[0x48, 'u32', 0x1234]]}
        if ship == 'on':
            records['ship']['fields'].append([0x4c, 'ptr', {'record': 'unit'}])
        fields.append([0x48, 'ptr', {'record': 'ship'}])
    if came_from == 'record':
        records['came'] = {'size': 0x10, 'fields': []}
        came_from = {'record': 'came'}
    return {'arguments': {'unit': {'record': 'unit'}, 'destination': {'record': destination},
                          'came_from': came_from},
            'globals': globals_, 'records': records}


def cases(random, runs):
    ground, sea, air = (4, 1), (6, 2), (8, 3)
    # route cost against move points
    for cost, note in ((3, 'cost below the move points'), (4, 'cost equal to the move points'),
                       (5, 'cost one above: refused'), (1000, 'not reached (1000): refused'),
                       (-1, 'cost -1'), (0, 'cost 0')):
        c = case(random, 1, 2, cost, 2, 3, 1, table=ground)
        c['note'] = 'ground unit into land not its own, ' + note
        yield c
    # own destination and room (the stub's answer by unit type % 4: 0 no room, 1, 1, the address)
    for unit_type in (0, 1, 2, 3):
        c = case(random, unit_type, 2, 1, 3, 2, 1, table=ground)
        c['note'] = 'into its own territory, unit type %d (room answer %s)' % (unit_type, ('0', '1', '1', 'address')[unit_type])
        yield c
    # terrain against path mode, destination not its own
    for move, name in ((ground, 'ground'), (sea, 'sea'), (air, 'air'), ((4, 4), 'move type 4'), ((4, 0), 'move type 0')):
        for terrain in (0, 1):
            c = case(random, 5, 1, 2, 1, 4, terrain, table=move, ship='on' if move == ground else None)
            c['note'] = '%s unit into %s not its own' % (name, 'ocean' if terrain == 0 else 'land')
            yield c
    c = case(random, 5, 1, 2, 1, 1, 0, table=ground, ship='on')
    c['note'] = 'ground unit on a ship into its own ocean: leaves the ship, boards one there'
    yield c
    c = case(random, 5, 1, 2, 1, 1, 0, table=ground, ship='off')
    c['note'] = 'ground unit linked to a ship that does not hold it'
    yield c
    c = case(random, 5, 1, 2, 1, 1, 0, table=ground)
    c['note'] = 'ground unit not on a ship into its own ocean'
    yield c
    # missions
    for mission in (10, 12, 11, 0, -1):
        for own in (True, False):
            c = case(random, 1, 3, 1, 3, 3 if own else 5, 1, mission=mission, table=air)
            c['note'] = 'mission %d into %s territory' % (mission, 'its own' if own else 'another\'s')
            yield c
    # Sea Transport
    c = case(random, 12, 2, 2, 2, 2, 0, others=3, cargo=('unit0', None, 'unit2'))
    c['note'] = 'Sea Transport with two cargo units into its own ocean'
    yield c
    c = case(random, 12, 2, 2, 4, 6, 0, others=3, cargo=('unit0', 'unit1', 'unit2'))
    c['note'] = 'Sea Transport with three cargo units from invaders to invaders'
    yield c
    # move points left wrap, came-from
    c = case(random, 7, 0, -100, 0, 1, 1, table=(127, 3), came_from='record')
    c['note'] = 'move points 127, cost -100: low 8 bits; came-from given'
    yield c
    c = case(random, 7, 0, 100, 0, 1, 1, table=(-128, 3))
    c['note'] = 'move points -128 (cost 100): refused'
    yield c
    c = case(random, 7, 0, -32768, 0, 1, 1, table=(5, 3), came_from=0x12345678)
    c['note'] = 'cost -32768, came-from a number'
    yield c
    # odd places
    c = case(random, 1, 2, 1, 2, 2, 1, table=ground, same=True)
    c['note'] = 'destination is the current territory (own): lists the same, nothing moves'
    yield c
    c = case(random, 1, 2, 1, 3, 2, 1, table=ground, in_list=False, others=2)
    c['note'] = 'the unit is not in its current list: DEBUG.TXT line, the move still counts'
    yield c
    c = case(random, 1, -1, 1, 255, 4, 1, table=air)
    c['note'] = 'owner -1 (byte 255): shift 31, route cost at + 0x660'
    yield c
    c = case(random, 1, 6, 1, 6, 0, 1, table=air, to_count=0)
    c['note'] = 'owner 6 into an empty invader list'
    yield c
    for _ in range(runs):
        unit_type = random.randrange(25)
        owner = random.randrange(7)
        table = random.choice([None, None, (random.randrange(0, 12), random.choice([1, 1, 2, 3]))])
        cost = random.choice([random.randrange(-2, 14), 1000])
        here_owner = random.choice([owner, random.randrange(8)])
        there_owner = random.choice([owner, owner, random.randrange(8)])
        terrain = random.choice([0, 0, 1, 2, 3])
        mission = random.choice([0, 10, 12, random.randrange(-1, 20)])
        others = random.randrange(0, 4)
        cargo = ()
        if unit_type == 12 and others:
            cargo = tuple(random.choice([None, 'unit%d' % random.randrange(others)]) for _ in range(3))
        ship = None if unit_type == 12 else random.choice([None, None, 'on', 'off'])
        yield case(random, unit_type, owner, cost, here_owner, there_owner, terrain, mission=mission,
                   table=table, came_from=random.choice([0, 0, 'record', random.getrandbits(32)]),
                   same=random.random() < 0.08, in_list=random.random() < 0.92, others=others,
                   cargo=cargo, ship=ship, to_count=random.randrange(0, 3))
