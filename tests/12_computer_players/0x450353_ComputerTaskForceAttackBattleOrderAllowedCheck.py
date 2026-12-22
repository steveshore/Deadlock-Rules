# Formula of 0x450353 ComputerTaskForceAttackBattleOrderAllowedCheck, from
# rewrite\pseudocode\12_computer_players\0x450353_ComputerTaskForceAttackBattleOrderAllowedCheck.md
ADDRESS = 0x450353
KEEP = 30
UNIT_SIZE = 0x5c
PLAYER_RACE = 0x4ed50e          # player records + 2 race, 0x25e bytes each
BERSERK_SWITCH = 0x4b877a       # race table row 27, a 16-bit word per race
JUGGERNAUT_SWITCH = 0x4b8788    # race table row 28


def formula(m, unit, order):
    if order == 1:                                                           # 0x45035c-0x45035f
        if m.i8(unit + 7) != 1:                                              # 0x450361-0x450366
            return 0                                                         # 0x450385-0x450387
        race = m.i8(u32(PLAYER_RACE + m.i8(unit + 8) * 0x25e))               # 0x450368-0x450372
        if m.u16(u32(BERSERK_SWITCH + race * 2)) == 0:                       # 0x45037a-0x450383
            return 0
    if order == 2:                                                           # 0x450389-0x45038c
        if m.i8(unit + 7) != 1:                                              # 0x45038e-0x450393
            return 0                                                         # 0x4503b2-0x4503b4
        race = m.i8(u32(PLAYER_RACE + m.i8(unit + 8) * 0x25e))               # 0x450395-0x45039f
        if m.u16(u32(JUGGERNAUT_SWITCH + race * 2)) == 0:                    # 0x4503a7-0x4503b0
            return 0
    return 1                                                                 # 0x4503b6


def case(random, order, unit_class, owner, race, berserk, juggernaut):
    globals_ = [[PLAYER_RACE + owner * 0x25e, 'i8', race],
                [BERSERK_SWITCH + race * 2, 'u16', berserk],
                [JUGGERNAUT_SWITCH + race * 2, 'u16', juggernaut]]
    return {'arguments': {'unit': {'record': 'unit'}, 'order': order},
            'records': {'unit': {'size': UNIT_SIZE, 'fields': [[0x7, 'i8', unit_class], [0x8, 'i8', owner]]}},
            'globals': globals_}


def cases(random, runs):
    for order in (1, 2, 0, 3, -1):
        for unit_class in (1, 0, 2, -1):
            for switches in ((0, 0), (1, 0), (0, 1), (0x100, 0x8000)):
                c = case(random, order, unit_class, 3, random.randrange(7), *switches)
                c['note'] = 'order %d, class %d, switches %s' % (order, unit_class, switches)
                yield c
    c = case(random, 2, 1, -1, 2, 1, 1)
    c['note'] = 'owner -1: the record before player 0'
    yield c
    c = case(random, 1, 1, 0, -1, 1, 1)
    c['note'] = 'race -1: the word before the row'
    yield c
    for _ in range(runs):
        yield case(random, random.choice([1, 2, 2, random.randrange(-1, 5)]), random.choice([1, 1, random.randrange(-1, 9)]),
                   random.randrange(7), random.randrange(7), random.choice([0, 1, random.getrandbits(16)]),
                   random.choice([0, 1, random.getrandbits(16)]))
