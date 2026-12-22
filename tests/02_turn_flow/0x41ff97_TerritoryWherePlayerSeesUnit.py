# Formula of 0x41ff97 TerritoryWherePlayerSeesUnit, from
# rewrite\pseudocode\02_turn_flow\0x41ff97_TerritoryWherePlayerSeesUnit.md
# UnitIsOnCovertMission 0x422ff1 runs its own formula file (not stubbed).
ADDRESS = 0x41ff97
KEEP = 40
UNIT_SIZE = 0x5c
TERRITORY_SIZE = 0x6ce


def formula(m, unit, viewer):
    if m.u8(unit + 0x6) == 0:                                        # 0x41ffa2-0x41ffa6: empty record
        return 0
    if viewer == sx8(m.i8(unit + 0x8)):                              # 0x41ffa8-0x41ffae
        return m.u32(unit + 0x3c)                                    # 0x41ffb0-0x41ffb3
    start_territory = m.u32(unit + 0x38)                             # 0x41ffb5
    if sx8(m.i8(start_territory + 0x66 + viewer)) < 2:               # 0x41ffb8-0x41ffc0
        return 0
    if m.call(0x422ff1, unit, site=0x41ffc5) != 0:                   # 0x41ffc2-0x41ffca
        return 0
    return m.u32(unit + 0x38)                                        # 0x41ffcc-0x41ffcf


def case(viewer, unit_type, owner, mission, seen, current=True):
    unit = [[0x6, 'u8', unit_type], [0x8, 'i8', owner], [0x25, 'i8', mission],
            [0x38, 'u32', {'record': 'start'}], [0x3c, 'u32', {'record': 'current'} if current else 0]]
    return {'arguments': {'unit': {'record': 'unit'}, 'viewer': viewer},
            'records': {'unit': {'size': UNIT_SIZE, 'fields': unit},
                        'start': {'size': TERRITORY_SIZE, 'fields': [[0x66, 'i8', list(seen), 1]]},
                        'current': {'size': TERRITORY_SIZE, 'fields': [[0x66, 'i8', [4] * 8, 1]]}}}


def cases(random, runs):
    c = case(2, 0, 2, 0, [4] * 8)
    c['note'] = 'empty record (unit type 0), owned by the viewer'
    yield c
    c = case(2, 0, 3, 0, [4] * 8)
    c['note'] = 'empty record (unit type 0), seen at level 4'
    yield c
    c = case(2, 5, 2, 1, [0] * 8)
    c['note'] = 'the viewer owns the unit (on a covert mission, not seen)'
    yield c
    c = case(2, 5, 2, 0, [0] * 8, current=False)
    c['note'] = 'the viewer owns the unit; current territory 0'
    yield c
    for level in (-1, 0, 1, 2, 3, 4, 127, -128):
        for mission in (0, 1, 4, 6, 7):
            seen = [0] * 8
            seen[2] = level
            c = case(2, 5, 3, mission, seen)
            c['note'] = 'other colony, seen level %d, mission %d' % (level, mission)
            yield c
    c = case(0, 5, -1, 0, [2] * 8)
    c['note'] = 'viewer 0, owner byte -1'
    yield c
    c = case(6, 255, 6, 0, [0] * 8)
    c['note'] = 'viewer 6 owns it; unit type 255'
    yield c
    for _ in range(runs):
        viewer = random.randrange(7)
        owner = random.choice([viewer, random.randrange(-1, 7)])
        yield case(viewer, random.choice([0, random.randrange(1, 25), random.randrange(256)]), owner,
                   random.choice([0, 0, random.randrange(0, 8), random.randrange(-128, 128)]),
                   [random.choice([0, 1, 2, 3, 4, random.randrange(-128, 128)]) for _ in range(8)],
                   current=random.random() < 0.9)
