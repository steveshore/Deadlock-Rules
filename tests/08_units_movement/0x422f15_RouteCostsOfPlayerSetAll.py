# Formula of 0x422f15 RouteCostsOfPlayerSetAll, from
# rewrite\pseudocode\08_units_movement\0x422f15_RouteCostsOfPlayerSetAll.md
ADDRESS = 0x422f15
KEEP = 12
TERRITORIES = 0x4f241e
COUNT = 0x47fb68


def formula(m, cost, player):
    territory = TERRITORIES                                                  # 0x422f20
    index = 0                                                                # 0x422f25
    while index <= m.i16(COUNT):                                             # 0x422f37-0x422f40 (tested first)
        m.set_u16(u32(territory + 0x662 + player * 2), cost & 0xffff)        # 0x422f29
        index = index + 1                                                    # 0x422f31
        territory = territory + 0x6ce                                        # 0x422f32


def cases(random, runs):
    for count, note in ((-1, 'territory count -1: nothing written'), (0, 'territory count 0: record 0 only'),
                        (111, 'territory count 111: all 112 records')):
        yield {'arguments': {'cost': 1000, 'player': 3}, 'globals': [[COUNT, 'i16', count]], 'note': note}
    yield {'arguments': {'cost': 0x12345, 'player': 6}, 'globals': [[COUNT, 'i16', 5]], 'note': 'cost above 16 bits'}
    for _ in range(runs):
        yield {'arguments': {'cost': random.choice([0, 1000, random.getrandbits(32)]), 'player': random.randrange(7)},
               'globals': [[COUNT, 'i16', random.randrange(-1, 112)]]}
