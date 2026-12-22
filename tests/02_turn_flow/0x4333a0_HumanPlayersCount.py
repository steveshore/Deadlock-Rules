# Formula of 0x4333a0 HumanPlayersCount, from
# rewrite\pseudocode\02_turn_flow\0x4333a0_HumanPlayersCount.md
ADDRESS = 0x4333a0
KEEP = 30


def formula(m):
    humans = 0
    for slot in range(max(0, m.i32(0x47fb48))):                              # 0x4333cb-0x4333d1
        kind = m.i8(0x4ed50c + slot * 0x25e + 1)
        if kind != 0 and kind < 3:                                           # 0x4333b2-0x4333c7
            humans += 1
    return humans


def cases(random, runs):
    for k in range(4 + runs // 4):
        yield {'globals': [['0x47fb48', 'i32', [0, -1, 1, 7][k] if k < 4 else random.randrange(1, 8)]]
               + [[hex(0x4ed50c + s * 0x25e + 1), 'i8', random.choice([0, 1, 2, 3, 4, 7, -1, -128, 127])] for s in range(7)]}
