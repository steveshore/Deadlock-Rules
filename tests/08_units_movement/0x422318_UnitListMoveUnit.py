# Formula of 0x422318 UnitListMoveUnit, from
# rewrite\pseudocode\08_units_movement\0x422318_UnitListMoveUnit.md
# UnitListValidateAll 0x422029 and DebugLogMessageWrite 0x430287 are stubbed on both sides (the usual boundary
# stubs): their calls and arguments (test number, text address) are compared; both answer 0.
ADDRESS = 0x422318
KEEP = 30
STUBS = {0x422029: 0, 0x430287: 0}
UNIT_SIZE = 0x60
TERRITORY_SIZE = 0x80


def formula(m, unit, territory, from_list, to_list):
    if to_list == from_list:                                                 # 0x422327-0x422329
        return 1                                                             # 0x42232b-0x422330
    m.call(0x422029, 6, site=0x422334)                                       # UnitListValidateAll(6)
    entry = m.u32(from_list)                                                 # 0x422339
    while entry != 0:                                                        # 0x42233b-0x42233d, 0x422397-0x422399
        if unit == entry:                                                    # 0x42233f-0x422341
            if m.u32(unit + 0x58) != 0:                                      # 0x422343-0x42234f
                m.set_u32(m.u32(unit + 0x58) + 0x54, m.u32(unit + 0x54))
            if m.u32(unit + 0x54) != 0:                                      # 0x422352-0x42235e
                m.set_u32(m.u32(unit + 0x54) + 0x58, m.u32(unit + 0x58))
            if unit == m.u32(from_list):                                     # 0x422361-0x422368
                m.set_u32(from_list, m.u32(unit + 0x54))
            if m.u32(to_list) != 0:                                          # 0x42236a-0x422371
                m.set_u32(m.u32(to_list) + 0x58, unit)
            m.set_u32(unit + 0x54, m.u32(to_list))                           # 0x422374-0x422376
            m.set_u32(unit + 0x58, 0)                                        # 0x422379-0x42237b
            m.set_u32(to_list, unit)                                         # 0x42237e
            m.set_u32(unit + 0x3c, territory)                                # 0x422380-0x422383
            m.call(0x422029, 7, site=0x422388)                               # UnitListValidateAll(7)
            return 1                                                         # 0x42238d-0x422392
        entry = m.u32(entry + 0x54)                                          # 0x422394
    m.call(0x430287, 0x477c69, site=0x4223a0)                                # 'Re-Linking an invalid ARMY.'
    return 0                                                                 # 0x4223a5


def lists(random, heads):
    """heads: {(territory record, offset): count}. Builds unit records linked as doubly linked lists.
    Returns (records, {(territory, offset): [unit names]})."""
    records, members = {}, {}
    for territory in sorted({t for t, _ in heads}):
        records[territory] = {'size': TERRITORY_SIZE, 'fields': []}
    for (territory, offset), count in heads.items():
        names = ['%s_%x_unit%d' % (territory, offset, k) for k in range(count)]
        members[(territory, offset)] = names
        if names:
            records[territory]['fields'].append([offset, 'ptr', {'record': names[0]}])
        for k, name in enumerate(names):
            fields = [[0x3c, 'u32', random.getrandbits(32)]]
            if k + 1 < count:
                fields.append([0x54, 'ptr', {'record': names[k + 1]}])
            if k > 0:
                fields.append([0x58, 'ptr', {'record': names[k - 1]}])
            records[name] = {'size': UNIT_SIZE, 'fields': fields}
    return records, members


def case(random, from_count, to_count, which, same=False, stray=False, from_offset=0x76, to_offset=0x76):
    """which: index of the moved unit in the from list. same: to_list is from_list.
    stray: the moved unit is in no list (a unit record of its own)."""
    heads = {('here', from_offset): from_count}
    if not same:
        heads[('there', to_offset)] = to_count
    records, members = lists(random, heads)
    if 'there' not in records:
        records['there'] = {'size': TERRITORY_SIZE, 'fields': []}
    if stray:
        records['stray'] = {'size': UNIT_SIZE, 'fields': [[0x54, 'u32', 0], [0x3c, 'u32', 7]]}
        unit = {'record': 'stray'}
    else:
        unit = {'record': members[('here', from_offset)][which]}
    to = ('here', from_offset) if same else ('there', to_offset)
    return {'arguments': {'unit': unit, 'territory': {'record': 'there'},
                          'from_list': {'record': 'here', 'offset': from_offset},
                          'to_list': {'record': to[0], 'offset': to[1]}},
            'records': records}


def cases(random, runs):
    for from_count, to_count, which, note in ((1, 0, 0, 'only unit to an empty list'),
                                              (1, 3, 0, 'only unit to a list of 3'),
                                              (3, 0, 0, 'first of 3'), (3, 2, 1, 'middle of 3'),
                                              (3, 2, 2, 'last of 3'), (8, 5, 7, 'last of 8')):
        c = case(random, from_count, to_count, which)
        c['note'] = note
        yield c
    c = case(random, 3, 0, 1, same=True)
    c['note'] = 'to_list is from_list: 1, nothing written'
    yield c
    c = case(random, 3, 2, 0, stray=True)
    c['note'] = 'the unit is not in the from list: DEBUG.TXT line, 0'
    yield c
    c = case(random, 0, 2, 0, stray=True)
    c['note'] = 'empty from list: DEBUG.TXT line, 0'
    yield c
    c = case(random, 2, 2, 0, from_offset=0x7a, to_offset=0x76)
    c['note'] = 'invaders to defenders'
    yield c
    for _ in range(runs):
        from_count = random.randrange(0, 7)
        stray = from_count == 0 or random.random() < 0.1
        yield case(random, from_count, random.randrange(0, 5), random.randrange(max(from_count, 1)),
                   same=random.random() < 0.1, stray=stray,
                   from_offset=random.choice([0x76, 0x7a]), to_offset=random.choice([0x76, 0x7a]))
