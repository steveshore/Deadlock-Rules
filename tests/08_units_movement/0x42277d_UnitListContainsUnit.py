# Formula of 0x42277d UnitListContainsUnit, from
# rewrite\pseudocode\08_units_movement\0x42277d_UnitListContainsUnit.md
ADDRESS = 0x42277d
KEEP = 30
UNIT_SIZE = 0x60
TERRITORY_SIZE = 0x80


def formula(m, unit, list_head):
    entry = m.u32(list_head)                                                 # 0x422786
    while entry != 0:                                                        # 0x422788-0x42278a, 0x42279a-0x42279c
        if unit == entry:                                                    # 0x42278c-0x42278e
            return 1                                                         # 0x422790-0x422795
        entry = m.u32(entry + 0x54)                                          # 0x422797
    return 0                                                                 # 0x42279e


def case(random, count, which, offset=0x76):
    """count units in the list at territory + offset; which: index of the asked unit, or None for a unit
    in no list."""
    names = ['unit%d' % k for k in range(count)]
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': []}}
    if names:
        records['territory']['fields'].append([offset, 'ptr', {'record': names[0]}])
    for k, name in enumerate(names):
        fields = [[0x3c, 'u32', random.getrandbits(32)]]
        if k + 1 < count:
            fields.append([0x54, 'ptr', {'record': names[k + 1]}])
        records[name] = {'size': UNIT_SIZE, 'fields': fields}
    if which is None:
        records['stray'] = {'size': UNIT_SIZE, 'fields': [[0x54, 'u32', 0]]}
        unit = {'record': 'stray'}
    else:
        unit = {'record': names[which]}
    return {'arguments': {'unit': unit, 'list_head': {'record': 'territory', 'offset': offset}},
            'records': records}


def cases(random, runs):
    for count, which, note in ((0, None, 'empty list: 0'), (1, 0, 'only unit: 1'), (3, 0, 'first of 3: 1'),
                               (3, 2, 'last of 3: 1'), (3, None, 'not in a list of 3: 0'),
                               (9, 8, 'last of 9: 1')):
        c = case(random, count, which)
        c['note'] = note
        yield c
    c = case(random, 2, 1, offset=0x7a)
    c['note'] = 'invader list: 1'
    yield c
    for _ in range(runs):
        count = random.randrange(0, 8)
        which = None if count == 0 or random.random() < 0.3 else random.randrange(count)
        yield case(random, count, which, offset=random.choice([0x76, 0x7a]))
