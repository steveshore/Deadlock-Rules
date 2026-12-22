# Formula of 0x416c7c ComputerPlayerPowerPlantsStaff, from
# rewrite\pseudocode\12_computer_players\0x416c7c_ComputerPlayerPowerPlantsStaff.md
# Callees run as the exe's code and as their formula files: the memset 0x45f34c, ComputerPlayerFreeWorkersCount
# 0x416c2c, BarOutputsOfBuilding 0x429d62 (with HousingRoomOfTerritory 0x43f788, WorkerLimitOfBuilding 0x4280c8 and
# YieldOfBuildingSquares 0x429c1e), ComputerPlayerBuildingBarIndexOfKind 0x412e57, WorkerLimitOfBuilding 0x4280c8,
# ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741 (with SendMoveOneWorkerBetweenBuildings 0x44597f and
# MoveOneWorkerBetweenBuildingsApply 0x4284af, so the workers really move), ComputerPlayerColonistMoveSourceFind 0x416bb5
# (with IdleWorkersInTerritory 0x42868d).
# Stubbed on both sides (calls and arguments compared):
#   SendMoveColonistsBetweenTerritories 0x445dd5 (a send routine): answer 0, the move refused. A stub cannot move
#     the colonists, so an accepted move would send the fill loop back to the same refused housing search and the
#     same source for ever; the accepted branch (0x416e55 to 0x416e90) is therefore not reached by these cases.
#   SendCommand 0x446945 (answer 0) and TerritoryWorkersAssignAutomatically 0x4281d3 (no answer), below 0x44597f.
# The five outputs (the stack array at ebp - 0x2c, filled by 0x429d62) are kept at a scratch place low in the
# machine's stack, and IGNORE_WRITES leaves the stack out (the exe's stack bytes are never compared).
# Bar index -1 (a family-3 building with no energy bar: the Art Complex) reads [ebp - 0x30], the caller's ebx saved
# at 0x416c82: CALLER_EBX, the harness's entry ebx 0xB3B3B3B3 here; 0x412aa2's formula sets it to its percent.
ADDRESS = 0x416c7c
KEEP = 20
CALLER_EBX = 0xB3B3B3B3
OUTPUTS = 0x0FE00200                    # scratch place for the stack array outputs[5]
IGNORE_WRITES = [(0x0FE00000, 0x100000)]
STUBS = {0x445dd5: 0, 0x446945: 0, 0x4281d3: None}
SLOTS = 0x4ed566                        # player records + 0x5a: minister slots
PLAYERS = 0x4ed50c
OUTPUT_SUM = 0x4b56bc                   # i32
PLACED = 0x4b56c0                       # i32 power plant workers placed


def output_of_bar(m, bar):
    if bar == -1:
        return i32(CALLER_EBX)                                               # [ebp - 0x30]
    return m.i32(OUTPUTS + bar * 4)


def formula(m, player, need, list):
    list_start = list                                                        # 0x416c85-0x416c88
    node = list
    for minister in range(6):                                                # 0x416c8b, 0x416cc6-0x416cc9
        slot = u32(SLOTS + i32(player * 0x25e) + i32(minister * 0x56))       # 0x416c8d-0x416c99
        if m.u8(slot + 0x1) == 0:                                            # 0x416c9f-0x416ca3
            m.call(0x45f34c, slot + 0x26, 0, 0x18, site=0x416cad)            # 0x416ca5-0x416cb2
            m.call(0x45f34c, slot + 0xe, 0, 0x18, site=0x416cbd)             # 0x416cb5-0x416cc2
    m.set_u32(PLACED, 0)                                                     # 0x416ccb-0x416ccd
    no_colonist_source = 0                                                   # 0x416cd2-0x416cd4
    free_workers = m.call(0x416c2c, player, node, site=0x416cdd)             # 0x416cd7-0x416ce2
    while True:                                                              # 0x416d11-0x416d17
        territory = m.u32(node + 0x0)                                        # 0x416ce5-0x416ce8
        for square in range(0x24):                                           # 0x416cea, 0x416d03-0x416d06
            building = m.u32(u32(territory + square * 32 + 0x154))           # 0x416cec-0x416cf1
            if building != 0:
                m.set_u16(building + 0x12, 0)                                # 0x416cf8-0x416cfc
        node = m.u32(node + 0x4)                                             # 0x416d08-0x416d0e
        if node == list_start:
            break
    best_territory = best_building = None
    while True:
        # rescan
        best_potential = 0                                                   # 0x416d19-0x416d1b
        m.set_u32(OUTPUT_SUM, 0)                                             # 0x416d1e-0x416d20
        while True:                                                          # 0x416de4-0x416dea
            territory = m.u32(node + 0x0)                                    # 0x416d25-0x416d28
            for square in range(0x24):                                       # 0x416d2a, 0x416dd2-0x416dd5
                building = m.u32(u32(territory + square * 32 + 0x154))       # 0x416d2c-0x416d31
                if (building != 0 and m.i8(building + 0x5) == 3 and (m.u8(building + 0x2) & 4) != 0
                        and m.u16(building + 0x14) == 0):                    # 0x416d38-0x416d58
                    m.call(0x429d62, u32(PLAYERS + i32(player * 0x25e)), territory, square, OUTPUTS, 0, site=0x416d70)   # 0x416d5a-0x416d70
                    bar = m.call(0x412e57, building, 0xf, site=0x416d78)     # 0x416d75-0x416d78
                    m.set_u32(OUTPUT_SUM, u32(m.u32(OUTPUT_SUM) + output_of_bar(m, bar)))   # 0x416d7d-0x416d81
                    if m.call(0x4280c8, building, site=0x416d88) > m.i8(building + 0x18) and m.u16(building + 0x12) == 0:   # 0x416d87-0x416d9a
                        m.call(0x429d62, u32(PLAYERS + i32(player * 0x25e)), territory, square, OUTPUTS, 1, site=0x416db2)   # 0x416d9c-0x416db2
                        bar = m.call(0x412e57, building, 0xf, site=0x416dba)  # 0x416db7-0x416dba
                        potential = output_of_bar(m, bar)                    # 0x416dbf
                        if potential > best_potential:                       # 0x416dc3-0x416dc6
                            best_potential = potential                       # 0x416dc8
                            best_territory = territory                       # 0x416dcb
                            best_building = building                         # 0x416dce
            node = m.u32(node + 0x4)                                         # 0x416ddb-0x416de1
            if node == list_start:
                break
        go_place = False
        if best_potential != 0 and no_colonist_source == 0:                  # 0x416df0-0x416dfa
            quarter = quotient(free_workers, 4)                              # 0x416dfc-0x416e06
            if quarter >= m.i32(PLACED) and m.i32(OUTPUT_SUM) < need:        # 0x416e09-0x416e19
                go_place = True
        if not go_place:
            return m.i32(OUTPUT_SUM)                                         # 0x416e1b-0x416e20
        # place: fill the chosen plant up to its worker limit
        while m.call(0x4280c8, best_building, site=0x416e96) > m.i8(best_building + 0x18):   # 0x416e90-0x416ea1
            if m.call(0x428741, best_territory, best_building, site=0x416e2b) == 0:      # 0x416e25-0x416e32
                source = m.call(0x416bb5, player, territory, node, site=0x416e3b)       # 0x416e34-0x416e40
                if source == 0:                                              # 0x416e42-0x416e44
                    no_colonist_source = 1                                   # 0x416e65
                    break                                                    # 0x416e6c to rescan
                if m.call(0x445dd5, source, best_territory, 0x64, 0, site=0x416e4e) == 0:   # 0x416e46-0x416e55
                    m.set_u16(best_building + 0x12, 1)                       # 0x416e57-0x416e5a
                    break                                                    # 0x416e60 to rescan
            else:
                m.set_u32(PLACED, u32(m.i32(PLACED) + 1))                    # 0x416e71
                quarter = quotient(free_workers, 4)                          # 0x416e77-0x416e81
                if quarter < m.i32(PLACED):                                  # 0x416e84-0x416e8a
                    break                                                    # to rescan
        # 0x416ea3: to rescan


# ---------------------------------------------------------------- cases

RACE_TABLE = 0x4b8600                   # working race table: row x 14 + race x 2 (i16)
PLAYER_RACE = 0x4ed50e
TREASURY = 0x4ed518


def world(random, player, need, territories, weights=None, race=None, start=0):
    """territories: dicts with 'plants' [(square, type, flags, labor, workers, tried)], 'housing'
    [(square, kind, workers)], 'population', 'plague'."""
    race = random.randrange(7) if race is None else race
    records = {}
    n = len(territories)
    for k in range(n):
        records['node%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 'territory%d' % k}],
                                                      [4, 'ptr', {'record': 'node%d' % ((k + 1) % n)}]]}
    for k, t in enumerate(territories):
        fields = [[0x140, 'i8', [q % 6 for q in range(36)], 32], [0x141, 'i8', [q // 6 for q in range(36)], 32],
                  [0x144, 'i8', [random.choice([0, 1, 2, 2, 3]) for _ in range(36)], 32],
                  [0x146, 'i16', [random.choice([0, 500, 2000, 3000, random.randrange(0, 10000)]) for _ in range(36)], 32],
                  [0x1a, 'i16', 10 + k], [0x20, 'i8', player], [0x30, 'i16', t.get('population', 100)],
                  [0x1c, 'u8', 0x20 if t.get('plague') else 0]]
        for j, (square, kind, flags, labor, workers, tried) in enumerate(t.get('plants', [])):
            name = 'plant%d_%d' % (k, j)
            family = 3 if kind in (10, 11, 12, 22) else 1
            codes = [0, 15, 16, 0, 0] if kind in (10, 11, 12) else ([0, 8, 0, 0, 0] if kind == 22 else [0, 12, 13, 0, 0])
            records[name] = {'size': 0x30, 'fields': [[0, 'u16', random.getrandbits(16)], [2, 'u8', flags], [4, 'i8', kind],
                                                      [5, 'i8', family], [8, 'i16', 10 + k], [0x12, 'u16', tried],
                                                      [0x14, 'u16', labor], [0x18, 'i8', workers],
                                                      [0x19, 'i8', [100] * 5, 1], [0x1e, 'i8', codes, 1]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        for j, (square, kind, workers) in enumerate(t.get('housing', [])):
            name = 'housing%d_%d' % (k, j)
            records[name] = {'size': 0x30, 'fields': [[0, 'u16', random.getrandbits(16)], [2, 'u8', 6], [4, 'i8', kind],
                                                      [5, 'i8', 13], [8, 'i16', 10 + k], [0x18, 'u8', workers]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        records['territory%d' % k] = {'size': 0x600, 'fields': fields}
    g = [[PLAYER_RACE + 0x25e * player, 'i8', race], [RACE_TABLE + 15 * 14 + race * 2, 'i16', 100],
         [RACE_TABLE + 18 * 14 + race * 2, 'i16', 100], [TREASURY + 0x25e * player, 'i32', random.choice([0, 500])]]
    weights = weights if weights is not None else [random.choice([0, 0, 5, 20]) for _ in range(6)]
    for s, w in enumerate(weights):
        base = SLOTS + 0x25e * player + 0x56 * s
        g += [[base + 0x1, 'u8', w], [base + 0xe, 'i16', random.randrange(1, 100)], [base + 0x26 + 22, 'i16', random.randrange(1, 100)],
              [base + 0xe + 22, 'i16', random.randrange(1, 100)], [base + 0x26, 'i16', random.randrange(1, 100)]]
    return {'arguments': {'player': player, 'need': need, 'list': {'record': 'node%d' % start}}, 'records': records, 'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    house = [(0, 3, 40)]
    yield noted(world(random, 0, 1000, [{}], weights=[0, 5, 0, 5, 0, 5]),
                'no buildings: 0; the weight-0 ministers lose their requests and grants')
    yield noted(world(random, 1, 1000, [{'plants': [(5, 10, 6, 0, 0, 0)], 'housing': house}]),
                'one empty Power Plant, 40 at home (quarter 10): filled to its limit 5, then measured again')
    yield noted(world(random, 1, 1000, [{'plants': [(5, 12, 6, 0, 0, 0)], 'housing': [(0, 3, 8)]}]),
                'free 8, quarter 2: the third placement passes the quarter')
    yield noted(world(random, 1, 1000, [{'plants': [(5, 10, 6, 0, 0, 0)], 'housing': [(0, 3, 3)]}]),
                'free 3, quarter 0: one placement, then over the quarter')
    yield noted(world(random, 2, 0, [{'plants': [(5, 10, 6, 0, 0, 0)], 'housing': house}]),
                'need 0: the output is not below it, nothing placed')
    yield noted(world(random, 2, -5, [{'plants': [(5, 10, 6, 0, 0, 0)], 'housing': house}]), 'need negative')
    yield noted(world(random, 2, 1000, [{'plants': [(5, 10, 6, 0, 5, 0)], 'housing': house}]),
                'the plant full: no candidate, the output returned')
    yield noted(world(random, 2, 1000, [{'plants': [(5, 10, 2, 0, 0, 0)], 'housing': house}]),
                'switched off: not measured')
    yield noted(world(random, 2, 1000, [{'plants': [(5, 10, 6, 40, 0, 0)], 'housing': house}]),
                'unfinished: not measured')
    yield noted(world(random, 3, 1000, [{'plants': [(5, 10, 6, 0, 0, 1)], 'housing': house}]),
                'the tried mark 1 at entry is cleared first')
    yield noted(world(random, 3, 1000, [{'plants': [(5, 4, 6, 0, 0, 0)], 'housing': house}]),
                'a farm (family 1): not measured')
    yield noted(world(random, 3, 1000, [{'plants': [(5, 10, 6, 0, 0, 0)], 'population': 100},
                                        {'housing': [(2, 3, 9)], 'population': 500}]),
                'no one at home in the plant\'s territory; a source of 500 with idle workers: the move refused, tried')
    yield noted(world(random, 3, 1000, [{'plants': [(5, 10, 6, 0, 0, 0)], 'population': 100},
                                        {'housing': [(2, 3, 9)], 'population': 200}]),
                'no colonist source: staffing ends')
    yield noted(world(random, 4, 1000, [{'plants': [(5, 22, 6, 0, 0, 0)], 'housing': house}]),
                'an Art Complex: no energy bar, the caller\'s ebx 0xB3B3B3B3 added to the output (and as its potential)')
    yield noted(world(random, 4, 1000, [{'plants': [(5, 22, 6, 0, 4, 0), (6, 10, 6, 0, 0, 0)], 'housing': house}]),
                'a full Art Complex and a Power Plant')
    yield noted(world(random, 5, 100000, [{'plants': [(5, 10, 6, 0, 0, 0), (9, 12, 6, 0, 0, 0), (13, 11, 6, 0, 1, 0)],
                                           'housing': [(0, 3, 100), (1, 3, 100)]}]),
                'three plants, 200 at home: the highest potential first')
    yield noted(world(random, 6, 100000, [{'plants': [(5, 11, 6, 0, 0, 0)], 'housing': [(0, 3, 20)]},
                                          {'plants': [(7, 12, 6, 0, 0, 0)], 'housing': [(3, 3, 20)]}], start=1),
                'two territories, started at the second node')
    for _ in range(runs):
        player = random.randrange(7)
        territories = []
        for _ in range(random.randrange(1, 4)):
            squares = random.sample(range(36), random.randrange(0, 7))
            plants, housing = [], []
            for s in squares:
                if random.random() < 0.4:
                    housing.append((s, random.choice([1, 2, 3]), random.choice([0, 0, 5, 20, 60, random.randrange(256)])))
                else:
                    kind = random.choice([10, 11, 12, 10, 22, 4])
                    plants.append((s, kind, random.choice([6, 6, 6, 2, 0x46]), random.choice([0, 0, 0, 0, 30]),
                                   random.choice([0, 0, 1, 2, 4]), random.choice([0, 0, 1])))
            territories.append({'plants': plants, 'housing': housing,
                                'population': random.choice([100, 301, 500, 1000]), 'plague': random.random() < 0.1})
        need = random.choice([0, 10, 100, 1000, 100000, random.randrange(-50, 5000)])
        yield world(random, player, need, territories, start=random.randrange(len(territories)))
