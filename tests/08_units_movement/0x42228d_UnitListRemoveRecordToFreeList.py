# Formula of 0x42228d UnitListRemoveRecordToFreeList, from
# rewrite\pseudocode\08_units_movement\0x42228d_UnitListRemoveRecordToFreeList.md
# UnitListValidateAll 0x422029 and DebugLogMessageWrite 0x430287 are stubbed on both sides (the usual boundary
# stubs, answer 0): their calls and arguments are compared. The memory fill 0x45f34c runs as its formula file.
ADDRESS = 0x42228d
KEEP = 30
STUBS = {0x422029: 0, 0x430287: 0}
UNIT_SIZE = 0x60
TERRITORY_SIZE = 0x80
FREE_LIST_BLOCK = 0x47792c


def formula(m, unit, list_head):
    free_list_block = FREE_LIST_BLOCK                                        # 0x422299
    m.call(0x422029, 4, site=0x4222a0)                                       # UnitListValidateAll(4)
    entry = m.u32(list_head)                                                 # 0x4222a5
    while entry != 0:                                                        # 0x4222a7-0x4222a9, 0x422303-0x422305
        if unit == entry:                                                    # 0x4222ab-0x4222ad
            if m.u32(unit + 0x58) != 0:                                      # 0x4222af-0x4222bb
                m.set_u32(m.u32(unit + 0x58) + 0x54, m.u32(unit + 0x54))
            if m.u32(unit + 0x54) != 0:                                      # 0x4222be-0x4222ca
                m.set_u32(m.u32(unit + 0x54) + 0x58, m.u32(unit + 0x58))
            if unit == m.u32(list_head):                                     # 0x4222cd-0x4222d4
                m.set_u32(list_head, m.u32(unit + 0x54))
            m.call(0x45f34c, unit, 0, 0x5c, site=0x4222e0)                   # 0x4222d6-0x4222e0 fill 92 bytes with 0
            m.set_u32(unit + 0x54, m.u32(free_list_block + 0x18))            # 0x4222e3-0x4222e6
            m.set_u32(unit + 0x58, 0)                                        # 0x4222e9-0x4222eb
            m.set_u32(m.u32(free_list_block + 0x18) + 0x58, unit)            # 0x4222ee-0x4222f1
            m.set_u32(free_list_block + 0x18, unit)                          # 0x4222f4
            m.call(0x422029, 5, site=0x4222f9)                               # UnitListValidateAll(5)
            return None                                                      # 0x4222fe
        entry = m.u32(entry + 0x54)                                          # 0x422300
    m.call(0x430287, 0x477c50, site=0x42230c)                                # 'Freeing an invalid ARMY.'
    return None


def case(random, count, which, offset=0x76):
    """count units in the list at territory + offset (doubly linked); which: index of the removed unit,
    or None for a unit in no list. The free list head 0x477944 points at a free record."""
    names = ['unit%d' % k for k in range(count)]
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': []},
               'free': {'size': UNIT_SIZE, 'fields': [[0x58, 'u32', random.getrandbits(32)]]}}
    if names:
        records['territory']['fields'].append([offset, 'ptr', {'record': names[0]}])
    for k, name in enumerate(names):
        fields = [[0, 'u32', [random.getrandbits(32) for _ in range(0x15)], 4]]
        fields.append([0x54, 'ptr', {'record': names[k + 1]}] if k + 1 < count else [0x54, 'u32', 0])
        fields.append([0x58, 'ptr', {'record': names[k - 1]}] if k > 0 else [0x58, 'u32', 0])
        fields.append([0x5c, 'u32', random.getrandbits(32)])
        records[name] = {'size': UNIT_SIZE, 'fields': fields}
    if which is None:
        records['stray'] = {'size': UNIT_SIZE, 'fields': [[0x54, 'u32', 0], [0x0, 'u32', 0x1234]]}
        unit = {'record': 'stray'}
    else:
        unit = {'record': names[which]}
    return {'arguments': {'unit': unit, 'list_head': {'record': 'territory', 'offset': offset}},
            'records': records, 'globals': [[FREE_LIST_BLOCK + 0x18, 'ptr', {'record': 'free'}]]}


def cases(random, runs):
    for count, which, note in ((1, 0, 'only unit'), (3, 0, 'first of 3'), (3, 1, 'middle of 3'),
                               (3, 2, 'last of 3'), (3, None, 'not in a list of 3: DEBUG.TXT line'),
                               (0, None, 'empty list: DEBUG.TXT line')):
        c = case(random, count, which)
        c['note'] = note
        yield c
    c = case(random, 2, 1, offset=0x7a)
    c['note'] = 'invader list, last of 2'
    yield c
    for _ in range(runs):
        count = random.randrange(0, 7)
        which = None if count == 0 or random.random() < 0.15 else random.randrange(count)
        yield case(random, count, which, offset=random.choice([0x76, 0x7a]))
