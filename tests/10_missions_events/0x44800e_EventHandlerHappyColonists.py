# Formula of 0x44800e EventHandlerHappyColonists, from
# rewrite\pseudocode\10_missions_events\0x44800e_EventHandlerHappyColonists.md
# Stubbed on both sides (each logs its call and arguments, answers 0): EventMessagePost 0x437021,
# TerritoryWorkersAssignAutomatically 0x4281d3 (407 bytes with two callees of its own).
# EventRecordClear 0x447efd and RandomBelowLimit 0x440678 run as their own formula files.
ADDRESS = 0x44800e
KEEP = 40
STUBS = {0x437021: 0, 0x4281d3: 0}
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
TERRITORY_SIZE = 0x6ce
TREASURY = 0x4ed518                     # i32, player records of 0x25e bytes + 0xc


def formula(m, record):
    if m.u32(record + 0x4) != 0:                                                     # 0x44801a-0x44801e
        territory = m.u32(record + 0x4)                                              # 0x448020-0x448023
    else:
        drawn = m.call(0x440678, m.i16(TERRITORY_COUNT), 0x480982, site=0x448032)   # 'Happy' 0x448025-0x448032
        territory = u32(TERRITORIES + i32((drawn + 1) * TERRITORY_SIZE))            # 0x448037-0x44803e
    if m.i8(territory + 0x20) != -1 and m.u16(territory + 0x30) != 0 and m.i8(territory + 0x27) >= 90:   # 0x448044-0x448059
        tenth = quotient(m.i16(territory + 0x30), 10)                                # 0x44805b-0x448067
        floor_amount = 50                                                            # 0x44806a
        amount = tenth if floor_amount <= tenth else floor_amount                    # 0x448071-0x448081
        place = u32(TREASURY + i32(m.i8(territory + 0x20) * 0x25e))
        m.set_u32(place, m.i32(place) + amount)                                      # 0x448083-0x44808d
        m.set_u8(territory + 0x27, 100)                                              # 0x448094
        m.call(0x4281d3, territory, site=0x448099)                                   # 0x448098-0x448099
        m.call(0x437021, m.i8(territory + 0x20), 84, territory, amount, 0, 0, site=0x4480ab)   # 0x44809e-0x4480ab
    m.call(0x447efd, record, site=0x4480b1)                                          # 0x4480b0-0x4480b1
    return None


def territory_fields(random, number, owner=None, colonists=None, morale=None):
    t = TERRITORIES + number * TERRITORY_SIZE
    return [[t + 0x20, 'i8', random.choice([-1, 0, 1, 2, 3, 4, 5, 6]) if owner is None else owner],
            [t + 0x27, 'i8', random.choice([89, 90, 91, 100, 127, -128, random.randrange(-128, 128)]) if morale is None else morale],
            [t + 0x30, 'i16', random.choice([0, 1, 9, 499, 500, 501, 510, random.randrange(0, 3000), random.randrange(-32768, 32768)])
             if colonists is None else colonists]]


def case(random, count, territories, placed=None):
    """territories: {number: (owner, colonists, morale)} (None fields random)."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    for number in range(0, max(count, 0) + 2):
        owner, colonists, morale = territories.get(number, (None, None, None))
        g += territory_fields(random, number, owner, colonists, morale)
    for player in range(-1, 8):
        g.append([TREASURY + player * 0x25e, 'i32', random.choice([0, 1000, random.getrandbits(32), 0x7fffffff - 20])])
    pointer = 0 if placed is None else TERRITORIES + placed * TERRITORY_SIZE
    return {'arguments': {'record': {'record': 'event'}},
            'records': {'event': {'size': 0x1c, 'fields': [[0, 'u32', 6], [4, 'u32', pointer],
                                                           [8, 'u32', random.getrandbits(32)]]}},
            'globals': g, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for owner, colonists, morale in ((-1, 600, 100), (3, 0, 100), (3, 600, 89), (3, 600, 90), (3, 600, -1),
                                     (3, 600, 127), (3, 499, 95), (3, 500, 95), (3, 501, 95), (3, 510, 95),
                                     (3, 1, 95), (3, -1, 95), (3, -32768, 95), (3, 32767, 95), (0, 9999, 90), (6, 700, 90)):
        c = case(random, 1, {1: (owner, colonists, morale)})
        c['note'] = 'new event, one territory: owner %d, colonists %d, morale %d' % (owner, colonists, morale)
        yield c
    c = case(random, 2, {1: (7, 60000 - 65536, 99)})
    c['note'] = 'owner 7 (eighth player record)'
    yield c
    c = case(random, 3, {2: (2, 800, 92)}, placed=2)
    c['note'] = 'territory already in the record: no draw'
    yield c
    c = case(random, 0, {1: (2, 800, 92)})
    c['note'] = 'territory count 0'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 7)
        yield case(random, count, {}, placed=random.randrange(0, count + 1) if random.random() < 0.1 else None)
