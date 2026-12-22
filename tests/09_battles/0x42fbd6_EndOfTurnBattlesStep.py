# Formula of 0x42fbd6 EndOfTurnBattlesStep, from
# rewrite\pseudocode\09_battles\0x42fbd6_EndOfTurnBattlesStep.md
# BattleRecordsAndPoolsClear 0x42fb6c (with the memory fill 0x45f34c) and RandomShort 0x44066c (with the second
# generator) run as the exe's own code and as their formula files: the 32 battle-record seeds and the draws are
# compared.
# Stubbed on both sides (calls and arguments logged and compared): TerritoryBorderBattlesThenMainBattle 0x42f5ee,
# answer None (Returns none). It is large: it sets up every battle of the territory (border battles 0x42ef7e,
# the invading colonies' knockout 0x42f24a, the main battle 0x42f3cd, with the field, unit and building set-up
# routines) and fights each through 0x42c88a, whose battles are compared in that routine's own vectors. Its calls
# here show which territories (by address) the step hands on, in order.
# Each vector writes the whole cleared battle pools (about 70,000 bytes), so few are kept.
ADDRESS = 0x42fbd6
KEEP = 6
STUBS = {0x42f5ee: None}

REPLAY = 0x478f44
COLONY_ORDER_SEED = 0x4bfdbc
TURN = 0x4ed500
TERRITORY_COUNT = 0x47fb68
TERRITORIES = 0x4f241e
TERRITORY_SIZE = 0x6ce
RECORDS = 0x4d03c4


def formula(m):
    m.set_u32(REPLAY, 0)                                                 # 0x42fbda-0x42fbdc
    m.call(0x42fb6c, site=0x42fbe1)                                      # BattleRecordsAndPoolsClear
    m.set_u32(COLONY_ORDER_SEED, m.u32(TURN))                            # 0x42fbe6-0x42fbeb
    record = 0                                                           # 0x42fbf0
    while True:                                                          # tested at the end of each pass
        seed = m.call(0x44066c, 0x47932e, site=0x42fbf7)                 # RandomShort; 0x42fbf2-0x42fbf7
        m.set_u16(RECORDS + record * 0x68, seed & 0xffff)                # 0x42fbfc-0x42fbff
        record = record + 1                                              # 0x42fc07
        if not record < 32:                                              # 0x42fc07-0x42fc0b
            break
    territory = 0x4f2aec                                                 # 0x42fc0d
    while territory <= u32(TERRITORIES + sx16(m.i16(TERRITORY_COUNT)) * TERRITORY_SIZE):   # 0x42fc12, 0x42fc26-0x42fc3b
        if m.u32(territory + 0x7a) != 0:                                 # 0x42fc14-0x42fc18
            m.call(0x42f5ee, territory, site=0x42fc1b)                   # TerritoryBorderBattlesThenMainBattle (stub)
        territory = territory + TERRITORY_SIZE                           # 0x42fc20
    return None


def case(random, count, invaded=(), replay=None, turn=None):
    g = [[TERRITORY_COUNT, 'i16', count], [REPLAY, 'u32', random.choice([0, 1]) if replay is None else replay],
         [TURN, 'u32', random.choice([0, 1, 250, random.getrandbits(32)]) if turn is None else turn]]
    for number in invaded:
        g.append([TERRITORIES + number * TERRITORY_SIZE + 0x7a, 'u32', random.choice([1, 0x20000000, random.getrandbits(32) | 1])])
    return {'globals': g, 'first_seed': random.getrandbits(32), 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = case(random, 0, (1, 2))
    c['note'] = 'territory count 0: no territory is looked at (the loop starts at territory 1)'
    yield c
    c = case(random, -1, (1,))
    c['note'] = 'territory count -1 (signed): no territory'
    yield c
    c = case(random, 1, (0, 1, 2))
    c['note'] = 'territory count 1: only territory 1 (territory 0 is never looked at)'
    yield c
    c = case(random, 5, (5, 6))
    c['note'] = 'invaders in the last territory and one past it'
    yield c
    c = case(random, 40, ())
    c['note'] = 'no invaders anywhere: no battle'
    yield c
    c = case(random, 40, range(1, 41), replay=1)
    c['note'] = 'every territory invaded; the replay flag 1 is cleared'
    yield c
    c = case(random, 12, (3, 7), turn=0xffffffff)
    c['note'] = 'turn number 0xffffffff copied into the colony order seed'
    yield c
    c = case(random, 12, (4,))
    c['second_seed'] = 0
    c['note'] = 'second generator seed 0'
    yield c
    for _ in range(runs):
        count = random.choice([random.randrange(1, 60), random.randrange(1, 120)])
        invaded = sorted(random.sample(range(0, count + 2), random.randrange(0, min(count + 2, 8))))
        yield case(random, count, invaded)
