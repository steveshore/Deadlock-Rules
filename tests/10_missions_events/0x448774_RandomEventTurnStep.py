# Formula of 0x448774 RandomEventTurnStep, from
# rewrite\pseudocode\10_missions_events\0x448774_RandomEventTurnStep.md
# Runs as their own formula files: SkirineenScandalRoll 0x448560, RandomBelowLimit 0x440678, EventRecordCreateOfType
# 0x447eb7 and the nine handlers of the table 0x4808e4 (0x447f13, 0x447f22, 0x448271, 0x448417, 0x4483ab, 0x44813d,
# 0x44800e, 0x4480bf, 0x4481bb) with their callees.
# Stubbed on both sides (each logs its call and arguments, answers 0): EventMessagePost 0x437021,
# EventMessagePostWithLogValues 0x437118, TerritoryWorkersAssignAutomatically 0x4281d3,
# RiotEffectsOnTerritory 0x440045 (another lot), SeenLevelsOfAllTerritoriesRefresh 0x441d36.
# The earthquake handler keeps its stack price block at a heap address the exe never uses (IGNORE_WRITES).
ADDRESS = 0x448774
KEEP = 30
STUBS = {0x437021: 0, 0x437118: 0, 0x4281d3: 0, 0x440045: 0, 0x441d36: 0}
IGNORE_WRITES = [(0x203ff000, 0x34)]
TURN = 0x4ed500                         # i32 turn number
RANDOM_EVENTS_OPTION = 0x47fb50         # u32
TUTORIAL = 0x499c20                     # u32 tutorial runs
EVENTS = 0x5749a0                       # event records, 50 x 0x1c bytes
HANDLERS = 0x4808e4                     # u32 handler routine by event type, 9 entries
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
TERRITORY_SIZE = 0x6ce
PLAYERS = 0x4ed50c                      # player records of 0x25e bytes
EVENT_FLAGS = 0x571da0                  # u32, bit 0 ion storm
LOG = 0x574c5c                          # deal log
RACE_HOUSING = 0x4b86fc
RACE_SCANDAL = 0x4b8876


def call_through_pointer(m, address, *arguments, return_address):
    # 'call eax' is not a 5-byte call, so the harness names the draws under it 'before 0x<return address>';
    # Model.call takes a number site only, so the formula names the site itself before the call.
    top = m.depth == 0
    if top:
        m.site = 'before 0x%x' % return_address
        m.depth += 1
    try:
        return m.call(address, *arguments)
    finally:
        if top:
            m.depth -= 1


def formula(m):
    m.call(0x448560, site=0x448778)                                                  # SkirineenScandalRoll 0x448778
    if m.i32(TURN) > 8 and m.u32(RANDOM_EVENTS_OPTION) != 0 and m.u32(TUTORIAL) == 0:   # 0x44877d-0x448796
        if u32(m.call(0x440678, 100, 0x480a0e, site=0x44879f)) < 100:                # 'CreateRnd' 0x448798-0x4487a7
            event_type = m.call(0x440678, 8, 0x480a18, site=0x4487b0) + 1            # 'CreateRnd2' 0x4487a9-0x4487b5
            m.call(0x447eb7, event_type, site=0x4487b7)                              # 0x4487b6-0x4487b7
        slot_index = 0                                                               # 0x4487bc
        while True:
            slot = EVENTS + slot_index * 0x1c                                        # 0x4487be-0x4487c1
            if m.u32(slot + 0) != 0:                                                 # 0x4487c7-0x4487ca
                handler = m.u32(HANDLERS + m.u32(slot + 0) * 4)                      # 0x4487cc-0x4487cf
                call_through_pointer(m, handler, slot, return_address=0x4487d8)      # 0x4487d6 call eax
            slot_index = slot_index + 1                                              # 0x4487d8
            if not slot_index < 25:                                                  # 0x4487d9-0x4487dc
                break
    return None


def world(random, count):
    """Globals for the territories 0 to count + 1, the players, the race tables, a few deal-log entries."""
    g = [[TERRITORY_COUNT, 'i16', count], [EVENT_FLAGS, 'u32', random.choice([0, 0, 1, random.getrandbits(32)])]]
    for number in range(0, count + 2):
        t = TERRITORIES + number * TERRITORY_SIZE
        g += [[t + 0x1a, 'i16', number], [t + 0x1c, 'u32', random.getrandbits(32)],
              [t + 0x20, 'i8', random.choice([-1, 0, 1, 2, 3, 4, 5, 6])], [t + 0x21, 'u8', random.choice([0, 1, 2, 3, 4, 5])],
              [t + 0x27, 'i8', random.choice([80, 81, 90, 100, 127, random.randrange(-128, 128)])],
              [t + 0x30, 'i16', random.choice([0, 49, 50, 51, 100, 600, random.randrange(0, 3000)])],
              [t + 0x3e, 'i32', random.choice([0, 1, 100, random.randrange(0, 70000)])]]
        for square in random.sample(range(36), random.randrange(0, 9)):
            g += [[t + 0x142 + 32 * square, 'u16', random.randrange(8)],
                  [t + 0x144 + 32 * square, 'u8', random.choice([0, 0, 1, 2, 3, 4, 6, random.randrange(256)])],
                  [t + 0x154 + 32 * square, 'ptr', random.choice([0, {'record': 'housing'}, {'record': 'site'},
                                                                  {'record': 'shop'}, {'record': 'damaged'}])]]
    for player in range(0, 7):
        p = PLAYERS + player * 0x25e
        g += [[p + 2, 'i8', random.randrange(0, 7)], [p + 0xc, 'i32', random.randrange(0, 100000)]]
    for race in range(0, 7):
        g += [[RACE_HOUSING + race * 2, 'i16', random.choice([100, 150])],
              [RACE_SCANDAL + race * 2, 'i16', random.choice([100, 150])]]
    for _ in range(random.randrange(0, 4)):
        e = LOG + random.randrange(7) * 200 + random.randrange(25) * 8
        g += [[e, 'u16', random.randrange(0, 7)], [e + 2, 'i16', random.randrange(1, count + 1)],
              [e + 4, 'i16', random.randrange(0, 4)], [e + 6, 'i16', random.choice([0, 0, 2000])]]
    return g


BUILDINGS = {'housing': {'size': 0x20, 'fields': [[2, 'u8', 2], [4, 'u8', 1], [5, 'i8', 13], [0x14, 'u16', 0]]},
             'site': {'size': 0x20, 'fields': [[2, 'u8', 0], [4, 'u8', 2], [5, 'i8', 13], [0x14, 'u16', 30]]},
             'shop': {'size': 0x20, 'fields': [[2, 'u8', 2], [4, 'u8', 7], [5, 'i8', 3], [0x14, 'u16', 0]]},
             'damaged': {'size': 0x20, 'fields': [[2, 'u8', 2], [4, 'u8', 12], [5, 'i8', 5], [0x14, 'u16', 60]]}}


def case(random, count, slots, turn=20, option=1, tutorial=0):
    """slots: {slot: (type, territory number or None, + 8 count)}."""
    # only slots 0 to 24 are set: slots 25 to 49 (0x574c5c-0x574f18) are the same memory as the deal log 0x574c5c,
    # which SkirineenScandalRoll reads and clears first
    g = [[TURN, 'i32', turn], [RANDOM_EVENTS_OPTION, 'u32', option], [TUTORIAL, 'u32', tutorial]]
    for slot in range(25):
        kind, number, length = slots.get(slot, (0, None, 0))
        e = EVENTS + slot * 0x1c
        g += [[e, 'u32', kind], [e + 4, 'u32', 0 if number is None else TERRITORIES + number * TERRITORY_SIZE],
              [e + 8, 'u32', length]]
    g += world(random, count)
    return {'globals': g, 'records': {k: dict(v) for k, v in BUILDINGS.items()}, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for turn, option, tutorial in ((8, 1, 0), (9, 1, 0), (-5, 1, 0), (0x7fffffff, 1, 0), (20, 0, 0), (20, 1, 1),
                                   (20, 0xffffffff, 0)):
        c = case(random, 2, {0: (1, 1, 2), 3: (4, None, 1)}, turn=turn, option=option, tutorial=tutorial)
        c['note'] = 'turn %d, Random Events 0x%x, tutorial %d' % (turn, option, tutorial)
        yield c
    for kind in range(0, 9):
        c = case(random, 3, {0: (kind, None, 0), 24: (kind, None, 0)})
        c['note'] = 'type %d in slots 0 and 24' % kind
        yield c
    c = case(random, 3, {k: (random.randrange(1, 9), None, 0) for k in range(25)})
    c['note'] = 'first 25 slots taken: the new event goes to slot 26, inside the cleared deal log, and does not run'
    yield c
    c = case(random, 3, {})
    c['note'] = 'no event: only the created one runs'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 5)
        slots = {}
        for slot in random.sample(range(25), random.randrange(0, 8)):
            kind = random.randrange(0, 9)
            number = random.choice([None, None, random.randrange(1, count + 1)])
            slots[slot] = (kind, number, random.choice([0, 0, 1, 2, 3]) if number is not None or kind == 4 else 0)
        yield case(random, count, slots, turn=random.choice([20, 20, 20, 8, 9, random.randrange(0, 200)]),
                   option=random.choice([1, 1, 1, 0]), tutorial=random.choice([0, 0, 0, 0, 1]))
