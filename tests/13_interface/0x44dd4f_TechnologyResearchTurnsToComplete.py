# Formula of 0x44dd4f TechnologyResearchTurnsToComplete, from
# rewrite\pseudocode\13_interface\0x44dd4f_TechnologyResearchTurnsToComplete.md
# 0x44dd41 TechnologyResearchCost runs as its own formula file.
ADDRESS = 0x44dd4f
KEEP = 40
TECHNOLOGIES = 0x498be4                 # technology table, 40-byte records
PROGRESS = 0x498bea                     # i16, technology record + 6, word per player number


def formula(m, player, technology):
    technology_record = u32(technology * 40 + TECHNOLOGIES)          # 0x44dd5a-0x44dd62
    cost = m.call(0x44dd41, player, technology_record, site=0x44dd6a)    # 0x44dd68-0x44dd6a
    left = i32(cost - m.i16(PROGRESS + technology * 40 + m.i8(player + 0) * 2))   # 0x44dd6f-0x44dd82
    points = m.i16(player + 0x3c)                                    # 0x44dd84-0x44dd88
    if left == 0:                                                    # 0x44dd8a-0x44dd8c
        return -1                                                    # 0x44ddb0
    if points == 0:                                                  # 0x44dd8e-0x44dd90
        return 0                                                     # 0x44ddac-0x44ddae
    if points >= left:                                               # 0x44dd92-0x44dd94 (signed)
        turns = 1                                                    # 0x44dd9d
    else:
        turns = quotient(left, points)                               # 0x44dd96-0x44dd9b idiv
    if left > i32(points * turns):                                   # 0x44dda2-0x44dda7 (signed)
        turns = turns + 1                                            # 0x44dda9-0x44ddaa
    return turns


def case(random, number, technology, points, cost=None, progress=None):
    globals_ = []
    if cost is not None:
        globals_.append([TECHNOLOGIES + technology * 40 + 0x1e, 'i16', cost])
    if progress is not None:
        globals_.append([PROGRESS + technology * 40 + number * 2, 'i16', progress])
    return {'arguments': {'player': {'record': 'player'}, 'technology': technology},
            'records': {'player': {'size': 0x40, 'fields': [[0, 'i8', number], [0x3c, 'i16', points]]}},
            'globals': globals_}


def cases(random, runs):
    edges = [
        ('cost 100, progress 0, 10 points: 10 turns', 2, 5, 10, 100, 0),
        ('cost 100, progress 1, 10 points: rounded up', 2, 5, 10, 100, 1),
        ('nothing left: -1', 2, 5, 10, 100, 100),
        ('no points: 0', 2, 5, 0, 100, 0),
        ('points equal to the work left: 1', 2, 5, 99, 100, 1),
        ('points above the work left: 1', 2, 5, 500, 100, 1),
        ('work left below 0: 1', 2, 5, 10, 100, 150),
        ('negative points', 2, 5, -7, 100, 0),
        ('negative points, negative work left', 2, 5, -7, 100, 150),
        ('points -1, work left -32768 - 32767', 0, 0, -1, -32768, 32767),
        ('technology -1 (no current research)', 3, -1, 10, None, None),
        ('technology 35', 6, 35, 10, None, None),
        ('player number -1', -1, 4, 10, 100, 3),
    ]
    for note, number, technology, points, cost, progress in edges:
        c = case(random, number, technology, points, cost, progress)
        c['note'] = note
        yield c
    for technology in range(36):
        c = case(random, 1, technology, 25)
        c['note'] = 'technology %d of the table, 25 points' % technology
        yield c
    for _ in range(runs):
        yield case(random, random.randrange(0, 7), random.choice([random.randrange(0, 36), -1]),
                   random.choice([0, random.randrange(1, 100), random.randrange(-50, 600), sx16(random.getrandbits(16))]),
                   random.choice([None, random.randrange(0, 3000), sx16(random.getrandbits(16))]),
                   random.choice([None, 0, random.randrange(0, 3000), sx16(random.getrandbits(16))]))
