# Formula of 0x4224ef TransportCargoMoveWithTransport, from
# rewrite\pseudocode\08_units_movement\0x4224ef_TransportCargoMoveWithTransport.md
# UnitListMoveUnit 0x422318 runs as the exe's own code and as its formula file; its boundary callees
# UnitListValidateAll 0x422029 and DebugLogMessageWrite 0x430287 are stubbed on both sides (answer 0).
ADDRESS = 0x4224ef
KEEP = 30
STUBS = {0x422029: 0, 0x430287: 0}
UNIT_SIZE = 0x60
TERRITORY_SIZE = 0x80


def formula(m, transport, territory, from_list, to_list):
    slot = 0                                                                 # 0x4224fb
    while True:
        if m.u32(transport + 0x48 + slot * 4) != 0:                          # 0x4224fd-0x422502
            m.call(0x422318, m.u32(transport + 0x48 + slot * 4), territory, from_list, to_list,
                   site=0x42250f)                                            # 0x422504-0x42250f
        slot += 1                                                            # 0x422514
        if not slot < 3:                                                     # 0x422515-0x422518
            break
    return None                                                              # Returns none


def case(random, from_count, to_count, cargo, from_offset=0x76, to_offset=0x76, same=False):
    """The from list holds the transport first, then from_count other units. cargo: 3 entries, None for an
    empty slot, an index into the from list's other units, or 'stray' for a unit in no list."""
    records = {'here': {'size': TERRITORY_SIZE, 'fields': []}, 'there': {'size': TERRITORY_SIZE, 'fields': []}}
    names = ['transport'] + ['unit%d' % k for k in range(from_count)]
    records['here']['fields'].append([from_offset, 'ptr', {'record': names[0]}])
    for k, name in enumerate(names):
        fields = [[0x3c, 'u32', random.getrandbits(32)]]
        if k + 1 < len(names):
            fields.append([0x54, 'ptr', {'record': names[k + 1]}])
        if k > 0:
            fields.append([0x58, 'ptr', {'record': names[k - 1]}])
        records[name] = {'size': UNIT_SIZE, 'fields': fields}
    old = ['old%d' % k for k in range(to_count)]
    if old:
        records['there']['fields'].append([to_offset, 'ptr', {'record': old[0]}])
    for k, name in enumerate(old):
        fields = []
        if k + 1 < len(old):
            fields.append([0x54, 'ptr', {'record': old[k + 1]}])
        if k > 0:
            fields.append([0x58, 'ptr', {'record': old[k - 1]}])
        records[name] = {'size': UNIT_SIZE, 'fields': fields}
    for slot, entry in enumerate(cargo):
        if entry == 'stray':
            records['stray%d' % slot] = {'size': UNIT_SIZE, 'fields': [[0x3c, 'u32', 5]]}
            records['transport']['fields'].append([0x48 + 4 * slot, 'ptr', {'record': 'stray%d' % slot}])
        elif entry is not None:
            records['transport']['fields'].append([0x48 + 4 * slot, 'ptr', {'record': 'unit%d' % entry}])
    to = ('here', from_offset) if same else ('there', to_offset)
    return {'arguments': {'transport': {'record': 'transport'}, 'territory': {'record': 'there'},
                          'from_list': {'record': 'here', 'offset': from_offset},
                          'to_list': {'record': to[0], 'offset': to[1]}},
            'records': records}


def cases(random, runs):
    c = case(random, 0, 2, [None, None, None])
    c['note'] = 'no cargo'
    yield c
    c = case(random, 3, 0, [0, 1, 2])
    c['note'] = 'three cargo units, empty to list'
    yield c
    c = case(random, 3, 2, [None, 2, None])
    c['note'] = 'only slot 1'
    yield c
    c = case(random, 3, 2, [2, None, 0], from_offset=0x7a)
    c['note'] = 'slots 0 and 2, from the invaders'
    yield c
    c = case(random, 2, 1, [0, 'stray', 1])
    c['note'] = 'a cargo unit not in the from list: DEBUG.TXT line'
    yield c
    c = case(random, 2, 1, [0, 0, 1])
    c['note'] = 'the same unit in two slots: the second move finds it missing'
    yield c
    c = case(random, 2, 1, [0, 1, None], same=True)
    c['note'] = 'to_list is from_list: nothing moves'
    yield c
    for _ in range(runs):
        from_count = random.randrange(0, 6)
        cargo = []
        for _ in range(3):
            pick = random.random()
            if pick < 0.35 or from_count == 0:
                cargo.append(None if pick < 0.9 else 'stray')
            elif pick < 0.95:
                cargo.append(random.randrange(from_count))
            else:
                cargo.append('stray')
        yield case(random, from_count, random.randrange(0, 4), cargo,
                   from_offset=random.choice([0x76, 0x7a]), to_offset=random.choice([0x76, 0x7a]),
                   same=random.random() < 0.05)
