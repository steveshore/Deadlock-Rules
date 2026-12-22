# Formula of 0x415de6 ComputerPlayerBudgetPoolReduceByRefusedCost, from
# rewrite\pseudocode\12_computer_players\0x415de6_ComputerPlayerBudgetPoolReduceByRefusedCost.md
# No callees. The cost record of a case is a heap record.
ADDRESS = 0x415de6
KEEP = 30

POOL = 0x4b51c4                         # i32, 11 amounts (0 credits to 10 art)


def formula(m, player, cost):
    pool = POOL                                                              # 0x415df1
    resource = 0                                                             # 0x415df9
    while True:
        difference = i32(m.i32(pool + resource * 4) - m.i32(u32(cost + 4 + resource * 4)))   # 0x415dfb-0x415e02
        zero = 0                                                             # 0x415e04-0x415e06
        chosen = zero if zero > difference else difference                   # 0x415e09-0x415e15
        m.set_u32(pool + resource * 4, u32(chosen))                          # 0x415e17-0x415e19
        resource = resource + 1                                              # 0x415e1c
        if not resource < 11:                                                # 0x415e1d-0x415e20
            break
    return None


# ---------------------------------------------------------------- cases

def case(random, pool, costs, labor=None):
    return {'arguments': {'player': random.getrandbits(32), 'cost': {'record': 'cost'}},
            'globals': [[POOL + 4 * k, 'i32', v] for k, v in enumerate(pool)],
            'records': {'cost': {'size': 0x34, 'fields': [[0, 'u32', random.getrandbits(32) if labor is None else labor],
                                                          [4, 'i32', costs, 4]]}}}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(random, [0] * 11, [0] * 11), 'all 0')
    yield noted(case(random, [10] * 11, [10] * 11), 'pool equal to the cost: 0')
    yield noted(case(random, [10] * 11, [11] * 11), 'cost above the pool: 0, not negative')
    yield noted(case(random, [10] * 11, [9] * 11), 'cost below the pool: 1 left')
    yield noted(case(random, [-5] * 11, [0] * 11), 'negative pool, cost 0: 0')
    yield noted(case(random, [5] * 11, [-5] * 11), 'negative cost: the pool grows')
    yield noted(case(random, [-0x80000000] * 11, [1] * 11), 'pool -2^31 less 1 wraps to 2^31 - 1')
    yield noted(case(random, [0x7fffffff] * 11, [-1] * 11), 'pool 2^31 - 1 less -1 wraps negative: 0')
    for _ in range(runs):
        yield case(random, [random.choice([0, 10, 100, random.randrange(-1000, 100000), i32(random.getrandbits(32))]) for _ in range(11)],
                   [random.choice([0, 0, 5, 50, random.randrange(-10, 1000), i32(random.getrandbits(32))]) for _ in range(11)])
