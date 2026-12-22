# Formula of 0x448271 EventHandlerEarthquake, from
# rewrite\pseudocode\10_missions_events\0x448271_EventHandlerEarthquake.md
# Stubbed on both sides (each logs its call and arguments, answers 0): EventMessagePost 0x437021,
# TerritoryWorkersAssignAutomatically 0x4281d3 (407 bytes with two callees of its own).
# PriceOfBuildingType 0x4295cd, EventRecordClear 0x447efd and RandomBelowLimit 0x440678 run as their own formula files.
# The price block is a stack local of the exe (ebp - 0x44); the formula keeps it at PRICE, a heap address the
# exe never uses, and IGNORE_WRITES leaves it out of the comparison (stack bytes are not compared either).
ADDRESS = 0x448271
KEEP = 40
STUBS = {0x437021: 0, 0x4281d3: 0}
PRICE = 0x203ff000
IGNORE_WRITES = [(PRICE, 0x34)]
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
TERRITORY_SIZE = 0x6ce
PLAYERS = 0x4ed50c                      # player records of 0x25e bytes
DAMAGE_WORDS = 0x4a1314                 # ptr, 7 words of message 75
BUILDING_LABOR = 0x4979ae               # i16, building table (0x4979a4 + 40 x type) bytes 10-11


def formula(m, record):
    if m.u32(record + 4) != 0:                                                       # 0x44827d-0x448281
        territory = m.u32(record + 4)                                                # 0x448283-0x448289
    else:
        pick = m.call(0x440678, m.i16(TERRITORY_COUNT), 0x48093b, site=0x448298)    # 'Earthquake' 0x44828b-0x448298
        territory = u32(TERRITORIES + i32((pick + 1) * TERRITORY_SIZE))            # 0x44829d-0x4482a4
    if m.u16(territory + 0x30) != 0:                                                 # 0x4482aa-0x4482af
        damage = 0                                                                   # 0x4482b5-0x4482b7
        labor_built = 0                                                              # 0x4482ba-0x4482bc
        word_index = 0                                                               # 0x4482bf-0x4482c1
        slot = 0                                                                     # 0x4482c4
        while True:
            building = m.u32(territory + 0x154 + slot * 32)                          # 0x4482c6-0x4482cb
            if building != 0:                                                        # 0x4482d2-0x4482d4
                m.call(0x4295cd, u32(PLAYERS + i32(m.i8(territory + 0x20) * 0x25e)), m.i8(building + 4),
                       m.i8(territory + 0x21), PRICE, site=0x4482f5)                 # 0x4482d6-0x4482f5
                labor_built = i32(labor_built + (m.i32(PRICE + 0) - m.i16(building + 0x14)))   # 0x4482fa-0x448303
                while m.i16(building + 0x14) < m.i32(PRICE + 0):                     # 0x448306, 0x448333-0x44833a
                    roll = m.call(0x440678, 100, 0x4809a9, site=0x448343)            # 'Earthquake2' 0x44833c-0x448343
                    if u32(roll) >= 25:                                              # 0x448348-0x44834b
                        break
                    raised = m.i16(building + 0x14) + 50                             # 0x448308-0x44830f
                    if m.i32(PRICE + 0) < raised:                                    # 0x448312-0x448318
                        new_left = m.i32(PRICE + 0)                                  # 0x44831a-0x44831d, 0x448322
                    else:
                        new_left = raised                                            # 0x44831f-0x448322
                    damage = i32(damage + (new_left - m.i16(building + 0x14)))       # 0x448324-0x44832c
                    m.set_u16(building + 0x14, new_left)                             # 0x44832f
            slot = slot + 1                                                          # 0x44834d
            if not slot < 36:                                                        # 0x44834d-0x448351
                break
        if labor_built != 0:                                                         # 0x448357-0x44835b
            word_index = quotient(quotient(i32(damage * 100), labor_built), 20)      # 0x44835d-0x44836d
        if damage != 0:                                                              # 0x448370-0x448376
            word_index = word_index + 1
        m.call(0x4281d3, territory, site=0x44837a)                                   # 0x448379-0x44837a
        m.call(0x437021, m.i8(territory + 0x20), 0x4b, territory,
               m.u32(u32(DAMAGE_WORDS + word_index * 4)), 0, 0, site=0x448395)       # 0x44837f-0x448395
    m.call(0x447efd, record, site=0x44839d)                                          # 0x44839a-0x44839d
    return None


def case(random, count, territories, buildings_of, placed=None):
    """territories: {number: (owner, colonists)}; buildings_of: {number: {slot: (type, labor_left)}}."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    records = {'event': {'size': 0x1c, 'fields': [[0, 'u32', 2], [4, 'u32', 0 if placed is None else
                                                                  TERRITORIES + placed * TERRITORY_SIZE],
                                                  [8, 'u32', random.getrandbits(32)]]}}
    for number in range(0, max(count, 0) + 2):
        owner, colonists = territories.get(number, (None, None))
        t = TERRITORIES + number * TERRITORY_SIZE
        g += [[t + 0x20, 'i8', random.randrange(-1, 7) if owner is None else owner],
              [t + 0x21, 'i8', random.randrange(0, 6)],
              [t + 0x30, 'i16', random.choice([0, 1, 100, random.randrange(-32768, 32768)]) if colonists is None else colonists]]
        for slot, (kind, left) in sorted(buildings_of.get(number, {}).items()):
            name = 'b%d_%d' % (number, slot)
            records[name] = {'size': 0x20, 'fields': [[4, 'i8', kind], [0x14, 'i16', left],
                                                      [0, 'u32', random.getrandbits(32)]]}
            g.append([t + 0x154 + slot * 32, 'ptr', {'record': name}])
    return {'arguments': {'record': {'record': 'event'}}, 'records': records, 'globals': g,
            'second_seed': random.getrandbits(64)}


def random_buildings(random, n=None):
    n = random.randrange(0, 12) if n is None else n
    out = {}
    for slot in random.sample(range(36), n):
        out[slot] = (random.choice([1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 33, random.randrange(0, 45)]),
                     random.choice([0, 0, 0, 10, 49, 50, 51, 100, random.randrange(0, 400), random.randrange(-32768, 32768)]))
    return out


def cases(random, runs):
    c = case(random, 1, {1: (2, 0)}, {1: {0: (1, 0)}})
    c['note'] = 'no colonists: nothing but the record cleared'
    yield c
    c = case(random, 1, {1: (2, 100)}, {})
    c['note'] = 'colonists, no building: word 0'
    yield c
    for left in (0, 1, 49, 50, 51, 0x7fff, -1, -32768):
        c = case(random, 1, {1: (3, 500)}, {1: {0: (1, left), 35: (2, 0)}})
        c['note'] = 'labor left %d in slot 0, slot 35 finished' % left
        yield c
    c = case(random, 1, {1: (-1, 500)}, {1: {k: (1, 0) for k in range(36)}})
    c['note'] = 'all 36 slots finished Housing, no owner'
    yield c
    c = case(random, 1, {1: (4, 500)}, {1: {5: (33, 0), 6: (33, 20)}})
    c['note'] = 'City Centers (type 33)'
    yield c
    c = case(random, 3, {2: (1, 300)}, {2: random_buildings(random, 8)}, placed=2)
    c['note'] = 'territory already in the record: no territory draw'
    yield c
    c = case(random, 0, {1: (1, 300)}, {1: random_buildings(random, 8)})
    c['note'] = 'territory count 0'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 5)
        buildings_of = {number: random_buildings(random) for number in range(1, count + 1)}
        yield case(random, count, {}, buildings_of,
                   placed=random.randrange(0, count + 1) if random.random() < 0.1 else None)
