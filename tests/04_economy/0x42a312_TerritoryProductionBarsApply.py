# Formula of 0x42a312 TerritoryProductionBarsApply, from
# rewrite\pseudocode\04_economy\0x42a312_TerritoryProductionBarsApply.md
# Stubbed on both sides (each answers 0 and writes nothing; the calls and their arguments are compared):
#   0x4281d3 TerritoryWorkersAssignAutomatically (407 bytes and its callees: the workers come from the case),
#   0x437021 EventMessagePost (the message calls 49, 50, 51, 53, 54 and 58 are compared),
#   0x448edc SettlementRoadsRebuild (the road search and path laying),
#   0x4298d5 UnitQueueBuildUnits (513 bytes, unit creation and the message log),
#   0x4440a0 MaterialCollectByShipping (476 bytes, the supplier search and the shipment log).
# Run as their formula files: 0x45f34c memory fill, 0x429d62 BarOutputsOfBuilding (with 0x4280c8 and 0x429c1e),
# 0x440678 RandomBelowLimit, 0x42864f UpgradeLaborOfBuilding (0x4285cf), 0x428bea BuildingFootprintClear,
# 0x42a21d BestSquareForUpgradedBuilding, 0x429057 BuildingFootprintMark, 0x429ad6 BuildingBarKindsSet,
# 0x428559 BuildingBarSharesReset.
# The outputs array [ebp - 0x60] is on the exe's stack; the formula keeps it at a scratch heap address
# (OUTPUTS) that the exe never touches, left out of the comparison by IGNORE_WRITES. The sums are locals.
ADDRESS = 0x42a312
KEEP = 40
STUBS = {0x4281d3: 0, 0x437021: 0, 0x448edc: 0, 0x4298d5: 0, 0x4440a0: 0}
OUTPUTS = 0x203ff000
IGNORE_WRITES = [(OUTPUTS, 20)]
PLAYER_RECORDS = 0x4ed50c
TUTORIAL, TURN, LOCAL_PLAYER = 0x499c20, 0x4ed500, 0x4dd920
FAST_PRODUCTION = 0x47fb54
RACE_TABLE = 0x4b8600
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x30
WORLD_TERRITORY = 7                  # building + 8: the world territory record whose owner 0x4285cf and 0x4280c8 read


def formula(m, territory, apply, pass_):
    owner = m.i8(territory + 0x20)
    player = u32(PLAYER_RECORDS + i32(owner * 0x25e))                    # 0x42a31e-0x42a32e
    m.call(0x4281d3, territory, site=0x42a334)                           # 0x42a331-0x42a334 (stubbed)
    resource_sums = [0] * 11                                             # 0x42a339-0x42a346 memset of the local array
    trade_sum = culture_sum = research_sum = triidium_sum = steel_sum = 0    # 0x42a349-0x42a359
    for square in range(36):                                             # 0x42a35c, 0x42a7c7-0x42a7cb
        building = m.u32(territory + 0x154 + square * 32)                # 0x42a35e-0x42a366
        if not (building != 0 and m.u8(building + 0x4) != 0 and (m.u8(building + 0x2) & 4) != 0
                and (m.u8(building + 0x2) & 2) != 0):                    # 0x42a36d-0x42a38d
            continue
        m.call(0x429d62, player, territory, square, OUTPUTS, 0, site=0x42a3a0)     # 0x42a393-0x42a3a0
        for bar in range(5):                                             # 0x42a3a5, 0x42a7bd-0x42a7c1
            output = m.i32(OUTPUTS + bar * 4)
            low = sx16(output & 0xffff)
            kind = m.i8(building + 0x1e + bar)                           # 0x42a3a7
            if u32(kind) > 17:                                           # 0x42a3ac-0x42a3af
                continue
            if kind in (0, 1):                                           # 0x42a3b5
                pass
            elif kind == 4:                                              # 0x42a409-0x42a41b endurium
                if pass_ == 1:
                    resource_sums[6] = i32(resource_sums[6] + low)
            elif kind == 3:                                              # 0x42a420-0x42a432 iron
                if pass_ == 1:
                    resource_sums[4] = i32(resource_sums[4] + low)
            elif kind == 12:                                             # 0x42a437-0x42a449 food
                if pass_ == 1:
                    resource_sums[1] = i32(resource_sums[1] + low)
            elif kind == 13:                                             # 0x42a44e-0x42a460 wood
                if pass_ == 1:
                    resource_sums[3] = i32(resource_sums[3] + low)
            elif kind == 15:                                             # 0x42a465-0x42a477 energy
                if pass_ == 1:
                    resource_sums[2] = i32(resource_sums[2] + low)
            elif kind == 8:                                              # 0x42a47c-0x42a48a art
                if apply != 0 and pass_ == 1:
                    roll = m.call(0x440678, 100, 0x478533, site=0x42a497)            # 0x42a490-0x42a497
                    if u32(roll) < u32(output):                                      # 0x42a49c-0x42a4a0
                        resource_sums[10] = i32(resource_sums[10] + 1)               # 0x42a4a6
                        m.call(0x437021, m.i8(territory + 0x20), 0x31, territory, 0, 0, 0, site=0x42a4bc)
            elif kind == 6:                                              # 0x42a4c6-0x42a4d8 electronic parts
                if pass_ == 1:
                    resource_sums[8] = i32(resource_sums[8] + low)
            elif kind == 16:                                             # 0x42a4dd-0x42a4ef anti-matter pods
                if pass_ == 1:
                    resource_sums[9] = i32(resource_sums[9] + low)
            elif kind == 17:                                             # 0x42a4f4-0x42a502 upgrade
                if apply != 0 and pass_ == 1:
                    if m.call(0x42864f, building, site=0x42a509) != -1:              # 0x42a508-0x42a50f
                        m.set_u16(building + 0x16, m.u16(building + 0x16) + (output & 0xffff))   # 0x42a515-0x42a51a
                        if m.call(0x42864f, building, site=0x42a51f) <= m.i16(building + 0x16):   # 0x42a51e-0x42a52a
                            kind_of_building = m.i8(building + 0x4)
                            if (m.i8(0x4979ad + kind_of_building * 40) == 2
                                    and m.i8(0x4979d5 + kind_of_building * 40) == 1):    # 0x42a530-0x42a554
                                column = remainder(m.i8(building + 0x7), 6)              # 0x42a556-0x42a562
                                row = quotient(m.i8(building + 0x7), 6)                  # 0x42a564-0x42a571
                                m.call(0x428bea, territory, column, row, 2, site=0x42a579)
                                m.set_u8(building + 0x7, m.call(0x42a21d, territory, building, site=0x42a582))
                                m.call(0x429057, territory, building, m.i8(building + 0x7), 1, site=0x42a595)
                            kind_of_building = m.i8(building + 0x4)
                            m.call(0x437021, m.i8(territory + 0x20), 0x3a, m.u32(0x4979a4 + kind_of_building * 40),
                                   territory, m.u32(0x4979cc + kind_of_building * 40), 0, site=0x42a5c5)   # 0x42a59a-0x42a5c5
                            m.set_u8(building + 0x4, m.u8(building + 0x4) + 1)   # 0x42a5ca
                            m.set_u16(building + 0x16, 0)                        # 0x42a5cd
                            m.set_u8(building + 0x19, 0)                         # 0x42a5d3
                            m.call(0x448edc, territory, site=0x42a5da)           # 0x42a5d7-0x42a5df
            elif kind == 2:                                              # 0x42a5e4-0x42a5f2 construction
                if apply != 0 and pass_ == 1:
                    if (m.u32(TUTORIAL) != 0 and m.u32(TURN) == 1
                            and m.i8(territory + 0x20) == m.i32(LOCAL_PLAYER)):  # 0x42a5f8-0x42a617
                        m.set_u16(building + 0x14, 0)                            # 0x42a619-0x42a61f
                    else:
                        m.set_u16(building + 0x14, m.u16(building + 0x14) - (output & 0xffff))   # 0x42a621-0x42a626
                        floor = 0                                                # 0x42a62a-0x42a62c
                        labor_left = m.i16(building + 0x14)                      # 0x42a62f-0x42a633
                        m.set_u16(building + 0x14, labor_left if labor_left > floor else floor)  # 0x42a636-0x42a649
                    if m.u16(building + 0x14) == 0:                              # 0x42a64d-0x42a652
                        m.call(0x429ad6, player, building, site=0x42a65c)        # 0x42a658-0x42a65c
                        if m.i8(player + 0x1) >= 3:                              # 0x42a661-0x42a66b
                            m.call(0x45f34c, building + 0x19, 0, 5, site=0x42a675)   # 0x42a66d-0x42a67a
                            if m.u8(building + 0x1f) == 0:                       # 0x42a67d-0x42a681
                                m.set_u8(building + 0x19, 100)                   # 0x42a683-0x42a687
                            else:
                                m.set_u8(building + 0x1a, 100)                   # 0x42a689-0x42a68d
                        else:
                            m.call(0x428559, building, site=0x42a690)            # 0x42a68f-0x42a690
                        if m.i8(building + 0x4) == 0x21:                         # 0x42a695-0x42a69c City Center
                            if m.i8(territory + 0x20) == m.i32(LOCAL_PLAYER):    # 0x42a69e-0x42a6ab
                                m.call(0x437021, m.i32(LOCAL_PLAYER), 0x36, territory, 0, 0, 0, site=0x42a6be)
                            else:
                                race = m.i8(0x4ed50e + m.i8(territory + 0x20) * 0x25e)
                                m.call(0x437021, m.i32(LOCAL_PLAYER), 0x35, m.u32(u32(0x4a1068 + race * 4)), 0, 0, 0,
                                       site=0x42a6f2)                            # 0x42a6c8-0x42a6f7
                        else:
                            kind_of_building = m.i8(building + 0x4)
                            if (m.u8(building + 0x2) & 0x40) == 0:               # 0x42a6fc-0x42a700
                                m.call(0x437021, m.i8(territory + 0x20), 0x32, m.u32(0x4979a4 + kind_of_building * 40),
                                       territory, 0, 0, site=0x42a721)           # 0x42a702-0x42a721
                                m.set_u16(building + 0x2, m.u16(building + 0x2) | 0x40)  # 0x42a726-0x42a72b
                            else:
                                m.call(0x437021, m.i8(territory + 0x20), 0x33, m.u32(0x4979a4 + kind_of_building * 40),
                                       territory, 0, 0, site=0x42a74f)           # 0x42a730-0x42a754
            elif kind == 11:                                             # 0x42a756-0x42a760 units
                if apply != 0 and pass_ == 1:
                    m.call(0x4298d5, territory, building, output, site=0x42a76a)     # 0x42a762-0x42a76f
            elif kind == 5:                                              # 0x42a771-0x42a77f research
                if pass_ == 1:
                    research_sum = i32(research_sum + low)
            elif kind == 7:                                              # 0x42a781-0x42a78f culture
                if pass_ == 1:
                    culture_sum = i32(culture_sum + low)
            elif kind == 14:                                             # 0x42a791-0x42a79f trade
                if pass_ == 1:
                    trade_sum = i32(trade_sum + low)
            elif kind == 9:                                              # 0x42a7a1-0x42a7ae steel
                if pass_ == 2:
                    steel_sum = i32(steel_sum + output)
            elif kind == 10:                                             # 0x42a7b0-0x42a7ba triidium
                if pass_ == 2:
                    triidium_sum = i32(triidium_sum + output)
    if apply == 0:                                                       # 0x42a7d1-0x42a7d5 forecast
        for resource in range(1, 11):                                    # 0x42a7d7-0x42a7ef
            place = territory + 0x69c + resource * 4
            m.set_u32(place, m.i32(place) + sx16(resource_sums[resource] & 0xffff))   # 0x42a7dc-0x42a7e4
        m.set_u32(territory + 0x6ac, m.i32(territory + 0x6ac) - sx16(steel_sum & 0xffff))        # 0x42a7f1-0x42a7f8
        m.set_u32(territory + 0x6b0, m.i32(territory + 0x6b0) + sx16(steel_sum & 0xffff))        # 0x42a7fe-0x42a805
        m.set_u32(territory + 0x6b4, m.i32(territory + 0x6b4) - sx16(triidium_sum & 0xffff))     # 0x42a80b-0x42a812
        m.set_u32(territory + 0x6b8, m.i32(territory + 0x6b8) + sx16(triidium_sum & 0xffff))     # 0x42a818-0x42a825
    else:
        m.set_u32(player + 0xc, m.i32(player + 0xc) + trade_sum)         # 0x42a82a-0x42a830
        m.set_u16(player + 0x3c, m.u16(player + 0x3c) + (research_sum & 0xffff))   # 0x42a833-0x42a83a
        for resource in range(1, 11):                                    # 0x42a83e-0x42a853
            place = territory + 0x3a + resource * 4
            m.set_u32(place, m.i32(place) + sx16(resource_sums[resource] & 0xffff))   # 0x42a843-0x42a84b
        if pass_ == 2:                                                   # 0x42a855-0x42a859
            if m.i32(territory + 0x4a) < steel_sum:                      # 0x42a85f-0x42a868
                m.call(0x4440a0, territory, 4, i32(steel_sum - m.i32(territory + 0x4a)), 1, site=0x42a87b)
            if m.i32(territory + 0x52) < triidium_sum:                   # 0x42a880-0x42a889
                m.call(0x4440a0, territory, 6, i32(triidium_sum - m.i32(territory + 0x52)), 1, site=0x42a89c)
            steel_sum = steel_sum if m.i32(territory + 0x4a) > steel_sum else m.i32(territory + 0x4a)            # 0x42a8a1-0x42a8b9
            triidium_sum = triidium_sum if m.i32(territory + 0x52) > triidium_sum else m.i32(territory + 0x52)   # 0x42a8bc-0x42a8d4
            m.set_u32(territory + 0x4a, m.i32(territory + 0x4a) - sx16(steel_sum & 0xffff))       # 0x42a8d7-0x42a8de
            m.set_u32(territory + 0x4e, m.i32(territory + 0x4e) + sx16(steel_sum & 0xffff))       # 0x42a8e1-0x42a8e8
            m.set_u32(territory + 0x52, m.i32(territory + 0x52) - sx16(triidium_sum & 0xffff))    # 0x42a8eb-0x42a8f2
            m.set_u32(territory + 0x56, m.i32(territory + 0x56) + sx16(triidium_sum & 0xffff))    # 0x42a8f5-0x42a8fc
    if pass_ == 1:                                                       # 0x42a8ff-0x42a903
        m.set_u16(territory + 0x2a, trade_sum)                           # 0x42a905-0x42a90c
        m.set_u16(territory + 0x2c, culture_sum)                         # 0x42a910-0x42a917
        m.set_u16(territory + 0x2e, research_sum)                        # 0x42a91b-0x42a922
    return None


# ---------------------------------------------------------------- cases

FAMILIES = [0, 13, 13, 13, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 6, 6, 3, 7, 7, 8, 8, 12, 14, 14, 14, 10, 10, 9, 11]
TABLE_KINDS = [[0, 0, 0, 0, 0]] * 4 + [[0, 12, 13, 0, 0]] * 3 + [[0, 3, 4, 0, 0]] * 3 + [[0, 15, 16, 0, 0]] * 3 + \
    [[0, 14, 9, 10, 11]] * 4 + [[0, 5, 6, 0, 0]] * 3 + [[0, 7, 0, 0, 0]] * 2 + [[0, 8, 0, 0, 0]] + \
    [[0, 14, 0, 0, 11]] * 4 + [[0, 0, 0, 0, 0]] * 4 + [[0, 0, 0, 0, 11]] * 2 + [[0, 14, 7, 0, 11], [0, 7, 5, 0, 0]]
TECHNOLOGIES = (1, 2, 3, 4, 6, 7, 9, 10, 11, 13, 14, 15, 17, 18, 21, 22, 23, 24, 26, 27, 28)


def building(square, kind, kinds, flags=6, labor=0, progress=0, workers=5, shares=(20, 20, 20, 20, 20), anchor=None):
    return {'square': square, 'kind': kind, 'kinds': list(kinds), 'flags': flags, 'labor': labor, 'progress': progress,
            'workers': workers, 'shares': list(shares), 'anchor': square if anchor is None else anchor}


def make_case(random, apply, pass_, buildings, owner=2, player_type=0, race=1, percents=None, known=-1,
              local=2, tutorial=0, turn=5, fast=None, stocks=None, forecast=None, values_big=False,
              treasury=1000, research=100, extra_pointers=()):
    if percents is None:
        percents = [100] * 18
    if stocks is None:
        stocks = [random.randrange(0, 500) for _ in range(10)]
    if forecast is None:
        forecast = [random.randrange(-100, 500) for _ in range(10)]
    fields = [[0x20, 'i8', owner], [0x35, 'i8', 100],
              [0x140, 'i8', [k % 6 for k in range(36)], 32], [0x141, 'i8', [k // 6 for k in range(36)], 32],
              [0x142, 'u16', [random.getrandbits(16) for _ in range(36)], 32],
              [0x144, 'i8', [random.choice([0, 1, 2, 3, 4, 6]) for _ in range(36)], 32],
              [0x150, 'u8', [random.getrandbits(8) for _ in range(36)], 32],
              [0x3e, 'i32', stocks, 4], [0x6a0, 'i32', forecast, 4],
              [0x2a, 'u16', [random.getrandbits(16) for _ in range(3)], 2]]
    for offset in (6, 8, 0xa, 0xc, 0xe):
        fields.append([0x140 + offset, 'i16', [sx16(random.getrandbits(16)) if values_big else random.randrange(0, 30)
                                              for _ in range(36)], 32])
    records = {'pad': {'size': 0x200}, 'territory': {'size': TERRITORY_SIZE, 'fields': fields}}
    for k, b in enumerate(buildings):
        name = 'building%d' % k
        fields.append([0x154 + b['square'] * 32, 'ptr', {'record': name}])
        records[name] = {'size': BUILDING_SIZE, 'fields': [
            [2, 'u8', b['flags']], [4, 'i8', b['kind']], [5, 'i8', FAMILIES[b['kind']] if 0 <= b['kind'] < 35 else 0],
            [7, 'i8', b['anchor']], [8, 'i16', WORLD_TERRITORY], [0x14, 'u16', b['labor']], [0x16, 'u16', b['progress']],
            [0x18, 'i8', b['workers']], [0x19, 'i8', b['shares'], 1], [0x1e, 'i8', b['kinds'], 1]]}
    for square, k in extra_pointers:                    # a second square holding the same building
        fields.append([0x154 + square * 32, 'ptr', {'record': 'building%d' % k}])
    player = PLAYER_RECORDS + owner * 0x25e
    globals_ = [[player + 0, 'u8', owner], [player + 1, 'i8', player_type], [player + 2, 'i8', race],
                [player + 0xc, 'i32', treasury], [player + 0x3c, 'u16', research],
                [0x4f241e + WORLD_TERRITORY * 0x6ce + 0x20, 'i8', owner],
                [TUTORIAL, 'u32', tutorial], [TURN, 'u32', turn], [LOCAL_PLAYER, 'i32', local]]
    globals_ += [[RACE_TABLE + code * 14 + race * 2, 'i16', percents[code]] for code in range(18)]
    globals_ += [[0x498be4 + t * 40, 'i16', known] for t in TECHNOLOGIES]
    if fast is not None:
        globals_.append([FAST_PRODUCTION, 'u32', fast])
    return {'arguments': {'territory': {'record': 'territory'}, 'apply': apply, 'pass': pass_},
            'records': records, 'globals': globals_, 'second_seed': random.getrandbits(64)}


def noted(c, note):
    c['note'] = note
    return c


def random_building(random, square):
    kind = random.randrange(1, 35)
    kinds = list(TABLE_KINDS[kind])
    labor = 0
    roll = random.random()
    if roll < 0.2:
        labor = random.choice([1, 5, 50, 300, random.randrange(65536)])
        kinds = [2, 0, 0, 0, 0]
    elif roll < 0.55:
        kinds[0] = 17
    elif roll < 0.65:
        kinds = [random.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, random.randrange(-128, 128)])
                 for _ in range(5)]
    flags = random.choice([6, 6, 6, 6, 0x46, 0x46, 2, 4, random.randrange(256)])
    anchor = square
    return building(square, kind, kinds, flags, labor, random.choice([0, 0, random.randrange(1000), random.randrange(65536)]),
                    random.choice([random.randrange(0, 11), random.randrange(-128, 128)]),
                    [random.choice([0, 20, 50, 100, random.randrange(-128, 128)]) for _ in range(5)], anchor)


def cases(random, runs):
    art = [building(8, 22, [0, 8, 8, 0, 8], workers=4, shares=(0, 100, 50, 0, 100))]
    # the second argument 0: the colony summary's and the Labor minister's forecast
    for pass_ in (1, 2):
        yield noted(make_case(random, 0, pass_, art + [building(14, 13, [0, 14, 9, 10, 11], shares=(0, 40, 30, 30, 0)),
                                                       building(20, 4, [17, 12, 13, 0, 0], progress=5000)]),
                    'forecast (second argument 0), pass %d: no art roll, no upgrade, sums to the forecast' % pass_)
    yield noted(make_case(random, 0, 1, []), 'forecast, empty territory: the forecast gets 0 added, the records 0')
    # art rolls: chance = output
    for percent in (0, 100, 200, -100, 32767):
        p = [100] * 18
        p[8] = percent
        for apply in (1, 0):
            yield noted(make_case(random, apply, 1, art, percents=p),
                        'art bars, race art percent %d, second argument %d' % (percent, apply))
    yield noted(make_case(random, 1, 2, art), 'art bars in pass 2: no roll')
    yield noted(make_case(random, 0x80000000, 1, art), 'second argument 0x80000000 (not 0): art rolls')
    for pass_ in (0, 3, -1):
        yield noted(make_case(random, 1, pass_, art + [building(14, 13, [0, 14, 9, 10, 11])]),
                    'pass %d: no bar adds, no roll' % pass_)
    # 16-bit wraps of the sums: many buildings with large race percents
    big = [100] * 18
    for code in (3, 4, 5, 6, 7, 9, 10, 12, 13, 14, 15, 16):
        big[code] = 32767
    many = [building(s, 13, [0, 14, 9, 10, 11], workers=10, shares=(0, 127, 127, 127, 0)) for s in range(36)]
    for apply in (1, 0):
        for pass_ in (1, 2):
            for fast in (0, 1):
                yield noted(make_case(random, apply, pass_, many, percents=big, fast=fast),
                            '36 factories, race percents 32767: trade, steel and triidium sums past 16 bits; '
                            'second argument %d, pass %d, Fast Production %d' % (apply, pass_, fast))
    yield noted(make_case(random, 1, 1, [building(s, 17, [0, 5, 6, 0, 0], workers=10, shares=(0, 127, 127, 0, 0))
                                         for s in range(36)], percents=big, research=0xff00, treasury=0x7fffff00),
                '36 universities: research past 16 bits, research points wrap, treasury near 2^31')
    yield noted(make_case(random, 1, 1, [building(s, 4, [0, 12, 13, 0, 0], workers=10, shares=(0, 127, 127, 0, 0))
                                         for s in range(0, 36, 2)], percents=big, values_big=True),
                'farms on large square values: single outputs past 16 bits')
    yield noted(make_case(random, 0, 1, [building(s, 7, [0, 3, 4, 0, 0], workers=10, shares=(0, 127, 127, 0, 0))
                                         for s in range(0, 36, 2)], percents=big, values_big=True),
                'forecast, mines on large square values')
    # pass 2: stock short or not
    for stocks_iron, stocks_endurium in ((0, 0), (10 ** 6, 10 ** 6), (-5, 3), (70000, 70000)):
        stocks = [100] * 10
        stocks[3], stocks[5] = stocks_iron, stocks_endurium
        yield noted(make_case(random, 1, 2, [building(14, 13, [0, 14, 9, 10, 11], shares=(0, 0, 60, 40, 0), workers=8)],
                              stocks=stocks, percents=[300] * 18),
                    'pass 2, iron stock %d, endurium stock %d' % (stocks_iron, stocks_endurium))
        yield noted(make_case(random, 1, 2, many, stocks=stocks, percents=big),
                    'pass 2, 36 factories (sums past 16 bits), iron stock %d, endurium stock %d' % (stocks_iron, stocks_endurium))
    # construction
    for player_type in (0, 2, 3, 6):
        for labor in (1, 100, 30000):
            for flags in (6, 0x46):
                for kind in (13, 33, 22):
                    yield noted(make_case(random, 1, 1, [building(9, kind, [2, 0, 0, 0, 0], flags=flags, labor=labor, workers=4,
                                                                  shares=(100, 0, 0, 0, 0))], player_type=player_type),
                                'construction of type %d, labor left %d, flags 0x%x, player type %d'
                                % (kind, labor, flags, player_type))
    for local in (2, 3):
        for tutorial, turn in ((1, 1), (1, 2), (0, 1)):
            yield noted(make_case(random, 1, 1, [building(9, 33, [2, 0, 0, 0, 0], labor=30000, workers=4, shares=(100, 0, 0, 0, 0))],
                                  local=local, tutorial=tutorial, turn=turn),
                        'City Center site, tutorial %d, turn %d, local player %d (owner 2)' % (tutorial, turn, local))
    for local in (2, 3, -1):
        yield noted(make_case(random, 1, 1, [building(9, 33, [2, 0, 0, 0, 0], labor=10, workers=4, shares=(100, 0, 0, 0, 0))],
                              local=local, race=random.randrange(7)),
                    'City Center site finished, local player %d (owner 2): message %d' % (local, 54 if local == 2 else 53))
    for output_percent in (-100, 32767, -32768):
        p = [100] * 18
        p[2] = output_percent
        yield noted(make_case(random, 1, 1, [building(9, 13, [2, 2, 0, 0, 0], labor=10, workers=4, shares=(100, 100, 0, 0, 0))],
                              percents=p), 'construction with race percent %d (negative output: the labor wraps up)' % output_percent)
    yield noted(make_case(random, 1, 1, [building(9, 13, [2, 0, 0, 0, 0], labor=10, workers=4, shares=(100, 0, 0, 0, 0))],
                          player_type=4, known=0), 'computer colony site finished, steel and triidium unknown: bar 1 kind 14')
    yield noted(make_case(random, 1, 1, [building(9, 20, [2, 0, 0, 0, 0], labor=10, workers=4, shares=(100, 0, 0, 0, 0))],
                          player_type=4), 'computer colony site of a Cultural Center finished')
    yield noted(make_case(random, 1, 1, [building(9, 27, [2, 0, 0, 0, 0], labor=10, workers=4, shares=(100, 0, 0, 0, 0))],
                          player_type=4), 'computer colony site of a Fuel Depot finished: bar 1 has no kind')
    yield noted(make_case(random, 1, 1, [building(9, 22, [2, 8, 8, 8, 8], labor=10, workers=4, shares=(100, 100, 100, 100, 100))]),
                'Art Complex site finished at bar 0: its later bars read with the new kinds')
    # upgrades
    for kind in (4, 5, 7, 13, 17, 10, 22, 33, 28, 34):
        for progress in (0, 1000, 0xfff0):
            for known in (-1, 0):
                yield noted(make_case(random, 1, 1, [building(14, kind, [17] + TABLE_KINDS[kind][1:], progress=progress,
                                                              workers=10, shares=(100, 0, 0, 0, 0))],
                                      percents=[3000] * 18, known=known),
                            'upgrade bar of type %d, progress %d, technologies %s' % (kind, progress, 'known' if known else 'unknown'))
    for anchor in (6, 7, 11, 30, 35, 0, 5):
        for kind in (5, 7, 13, 17):
            yield noted(make_case(random, 1, 1, [building(anchor, kind, [17] + TABLE_KINDS[kind][1:], progress=10000,
                                                          workers=10, shares=(100, 50, 50, 0, 0))],
                                  percents=[3000] * 18),
                        'upgrade of 2 x 2 type %d to a one-square building, anchor square %d' % (kind, anchor))
    yield noted(make_case(random, 1, 1, [building(7, 5, [17, 12, 13, 0, 0], progress=10000, workers=10, shares=(100, 50, 50, 0, 0)),
                                         building(8, 7, [17, 3, 4, 0, 0], progress=10000, workers=10, shares=(100, 50, 50, 0, 0))],
                          percents=[3000] * 18, values_big=False, extra_pointers=((20, 0),)),
                'two upgrades; the first building also held by square 20 (reached a second time)')
    yield noted(make_case(random, 1, 1, [building(9, 13, [0, 14, 9, 10, 11], shares=(0, 30, 30, 30, 10), workers=6)]),
                'unit bar: the queue call gets the whole output')
    for flags in (0, 2, 4, 0xf9, 0xfb, 0xfd):
        yield noted(make_case(random, 1, 1, [building(9, 13, [0, 14, 9, 10, 11], flags=flags)]),
                    'flags 0x%x' % flags)
    yield noted(make_case(random, 1, 1, [building(9, 0, [0, 14, 9, 10, 11])]), 'a building of type 0: skipped')
    for kinds in ([18, 0x7f, -1, -128, 1], [1, 1, 1, 1, 1], [0, 0, 0, 0, 0]):
        yield noted(make_case(random, 1, 1, [building(9, 13, kinds)]), 'bar kinds %s: nothing' % kinds)
    for _ in range(runs):
        count = random.choice([0, 1, 2, 3, 5, 8, 12, 20, 36])
        squares = random.sample(range(36), count)
        buildings = [random_building(random, s) for s in squares]
        extra = []
        if buildings and random.random() < 0.2:
            free = [s for s in range(36) if s not in squares]
            if free:
                extra = [(random.choice(free), random.randrange(len(buildings)))]
        percents = [random.choice([100, 200, random.randrange(0, 400), random.randrange(-300, 3000), sx16(random.getrandbits(16))])
                    for _ in range(18)]
        apply = random.choice([0, 1, 1, 1, random.getrandbits(32)])
        pass_ = random.choice([1, 1, 2, 2, random.randrange(-1, 4)])
        stocks = [random.choice([random.randrange(0, 500), random.randrange(-100, 100), i32(random.getrandbits(32))]) for _ in range(10)]
        owner = random.randrange(0, 7)
        yield make_case(random, apply, pass_, buildings, owner=owner, player_type=random.randrange(0, 7),
                        race=random.randrange(0, 7), percents=percents, known=random.choice([-1, 0, sx16(random.getrandbits(16))]),
                        local=random.choice([owner, owner, random.randrange(0, 7)]), tutorial=random.choice([0, 0, 1]),
                        turn=random.choice([1, 1, 2, random.randrange(100)]), fast=random.choice([None, 0, 1]),
                        stocks=stocks, values_big=random.random() < 0.3, treasury=i32(random.getrandbits(32)),
                        research=random.getrandbits(16), extra_pointers=extra)
