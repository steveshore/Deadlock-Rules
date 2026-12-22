# Formula of 0x429641 PriceOfCityCenterByNumber, from
# rewrite\pseudocode\06_buildings\0x429641_PriceOfCityCenterByNumber.md
ADDRESS = 0x429641
KEEP = 30
CITY_CENTER_LABOR = 0x497ed6            # i16, building table, type 33, bytes 10-11
CITY_CENTER_COST = 0x4984c8             # i32 x 11, building cost table, City Center row
CITY_CENTER_TECHNOLOGY = 0x497ef1       # i8, building table, type 33, byte 37


def formula(m, building, price):
    m.set_u32(price + 0, m.i16(CITY_CENTER_LABOR))                   # 0x429648-0x42964f
    k = 0                                                            # 0x429651
    while True:
        m.set_u32(price + 4 + k * 4, m.i32(CITY_CENTER_COST + k * 4))    # 0x429653-0x42965a
        k = k + 1                                                    # 0x42965e
        if not k < 11:                                               # 0x42965f-0x429662
            break
    m.set_u32(price + 0x30, m.i8(CITY_CENTER_TECHNOLOGY))            # 0x429664-0x42966b
    number = m.i16(building + 0xc)                                   # 0x42966e-0x429671
    if number > 0:                                                   # 0x429675-0x429677
        k = 0                                                        # 0x429679
        while True:
            m.set_u32(price + 4 + k * 4, i32(number * m.i32(price + 4 + k * 4)))   # 0x42967b-0x429682
            k = k + 1                                                # 0x429686
            if not k < 11:                                           # 0x429687-0x42968c
                break
    else:
        m.set_u32(price + 4, m.i32(price + 4) >> 1)                  # 0x42968e sar
    return None


def case(random, number, costs=None, labor=None, technology=None):
    globals_ = []
    if costs is not None:
        globals_ += [[CITY_CENTER_COST + 4 * k, 'i32', v] for k, v in enumerate(costs)]
    if labor is not None:
        globals_.append([CITY_CENTER_LABOR, 'i16', labor])
    if technology is not None:
        globals_.append([CITY_CENTER_TECHNOLOGY, 'i8', technology])
    return {'arguments': {'building': {'record': 'building'}, 'price': {'record': 'price'}},
            'records': {'building': {'size': 0x20, 'fields': [[0xc, 'i16', number]]},
                        'price': {'size': 0x34, 'fields': [[0, 'u32', [random.getrandbits(32) for _ in range(13)], 4]]}},
            'globals': globals_}


def cases(random, runs):
    for number in (-32768, -1, 0, 1, 2, 3, 6, 32767):
        c = case(random, number)
        c['note'] = 'City Center number %d, the exe table' % number
        yield c
    c = case(random, 0, costs=[-3] + [0] * 10)
    c['note'] = 'credits -3 halved (rounds toward minus infinity)'
    yield c
    c = case(random, 0, costs=[-2 ** 31] + [5] * 10, labor=-1, technology=-1)
    c['note'] = 'credits -2^31, labor -1, technology -1'
    yield c
    c = case(random, 3, costs=[2 ** 30] * 11, labor=32767, technology=127)
    c['note'] = 'number 3 times 2^30 wraps'
    yield c
    for _ in range(runs):
        yield case(random, random.choice([random.randrange(-2, 8), sx16(random.getrandbits(16))]),
                   costs=[random.choice([0, random.randrange(0, 500), i32(random.getrandbits(32))]) for _ in range(11)],
                   labor=sx16(random.getrandbits(16)), technology=sx8(random.getrandbits(8)))
