# Formula of 0x4512c9 SabotageTargetUnitOldest, from
# rewrite\pseudocode\10_missions_events\0x4512c9_SabotageTargetUnitOldest.md
ADDRESS = 0x4512c9
KEEP = 30
TERRITORY_SIZE = 0x80
UNIT_SIZE = 0x5c


def formula(m, territory):
    target = 0                                                       # 0x4512cd
    lowest = 0x7fffffff                                              # 0x4512cf
    unit = m.u32(territory + 0x76)                                   # 0x4512d7
    while unit != 0:                                                 # 0x4512da-0x4512dc, 0x4512ff-0x451301
        unit_class = m.u8(unit + 0x7)                                # 0x4512de
        if ((unit_class - 2) & 0xff) < 2 or ((unit_class - 9) & 0xff) == 0:  # 0x4512e1-0x4512ee
            if m.u16(unit + 0x0) < lowest:                           # 0x4512f0-0x4512f5 (signed; zero-extended number)
                target = unit                                        # 0x4512f7
                lowest = m.u16(unit + 0x0)                           # 0x4512f9
        unit = m.u32(unit + 0x54)                                    # 0x4512fc
    return target                                                    # 0x451303


def case(units):
    """units: [(number, class)] in list order"""
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': []}}
    for k, (number, unit_class) in enumerate(units):
        fields = [[0, 'u16', number], [7, 'u8', unit_class]]
        if k + 1 < len(units):
            fields.append([0x54, 'ptr', {'record': 'unit%d' % (k + 1)}])
        records['unit%d' % k] = {'size': UNIT_SIZE, 'fields': fields}
    if units:
        records['territory']['fields'].append([0x76, 'ptr', {'record': 'unit0'}])
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records}


def cases(random, runs):
    edges = [
        ('no defenders', []),
        ('one artillery', [(5, 2)]),
        ('one aircraft', [(5, 3)]),
        ('one warhead', [(5, 9)]),
        ('classes 0, 1, 4 to 8, 10, 255: none', [(1, c) for c in (0, 1, 4, 5, 6, 7, 8, 10, 255)]),
        ('the lowest number of three', [(30, 2), (7, 9), (12, 3)]),
        ('equal numbers: the first kept', [(7, 2), (7, 3)]),
        ('number 0xffff (zero-extended)', [(0xffff, 2), (0x8000, 3)]),
        ('number 0', [(3, 2), (0, 9)]),
    ]
    for note, units in edges:
        c = case(units)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case([(random.choice([random.randrange(0, 600), random.getrandbits(16)]),
                     random.choice([2, 3, 9, 1, 4, random.getrandbits(8)])) for _ in range(random.randrange(0, 7))])
