# Formula of 0x4480bf EventHandlerNewBonus, from
# rewrite\pseudocode\10_missions_events\0x4480bf_EventHandlerNewBonus.md
# Stubbed on both sides (logs its call and arguments, answers 0): EventMessagePost 0x437021.
# ResourceBonusSquareAdd 0x43c4a4, EventRecordClear 0x447efd and RandomBelowLimit 0x440678 run as their own formula files.
ADDRESS = 0x4480bf
KEEP = 40
STUBS = {0x437021: 0}
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
TERRITORY_SIZE = 0x6ce
BONUS_CODES = 0x4808a0                  # i32, 5 resource codes
BONUS_NAMES = 0x4a1300                  # ptr, 5 bonus names


def formula(m, record):
    if m.u32(record + 0x4) != 0:                                                     # 0x4480c8-0x4480cc
        territory = m.u32(record + 0x4)                                              # 0x4480ce-0x4480d1
    else:
        drawn = m.call(0x440678, m.i16(TERRITORY_COUNT), 0x48095f, site=0x4480e0)   # 'Bonus' 0x4480d3-0x4480e0
        territory = u32(TERRITORIES + i32((drawn + 1) * TERRITORY_SIZE))            # 0x4480e5-0x4480ec
    if m.u16(territory + 0x30) != 0:                                                 # 0x4480f2-0x4480f7
        kind = m.call(0x440678, 5, 0x480988, site=0x448100)                          # 'Bonus2' 0x4480f9-0x448105
        added = m.call(0x43c4a4, territory, m.u32(BONUS_CODES + kind * 4), site=0x44810f)   # 0x448107-0x44810f
        if added != 0:                                                               # 0x448114-0x448116
            m.call(0x437021, m.i8(territory + 0x20), 85, m.u32(BONUS_NAMES + kind * 4), territory, 0, 0,
                   site=0x44812b)                                                    # 0x448118-0x44812b
    m.call(0x447efd, record, site=0x448131)                                          # 0x448130-0x448131
    return None


def case(random, count, territories, placed=None):
    """territories: {number: (owner, colonists, square kinds, square bonuses)} (None: random)."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    for number in range(0, max(count, 0) + 2):
        owner, colonists, kinds, bonuses = territories.get(number, (None, None, None, None))
        t = TERRITORIES + number * TERRITORY_SIZE
        free = random.choice([0.0, 0.3, 1.0])
        kinds = [random.randrange(8) | (random.randrange(16) << 12) for _ in range(36)] if kinds is None else kinds
        bonuses = [0 if random.random() < free else random.randrange(1, 256) for _ in range(36)] if bonuses is None else bonuses
        g += [[t + 0x20, 'i8', random.randrange(-1, 7) if owner is None else owner],
              [t + 0x30, 'u16', random.choice([0, 1, 100, random.getrandbits(16)]) if colonists is None else colonists]]
        g += [[t + 0x142 + 32 * k, 'u16', kinds[k]] for k in range(36)]
        g += [[t + 0x144 + 32 * k, 'u8', bonuses[k]] for k in range(36)]
    pointer = 0 if placed is None else TERRITORIES + placed * TERRITORY_SIZE
    return {'arguments': {'record': {'record': 'event'}},
            'records': {'event': {'size': 0x1c, 'fields': [[0, 'u32', 7], [4, 'u32', pointer],
                                                           [8, 'u32', random.getrandbits(32)]]}},
            'globals': g, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = case(random, 1, {1: (2, 0, None, None)})
    c['note'] = 'no colonists: one draw, the record cleared'
    yield c
    c = case(random, 1, {1: (2, 0xffff, [k % 8 for k in range(36)], [0] * 36)})
    c['note'] = 'colonists 0xffff, square types 0 to 7 in turn, no bonus'
    yield c
    c = case(random, 1, {1: (2, 50, [k % 8 for k in range(36)], [9] * 36)})
    c['note'] = 'every square already has a bonus: no message'
    yield c
    c = case(random, 1, {1: (-1, 50, [0] * 36, [0] * 36)})
    c['note'] = 'all squares of type 0, no owner'
    yield c
    c = case(random, 3, {2: (5, 70, None, None)}, placed=2)
    c['note'] = 'territory already in the record: no territory draw'
    yield c
    c = case(random, 0, {1: (5, 70, None, None)})
    c['note'] = 'territory count 0'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 4)
        yield case(random, count, {}, placed=random.randrange(0, count + 1) if random.random() < 0.1 else None)
