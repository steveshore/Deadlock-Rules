# Formula of 0x42d423 BattleUnitBuildingTargetChoose, from
# rewrite\pseudocode\09_battles\0x42d423_BattleUnitBuildingTargetChoose.md
# No stubs: BattleUnitTargetNearestEnemyFortification 0x42d319, BuildingFootprintNearestCell 0x42cefa,
# BattleBuildingPickedByEnoughWarheads 0x42d2c0, RangeSquaredOfBattleUnit 0x423f6e and the routine itself run as
# the exe's code and as their formula files.
# The two stack locals 0x42cefa writes through its out pointers (nearest column [ebp-0x18], nearest row
# [ebp-0x1c]) are kept at scratch places at the bottom of the machine's stack (never reached by the exe's
# stack); stack bytes are never part of the exe's writes, so IGNORE_WRITES leaves the whole stack out of the
# comparison. A caller's formula file must ignore it too.
ADDRESS = 0x42d423
KEEP = 20
NEAREST_COLUMN = 0x0FE00010
NEAREST_ROW = 0x0FE00014
IGNORE_WRITES = [(0x0FE00000, 0x100000)]
CURRENT_BATTLE = 0x4d10c4
TARGET_DISTANCE = 0x4d1868
SHARE_LEVEL = 0x4bfdc8
UNIT_TABLE_CLASS = 0x49854b
UNIT_TABLE_RANGE = 0x498557
BUILDING_TABLE_FAMILY = 0x4979ab


def formula(m, unit, in_range_only):
    is_warhead = 1 if m.i8(u32(UNIT_TABLE_CLASS + m.u32(unit + 0x4) * 24)) == 9 else 0   # 0x42d42f-0x42d446
    best_building = 0                                                        # 0x42d449-0x42d44b
    best_distance = 0xffffffff                                               # 0x42d44e
    best_hit_points_left = 0 if is_warhead != 0 else 0xffffffff              # 0x42d455-0x42d45e
    wanted_family = 0                                                        # 0x42d461
    if m.u8(unit + 0x9) > 4:                                                 # 0x42d467-0x42d46b
        wanted_family = sx16((m.u8(unit + 0x9) - 4) & 0xffff)                # 0x42d46d-0x42d476
    if m.u8(unit + 0x9) == 0x12:                                             # 0x42d47a-0x42d47e
        if u32(m.call(0x42d319, unit, in_range_only, site=0x42d484) + 1) != 0:   # 0x42d480-0x42d48a
            return m.u32(TARGET_DISTANCE)                                    # 0x42d48c-0x42d491
        wanted_family = 0                                                    # 0x42d496
    building = m.u32(m.u32(CURRENT_BATTLE) + 0x60)                           # 0x42d49c-0x42d4a1
    while building != 0:                                                     # 0x42d4a4-0x42d4a6, 0x42d59b-0x42d59d
        if m.i16(building + 0x8) < m.i16(building + 0xe) and (               # 0x42d4ac-0x42d4b4
                wanted_family == 0 or                                        # 0x42d4ba-0x42d4bf
                m.i8(u32(BUILDING_TABLE_FAMILY + m.i16(building + 0x4) * 40)) == wanted_family):   # 0x42d4c1-0x42d4d6
            m.call(0x42cefa, building, m.i8(unit + 0x19), m.i8(unit + 0x1a), NEAREST_COLUMN, NEAREST_ROW,
                   site=0x42d4ef)                                            # 0x42d4dc-0x42d4ef
            nearest_row_copy = m.i32(NEAREST_ROW)                            # 0x42d4f4-0x42d4fd
            nearest_column_copy = m.i32(NEAREST_COLUMN)
            column_difference = i32(m.i8(unit + 0x19) - nearest_column_copy) # 0x42d500-0x42d506
            row_difference = i32(m.i8(unit + 0x1a) - nearest_row_copy)       # 0x42d509-0x42d510
            distance = u32(i32(column_difference * column_difference) + i32(row_difference * row_difference))   # 0x42d513-0x42d51e
            if is_warhead != 0:                                              # 0x42d520-0x42d524
                if m.call(0x42d2c0, building, site=0x42d527) == 0:           # 0x42d526-0x42d52e
                    hit_points_left = u32(m.i16(building + 0xe) - m.i16(building + 0x8))   # 0x42d530-0x42d538
                    if m.i8(u32(BUILDING_TABLE_FAMILY + m.i16(building + 0x4) * 40)) == 0xa:   # 0x42d53a-0x42d54c
                        hit_points_left = u32(hit_points_left + 0x32)        # 0x42d54e
                    if hit_points_left > best_hit_points_left:               # 0x42d551-0x42d554
                        best_hit_points_left = hit_points_left               # 0x42d556
                        best_distance = distance                             # 0x42d559
                        best_building = building                             # 0x42d55c-0x42d55f
            else:
                if in_range_only == 0 or i32(distance) <= i32(m.call(0x423f6e, unit, site=0x42d568)):   # 0x42d561-0x42d56f
                    if distance < best_distance:                             # 0x42d571-0x42d574
                        best_distance = distance                             # 0x42d576
                        best_building = building                             # 0x42d579-0x42d57c
                    elif distance == best_distance:                          # 0x42d57e-0x42d581
                        tie_hit_points_left = u32(m.i16(building + 0xe) - m.i16(building + 0x8))   # 0x42d583-0x42d58b
                        if tie_hit_points_left < best_hit_points_left:       # 0x42d58d-0x42d590
                            best_hit_points_left = tie_hit_points_left       # 0x42d592
                            best_building = building                         # 0x42d595
        building = m.u32(building + 0x10)                                    # 0x42d598
    if best_building == 0 and wanted_family != 0:                            # 0x42d5a3-0x42d5ae
        saved_order = m.u8(unit + 0x9)                                       # 0x42d5b0
        m.set_u8(unit + 0x9, 4)                                              # 0x42d5b3
        best_distance = u32(m.call(0x42d423, unit, in_range_only, site=0x42d5bb))   # 0x42d5b7-0x42d5c0
        m.set_u8(unit + 0x9, saved_order)                                    # 0x42d5c3
    m.set_u32(unit + 0x2c, best_building)                                    # 0x42d5c6-0x42d5c9
    m.set_u32(TARGET_DISTANCE, best_distance)                                # 0x42d5cc-0x42d5cf
    return best_distance                                                     # 0x42d5d4


def case(random, chooser, buildings, in_range_only, units=(), share=0, ranges=None):
    """chooser: (type, order, side, column, row). buildings: list of (type, column, row, damage, hit points).
    units: other battle units (type, alive, side, column, row, unit target index or None, building target index or
    None); the chooser is first in the battle list."""
    records = {'battle': {'size': 0x68, 'fields': [[0x58, 'ptr', {'record': 'chooser'}]]}}
    t, order, side, column, row = chooser
    records['chooser'] = {'size': 0x38, 'fields': [[0x4, 'u32', t], [0x9, 'u8', order], [0x18, 'u8', side],
                                                   [0x19, 'i8', column], [0x1a, 'i8', row], [0x17, 'u8', 1],
                                                   [0x2c, 'u32', random.getrandbits(32)]]}
    bnames = ['building%d' % k for k in range(len(buildings))]
    if bnames:
        records['battle']['fields'].append([0x60, 'ptr', {'record': bnames[0]}])
    for k, (bt, c, r, damage, hp) in enumerate(buildings):
        fields = [[0x4, 'i16', bt], [0x6, 'u8', c], [0x7, 'u8', r], [0x8, 'u16', damage & 0xffff], [0xe, 'i16', hp]]
        if k + 1 < len(buildings):
            fields.append([0x10, 'ptr', {'record': bnames[k + 1]}])
        records[bnames[k]] = {'size': 0x14, 'fields': fields}
    unames = ['unit%d' % k for k in range(len(units))]
    order_list = ['chooser'] + unames
    for k, (ut, alive, s, c, r, target, btarget) in enumerate(units):
        fields = [[0x4, 'u32', ut], [0x17, 'u8', alive], [0x18, 'u8', s], [0x19, 'i8', c], [0x1a, 'i8', r]]
        if target is not None:
            fields.append([0x28, 'ptr', {'record': unames[target]}])
        if btarget is not None and bnames:
            fields.append([0x2c, 'ptr', {'record': bnames[btarget % len(bnames)]}])
        records[unames[k]] = {'size': 0x38, 'fields': fields}
    for k, name in enumerate(order_list):
        if k + 1 < len(order_list):
            records[name]['fields'].append([0x30, 'ptr', {'record': order_list[k + 1]}])
    globals_ = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}], [SHARE_LEVEL, 'u32', share],
                [TARGET_DISTANCE, 'u32', random.getrandbits(32)]]
    for ut, value in (ranges or {}).items():
        globals_.append([UNIT_TABLE_RANGE + ut * 24, 'i8', value])
    return {'arguments': {'unit': {'record': 'chooser'}, 'in_range_only': in_range_only},
            'globals': globals_, 'records': records}


def random_buildings(random, count):
    out = []
    for _ in range(count):
        out.append((random.choice([random.randrange(1, 35), 31, 32, 4, 10]), random.randrange(0, 26),
                    random.randrange(0, 17), random.choice([0, random.randrange(0, 30)]),
                    random.choice([random.randrange(0, 40), 10, 25])))
    return out


def random_units(random, count, buildings):
    out = []
    for _ in range(count):
        out.append((random.choice([random.randrange(1, 25), 16, 17, 18, 19, 20, 21]), random.choice([1, 1, 0]),
                    random.randrange(3), random.randrange(27), random.randrange(18),
                    random.choice([None, None, random.randrange(count)]),
                    random.choice([None, random.randrange(max(1, buildings))])))
    return out


def cases(random, runs):
    # building types: 4 farm (family 1, size 2), 10 power plant (family 3), 31 and 32 missile buildings (family 10)
    farm_a, farm_b = (4, 10, 5, 0, 10), (4, 2, 5, 0, 10)
    c = case(random, (1, 0, 0, 6, 6), [], 0)
    c['note'] = 'no battle buildings: -1'
    yield c
    c = case(random, (1, 0, 0, 6, 6), [farm_a, farm_b], 0)
    c['note'] = 'Attack (order 0): the nearer farm'
    yield c
    c = case(random, (1, 4, 0, 6, 6), [(4, 9, 5, 0, 10), (4, 2, 5, 3, 10), (4, 2, 5, 1, 10)], 0)
    c['note'] = 'order 4: equal distance, the tie goes to fewer hit points left'
    yield c
    c = case(random, (1, 4, 0, 6, 6), [(10, 9, 6, 0, 10), (10, 2, 6, 0, 10), (10, 6, 9, 0, 10), (10, 6, 2, 0, 12)], 0)
    c['note'] = 'order 4: four power plants at distance 9; the first tie takes the second, equal hit points keep it'
    yield c
    c = case(random, (1, 5, 0, 6, 6), [farm_a, (10, 7, 7, 0, 10)], 0)
    c['note'] = 'order 5 (Attack family 1): only farms'
    yield c
    c = case(random, (1, 8, 0, 6, 6), [farm_a, farm_b], 0)
    c['note'] = 'order 8 (family 4) with no such building: the repeat search as order 4, target cleared'
    yield c
    c = case(random, (1, 8, 0, 6, 6), [], 0)
    c['note'] = 'order 8 with no buildings at all: the repeat search gives -1'
    yield c
    c = case(random, (1, 0x12, 0, 6, 6), [farm_a], 0, units=[(19, 1, 1, 9, 9, None, None)])
    c['note'] = 'Attack Forts with an enemy fort: its distance, building target untouched'
    yield c
    c = case(random, (1, 0x12, 0, 6, 6), [farm_a], 0, units=[(19, 1, 0, 9, 9, None, None)])
    c['note'] = 'Attack Forts with no enemy fort: any building'
    yield c
    c = case(random, (1, 0, 0, 6, 6), [(4, 10, 5, 10, 10), (4, 7, 6, 0x7fff, 10), (4, 7, 6, 0, -1)], 0)
    c['note'] = 'destroyed buildings (damage at least hit points) are skipped'
    yield c
    for distance, ranges in ((3, None), (4, None), (2, {1: 2})):
        c = case(random, (1, 0, 0, 6, 6), [(10, 6 + distance, 6, 0, 10)], 1, ranges=ranges)
        c['note'] = 'in range only, building %d columns away, ranges %s' % (distance, ranges)
        yield c
    # warheads (type 16, class 9)
    c = case(random, (16, 0, 0, 30, 6), [(4, 2, 5, 0, 10), (4, 10, 5, 0, 20), (31, 20, 5, 0, 5), (4, 3, 3, 0, 20)], 1)
    c['note'] = 'warhead: most hit points left, missile buildings + 50, first of equals'
    yield c
    units = [(16, 1, 0, 0, 0, None, 0), (17, 1, 0, 0, 0, None, 0)]
    for share in (0, 1, 2):
        c = case(random, (16, 5, 0, 30, 6), [(4, 2, 5, 0, 30), (4, 10, 5, 0, 20)], 0, units=units, share=share)
        c['note'] = 'warhead order 5: the best farm held by two warheads, share level %d' % share
        yield c
    c = case(random, (16, 0, 0, 30, 6), [(4, 2, 5, 40, 30)], 0)
    c['note'] = 'warhead: only a destroyed building: -1'
    yield c
    c = case(random, (16, 0, 0, 30, 6), [(4, 2, 5, 0, 0x7fff), (32, 2, 9, -0x8000, 0x7fff)], 0)
    c['note'] = 'warhead: hit points left past 0x7fff (unsigned compare)'
    yield c
    for _ in range(runs):
        buildings = random_buildings(random, random.randrange(0, 7))
        units = random_units(random, random.randrange(0, 5), len(buildings))
        chooser = (random.choice([random.randrange(1, 25), 16, 17, 1]),
                   random.choice([0, 3, 4, 5, 6, 7, 8, 9, 13, 14, 0x12, 0x12, random.randrange(256)]),
                   random.randrange(3), random.randrange(-1, 28), random.randrange(-1, 19))
        ranges = {chooser[0]: random.randrange(-1, 30)} if random.random() < 0.3 else None
        yield case(random, chooser, buildings, random.choice([0, 1]), units=units, share=random.randrange(3), ranges=ranges)
