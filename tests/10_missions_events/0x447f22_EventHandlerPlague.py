# Formula of 0x447f22 EventHandlerPlague, from
# rewrite\pseudocode\10_missions_events\0x447f22_EventHandlerPlague.md
# Stubbed on both sides (each logs its call and arguments, answers 0): EventMessagePost 0x437021,
# EventMessagePostWithLogValues 0x437118, TerritoryWorkersAssignAutomatically 0x4281d3 (407 bytes with two callees
# of its own). EventRecordClear 0x447efd and RandomBelowLimit 0x440678 run as their own formula files.
ADDRESS = 0x447f22
KEEP = 40
STUBS = {0x437021: 0, 0x437118: 0, 0x4281d3: 0}
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes, territory n at 0x4f241e + n x 0x6ce
TERRITORY_SIZE = 0x6ce


def formula(m, record):
    if m.u32(record + 0x8) == 0:                                                     # 0x447f2a-0x447f2e
        drawn = m.call(0x440678, m.i16(TERRITORY_COUNT), 0x480934, site=0x447f3d)   # 'Plague' 0x447f30-0x447f3d
        m.set_u32(record + 0x4, TERRITORIES + i32((drawn + 1) * TERRITORY_SIZE))    # 0x447f42-0x447f4f
        placed = m.u32(record + 0x4)                                                 # 0x447f52
        if m.i8(placed + 0x20) != -1 and m.u8(placed + 0x21) != 0 and m.i16(placed + 0x30) > 50:   # 0x447f55-0x447f6d
            extra = m.call(0x440678, 2, 0x480934, site=0x447f76)                     # 'Plague' 0x447f6f-0x447f76
            m.set_u32(record + 0x8, extra + 2)                                       # 0x447f7b-0x447f81
        else:
            m.call(0x447efd, record, site=0x447f84)                                  # EventRecordClear 0x447f83-0x447f84
            return None                                                              # 0x447f89
    territory = m.u32(record + 0x4)                                                  # 0x447f8b
    if m.i16(territory + 0x30) >= 50:                                                # 0x447f8e-0x447f93
        m.set_u32(record + 0x8, m.u32(record + 0x8) - 1)                             # 0x447f95
        if m.i32(record + 0x8) > 0:                                                  # 0x447f98-0x447f9d
            territory = m.u32(record + 0x4)                                          # 0x447fc6
            deaths = m.i16(territory + 0x30) >> 2                                    # 0x447fc9-0x447fcd sar
            m.set_u32(territory + 0x1c, m.u32(territory + 0x1c) | 0x20)              # 0x447fd3
            m.set_u16(territory + 0x30, m.u16(territory + 0x30) - (deaths & 0xffff)) # 0x447fda
            m.call(0x4281d3, m.u32(record + 0x4), site=0x447fe1)                     # 0x447fde-0x447fe1
            m.call(0x437118, m.i8(territory + 0x20), 71, territory, deaths, m.u32(record + 0x8), 0,
                   m.i16(territory + 0x1a), 0, site=0x448003)                        # 0x447fe6-0x448003
            return None                                                              # 0x448003
    territory = m.u32(record + 0x4)                                                  # 0x447f9f, 0x447fb1
    m.set_u32(territory + 0x1c, m.u32(territory + 0x1c) & 0xffffffdf)                # 0x447fa2
    m.call(0x437021, m.i8(territory + 0x20), 72, m.u32(record + 0x4), 0, 0, 0, site=0x447fb9)   # 0x447fa6-0x447fb9
    m.call(0x447efd, record, site=0x447fbf)                                          # 0x447fbe-0x447fbf
    return None                                                                      # 0x447fc4


def territory_fields(random, number, owner=None, terrain=None, colonists=None):
    t = TERRITORIES + number * TERRITORY_SIZE
    return [[t + 0x1a, 'i16', number], [t + 0x1c, 'u32', random.getrandbits(32)],
            [t + 0x20, 'i8', random.choice([-1, 0, 1, 2, 3, 4, 5, 6]) if owner is None else owner],
            [t + 0x21, 'u8', random.choice([0, 1, 2, 3, 4, 5]) if terrain is None else terrain],
            [t + 0x30, 'i16', random.choice([0, 49, 50, 51, 100, random.randrange(0, 2000), random.randrange(-32768, 32768)])
             if colonists is None else colonists]]


def case(random, count, territories, length, placed=None):
    """territories: {number: (owner, terrain, colonists)} (None fields random); placed: the territory number already
    in record + 4, or None for 0."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    for number in range(0, max(count, 0) + 2):
        owner, terrain, colonists = territories.get(number, (None, None, None))
        g += territory_fields(random, number, owner, terrain, colonists)
    pointer = 0 if placed is None else TERRITORIES + placed * TERRITORY_SIZE
    return {'arguments': {'record': {'record': 'event'}},
            'records': {'event': {'size': 0x1c, 'fields': [[0, 'u32', 1], [4, 'u32', pointer], [8, 'u32', length],
                                                           [0xc, 'u32', [random.getrandbits(32) for _ in range(4)], 4]]}},
            'globals': g, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    # a new plague: the territory test (owner, terrain, more than 50 colonists)
    for owner, terrain, colonists in ((-1, 1, 500), (2, 0, 500), (2, 1, 50), (2, 1, 51), (2, 1, -1), (2, 1, 32767),
                                      (0, 255, 200), (-128, 1, 200)):
        c = case(random, 1, {1: (owner, terrain, colonists)}, 0)
        c['note'] = 'new event, one territory: owner %d, terrain %d, colonists %d' % (owner, terrain, colonists)
        yield c
    for count in (0, -1):
        c = case(random, count, {1: (3, 2, 400)}, 0)
        c['note'] = 'new event, territory count %d' % count
        yield c
    # a running plague
    for length in (1, 2, 3, 0xffffffff, 0x80000000, 0x80000001):
        for colonists in (49, 50, 51, 203, 32767, -32768):
            c = case(random, 3, {2: (4, 3, colonists)}, length, placed=2)
            c['note'] = 'running, length 0x%x, colonists %d' % (length, colonists)
            yield c
    c = case(random, 3, {2: (-1, 3, 400)}, 2, placed=2)
    c['note'] = 'running in a territory with no owner (message to -1)'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 7)
        if random.random() < 0.5:
            yield case(random, count, {}, 0)
        else:
            yield case(random, count, {}, random.choice([1, 2, 3, random.getrandbits(32)]),
                       placed=random.randrange(0, count + 1))
