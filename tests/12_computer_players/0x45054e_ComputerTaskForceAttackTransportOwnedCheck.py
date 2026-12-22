# Formula of 0x45054e ComputerTaskForceAttackTransportOwnedCheck, from
# rewrite\pseudocode\12_computer_players\0x45054e_ComputerTaskForceAttackTransportOwnedCheck.md
ADDRESS = 0x45054e
KEEP = 16
UNITS = 0x56545e
UNITS_END = 0x571d9e


def formula(m, player):
    unit = UNITS                                                             # 0x450554
    while unit < UNITS_END:                                                  # 0x450576-0x45057b (tested first)
        if m.i8(unit + 7) == 4 and m.i8(unit + 8) == player:                 # 0x45055b-0x45056a
            return 1                                                         # 0x45056c-0x450571
        unit = unit + 0x5c                                                   # 0x450573
    return 0                                                                 # 0x45057d


def make_case(player, units):
    g = []
    for k, (unit_class, owner) in units.items():
        g += [[UNITS + k * 0x5c + 7, 'i8', unit_class], [UNITS + k * 0x5c + 8, 'i8', owner]]
    return {'arguments': {'player': player}, 'globals': g}


def cases(random, runs):
    c = make_case(2, {})
    c['note'] = 'no unit: 0'
    yield c
    c = make_case(2, {559: (4, 2)})
    c['note'] = 'the last record holds the player\'s Sea Transport'
    yield c
    c = make_case(0, {3: (4, 1), 4: (5, 0)})
    c['note'] = 'player 0: empty records (owner 0) are not class 4'
    yield c
    c = make_case(-1, {3: (4, -1)})
    c['note'] = 'player -1'
    yield c
    for _ in range(runs):
        yield make_case(random.randrange(7), {k: (random.choice([4, 4, 1, 3, 5, random.randrange(12)]), random.randrange(7))
                                             for k in random.sample(range(560), random.randrange(0, 6))})
