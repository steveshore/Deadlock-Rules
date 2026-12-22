# Formula of 0x44813d EventHandlerNoBonus, from
# rewrite\pseudocode\10_missions_events\0x44813d_EventHandlerNoBonus.md
# Stubbed on both sides (logs its call and arguments, answers 0): EventMessagePost 0x437021.
# ResourceBonusSquareRemove 0x43c515, EventRecordClear 0x447efd and RandomBelowLimit 0x440678 run as their own formula files.
ADDRESS = 0x44813d
KEEP = 40
STUBS = {0x437021: 0}
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
TERRITORY_SIZE = 0x6ce
BONUS_CODES = 0x4808a0                  # i32, 5 resource codes
BONUS_NAMES = 0x4a1300                  # ptr, 5 bonus names


def formula(m, record):
    if m.u32(record + 0x4) != 0:                                                     # 0x448146-0x44814a
        territory = m.u32(record + 0x4)                                              # 0x44814c-0x44814f
    else:
        drawn = m.call(0x440678, m.i16(TERRITORY_COUNT), 0x48095d, site=0x44815e)   # 'NoBonus' 0x448151-0x44815e
        territory = u32(TERRITORIES + i32((drawn + 1) * TERRITORY_SIZE))            # 0x448163-0x44816a
    if m.u16(territory + 0x30) != 0:                                                 # 0x448170-0x448175
        kind = m.call(0x440678, 5, 0x48098f, site=0x44817e)                          # 'NoBonus2' 0x448177-0x448183
        removed = m.call(0x43c515, territory, m.u32(BONUS_CODES + kind * 4), site=0x44818d)   # 0x448185-0x44818d
        if removed != 0:                                                             # 0x448192-0x448194
            m.call(0x437021, m.i8(territory + 0x20), 79, m.u32(BONUS_NAMES + kind * 4), territory, 0, 0,
                   site=0x4481a9)                                                    # 0x448196-0x4481a9
    m.call(0x447efd, record, site=0x4481af)                                          # 0x4481ae-0x4481af
    return None


def case(random, count, territories, placed=None):
    """territories: {number: (owner, colonists, square bonuses)} (None: random)."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    for number in range(0, max(count, 0) + 2):
        owner, colonists, bonuses = territories.get(number, (None, None, None))
        t = TERRITORIES + number * TERRITORY_SIZE
        if bonuses is None:
            some = random.choice([0.0, 0.1, 0.5, 1.0])
            bonuses = [random.choice([1, 2, 3, 4, 6, 5, 0x81, random.randrange(256)]) if random.random() < some else 0
                       for _ in range(36)]
        g += [[t + 0x20, 'i8', random.randrange(-1, 7) if owner is None else owner],
              [t + 0x30, 'u16', random.choice([0, 1, 100, random.getrandbits(16)]) if colonists is None else colonists]]
        g += [[t + 0x144 + 32 * k, 'u8', bonuses[k]] for k in range(36)]
    pointer = 0 if placed is None else TERRITORIES + placed * TERRITORY_SIZE
    return {'arguments': {'record': {'record': 'event'}},
            'records': {'event': {'size': 0x1c, 'fields': [[0, 'u32', 5], [4, 'u32', pointer],
                                                           [8, 'u32', random.getrandbits(32)]]}},
            'globals': g, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = case(random, 1, {1: (2, 0, None)})
    c['note'] = 'no colonists: one draw, the record cleared'
    yield c
    c = case(random, 1, {1: (2, 0xffff, [0] * 36)})
    c['note'] = 'colonists 0xffff, no bonus anywhere: no message'
    yield c
    for code in (1, 2, 3, 4, 6):
        c = case(random, 1, {1: (3, 40, [code] * 36)})
        c['note'] = 'every square holds bonus %d' % code
        yield c
    c = case(random, 1, {1: (-1, 40, [1, 2, 3, 4, 6, 0] * 6)})
    c['note'] = 'every kind present, no owner'
    yield c
    c = case(random, 3, {2: (5, 70, None)}, placed=2)
    c['note'] = 'territory already in the record: no territory draw'
    yield c
    c = case(random, 0, {1: (5, 70, None)})
    c['note'] = 'territory count 0'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 4)
        yield case(random, count, {}, placed=random.randrange(0, count + 1) if random.random() < 0.1 else None)
