# Formula of 0x429547 PriceOfUnitType, from rewrite\pseudocode\12_computer_players\0x429547_PriceOfUnitType.md
ADDRESS = 0x429547
KEEP = 40
UNIT_TABLE_LABOR = 0x49854c             # i16, unit table bytes 12-13 (0x498540 + 24 x type)
UNIT_COST_TABLE = 0x498798              # i32, 11 amounts per type (44-byte records)
UNIT_TABLE_TECHNOLOGY = 0x49854f        # i8, unit table byte 15 (0x498540 + 24 x type)
PRICE_SIZE = 0x34


def formula(m, player, type, price):
    # argument 1, the player record, is never read                    0x42954b-0x42954e
    m.set_u32(price + 0, sx16(m.i16(UNIT_TABLE_LABOR + type * 24)))   # 0x429551-0x42955c
    resource = 0                                                       # 0x42955e
    while True:                                                        # first pass always runs
        m.set_u32(price + 4 + resource * 4, m.i32(UNIT_COST_TABLE + type * 44 + resource * 4))   # 0x429560-0x42956d
        resource = resource + 1                                        # 0x429571
        if not resource < 11:                                          # 0x429572-0x429575
            break
    m.set_u32(price + 0x30, sx8(m.i8(UNIT_TABLE_TECHNOLOGY + type * 24)))   # 0x429577-0x429582
    return None


def case(random, type, table=None, fill=0):
    c = {'arguments': {'player': random.getrandbits(32), 'type': type, 'price': {'record': 'price'}},
         'records': {'price': {'size': PRICE_SIZE, 'fields': [[0, 'u32', [fill] * 13, 4]]}}}
    if table is not None:
        labor, costs, technology = table
        c['globals'] = ([[UNIT_TABLE_LABOR + type * 24, 'i16', labor],
                         [UNIT_TABLE_TECHNOLOGY + type * 24, 'i8', technology]] +
                        [[UNIT_COST_TABLE + type * 44 + k * 4, 'i32', v] for k, v in enumerate(costs)])
    return c


def cases(random, runs):
    for type in range(25):
        c = case(random, type, fill=0xdeadbeef)
        c['note'] = 'unit type %d with the exe\'s own tables' % type
        yield c
    for type in (-1, 25):
        c = case(random, type)
        c['note'] = 'unit type %d, which no caller passes (reads the neighbouring table bytes)' % type
        yield c
    c = case(random, 3, ( -1, [-1] * 11, -1))
    c['note'] = 'negative table values: labor -1, amounts -1, technology -1 (sign extension)'
    yield c
    c = case(random, 24, (-32768, [-0x80000000] * 11, -128))
    c['note'] = 'the smallest table values'
    yield c
    c = case(random, 0, (32767, [0x7fffffff] * 11, 127))
    c['note'] = 'the largest table values'
    yield c
    for _ in range(runs):
        type = random.randrange(25)
        if random.random() < 0.5:
            yield case(random, type, fill=random.getrandbits(32))
        else:
            yield case(random, type, (sx16(random.getrandbits(16)),
                                      [random.choice([0, random.randrange(0, 50), i32(random.getrandbits(32))]) for _ in range(11)],
                                      sx8(random.getrandbits(8))), fill=random.getrandbits(32))
