# Formula of 0x4510df UncloakEnemyCovertUnitsInTerritory, from
# rewrite\pseudocode\10_missions_events\0x4510df_UncloakEnemyCovertUnitsInTerritory.md
# Run as their formula files: 0x422ff1 UnitIsOnCovertMission, 0x440678 RandomBelowLimit.
ADDRESS = 0x4510df
KEEP = 30
UNCLOAK = 0x4a72b4                      # 'Uncloak'
TERRITORY_SIZE = 0x80
UNIT_SIZE = 0x5c


def formula(m, player, territory):
    unit = m.u32(territory + 0x7a)                                   # 0x4510eb invaders
    while unit != 0:                                                 # 0x4510ee-0x4510f0, 0x45111b-0x45111d
        if player != m.i8(unit + 0x8):                               # 0x4510f2-0x4510f8
            if m.call(0x422ff1, unit, site=0x4510fb) != 0:           # 0x4510fa-0x451102
                if m.call(0x440678, 2, UNCLOAK, site=0x45110b) == 0:     # 0x451104-0x45110b
                    m.set_u8(unit + 0x25, 0)                         # 0x451114
        unit = m.u32(unit + 0x54)                                    # 0x451118
    unit = m.u32(territory + 0x76)                                   # 0x45111f defenders
    while unit != 0:                                                 # 0x451122-0x451124, 0x45114f-0x451151
        if player != m.i8(unit + 0x8):                               # 0x451126-0x45112c
            if m.call(0x422ff1, unit, site=0x45112f) != 0:           # 0x45112e-0x451136
                if m.call(0x440678, 2, UNCLOAK, site=0x45113f) == 0:     # 0x451138-0x45113f
                    m.set_u8(unit + 0x25, 0)                         # 0x451148
        unit = m.u32(unit + 0x54)                                    # 0x45114c
    return None


def case(random, player, invaders, defenders):
    """invaders, defenders: [(owner, mission)] in list order"""
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': []}}
    for prefix, offset, units in (('i', 0x7a, invaders), ('d', 0x76, defenders)):
        for k, (owner, mission) in enumerate(units):
            fields = [[8, 'i8', owner], [0x25, 'i8', mission]]
            if k + 1 < len(units):
                fields.append([0x54, 'ptr', {'record': '%s%d' % (prefix, k + 1)}])
            records['%s%d' % (prefix, k)] = {'size': UNIT_SIZE, 'fields': fields}
        if units:
            records['territory']['fields'].append([offset, 'ptr', {'record': '%s0' % prefix}])
    return {'arguments': {'player': player, 'territory': {'record': 'territory'}}, 'records': records,
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    edges = [
        ('empty lists', 2, [], []),
        ('enemy invaders on missions 1 to 6', 2, [(3, m) for m in range(1, 7)], []),
        ('enemy defenders on missions 1 to 6', 2, [], [(3, m) for m in range(1, 7)]),
        ('missions 0, 7 to 13, -1: no roll', 2, [(3, m) for m in (0, 7, 8, 9, 10, 11, 12, 13, -1)], []),
        ('own units: no roll', 2, [(2, 1), (2, 5)], [(2, 4)]),
        ('player -1 against owner -1', -1, [(-1, 1)], [(0, 1)]),
        ('both lists mixed', 4, [(1, 1), (4, 2), (6, 3)], [(0, 4), (4, 5), (5, 0), (3, 6)]),
    ]
    for note, player, invaders, defenders in edges:
        c = case(random, player, invaders, defenders)
        c['note'] = note
        yield c
    for _ in range(runs):
        player = random.randrange(0, 7)
        pick = lambda: (random.choice([player, random.randrange(-1, 7)]), random.choice([random.randrange(0, 14), random.randrange(1, 7)]))
        yield case(random, player, [pick() for _ in range(random.randrange(0, 5))], [pick() for _ in range(random.randrange(0, 5))])
