# Formula of 0x412aa2 ComputerPlayerBudgetAllocate, from
# rewrite\pseudocode\12_computer_players\0x412aa2_ComputerPlayerBudgetAllocate.md
# Every callee runs as the exe's code and as its formula file: ColonyStockTotalsSum 0x4435f8, ComputerPlayer-
# MinisterGrantsAndRequestsSum 0x412555, ComputerPlayerMinisterWorkerCountsClear 0x416eb1, ComputerPlayerUpkeepOf-
# UnfinishedOrSwitchedOffBuildings 0x412944, ComputerPlayerPowerPlantsStaff 0x416c7c (with everything it reaches,
# see its file), the memset 0x45f34c, LaborMinisterFreeWorkersShareOut 0x416fcd (with 0x416c2c and 0x416edc) and
# ComputerPlayerPowerShareDistribute 0x412795.
# Stubbed on both sides, below 0x416c7c only (as in its file): SendMoveColonistsBetweenTerritories 0x445dd5 (answer 0,
# the move refused), SendCommand 0x446945 (answer 0), TerritoryWorkersAssignAutomatically 0x4281d3 (no answer).
# The stack arrays stock[11] (ebp - 0x54), granted_totals[12] (ebp - 0x84) and requested_totals[12] (ebp - 0xb4),
# filled by the callees, are kept at scratch places low in the machine's stack, as are the callees' own arrays;
# IGNORE_WRITES leaves the stack out (the exe's stack bytes are never compared).
# ebx holds percent when 0x416c7c runs, which reads it for a family-3 building with no energy bar (the Art
# Complex): the formula hands percent to 0x416c7c's formula as CALLER_EBX.
ADDRESS = 0x412aa2
KEEP = 16
STOCK = 0x0FE00300                      # scratch place for stock[11]
GRANTED = 0x0FE00340                    # scratch place for granted_totals[12]
REQUESTED = 0x0FE00380                  # scratch place for requested_totals[12]
IGNORE_WRITES = [(0x0FE00000, 0x100000)]
STUBS = {0x445dd5: 0, 0x446945: 0, 0x4281d3: None}
CREDITS = 0x4ed518                      # i32, player records + 0xc
SLOTS = 0x4ed566                        # player records + 0x5a: minister slots (0x56 bytes each)
POOL = 0x4b51c4                         # i32 x 11 shared budget pool
HANDED = 0x4b51fc                       # i16 x 6 workers handed out and not yet placed
RING = 0x4b4d60                         # the colony's territory list ring, first entry


def formula(m, player, percent):
    m.harness.formula_module(0x416c7c).CALLER_EBX = u32(percent)             # ebx = percent (0x412aae)
    m.call(0x4435f8, player, STOCK, site=0x412ab8)                           # 0x412ab4-0x412ab8
    stock = [m.i32(STOCK + 4 * k) for k in range(11)]
    stock[0] = m.i32(u32(CREDITS + i32(player * 0x25e)))                     # 0x412abd-0x412acb
    m.call(0x412555, player, GRANTED, REQUESTED, site=0x412adf)              # 0x412adc-0x412adf
    granted_totals = [m.i32(GRANTED + 4 * k) for k in range(12)]
    requested_totals = [m.i32(REQUESTED + 4 * k) for k in range(12)]
    m.call(0x416eb1, player, site=0x412ae7)                                  # 0x412ae4-0x412ae7
    energy_tenth = quotient(stock[2], 10)                                    # 0x412aec-0x412af7
    upkeep_requested = requested_totals[11]                                  # 0x412afa
    power_from_stock = upkeep_requested if upkeep_requested < energy_tenth else energy_tenth   # 0x412b00-0x412b10
    idle_upkeep = m.call(0x412944, player, site=0x412b15)                    # 0x412b12-0x412b15
    plant_need = i32(upkeep_requested - power_from_stock - idle_upkeep)      # 0x412b1a-0x412b24
    plant_need = plant_need if plant_need > 0 else 0                         # 0x412b27-0x412b3c
    plant_output = m.call(0x416c7c, player, plant_need, RING, site=0x412b47)  # 0x412b3e-0x412b47
    power_figure = i32(plant_output + power_from_stock)                      # 0x412b4c-0x412b4f
    stock[4] = i32(stock[4] + i32(stock[5] * 5) + i32(stock[6] * 5) + i32(stock[7] * 10))   # 0x412b52-0x412b6d
    stock[5] = 0; stock[6] = 0; stock[7] = 0                                 # 0x412b70-0x412b7c
    for resource in range(11):                                               # 0x412b7f, 0x412ba1-0x412ba5
        pooled = quotient(i32(stock[resource] * percent), 100)               # 0x412b81-0x412b8d
        m.set_u32(POOL + resource * 4, u32(pooled))                          # 0x412b8f
        stock[resource] = i32(stock[resource] - m.i32(POOL + resource * 4))  # 0x412b96-0x412b9d
    for resource in range(11):                                               # 0x412ba7, 0x412d82-0x412d86
        weight_working = [0] * 6
        weight_of_pass = [0] * 6
        for minister in range(6):                                            # 0x412ba9, 0x412bce-0x412bd2
            weight = m.i8(u32(SLOTS + 1 + i32(player * 0x25e) + minister * 0x56))   # 0x412bab-0x412bbc
            weight_working[minister] = weight                                # 0x412bc0
            weight_of_pass[minister] = weight                                # 0x412bc7
        pass_number = 1                                                      # 0x412bd4
        while True:
            m.call(0x412555, player, GRANTED, REQUESTED, site=0x412bec)      # 0x412bdb-0x412bec
            granted_totals = [m.i32(GRANTED + 4 * k) for k in range(12)]
            for slot_number in range(6):                                     # 0x412bf1, 0x412d55-0x412d59
                slot = u32(SLOTS + i32(player * 0x25e) + slot_number * 0x56)  # 0x412bf3-0x412bff
                left_over = i32(stock[resource] - granted_totals[resource])  # 0x412c05-0x412c09
                new_grant = m.i16(slot + 0xe + resource * 2)                 # 0x412c10-0x412c15
                if left_over > 0:                                            # 0x412c18-0x412c1a
                    share = quotient(i32(weight_of_pass[slot_number] * left_over), 100)   # 0x412c20-0x412c2f
                    if share == 0 and pass_number > 1 and weight_of_pass[slot_number] > 0:   # 0x412c31-0x412c45
                        share = 1
                    new_grant = i32(share + m.i16(slot + 0xe + resource * 2))  # 0x412c4a-0x412c51
                    if m.i16(slot + 0x26 + resource * 2) <= new_grant:       # 0x412c54-0x412c5c
                        new_grant = m.i16(slot + 0x26 + resource * 2)        # 0x412c62-0x412c67
                        askers = 0                                           # 0x412c6a
                        weight_sum = 0                                       # 0x412c6c-0x412c6e
                        for other in range(6):                               # 0x412c71, 0x412c88-0x412c8c
                            if weight_working[other] > 0:                    # 0x412c73-0x412c7b
                                weight_sum = i32(weight_sum + weight_working[other])   # 0x412c7d-0x412c84
                                askers = askers + 1                          # 0x412c87
                        askers = askers - 1                                  # 0x412c8e
                        if askers <= 0:                                      # 0x412c8f
                            pass_number = 6                                  # 0x412c91-0x412c98
                        else:
                            freed_weight = weight_working[slot_number]       # 0x412c9d-0x412ca7
                            weight_sum = i32(weight_sum - freed_weight)      # 0x412caa
                            weight_working[slot_number] = 0                  # 0x412cad-0x412caf
                            for other in range(6):                           # 0x412cb6, 0x412cd7-0x412cdd
                                if weight_working[other] > 0:                # 0x412cb8-0x412cc0
                                    weight_working[other] = i32(weight_working[other] + quotient(
                                        i32(weight_working[other] * freed_weight), weight_sum))   # 0x412cc2-0x412cd0
                elif left_over < 0:                                          # 0x412cdf-0x412ce1
                    change = quotient(i32(i32((100 - m.i8(slot + 0x1)) * left_over) - 499), 500)   # 0x412ce3-0x412d00
                    if resource == 0:                                        # 0x412d01-0x412d03
                        change = quotient(i32(i32((100 - m.i8(slot + 0x1)) * left_over) - 499), 500)   # 0x412d05-0x412d1f
                    new_grant = i32(change + m.i16(slot + 0xe + resource * 2))
                    new_grant = new_grant if new_grant > 0 else 0            # 0x412d21-0x412d42
                    pass_number = 6                                          # 0x412d45
                m.set_u16(slot + 0xe + resource * 2, new_grant & 0xffff)     # 0x412d4c-0x412d50
            for index in range(6):                                           # 0x412d5f, 0x412d6f-0x412d73
                weight_of_pass[index] = weight_working[index]                # 0x412d61-0x412d68
            pass_number = pass_number + 1                                    # 0x412d75
            if not pass_number <= 6:                                         # 0x412d75-0x412d7c
                break
    m.call(0x45f34c, HANDED, 0, 12, site=0x412d9a)                           # 0x412d8c-0x412d9a
    m.call(0x416fcd, player, RING, site=0x412da5)                            # 0x412d9d-0x412da5
    m.call(0x412795, player, i32(power_figure - granted_totals[11]), site=0x412db4)   # 0x412daa-0x412db4
    return None


# ---------------------------------------------------------------- cases

TERRITORY_COUNT = 0x47fb68
TERRITORIES = 0x4f241e
BUILDINGS, BUILDING_SIZE = 0x521e3e, 0x114
PLAYER_RACE = 0x4ed50e
RACE_TABLE = 0x4b8600
LEFTOVER_FLAGS = 0x4b51f0
COUNTERS = 0x4b5368
PENDING_WINNER = 0x4b53bc


def world(random, player, percent, credits, stocks, slots, ring, idle=(), flags=None, race=None):
    """stocks: per owned world territory 11 stocks (territories 1..n; others owned by another player);
    slots: 6 x (weight, grants[12], requests[12], power share); ring: per ring territory
    {'plants': [(square, type, flags, labor, workers, minister)], 'housing': [(square, workers)]};
    idle: building records of the world table (type, flags, labor) in the player's territory 1."""
    race = random.randrange(7) if race is None else race
    g = [[CREDITS + 0x25e * player, 'i32', credits], [PLAYER_RACE + 0x25e * player, 'i8', race],
         [RACE_TABLE + 15 * 14 + race * 2, 'i16', 100], [RACE_TABLE + 18 * 14 + race * 2, 'i16', 100]]
    n = len(stocks) + 1
    g.append([TERRITORY_COUNT, 'i16', n])
    for k, values in enumerate(stocks):
        base = TERRITORIES + 0x6ce * (k + 1)
        g.append([base + 0x20, 'i8', player])
        g += [[base + 0x3a + 4 * r, 'i32', v] for r, v in enumerate(values) if v]
    other = TERRITORIES + 0x6ce * n
    g += [[other + 0x20, 'i8', (player + 1) % 7], [other + 0x3a + 8, 'i32', 5000]]
    for j, (kind, bits, labor) in enumerate(idle):
        base = BUILDINGS + BUILDING_SIZE * (3 + 7 * j)
        g += [[base + 2, 'u8', bits], [base + 4, 'u8', kind], [base + 8, 'i16', 1], [base + 0x14, 'u16', labor]]
    for s, (weight, grants, requests, share) in enumerate(slots):
        base = SLOTS + 0x25e * player + 0x56 * s
        g += [[base + 0x1, 'i8', weight], [base + 0x3e, 'i16', share], [base + 0x42, 'u16', random.getrandbits(16)]]
        g += [[base + 0xe + 2 * k, 'i16', v] for k, v in enumerate(grants) if v]
        g += [[base + 0x26 + 2 * k, 'i16', v] for k, v in enumerate(requests) if v]
        g.append([COUNTERS + 12 * player + 2 * s, 'i16', random.choice([0, 50, 99])])
    flags = flags or [0] * 6
    g += [[LEFTOVER_FLAGS + 2 * s, 'u16', f] for s, f in enumerate(flags)]
    g += [[HANDED + 2 * s, 'i16', random.randrange(-3, 10)] for s in range(6)]
    g += [[POOL + 4 * r, 'i32', 0x3c3c3c3c] for r in range(11)]
    g.append([PENDING_WINNER, 'i32', random.choice([-1, 2])])
    # the ring: the first entry is the global 0x4b4d60, the others heap records
    records = {}
    count = len(ring)
    g.append([RING, 'ptr', {'record': 'territory0'}])
    g.append([RING + 4, 'ptr', {'record': 'node1'}] if count > 1 else [RING + 4, 'u32', RING])
    for k in range(1, count):
        nxt = [4, 'ptr', {'record': 'node%d' % (k + 1)}] if k + 1 < count else [4, 'u32', RING]
        records['node%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 'territory%d' % k}], nxt]}
    for k, t in enumerate(ring):
        fields = [[0x140, 'i8', [q % 6 for q in range(36)], 32], [0x141, 'i8', [q // 6 for q in range(36)], 32],
                  [0x146, 'i16', [random.choice([0, 2000, 3000, random.randrange(0, 10000)]) for _ in range(36)], 32],
                  [0x1a, 'i16', 10 + k], [0x20, 'i8', player], [0x30, 'i16', t.get('population', 100)]]
        for j, (square, kind, bits, labor, workers, minister) in enumerate(t.get('plants', [])):
            name = 'plant%d_%d' % (k, j)
            family = 3 if kind in (10, 11, 12, 22) else (1 if kind in (4, 5, 6) else 4)
            codes = {10: [0, 15, 16, 0, 0], 11: [0, 15, 16, 0, 0], 12: [0, 15, 16, 0, 0], 22: [0, 8, 0, 0, 0]}.get(kind, [0, 12, 13, 0, 0])
            records[name] = {'size': 0x30, 'fields': [[0, 'u16', random.getrandbits(16)], [2, 'u8', bits], [4, 'i8', kind],
                                                      [5, 'i8', family], [8, 'i16', 1], [0xe, 'i8', minister],
                                                      [0x14, 'u16', labor], [0x18, 'i8', workers],
                                                      [0x19, 'i8', [100] * 5, 1], [0x1e, 'i8', codes, 1]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        for j, (square, workers) in enumerate(t.get('housing', [])):
            name = 'housing%d_%d' % (k, j)
            records[name] = {'size': 0x30, 'fields': [[0, 'u16', random.getrandbits(16)], [2, 'u8', 6], [4, 'i8', 3],
                                                      [5, 'i8', 13], [8, 'i16', 1], [0x18, 'u8', workers]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        records['territory%d' % k] = {'size': 0x600, 'fields': fields}
    return {'arguments': {'player': player, 'percent': percent}, 'globals': g, 'records': records}


def random_slots(random, weights=None):
    out = []
    for s in range(6):
        weight = weights[s] if weights else random.choice([0, 5, 10, 20, 30, 50])
        requests = [random.choice([0, 0, 20, 100, 500, random.randrange(0, 3000)]) for _ in range(12)]
        grants = [random.choice([0, r // 2, r, random.randrange(0, 3000)]) for r in requests]
        out.append((weight, grants, requests, random.choice([0, 0, 10])))
    return out


def random_stock(random):
    return [random.choice([0, 100, 1000, 20000, random.randrange(0, 50000)]) for _ in range(11)]


def random_ring(random):
    ring = []
    for _ in range(random.randrange(1, 4)):
        squares = random.sample(range(36), random.randrange(0, 6))
        plants, housing = [], []
        for s in squares:
            if random.random() < 0.35:
                housing.append((s, random.choice([0, 5, 20, 60])))
            else:
                plants.append((s, random.choice([10, 11, 12, 10, 22, 4, 13]), random.choice([6, 6, 6, 2]),
                               random.choice([0, 0, 0, 30]), random.choice([0, 0, 1, 2]), random.choice([0, 1, 2, 3, 4, 5, -1])))
        ring.append({'plants': plants, 'housing': housing, 'population': random.choice([100, 500])})
    return ring


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    small_ring = [{'plants': [(5, 10, 6, 0, 0, 0), (6, 4, 6, 0, 0, 5)], 'housing': [(0, 30)]}]
    quiet = [(10, [0] * 12, [0] * 12, 0)] * 6
    yield noted(world(random, 0, 100, 0, [], quiet, [{}]), 'nothing owned, nothing granted: the pool all 0')
    yield noted(world(random, 1, 100, 5000, [random_stock(random)], random_slots(random), small_ring),
                'percent 100 (every caller): the whole stock pooled, every grant shrinks')
    yield noted(world(random, 1, 100, 5000, [[0, 10, 50000, 0, 7, 1, 2, 3, 0, 0, 0]], random_slots(random), small_ring),
                'Steel, Endurium and Triidium counted into Iron (5, 5, 10)')
    yield noted(world(random, 2, 50, 5000, [random_stock(random)], random_slots(random), small_ring),
                'percent 50: half pooled, the rest shared out by weight in passes')
    yield noted(world(random, 2, 0, 5000, [random_stock(random)], random_slots(random), small_ring),
                'percent 0: nothing pooled, everything shared out')
    yield noted(world(random, 2, 0, 5000, [random_stock(random)], random_slots(random, [30, 0, 0, 0, 0, 0]), small_ring),
                'percent 0, one minister with weight: the first capped grant ends the passes')
    yield noted(world(random, 2, 0, 5000, [random_stock(random)], random_slots(random, [10, 20, 30, 40, -5, 0]), small_ring),
                'percent 0, weights 10 to 40 and -5: the freed weight shared among the rest')
    yield noted(world(random, 3, 200, 5000, [random_stock(random)], random_slots(random), small_ring),
                'percent 200: the stock left is negative')
    yield noted(world(random, 3, -100, 5000, [random_stock(random)], random_slots(random), small_ring),
                'percent -100')
    yield noted(world(random, 3, 100, -500, [[0x7fffffff] * 11, [0x7fffffff] * 11], random_slots(random), small_ring),
                'stocks wrap when summed and multiplied')
    yield noted(world(random, 4, 100, 5000, [[0, 0, 300, 0, 0, 0, 0, 0, 0, 0, 0]],
                      [(20, [0] * 11 + [10], [0] * 11 + [100], 0)] * 6, small_ring),
                'Energy 300 (tenth 30) below the upkeep requests 600: the plants are asked for the rest')
    yield noted(world(random, 4, 100, 5000, [[0, 0, 300, 0, 0, 0, 0, 0, 0, 0, 0]],
                      [(20, [0] * 11 + [10], [0] * 11 + [100], 0)] * 6, small_ring, idle=[(6, 2, 0), (9, 0, 5)]),
                'idle upkeep of a switched-off and an unfinished building lowers the plant need')
    yield noted(world(random, 4, 100, 5000, [[0, 0, 900000, 0, 0, 0, 0, 0, 0, 0, 0]],
                      [(20, [0] * 11 + [10], [0] * 11 + [100], 0)] * 6, small_ring),
                'Energy tenth above the upkeep requests: plant need 0')
    yield noted(world(random, 5, 100, 5000, [random_stock(random)], random_slots(random, [0, 0, 5, 0, 5, 0]), small_ring),
                'ministers of weight 0 lose their requests and grants in 0x416c7c')
    yield noted(world(random, 5, 77, 5000, [random_stock(random)], random_slots(random),
                      [{'plants': [(5, 22, 6, 0, 0, 1)], 'housing': [(0, 30)]}]),
                'an Art Complex: 0x416c7c adds ebx, the percent 77, as its output and potential')
    yield noted(world(random, 6, 100, 5000, [random_stock(random)], random_slots(random), small_ring, flags=[1, 0, 0, 0, 0, 1]),
                'leftover flags on slots 0 and 5: their worker requests are 0')
    for _ in range(runs):
        player = random.randrange(7)
        percent = random.choice([100, 100, 100, 0, 50, 90, random.randrange(-200, 300)])
        stocks = [random_stock(random) for _ in range(random.randrange(0, 4))]
        idle = [(random.choice([5, 6, 8, 9, 13, 16, 19]), random.choice([0, 2, 4, 6]), random.choice([0, 0, 7]))
                for _ in range(random.randrange(0, 3))]
        flags = [random.choice([0, 0, 0, 1]) for _ in range(6)]
        yield world(random, player, percent, random.choice([0, 1000, 50000, i32(random.getrandbits(32))]), stocks,
                    random_slots(random), random_ring(random), idle=idle, flags=flags)
