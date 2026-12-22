# Formula of 0x45318c ColonyEliminationRemoveEverything, from
# rewrite\pseudocode\11_victory\0x45318c_ColonyEliminationRemoveEverything.md
# Stubbed on both sides, their calls and arguments compared: UnitRemoveWithCargo 0x4227fb, BuildingDemolishWithRefund
# 0x428caa, NetworkSessionDropPlayer 0x446dd6, EndTurnOfAllComputerColonies 0x441d70, the map redraw 0x4253ce.
# HumanPlayersCount 0x4333a0 runs in the exe and as its formula here. Because 0x4227fb is stubbed, a carried unit
# is passed to it again as a record of its own.
ADDRESS = 0x45318c
KEEP = 30
STUBS = {0x4227fb: 0, 0x428caa: 0, 0x446dd6: 0, 0x441d70: 0, 0x4253ce: 0}
PLAYERS, PLAYER_SIZE = 0x4ed50c, 0x25e
UNITS, UNIT_SIZE, UNITS_END = 0x56545e, 0x5c, 0x571d9e
TERRITORIES, TERRITORY_SIZE = 0x4f241e, 0x6ce


def formula(m, player):
    p = PLAYERS + player * PLAYER_SIZE
    if m.u8(p + 1) != 0:
        for unit in range(UNITS, UNITS_END, UNIT_SIZE):
            if m.u8(unit + 6) != 0 and m.i8(unit + 8) == player:
                m.call(0x4227fb, unit, site=0x4531bf)
        t = TERRITORIES + TERRITORY_SIZE
        while t <= u32(TERRITORIES + m.i16(0x47fb68) * TERRITORY_SIZE):
            if m.i8(t + 0x20) == player:
                m.set_u16(t + 0x30, 0)
                m.set_u8(t + 0x20, 0xff)
                for square in range(36):
                    if m.u32(t + 0x154 + square * 32) != 0:
                        m.call(0x428caa, p, t, square, 0, site=0x45320a)
            t = t + TERRITORY_SIZE
        if m.u32(0x47fab0) != 0xffffffff and m.i8(p + 1) < 3:
            m.call(0x446dd6, player, 0, site=0x453251)
        m.set_u8(p + 1, 0)
        if player != m.i32(0x4dd920) and m.u32(0x47fab0) != 0xffffffff:
            if m.call(0x4333a0, site=0x453275) == 1 and m.u32(0x57e850) == 0:
                m.set_u32(0x4dd928, 0)
                m.set_u32(0x47fab0, 0xffffffff)
                m.set_u32(0x47fab8, m.u32(0x4dd920))
                m.call(0x441d70, site=0x4532a1)
    m.call(0x4253ce, site=0x4532a6)
    return None


def cases(random, runs):
    for _ in range(4 + runs // 4):
        count, player = random.randrange(0, 8), random.randrange(7)
        g = [['0x47fb68', 'i16', count], ['0x47fab0', 'i32', random.choice([-1, 0, 2])],
             ['0x4dd920', 'u32', random.choice([player, 0, random.randrange(7)])], ['0x4dd928', 'u32', 1],
             ['0x47fab8', 'u32', random.randrange(7)], ['0x57e850', 'u32', random.choice([0, 0, 1])]]
        for k in range(7):
            g.append([hex(PLAYERS + k * PLAYER_SIZE + 1), 'i8', random.choice([0, 0, 1, 2, -1, 3, 7, 5])])
        for k in random.sample(range(560), 12) + [0, 559]:
            g += [[hex(UNITS + k * UNIT_SIZE + 6), 'u8', random.choice([0, 1, 12, 200])],
                  [hex(UNITS + k * UNIT_SIZE + 8), 'i8', random.choice([player, player, -1, random.randrange(7)])]]
        for n in range(0, count + 2):
            t = TERRITORIES + n * TERRITORY_SIZE
            g += [[hex(t + 0x20), 'i8', random.choice([player, player, -1, random.randrange(7)])], [hex(t + 0x30), 'u16', random.randrange(500)]]
            for square in random.sample(range(36), random.randrange(4)):
                g.append([hex(t + 0x154 + square * 32), 'u32', random.getrandbits(31) | 1])
        yield {'arguments': {'player': player}, 'globals': g}
