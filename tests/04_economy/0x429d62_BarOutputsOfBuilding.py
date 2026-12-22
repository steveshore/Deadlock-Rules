# Formula of 0x429d62 BarOutputsOfBuilding, from
# rewrite\pseudocode\04_economy\0x429d62_BarOutputsOfBuilding.md
# (written in session 175 lot L as a callee of 0x42a312 TerritoryProductionBarsApply)
# Callees run as their formula files: 0x43f788 HousingRoomOfTerritory, 0x4280c8 WorkerLimitOfBuilding,
# 0x429c1e YieldOfBuildingSquares.
ADDRESS = 0x429d62
KEEP = 40
FAST_PRODUCTION = 0x47fb54
RACE_TABLE = 0x4b8600               # working race table: row = bar code (14 bytes), word per race; 0 in the exe image
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x30
YIELD_CODES = (4, 3, 13, 12, 15)


def formula(m, player, territory, square, outputs, potential):
    square_record = u32(territory + 0x140 + i32(square * 32))           # 0x429d6b-0x429d79
    building = m.u32(square_record + 0x14)                               # 0x429d7c-0x429d7f
    if building == 0:                                                    # 0x429d82-0x429d84
        return None
    if m.u8(building + 2) & 4 == 0 and potential == 0:                   # 0x429d8a-0x429d94
        for clear_bar in range(5):                                       # 0x429f3c-0x429f4a
            m.set_u32(outputs + clear_bar * 4, 0)
        return None
    race = m.i8(player + 2)                                              # 0x429d9a-0x429da1
    kind = m.i8(building + 4)                                            # 0x429da4-0x429da8 type
    for bar in range(5):                                                 # 0x429dab, 0x429f30-0x429f34
        output = 0                                                       # 0x429dad-0x429daf
        if potential != 0:                                               # 0x429db2-0x429db6
            code = m.i8(0x4979bc + m.i8(building + 4) * 40 + bar)        # 0x429db8-0x429dc6
        else:
            code = m.i8(building + 0x1e + bar)                           # 0x429dcc
        if code != 0:                                                    # 0x429dd1-0x429dd3
            if potential != 0:                                           # 0x429dd9-0x429ddd
                room = m.call(0x43f788, territory, site=0x429de2)        # 0x429ddf-0x429de7
                limit = m.i8(0x4979ac + m.i8(building + 4) * 40)         # 0x429dea-0x429df9
                workers = limit if limit < room else room                # 0x429dfc-0x429e0e
                share = 100                                              # 0x429e11
            else:
                workers = m.i8(building + 0x18)                          # 0x429e1a-0x429e1e
                share = m.i8(building + 0x19 + bar)                      # 0x429e21-0x429e26
                if m.u8(0x4979b0 + kind * 40) != 0 and m.u16(building + 0x14) == 0:   # 0x429e29-0x429e3e
                    share = quotient(i32(m.i8(territory + 0x35) * share), 100)      # 0x429e40-0x429e52
            row = m.call(0x4280c8, building, site=0x429e5d)              # 0x429e55-0x429e62
            if row >= 10:                                                # 0x429e65-0x429e72
                row = 10
            column = workers                                             # 0x429e7f-0x429e86
            if column >= 10:                                             # 0x429e89-0x429e96
                column = 10
            efficiency = m.i32(u32(0x4977ac + i32(row * 44) + column * 4))           # 0x429e75-0x429e78, 0x429e98
            output = i32(efficiency * share)                                         # 0x429e9b
            output = i32(output * m.i16(u32(RACE_TABLE + code * 14 + race * 2)))     # 0x429e9e-0x429eb3
            output = i32(output * m.i16(u32(0x4979b2 + kind * 40 + bar * 2)))        # 0x429eb5-0x429ec6
            output = quotient(output, 1000000)                                       # 0x429ec8-0x429ed0
        if code in YIELD_CODES:                                          # 0x429ed3-0x429eea
            size = m.i8(0x4979ad + m.i8(building + 4) * 40)              # 0x429eec-0x429efb
            m.set_u32(outputs + bar * 4, m.call(0x429c1e, territory, square_record, code, output, size,
                                                site=0x429f0b))          # 0x429efe-0x429f13
        else:
            factor = 2                                                   # 0x429f18
            if m.u32(FAST_PRODUCTION) == 0:                              # 0x429f1d-0x429f26
                factor = factor - 1
            m.set_u32(outputs + bar * 4, i32(factor * output))           # 0x429f27-0x429f2d
    return None


def case(random, square, kind, flags, labor, workers, shares, codes, race, percents, energy, fast,
         potential=0, values_big=False, empty=False):
    fields = [[0x140, 'i8', [k % 6 for k in range(36)], 32], [0x141, 'i8', [k // 6 for k in range(36)], 32],
              [0x144, 'i8', [random.choice([0, 1, 2, 3, 4, 6]) for _ in range(36)], 32], [0x35, 'i8', energy]]
    for offset in (6, 8, 0xa, 0xc, 0xe):
        fields.append([0x140 + offset, 'i16', [sx16(random.getrandbits(16)) if values_big else random.randrange(0, 30)
                                              for _ in range(36)], 32])
    if not empty:
        fields.append([0x154 + square * 32, 'ptr', {'record': 'building'}])
    globals_ = [[RACE_TABLE + code * 14 + race * 2, 'i16', percents[code]] for code in range(18)]
    if fast is not None:
        globals_.append([FAST_PRODUCTION, 'u32', fast])
    globals_.append([0x4f241e + 7 * 0x6ce + 0x20, 'i8', 1])           # the building's world territory 7 has owner 1
    return {'arguments': {'player': {'record': 'player'}, 'territory': {'record': 'territory'}, 'square': square,
                          'outputs': {'record': 'outputs'}, 'potential': potential},
            'records': {'pad': {'size': 0x100},
                        'territory': {'size': TERRITORY_SIZE, 'fields': fields},
                        'building': {'size': BUILDING_SIZE, 'fields': [
                            [2, 'u8', flags], [4, 'i8', kind], [5, 'i8', m_family(kind)], [8, 'i16', 7],
                            [0x14, 'u16', labor], [0x18, 'i8', workers], [0x19, 'i8', shares, 1], [0x1e, 'i8', codes, 1]]},
                        'player': {'size': 0x10, 'fields': [[2, 'i8', race]]},
                        'outputs': {'size': 20, 'fields': [[0, 'u32', [0x11111111 * (k + 1) for k in range(5)], 4]]}},
            'globals': globals_,
            'second_seed': random.getrandbits(64)}


FAMILIES = [0, 13, 13, 13, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 6, 6, 3, 7, 7, 8, 8, 12, 14, 14, 14, 10, 10, 9, 11]


def m_family(kind):
    return FAMILIES[kind] if 0 <= kind < len(FAMILIES) else 0


def table_codes(kind):
    return {4: [0, 12, 13, 0, 0], 7: [0, 3, 4, 0, 0], 10: [0, 15, 16, 0, 0], 13: [0, 14, 9, 10, 11],
            17: [0, 5, 6, 0, 0], 20: [0, 7, 0, 0, 0], 22: [0, 8, 0, 0, 0], 33: [2, 14, 7, 0, 11]}.get(kind, [17, 12, 3, 8, 11])


def cases(random, runs):
    normal = [100] * 18
    for kind in (4, 7, 10, 13, 17, 20, 22, 33, 6, 8):
        for flags in (6, 2, 0x46):
            for labor in (0, 30):
                c = case(random, 14, kind, flags, labor, 5, [50, 50, 30, 20, 0], table_codes(kind), 2, normal, 80, None)
                c['note'] = 'type %d, flags 0x%x, labor left %d, race percents 100, energy 80%%' % (kind, flags, labor)
                yield c
    c = case(random, 14, 4, 6, 0, 5, [50] * 5, [0, 12, 13, 0, 0], 2, normal, 80, None, empty=True)
    c['note'] = 'no building on the square: the outputs are left as they were'
    yield c
    for workers in (-5, 0, 1, 9, 10, 11, 127):
        c = case(random, 20, 13, 6, 0, workers, [100, 100, 100, 100, 100], [14, 9, 10, 11, 7], 3, normal, 100, None)
        c['note'] = 'workers %d (the column capped at 10)' % workers
        yield c
    for energy in (0, 100, -100, 127, -128):
        for share in (0, 100, 127, -128):
            c = case(random, 8, 14, 6, 0, 6, [share] * 5, [14, 9, 10, 11, 6], 1, normal, energy, None)
            c['note'] = 'uses energy, energy %d%%, every share %d' % (energy, share)
            yield c
    for percent in (32767, -32768, 0, -1):
        for fast in (0, 1):
            c = case(random, 20, 16, 6, 0, 10, [127] * 5, [14, 9, 10, 11, 8], 6, [percent] * 18, 100, fast)
            c['note'] = 'race percent %d, Fast Production %d, shares 127 (32-bit product wraps)' % (percent, fast)
            yield c
            c = case(random, 20, 4, 6, 0, 10, [127] * 5, [12, 13, 3, 4, 15], 6, [percent] * 18, 100, fast, values_big=True)
            c['note'] = 'yield bars, race percent %d, Fast Production %d, large square values' % (percent, fast)
            yield c
    for codes in ([-1, 18, 0x7f, -128, 1], [0] * 5, [2, 17, 11, 5, 7]):
        c = case(random, 0, 13, 6, 0, 4, [20] * 5, codes, 0, normal, 100, None)
        c['note'] = 'bar codes %s' % codes
        yield c
    for kind in (1, 4, 13, 33):
        c = case(random, 35, kind, 6, 0, 3, [20] * 5, [0] * 5, 4, normal, 100, None, potential=1)
        c['note'] = 'potential output, type %d' % kind
        yield c
    for _ in range(runs):
        kind = random.randrange(1, 35)
        codes = table_codes(kind) if random.random() < 0.6 else [random.choice([0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17,
                                                                                random.randrange(-128, 128)]) for _ in range(5)]
        yield case(random, random.randrange(36), kind, random.choice([6, 6, 6, 2, 0x46, random.randrange(256)]),
                   random.choice([0, 0, 0, random.randrange(1, 65536)]),
                   random.choice([random.randrange(0, 12), random.randrange(-128, 128)]),
                   [random.choice([0, 20, 50, 100, random.randrange(-128, 128)]) for _ in range(5)], codes,
                   random.randrange(0, 7),
                   [random.choice([100, 200, random.randrange(0, 300), sx16(random.getrandbits(16))]) for _ in range(18)],
                   random.choice([100, random.randrange(0, 101), random.randrange(-128, 128)]),
                   random.choice([None, 0, 1]), potential=1 if random.random() < 0.1 else 0,
                   values_big=random.random() < 0.3)
