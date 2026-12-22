# Formula of 0x415727 ComputerPlayerReplyMessageTypeFirstGeneratorRoll, from
# rewrite\pseudocode\12_computer_players\0x415727_ComputerPlayerReplyMessageTypeFirstGeneratorRoll.md
ADDRESS = 0x415727
KEEP = 40
DIPLOMACY_ODDS = 0x4b526c               # i32, 7 x 7, [player x 7 + other player]


def formula(m, player, sender, reply_table):
    draw = m.call(0x440696, site=0x41572f)                           # FirstGeneratorNext
    roll = u32(draw) % 100                                           # 0x415734-0x41573b (unsigned remainder)
    odds_row = DIPLOMACY_ODDS + (player * 8 - player) * 4            # 0x415740-0x415747
    diplomacy_value = m.i32(u32(odds_row + sender * 4))              # 0x41574e-0x415751
    row = i32(diplomacy_value + 1)                                   # 0x415754
    choice = 0                                                       # 0x415755
    while True:
        roll = i32(roll - m.i32(u32(reply_table + row * 16 + choice * 4)))   # 0x415757-0x41575f
        if roll <= 0:                                                # 0x415762-0x415764
            break
        choice += 1                                                  # 0x415766
        if not choice < 3:                                           # 0x415767-0x41576a
            break
    return choice + 35                                               # 0x41576c


def case(random, player, sender, value, weights):
    return {'arguments': {'player': player, 'sender': sender, 'reply_table': {'record': 'table'}},
            'globals': [[DIPLOMACY_ODDS + (player * 7 + sender) * 4, 'i32', value]],
            'records': {'table': {'size': 64, 'fields': [[0, 'i32', weights, 4]]}},
            'first_seed': random.getrandbits(32)}


def cases(random, runs):
    # the exe's tables: insult 0x475a54, threaten 0x4759c4, brag 0x4759f4, complain 0x475a24 (3 rows of 4 weights)
    standard = [40, 30, 20, 10] * 3
    for value in (-1, 0, 1):
        for seed in (0, 1, 0x7fffffff, 0xffffffff):
            c = case(random, 2, 5, value, standard)
            c['first_seed'] = seed
            c['note'] = 'diplomacy value %d, weights 40/30/20/10, seed 0x%x' % (value, seed)
            yield c
    for value in (-1, 0, 1):
        c = case(random, 0, 6, value, [0] * 12)
        c['note'] = 'diplomacy value %d, every weight 0 (the first pass takes 35 only when the roll is 0)' % value
        yield c
        c = case(random, 6, 0, value, [100] * 12)
        c['note'] = 'diplomacy value %d, every weight 100: always 35' % value
        yield c
        c = case(random, 3, 3, value, [-5, -5, -5, 0] * 3)
        c['note'] = 'diplomacy value %d, negative weights: always 38' % value
        yield c
        c = case(random, 1, 4, value, [0, 0, 0, 100] * 3)
        c['note'] = 'diplomacy value %d, only the fourth weight (never read): 38 unless the roll is 0' % value
        yield c
        c = case(random, 4, 2, value, [-0x80000000, 0x7fffffff, 1, 0] * 3)
        c['note'] = 'diplomacy value %d, extreme weights (the subtraction wraps)' % value
        yield c
    c = case(random, 5, 1, 2, standard + [99, 0, 0, 0])
    c['note'] = 'diplomacy value 2, outside -1 to 1: reads the row after the table'
    yield c
    for _ in range(runs):
        weights = [random.choice([random.randrange(0, 101), random.randrange(-50, 150), 0, 10, 25, 50])
                   for _ in range(12)]
        yield case(random, random.randrange(7), random.randrange(7), random.choice([-1, 0, 1]), weights)
