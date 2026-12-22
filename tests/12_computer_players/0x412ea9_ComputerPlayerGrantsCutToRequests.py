# Formula of 0x412ea9 ComputerPlayerGrantsCutToRequests, from
# rewrite\pseudocode\12_computer_players\0x412ea9_ComputerPlayerGrantsCutToRequests.md
# No callees.
ADDRESS = 0x412ea9
KEEP = 30
PLAYER_RECORD_0X42 = 0x4ed54e           # player record + 0x42 (records of 0x25e bytes from 0x4ed50c)


def formula(m, player):
    record_0x42 = u32(i32(player * 0x25e) + PLAYER_RECORD_0X42)              # 0x412eae-0x412eb5
    slot_index = 0                                                           # 0x412ebb
    while True:
        slot = u32(slot_index * 0x56 + record_0x42 + 0x18)                   # 0x412ebd-0x412ec2
        word = 0                                                             # 0x412ec5
        while True:
            grant = m.i16(u32(slot + 0xe + word * 2))                        # 0x412ec7
            if grant > m.i16(u32(slot + 0x26 + word * 2)):                   # 0x412ecc-0x412ed1
                m.set_u16(u32(slot + 0xe + word * 2), m.u16(u32(slot + 0x26 + word * 2)))   # 0x412ed3-0x412ed8
            word = word + 1                                                  # 0x412edd
            if not word < 12:                                                # 0x412ede-0x412ee1
                break
        slot_index = slot_index + 1                                          # 0x412ee3
        if not slot_index < 6:                                               # 0x412ee4-0x412ee7
            break
    return None


def case(player, grants, requests):
    """grants, requests: 6 lists of 12 signed words"""
    g = []
    for s in range(6):
        slot = PLAYER_RECORD_0X42 + player * 0x25e + 0x18 + s * 0x56
        for w in range(12):
            g += [[slot + 0xe + 2 * w, 'i16', grants[s][w]], [slot + 0x26 + 2 * w, 'i16', requests[s][w]]]
    return {'arguments': {'player': player}, 'globals': g}


def cases(random, runs):
    zero = [[0] * 12 for _ in range(6)]
    c = case(3, zero, zero)
    c['note'] = 'all 0: nothing cut'
    yield c
    c = case(3, [[100] * 12 for _ in range(6)], [[50] * 12 for _ in range(6)])
    c['note'] = 'every grant above its request: all cut to 50'
    yield c
    c = case(3, [[50] * 12 for _ in range(6)], [[50] * 12 for _ in range(6)])
    c['note'] = 'grants equal to the requests: kept'
    yield c
    c = case(0, [[10] * 12 for _ in range(6)], [[-5] * 12 for _ in range(6)])
    c['note'] = 'negative requests: the grants cut to -5 (signed compare)'
    yield c
    c = case(6, [[-32768, 32767] * 6 for _ in range(6)], [[32767, -32768] * 6 for _ in range(6)])
    c['note'] = 'the word limits: 32767 cut to -32768, -32768 kept'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        grants = [[random.choice([0, random.randrange(-50, 500), random.randrange(-32768, 32768)]) for _ in range(12)]
                  for _ in range(6)]
        requests = [[random.choice([0, g, random.randrange(-50, 500), random.randrange(-32768, 32768)]) for g in row]
                    for row in grants]
        yield case(player, grants, requests)
