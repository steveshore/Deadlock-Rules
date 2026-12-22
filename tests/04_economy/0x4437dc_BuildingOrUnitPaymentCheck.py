# Formula of 0x4437dc BuildingOrUnitPaymentCheck, from
# rewrite\pseudocode\04_economy\0x4437dc_BuildingOrUnitPaymentCheck.md
ADDRESS = 0x4437dc
KEEP = 40
TECHNOLOGY_KNOWN_BY = 0x498be4          # i16, technology table + 0 known-by-player bits, 40-byte records


def formula(m, player, territory, cost):
    result = 0                                                       # 0x4437e9
    total = 0                                                        # 0x4437eb
    player_bit = u32(1 << (m.u8(player + 0) & 31))                   # 0x4437ed-0x4437f6 (shl by cl: mod 32)
    technology = m.i32(cost + 0x30)                                  # 0x4437f9
    if technology != 0:                                              # 0x4437fc-0x4437fe
        if u32(m.i16(TECHNOLOGY_KNOWN_BY + technology * 40)) & player_bit == 0:     # 0x443800-0x44380e
            result = result | 0x1000                                 # 0x443810
    total = i32(total + m.i32(cost + 4))                             # 0x443815
    if total > m.i32(player + 0xc):                                  # 0x443818-0x44381b (signed)
        result = result | 1                                          # 0x44381d
    return result


def case(random, number, treasury, credits, technology, known_by):
    c = {'arguments': {'player': {'record': 'player'}, 'territory': random.getrandbits(32), 'cost': {'record': 'cost'}},
         'records': {'player': {'size': 0x10, 'fields': [[0, 'u8', number], [0xc, 'i32', treasury]]},
                     'cost': {'size': 0x34, 'fields': [[4, 'i32', credits], [0x30, 'i32', technology]]}}}
    if technology != 0:
        c['globals'] = [[TECHNOLOGY_KNOWN_BY + technology * 40, 'i16', known_by]]
    return c


def cases(random, runs):
    for technology, known_by, note in ((0, 0, 'no technology needed'), (5, 0, 'technology 5 not known'),
                                       (5, 1 << 3, 'technology 5 known by player 3'),
                                       (5, 0x7ff7, 'technology 5 known by all but player 3')):
        for treasury, credits in ((100, 100), (100, 101), (0, 0), (-1, 0), (0, -1)):
            c = case(random, 3, treasury, credits, technology, known_by)
            c['note'] = '%s; treasury %d, credits %d' % (note, treasury, credits)
            yield c
    c = case(random, 20, 0, 0, 7, -0x8000)
    c['note'] = 'player number 20, known-by bit 15 set: the sign-extended word holds bit 20'
    yield c
    c = case(random, 35, 0, 0, 7, 1 << 3)
    c['note'] = 'player number 35: the shift count is taken mod 32 (bit 3)'
    yield c
    c = case(random, 255, 0, 0, 7, -0x8000)
    c['note'] = 'player number 255: bit 31, set by the sign extension of bit 15'
    yield c
    c = case(random, 1, 0x7fffffff, -0x80000000, 35, 0)
    c['note'] = 'the largest treasury, the smallest credits; Time Dilation not known'
    yield c
    c = case(random, 1, -0x80000000, 0x7fffffff, -3, 2)
    c['note'] = 'the smallest treasury, the largest credits; a negative technology number'
    yield c
    for _ in range(runs):
        treasury = random.choice([random.randrange(-100, 5000), sx16(random.getrandbits(16)), i32(random.getrandbits(32))])
        credits = random.choice([treasury, treasury + 1, treasury - 1, random.randrange(0, 2000), i32(random.getrandbits(32))])
        yield case(random, random.choice([random.randrange(8), random.getrandbits(8)]), i32(treasury), i32(credits),
                   random.choice([0, random.randrange(36), random.randrange(-128, 128)]), sx16(random.getrandbits(16)))
