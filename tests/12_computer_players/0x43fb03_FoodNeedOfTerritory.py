# Formula of 0x43fb03 FoodNeedOfTerritory, from rewrite\pseudocode\12_computer_players\0x43fb03_FoodNeedOfTerritory.md
ADDRESS = 0x43fb03
KEEP = 30


def formula(m, territory):
    population = m.i16(territory + 0x30)                             # 0x43fb09
    return quotient(population, 100)                                 # 0x43fb0d-0x43fb13 idiv, rounds toward zero


def case(population):
    return {'arguments': {'territory': {'record': 'territory'}},
            'records': {'territory': {'size': 0x40, 'fields': [[0x30, 'i16', population]]}}}


def cases(random, runs):
    for p in (0, 1, 99, 100, 101, 199, 200, 32767, -1, -99, -100, -101, -32768):
        c = case(p)
        c['note'] = 'population %d' % p
        yield c
    for _ in range(runs):
        yield case(random.choice([random.randrange(0, 5000), sx16(random.getrandbits(16))]))
