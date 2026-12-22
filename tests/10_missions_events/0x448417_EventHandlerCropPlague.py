# Formula of 0x448417 EventHandlerCropPlague, from
# rewrite\pseudocode\10_missions_events\0x448417_EventHandlerCropPlague.md
# Stubbed on both sides (each logs its call and arguments, answers 0): EventMessagePost 0x437021,
# TerritoryWorkersAssignAutomatically 0x4281d3 (407 bytes with two callees of its own).
# EventRecordClear 0x447efd and RandomBelowLimit 0x440678 run as their own formula files.
ADDRESS = 0x448417
KEEP = 40
STUBS = {0x437021: 0, 0x4281d3: 0}
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
TERRITORY_SIZE = 0x6ce


def formula(m, record):
    if m.u32(record + 4) != 0:                                                       # 0x448420-0x448424
        territory = m.u32(record + 4)                                                # 0x448426-0x448429
    else:
        pick = m.call(0x440678, m.i16(TERRITORY_COUNT), 0x4809b5, site=0x448438)    # 'Crop' 0x44842b-0x448438
        territory = u32(TERRITORIES + i32((pick + 1) * TERRITORY_SIZE))            # 0x44843d-0x448444
    if m.i8(territory + 0x20) + 1 != 0:                                              # 0x44844a-0x44844f
        if m.u8(territory + 0x21) != 0:                                              # 0x448451-0x448455
            if m.u32(territory + 0x3e) != 0:                                         # 0x448457-0x44845b
                burned = m.i32(territory + 0x3e) >> 1                                # 0x44845d-0x448460 sar
                m.call(0x437021, m.i8(territory + 0x20), 0x4a, territory, burned, 0, 0, site=0x44846f)   # 0x448462-0x44846f
                m.set_u32(territory + 0x3e, m.i32(territory + 0x3e) - sx16(burned))  # 0x448474-0x448477
                m.set_u32(territory + 0x1c, m.u32(territory + 0x1c) | 0x40)          # 0x44847a
                m.call(0x4281d3, territory, site=0x44847f)                           # 0x44847e-0x44847f
    m.call(0x447efd, record, site=0x448485)                                          # 0x448484-0x448485
    return None


def case(random, count, territories, placed=None):
    """territories: {number: (owner, terrain, food)} (None fields random)."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    for number in range(0, max(count, 0) + 2):
        owner, terrain, food = territories.get(number, (None, None, None))
        t = TERRITORIES + number * TERRITORY_SIZE
        g += [[t + 0x1c, 'u32', random.getrandbits(32)],
              [t + 0x20, 'i8', random.choice([-1, 0, 1, 2, 3, 4, 5, 6]) if owner is None else owner],
              [t + 0x21, 'u8', random.choice([0, 1, 2, 3, 4, 5]) if terrain is None else terrain],
              [t + 0x3e, 'i32', random.choice([0, 1, 2, 3, 100, random.randrange(0, 70000), random.getrandbits(32)])
               if food is None else food]]
    pointer = 0 if placed is None else TERRITORIES + placed * TERRITORY_SIZE
    return {'arguments': {'record': {'record': 'event'}},
            'records': {'event': {'size': 0x1c, 'fields': [[0, 'u32', 3], [4, 'u32', pointer],
                                                           [8, 'u32', random.getrandbits(32)]]}},
            'globals': g, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for owner, terrain, food in ((-1, 1, 1000), (2, 0, 1000), (2, 1, 0), (2, 1, 1), (2, 1, 2), (2, 1, 3),
                                 (2, 1, -1), (2, 1, -2), (2, 1, -3), (2, 1, 0xffff), (2, 1, 0x10000), (2, 1, 0x1fffe),
                                 (2, 1, 0x20000), (2, 1, 0x7fffffff), (2, 1, -0x80000000), (2, 255, 500), (127, 1, 500),
                                 (-128, 1, 500)):
        c = case(random, 1, {1: (owner, terrain, food)})
        c['note'] = 'new event, one territory: owner %d, terrain %d, food %d' % (owner, terrain, food)
        yield c
    c = case(random, 4, {3: (5, 2, 4000)}, placed=3)
    c['note'] = 'territory already in the record (Poison Land): no draw'
    yield c
    c = case(random, 0, {1: (5, 2, 4000)})
    c['note'] = 'territory count 0'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 7)
        yield case(random, count, {}, placed=random.randrange(0, count + 1) if random.random() < 0.15 else None)
