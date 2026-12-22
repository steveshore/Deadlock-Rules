# Formula of 0x4163b4 ComputerPlayerBuildUpScriptRun, from
# rewrite\pseudocode\12_computer_players\0x4163b4_ComputerPlayerBuildUpScriptRun.md
# Callees that run as the exe's code and as their formula files: the three counts 0x415ec8
# ComputerPlayerBuildUpUnitCountsByType, 0x415e2a ComputerPlayerBuildUpBuildingCountsByType and 0x4162f0
# ComputerTaskForceCountsByKind (with the memset 0x45f34c; the cases set unit, building and task-force records,
# and the generator works out the counts to put the steps on their boundaries), 0x41476c
# ComputerPlayerTerritoryNeedingCultureFind (the ring at 0x4b4d60 as heap records), 0x429547 PriceOfUnitType,
# 0x415de6 ComputerPlayerBudgetPoolReduceByRefusedCost and 0x41cec4 ComputerTaskForceCreate (with 0x41bf98,
# 0x41cf43, 0x45f34c).
# Stubbed on both sides (calls and arguments compared), each 100 to 280 bytes with send routines or two more
# levels of callees below it; answers built from the arguments:
#   0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered: 1 when the need is at most the credits argument, else 0
#   (as in 0x41483c's file);
#   0x41609e ComputerPlayerBuildUpUnitQueue: 0 (refused) for unit types 3, 8, 13, 18 and 23 (type % 5 == 3), else 1;
#   0x4161b2 ComputerPlayerBuildUpConstructionSitesOfTypeStaff, 0x41634e ComputerPlayerBuildUpBuildingsStart,
#   0x416249 ComputerPlayerBuildUpQueuedUnitBuildingsStaff: no answer (Returns none);
#   below 0x41cec4, as in its own file: ComputerTaskForceFill 0x41c2f8 (no answer).
# The cost record (the routine's stack local at ebp - 0x48, filled by 0x429547) is the scratch place COST_PLACE
# on the formula side, left out by IGNORE_WRITES; the stub 0x41609e's cost argument is a stack address on the
# exe side, so the formula logs ANY for it.
ADDRESS = 0x4163b4
KEEP = 86


def farms_staff(arguments):
    need, credits = i32(arguments[2]), i32(arguments[3])
    return 1 if need <= credits else 0


def unit_queue(arguments):
    return 0 if i32(arguments[1]) % 5 == 3 else 1


STUBS = {0x41468f: farms_staff, 0x41609e: unit_queue, 0x4161b2: None, 0x41634e: None, 0x416249: None,
         0x41c2f8: None}

COST_PLACE = 0x201ff000
IGNORE_WRITES = [(COST_PLACE, 0x34)]

WORKERS_PLACED = 0x4b549c               # u32
FINISHED, UNDER_CONSTRUCTION = 0x4b54a0, 0x4b5590
OWNED, QUEUED = 0x4b552c, 0x4b561c
TASK_FORCE_COUNTS = 0x4b5680
PLAYERS = 0x4ed50c
PLAYER_RACE = 0x4ed50e                  # i8, player records + 2
RIOT_THRESHOLD = 0x4b8726               # u16 per race
CREDITS = 0x4ed518                      # i32, player records + 0xc
COLONISTS = 0x4b4cec                    # i32
FOOD_STOCK = 0x4b4d0c                   # i32
RING = 0x4b4d60


def formula(m, player, script):
    step = u32(script)                                                       # 0x4163bd
    m.call(0x415ec8, player, site=0x4163c4)                                  # unit counts
    m.call(0x415e2a, player, site=0x4163ca)                                  # building counts
    m.call(0x4162f0, player, site=0x4163d0)                                  # task-force counts
    m.set_u32(WORKERS_PLACED, 0)                                             # 0x4163d5-0x4163d7
    while step != 0 and m.u8(step) != 0:                                     # 0x41669a-0x4166a1
        kind = m.u8(step)                                                    # 0x4163e1
        if kind == 2:                                                        # 0x4163e3-0x4163e5 building step
            if m.i8(u32(step + 1)) == 21:                                    # 0x416404-0x41640b Museum
                if m.call(0x41476c, player, RING, site=0x416413) == 0:       # 0x41640d-0x41641a
                    step = u32(step + 4)                                     # step_done
                    continue
                if m.u32(0x4b55e4) != 0:                                     # 0x416420-0x416427
                    m.call(0x4161b2, player, 21, 5, site=0x41642e)
                else:
                    m.call(0x41634e, player, step, 1, site=0x416439)
                return step                                                  # 0x41643e-0x416440
            if m.i8(u32(step + 1)) == 4:                                     # 0x416445-0x41644c Farm
                race = m.i8(u32(PLAYER_RACE + player * 0x25e))               # 0x416452-0x416458
                if m.u16(u32(RIOT_THRESHOLD + race * 2)) == 0:               # 0x416460-0x416469
                    step = u32(step + 4)
                    continue
                credits_cap = 25                                             # 0x416474
                credits = m.i32(u32(CREDITS + player * 0x25e))
                budget = credits_cap if credits > credits_cap else credits   # 0x41647b-0x41649e
                food_need = quotient(i32(m.i32(COLONISTS) + 99), 100)        # 0x4164a0-0x4164ae
                food_need = i32(food_need - m.i32(FOOD_STOCK))               # 0x4164b0-0x4164b6
                zero = 0                                                     # 0x4164b9-0x4164bb
                need = zero if zero > food_need else food_need               # 0x4164be-0x4164ce
                if m.call(0x41468f, player, 12, need, budget, RING, site=0x4164d3) != 0:   # 0x4164d3-0x4164da
                    step = u32(step + 4)
                    continue
                if m.u32(0x4b55a0) != 0:                                     # 0x4164e0-0x4164e7
                    m.call(0x4161b2, player, m.i8(u32(step + 1)), m.u32(0x4b55a0), site=0x4164f5)
                else:
                    m.call(0x41634e, player, step, 1, site=0x416500)
                return step                                                  # 0x416505-0x416507
            building_type = m.i8(u32(step + 1))                              # 0x41650c
            count = m.i8(u32(step + 3))
            finished = m.u32(u32(FINISHED + building_type * 4))
            under = m.u32(u32(UNDER_CONSTRUCTION + building_type * 4))
            if i32(finished + under) < count:                                # 0x416510-0x416528
                buildings_missing = i32(count - finished - under)            # 0x41652a-0x41653d
                m.call(0x41634e, player, step, buildings_missing, site=0x416547)
                return step                                                  # 0x41654c-0x41654e
            if i32(finished) >= count:                                       # 0x416553-0x416564
                step = u32(step + 4)
                continue
            m.call(0x4161b2, player, building_type, i32(count - finished), site=0x416580)   # 0x41656a-0x416580
            return step                                                      # 0x416585-0x416587
        if kind == 3:                                                        # 0x4163e7-0x4163e9 unit step
            unit_type = m.i8(u32(step + 1))                                  # 0x41658c
            count = m.i8(u32(step + 3))
            owned = m.u32(u32(OWNED + unit_type * 4))
            queued_count = m.u32(u32(QUEUED + unit_type * 4))
            if i32(owned + queued_count) < count:                            # 0x416590-0x4165a8
                units_missing = i32(count - owned - queued_count)            # 0x4165aa-0x4165c4
                m.call(0x429547, u32(PLAYERS + player * 0x25e), unit_type, COST_PLACE, site=0x4165dd)
                queued = 0                                                   # 0x4165e2
                if queued < units_missing:                                   # 0x4165e4-0x4165e7
                    while True:
                        if m.call(0x41609e, player, unit_type, ANY, site=0x4165f3) == 0:   # 0x4165e9-0x4165fa
                            m.call(0x415de6, player, COST_PLACE, site=0x416601)
                            return step                                      # 0x416606-0x416608
                        queued = queued + 1                                  # 0x41660d
                        if not queued < units_missing:                       # 0x41660e-0x416611
                            break
                return step                                                  # 0x416613-0x416615
            if i32(owned) >= count:                                          # 0x41661a-0x41662b
                step = u32(step + 4)
                continue
            m.call(0x416249, player, unit_type, i32(count - owned), site=0x416643)   # 0x41662d-0x416643
            return step                                                      # 0x416648-0x41664a
        if kind == 4:                                                        # 0x4163ef-0x4163f1 task-force step
            task_force_kind = m.i8(u32(step + 1))                            # 0x41664c
            count = m.i8(u32(step + 3))
            existing = m.u32(u32(TASK_FORCE_COUNTS + task_force_kind * 4))
            if i32(existing) >= count:                                       # 0x416650-0x41665d
                step = u32(step + 4)
                continue
            task_forces_missing = i32(count - existing)                      # 0x41665f-0x41666e
            created = 0                                                      # 0x416671
            if created < task_forces_missing:                                # 0x416673-0x416676
                while True:
                    m.call(0x41cec4, player, -1, -1, 0, task_force_kind, 100, site=0x416686)   # 0x416678-0x416686
                    created = created + 1                                    # 0x41668b
                    if not created < task_forces_missing:                    # 0x41668c-0x41668f
                        break
            step = u32(step + 4)                                             # 0x416691
            continue
        if kind == 5:                                                        # 0x4163f7-0x4163f9 skip
            step = u32(step + 4)
            continue
        return 0                                                             # 0x416693-0x416695 unknown kind
    return step                                                              # 0x4166a7


# ---------------------------------------------------------------- cases

BUILDINGS, BUILDING_SIZE = 0x521e3e, 0x114
UNITS, UNIT_SIZE = 0x56545e, 0x5c
TERRITORY_OWNER = 0x4f243e
TASK_FORCES = 0x4b6904
TERRITORY_SIZE = 0x154 + 36 * 32
FAMILY = [0, 13, 13, 13, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 6, 6, 3, 7, 7, 8, 8, 12, 14, 14, 14,
          10, 10, 9, 11, 0]             # the exe's building family bytes (0x4979ab + 40 x type), types 0 to 35
CLASS = [0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 5, 5, 6, 9, 9, 9, 10, 10, 10, 1, 7, 8, 0]   # unit class bytes


class World:
    """The generator's own view of a case: it places records and works out the counts the routine will see."""

    def __init__(self, random, player):
        self.random, self.player = random, player
        self.g, self.records = [], {}
        self.building_index, self.unit_index = random.randrange(0, 900), random.randrange(0, 500)
        self.own_territory, self.other_territory = random.randrange(1, 40), random.randrange(40, 80)
        self.g += [[TERRITORY_OWNER + 0x6ce * self.own_territory, 'i8', player],
                   [TERRITORY_OWNER + 0x6ce * self.other_territory, 'i8', (player + 1) % 7]]
        self.finished, self.under = [0] * 36, [0] * 36
        self.owned, self.queued = [0] * 26, [0] * 26
        self.kinds = [0] * 8

    def building(self, type, finished=True, own=True):
        b = BUILDINGS + BUILDING_SIZE * self.building_index
        self.building_index += 1
        territory = self.own_territory if own else self.other_territory
        self.g += [[b + 4, 'i8', type], [b + 8, 'i16', territory], [b + 0x14, 'u16', 0 if finished else 40]]
        if own:
            t = type
            while FAMILY[t] == FAMILY[type]:
                (self.finished if finished else self.under)[t] += 1
                t -= 1
        return b

    def unit(self, type, own=True):
        u = UNITS + UNIT_SIZE * self.unit_index
        self.unit_index += 1
        self.g += [[u + 6, 'i8', type], [u + 8, 'i8', self.player if own else (self.player + 1) % 7]]
        if own:
            t = type
            while CLASS[t] == CLASS[type]:
                self.owned[t] += 1
                t -= 1

    def queue(self, types):
        b = self.building(random_type(self.random))
        self.g += [[b + 0x23 + k, 'i8', q] for k, q in enumerate(types)]
        for q in types:
            t = q
            while q and CLASS[t] == CLASS[q]:
                self.queued[t] += 1
                t -= 1

    def task_forces(self, kinds, weights=None):
        self.kinds = kinds
        weights = weights if weights is not None else [self.random.choice([0, 50, 100, 150]) for _ in range(8)]
        for s in range(8):
            base = TASK_FORCES + 0x420 * self.player + 0x84 * s
            self.g += [[base, 'u32', kinds[s]], [base + 0xe, 'i16', weights[s]]]

    def task_force_count(self, kind):
        return sum(1 for k in self.kinds if k == kind) + (sum(1 for k in self.kinds if k == 9) if kind == 3 else 0)

    def colony(self, colonists=0, food=0, race=0, threshold=0, credits=100, ring=None):
        self.g += [[COLONISTS, 'i32', colonists], [FOOD_STOCK, 'i32', food],
                   [PLAYER_RACE + self.player * 0x25e, 'i8', race], [RIOT_THRESHOLD + race * 2, 'u16', threshold],
                   [CREDITS + self.player * 0x25e, 'i32', credits]]
        ring = ring if ring is not None else [(100, [])]
        n = len(ring)
        for k, (morale, buildings) in enumerate(ring):
            fields = [[0x27, 'i8', morale]]
            for j, (square, labor, family) in enumerate(buildings):
                name = 'b%d_%d' % (k, j)
                self.records[name] = {'size': 0x18, 'fields': [[0x5, 'i8', family], [0x14, 'u16', labor]]}
                fields.append([0x154 + square * 32, 'ptr', {'record': name}])
            self.records['t%d' % k] = {'size': TERRITORY_SIZE, 'fields': fields}
        self.g.append([RING, 'ptr', {'record': 't0'}])
        self.g.append([RING + 4, 'ptr', {'record': 'n1'}] if n > 1 else [RING + 4, 'u32', RING])
        for k in range(1, n):
            nxt = {'record': 'n%d' % (k + 1)} if k + 1 < n else None
            self.records['n%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 't%d' % k}],
                                                             [4, 'ptr', nxt] if nxt else [4, 'u32', RING]]}

    def case(self, steps, end=True, script=None):
        """steps: (kind, type, minister, count) bytes; an end step (0) is added unless end is False."""
        if script is None:
            data = b''.join(bytes([k & 0xff, t & 0xff, mi & 0xff, c & 0xff]) for k, t, mi, c in steps)
            if end:
                data += bytes([0, self.random.getrandbits(8), 0, 0])
            self.records['script'] = {'size': len(data), 'fields': [[0, 'bytes', data.hex()]]}
            script = {'record': 'script'}
        return {'arguments': {'player': self.player, 'script': script}, 'globals': self.g, 'records': self.records,
                'first_seed': self.random.getrandbits(32)}


def random_type(random):
    return random.choice([t for t in range(1, 35) if t not in (4, 21)])


def basic(random, player=None):
    w = World(random, player if player is not None else random.randrange(7))
    w.colony(threshold=1)
    w.task_forces([0] * 8)
    return w


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    # the script itself
    w = basic(random)
    yield noted(w.case([], script=0), 'script argument 0: counts made, 0 returned')
    w = basic(random)
    yield noted(w.case([]), 'empty script (kind 0 first): the end step returned')
    for k in (1, 6, 0xff):
        w = basic(random)
        yield noted(w.case([(5, 0, 0, 0), (k, 3, 0, 1)]), 'a skip step, then kind %d: 0' % k)
    w = basic(random)
    yield noted(w.case([(5, 4, 5, 9), (5, 21, 5, 9)]), 'two skip steps, then the end')
    # building steps
    for exe_script in (0x470994, 0x470970, 0x470770, 0x47079c, 0x470cdc):
        w = basic(random)
        yield noted(w.case([], script=exe_script), 'the exe\'s script 0x%x, no buildings or units' % exe_script)
    w = basic(random)
    t = 10
    w.building(t)
    w.building(t, finished=False)
    yield noted(w.case([(2, t, 1, 3)]), 'building step count 3, 1 finished + 1 under construction: start 1')
    w = basic(random)
    w.building(t)
    w.building(t, finished=False)
    yield noted(w.case([(2, t, 1, 2)]), 'count 2 = 1 finished + 1 under construction: staff the sites, count 2 - 1')
    w = basic(random)
    w.building(t)
    w.building(t)
    yield noted(w.case([(2, t, 1, 2), (2, 7, 1, 1)]), 'count 2 = 2 finished: met, the next step starts type 7')
    w = basic(random)
    w.building(12)
    yield noted(w.case([(2, 10, 1, 1)]), 'a type 12 counts for 10 and 11 (family 3): step for type 10 met, end')
    w = basic(random)
    w.building(t, own=False)
    yield noted(w.case([(2, t, 1, 1)]), 'a building in another player\'s territory does not count: start 1')
    w = basic(random)
    yield noted(w.case([(2, t, 1, -1)]), 'count byte -1 (signed): met with none')
    w = basic(random)
    yield noted(w.case([(2, t, 1, 0x7f)]), 'count 127: start 127')
    w = basic(random)
    yield noted(w.case([(2, 35, 1, 1)]), 'building type 35 (outside the 35 types): reads the next table')
    # Museum steps
    w = World(random, 2)
    w.colony(threshold=0, ring=[(10, [])])
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 21, 5, 1)]), 'Museum step, riot threshold 0: no territory needs culture, met')
    w = World(random, 2)
    w.colony(threshold=1, ring=[(100, []), (10, [(3, 0, 6)])])
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 21, 5, 1)]), 'Museum step, no territory needs culture: met (its count not read)')
    w = World(random, 2)
    w.colony(threshold=1, ring=[(100, []), (10, [])])
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 21, 5, 0)]), 'Museum step count 0, a territory needs culture, none under construction: start 1')
    w = World(random, 2)
    w.colony(threshold=1, ring=[(10, [])])
    w.task_forces([0] * 8)
    w.building(21, finished=False)
    yield noted(w.case([(2, 21, 5, 1)]), 'Museum step, a Museum under construction: staff type 21, at most 5')
    w = World(random, 2)
    w.colony(threshold=1, ring=[(10, [])])
    w.task_forces([0] * 8)
    w.building(20, finished=False)
    yield noted(w.case([(2, 21, 5, 1)]), 'Museum step, a type 20 under construction (not counted for 21): start 1')
    # Farm steps
    w = World(random, 3)
    w.colony(colonists=900, threshold=0, credits=0)
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 4, 5, 1)]), 'Farm step, riot threshold 0: met')
    w = World(random, 3)
    w.colony(colonists=900, food=0, threshold=1, credits=0)
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 4, 5, 0)]), 'Farm step count 0, need 9, credits 0: not covered, none under construction: start 1')
    w = World(random, 3)
    w.colony(colonists=900, food=0, threshold=1, credits=0)
    w.task_forces([0] * 8)
    w.building(6, finished=False)
    w.building(4, finished=False)
    yield noted(w.case([(2, 4, 5, 1)]), 'Farm step, need not covered, types 6 and 4 under construction: staff type 4, count 2')
    w = World(random, 3)
    w.colony(colonists=900, food=0, threshold=1, credits=30)
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 4, 5, 1), (2, 7, 1, 1)]), 'Farm step, need 9, credits capped at 25: covered, met; next step starts type 7')
    w = World(random, 3)
    w.colony(colonists=2600, food=0, threshold=1, credits=1000)
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 4, 5, 1)]), 'Farm step, need 26, credits 1000 capped at 25: not covered')
    w = World(random, 3)
    w.colony(colonists=-250, food=-30, threshold=1, credits=25)
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 4, 5, 1)]), 'Farm step, colonists -250, food -30: need 29 (rounded toward zero)')
    w = World(random, 3)
    w.colony(colonists=100, food=50, threshold=1, credits=-4)
    w.task_forces([0] * 8)
    yield noted(w.case([(2, 4, 5, 1)]), 'Farm step, food above the shortfall: need 0, credits -4: not covered')
    # unit steps
    w = basic(random)
    w.unit(6)
    w.queue([6, 0, 0, 0])
    yield noted(w.case([(3, 6, 0, 4)]), 'unit step type 6, count 4, 1 owned + 1 queued: queue 2 (accepted)')
    w = basic(random)
    w.unit(8)
    yield noted(w.case([(3, 8, 0, 3)]), 'unit step type 8 (refused by the stub): first refusal, cost set aside')
    w = basic(random)
    w.unit(6)
    w.queue([6, 6, 0, 0])
    yield noted(w.case([(3, 6, 0, 3)]), 'count 3 = 1 owned + 2 queued: staff the queues, count 3 - 1')
    w = basic(random)
    w.unit(7)
    w.unit(6)
    yield noted(w.case([(3, 6, 0, 2), (3, 22, 0, 1)]), 'a type 7 counts for 6 and 5: 2 owned, met; next queues type 22')
    w = basic(random)
    w.unit(6, own=False)
    yield noted(w.case([(3, 6, 0, 1)]), 'another player\'s unit: not counted, queue 1')
    w = basic(random)
    yield noted(w.case([(3, 6, 0, -2)]), 'unit count -2: met')
    w = basic(random)
    yield noted(w.case([(3, 0, 0, 1)]), 'unit type 0: queue 1 of type 0')
    # task-force steps
    w = basic(random)
    w.task_forces([0, 0, 0, 9, 0, 0, 0, 0])
    yield noted(w.case([(4, 3, 0, 1), (4, 6, 0, 2), (2, 7, 1, 1)]),
                'a Ghosts task force counts as Attack: met; two Defend created; the step after them runs')
    w = basic(random)
    w.task_forces([0, 4, 4, 0, 0, 0, 0, 0])
    yield noted(w.case([(4, 4, 0, 2), (4, 5, 0, 1)]), 'two Colonize Continent: met; one kind 5 created')
    w = basic(random)
    w.task_forces([12] * 8, weights=[150] * 8)
    yield noted(w.case([(4, 12, 0, 9)]), 'eight of kind 12, count 9: one create tried, every slot weighs 150: none made')
    w = basic(random)
    w.task_forces([0] * 8, weights=[0, 100, 100, 100, 100, 100, 100, 100])
    yield noted(w.case([(4, 6, 0, 3)]), 'count 3: three created in turn, each into the lowest-weight slot')
    w = basic(random)
    yield noted(w.case([(4, 0, 0, 0x7f)]), 'kind 0 None with 8 free records, count 127: 119 creates')
    for _ in range(runs):
        yield random_case(random)


def random_case(random):
    w = World(random, random.randrange(7))
    w.colony(colonists=random.choice([0, 100, 900, 2600, random.randrange(-500, 20000)]),
             food=random.choice([0, 0, 5, 30, random.randrange(-50, 300)]), race=random.randrange(7),
             threshold=random.choice([0, 1, 1, 1]), credits=random.choice([0, 10, 25, 26, 1000, -3]),
             ring=[(random.choice([100, 100, 50]), [(random.randrange(36), random.choice([0, 0, 2]), random.choice([6, 6, 5]))
                                                     for _ in range(random.randrange(3))]) for _ in range(random.randrange(1, 3))])
    w.task_forces([random.choice([0, 0, 3, 4, 6, 9, 12]) for _ in range(8)])
    for _ in range(random.randrange(0, 8)):
        w.building(random.randrange(1, 35), finished=random.random() < 0.6, own=random.random() < 0.85)
    for _ in range(random.randrange(0, 6)):
        w.unit(random.randrange(1, 25), own=random.random() < 0.85)
    for _ in range(random.randrange(0, 3)):
        w.queue([random.choice([0, 0, random.randrange(1, 25)]) for _ in range(4)])
    if random.random() < 0.2:
        return w.case([], script=random.choice([0x470994, 0x470970, 0x470770, 0x47079c, 0x470cdc, 0x4709d4]))
    steps = []
    for _ in range(random.randrange(1, 7)):
        kind = random.choice([2, 2, 2, 3, 3, 4, 5])
        if kind == 2:
            t = random.choice([4, 21, random.randrange(1, 35), random.randrange(1, 35)])
            have = w.finished[t] + w.under[t]
            steps.append((2, t, random.randrange(6), random.choice([have, have + 1, w.finished[t], 0, random.randrange(0, 5)])))
        elif kind == 3:
            t = random.randrange(0, 25)
            have = w.owned[t] + w.queued[t]
            steps.append((3, t, 0, random.choice([have, have + 1, w.owned[t], random.randrange(0, 5)])))
        elif kind == 4:
            k = random.choice([3, 4, 6, 9, 12, random.randrange(15)])
            steps.append((4, k, 0, random.choice([w.task_force_count(k), w.task_force_count(k) + 1, random.randrange(0, 3)])))
        else:
            steps.append((5, random.randrange(35), 0, random.randrange(5)))
    if random.random() < 0.05:
        steps.append((random.choice([1, 6, 7, 200]), 1, 0, 1))
    return w.case(steps)
