# Formula of 0x4227fb UnitRemoveWithCargo, from
# rewrite\pseudocode\08_units_movement\0x4227fb_UnitRemoveWithCargo.md
# UnitListValidateAll 0x422029 and DebugLogMessageWrite 0x430287 are stubbed on both sides (the usual boundary
# stubs, answer 0): their calls and arguments are compared. The callees UnitLeaveShip 0x4224a2,
# UnitListContainsUnit 0x42277d, UnitListRemoveRecordToFreeList 0x42228d and the memory fill 0x45f34c run as
# their formula files, and the routine's call of itself runs through m.call.
ADDRESS = 0x4227fb
KEEP = 30
STUBS = {0x422029: 0, 0x430287: 0}
UNIT_SIZE = 0x60
TERRITORY_SIZE = 0x80
FREE_LIST_HEAD = 0x477944


def formula(m, unit):
    if m.u8(unit + 0x6) == 0:                                                # 0x422804-0x422808
        return None
    territory = m.u32(unit + 0x3c)                                           # 0x42280a
    unit_class = sx8(m.i8(unit + 0x7))                                       # 0x42280d
    if unit_class == 5 or unit_class == 4:                                   # 0x422811-0x422819
        slot = 0                                                             # 0x42281b
        while True:
            if m.u32(unit + 0x48 + slot * 4) != 0:                           # 0x42281d-0x422822
                m.call(0x4227fb, m.u32(unit + 0x48 + slot * 4), site=0x422828)
            slot = slot + 1                                                  # 0x42282d
            if not slot < 3:                                                 # 0x42282e-0x422831
                break
    else:
        if m.u32(unit + 0x48) != 0:                                          # 0x422835-0x422839
            m.call(0x4224a2, unit, site=0x42283c)                            # UnitLeaveShip
    if m.call(0x42277d, unit, u32(territory + 0x76), site=0x422848) != 0:    # 0x422841-0x42284d
        m.call(0x42228d, unit, u32(territory + 0x76), site=0x422854)         # 0x42284f-0x422854
        return None                                                          # 0x422859
    if m.call(0x42277d, unit, u32(territory + 0x7a), site=0x422862) != 0:    # 0x42285b-0x422867
        m.call(0x42228d, unit, u32(territory + 0x7a), site=0x42286e)         # 0x422869-0x42286e
        return None                                                          # 0x422873
    m.call(0x430287, 0x477d63, site=0x42287a)                                # 'A Deleted unit was not in the ...'
    return None


def build(random, units, fillers=True):
    """units: {name: {'type', 'class', 'territory', 'list' (0x76, 0x7a or None), 'ship' (name or None),
    'slots' ([name or None] * 3)}}. Adds filler units to the lists, links each list in a random order
    (doubly), and a free record at the free list head."""
    records = {'here': {'size': TERRITORY_SIZE, 'fields': []}, 'there': {'size': TERRITORY_SIZE, 'fields': []},
               'free': {'size': UNIT_SIZE, 'fields': [[0x58, 'u32', random.getrandbits(32)]]}}
    lists = {(t, o): [] for t in ('here', 'there') for o in (0x76, 0x7a)}
    for name, u in units.items():
        if u.get('list') is not None:
            lists[(u['territory'], u['list'])].append(name)
    all_units = dict(units)
    if fillers:
        for key in lists:
            for k in range(random.randrange(0, 3)):
                name = 'filler_%s_%x_%d' % (key[0], key[1], k)
                all_units[name] = {'type': random.randrange(1, 30), 'class': random.randrange(0, 4),
                                   'territory': key[0], 'list': key[1], 'ship': None, 'slots': [None] * 3}
                lists[key].append(name)
    links = {}
    for key, names in lists.items():
        random.shuffle(names)
        if names:
            records[key[0]]['fields'].append([key[1], 'ptr', {'record': names[0]}])
        for k, name in enumerate(names):
            links[name] = (names[k + 1] if k + 1 < len(names) else None, names[k - 1] if k > 0 else None)
    for name, u in all_units.items():
        fields = [[0x0, 'u16', random.randrange(1, 400)], [0x6, 'u8', u['type']], [0x7, 'i8', u['class']],
                  [0x3c, 'ptr', {'record': u['territory']}]]
        if u.get('ship') is not None:
            fields.append([0x48, 'ptr', {'record': u['ship']}])
        else:
            for slot, entry in enumerate(u.get('slots') or [None] * 3):
                if entry is not None:
                    fields.append([0x48 + 4 * slot, 'ptr', {'record': entry}])
        following, previous = links.get(name, (None, None))
        if following is not None:
            fields.append([0x54, 'ptr', {'record': following}])
        if previous is not None:
            fields.append([0x58, 'ptr', {'record': previous}])
        records[name] = {'size': UNIT_SIZE, 'fields': fields}
    return {'arguments': {'unit': {'record': 'unit'}}, 'records': records,
            'globals': [[FREE_LIST_HEAD, 'ptr', {'record': 'free'}]]}


def plain(type=7, unit_class=0, territory='here', list_=0x76, ship=None, slots=None):
    return {'type': type, 'class': unit_class, 'territory': territory, 'list': list_, 'ship': ship,
            'slots': slots or [None] * 3}


def ship_case(random, unit_class, cargo, list_=0x76):
    """cargo: 3 entries: None, 'carried' (a carried unit, on the ship), 'freed' (a free record, type 0),
    'invader' (a carried unit in the invader list), 'lost' (a carried unit in no list),
    'elsewhere' (a carried unit in the other territory)."""
    units = {'unit': plain(type=random.randrange(1, 30), unit_class=unit_class, list_=list_)}
    slots = []
    for k, kind in enumerate(cargo):
        if kind is None:
            slots.append(None)
            continue
        name = 'cargo%d' % k
        slots.append(name)
        units[name] = plain(type=0 if kind == 'freed' else random.randrange(1, 30),
                            unit_class=random.randrange(0, 4), ship='unit',
                            territory='there' if kind == 'elsewhere' else 'here',
                            list_={'invader': 0x7a, 'lost': None, 'freed': None}.get(kind, 0x76))
    units['unit']['slots'] = slots
    return build(random, units)


def cases(random, runs):
    c = build(random, {'unit': plain(type=0)})
    c['note'] = 'type 0: a free record, nothing done'
    yield c
    c = build(random, {'unit': plain()})
    c['note'] = 'a defender: removed from + 0x76'
    yield c
    c = build(random, {'unit': plain(list_=0x7a)})
    c['note'] = 'an invader: removed from + 0x7a'
    yield c
    c = build(random, {'unit': plain(list_=None)})
    c['note'] = 'in neither list: DEBUG.TXT line'
    yield c
    c = build(random, {'unit': plain(list_=None)}, fillers=False)
    c['note'] = 'both lists empty: DEBUG.TXT line'
    yield c
    c = build(random, {'unit': plain(ship='boat'), 'boat': plain(unit_class=4, slots=[None, 'unit', None])})
    c['note'] = 'a carried unit: leaves its ship, then removed'
    yield c
    c = build(random, {'unit': plain(ship='boat'), 'boat': plain(unit_class=4, slots=[None, None, None])})
    c['note'] = 'a carried unit not on its ship: DEBUG.TXT line of UnitLeaveShip, then removed'
    yield c
    c = ship_case(random, 4, ['carried', 'carried', 'carried'])
    c['note'] = 'Sea Transport with 3 carried units'
    yield c
    c = ship_case(random, 5, [None, 'carried', None])
    c['note'] = 'warship with one carried unit in slot 1'
    yield c
    c = ship_case(random, 4, ['freed', 'invader', 'lost'], list_=0x7a)
    c['note'] = 'Sea Transport (invader) with a freed record, an invader and a unit in no list'
    yield c
    c = ship_case(random, 4, [None, None, None], list_=None)
    c['note'] = 'empty Sea Transport in neither list'
    yield c
    c = build(random, {'unit': plain(unit_class=-1)})
    c['note'] = 'class -1 (signed)'
    yield c
    c = build(random, {'unit': plain(unit_class=6, ship='boat'), 'boat': plain(unit_class=4, slots=['unit', None, None])})
    c['note'] = 'class 6 carried'
    yield c
    for _ in range(runs):
        r = random.random()
        list_ = random.choice([0x76, 0x76, 0x7a, 0x7a, None])
        if r < 0.45:
            yield ship_case(random, random.choice([4, 5]),
                            [random.choice([None, 'carried', 'carried', 'freed', 'invader', 'lost', 'elsewhere'])
                             for _ in range(3)], list_=list_)
        elif r < 0.7:
            slots = [random.choice([None, 'other']) for _ in range(3)]
            slots[random.randrange(3)] = random.choice(['unit', 'unit', None])
            units = {'unit': plain(type=random.randrange(1, 30), unit_class=random.choice([0, 1, 2, 3, 6, -1]),
                                   list_=list_, ship='boat'),
                     'boat': plain(unit_class=random.choice([4, 5]), slots=slots),
                     'other': plain(list_=0x76, ship='boat')}
            yield build(random, units)
        else:
            yield build(random, {'unit': plain(type=random.choice([0, 1, 5, 255]),
                                               unit_class=random.choice([0, 1, 2, 3, 6, 7, -1, -128]),
                                               list_=list_)})
