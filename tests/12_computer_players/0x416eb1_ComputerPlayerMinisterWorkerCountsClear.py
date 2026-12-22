# Formula of 0x416eb1 ComputerPlayerMinisterWorkerCountsClear, from
# rewrite\pseudocode\12_computer_players\0x416eb1_ComputerPlayerMinisterWorkerCountsClear.md
# (written in session 180 lot C as a callee of 0x412aa2 ComputerPlayerBudgetAllocate)
ADDRESS = 0x416eb1
KEEP = 20
SLOTS = 0x4ed566


def formula(m, player):
    for slot in range(6):                                                    # 0x416eb8, 0x416ed2-0x416ed5
        slot_record = u32(i32(player * 0x25e) + i32(slot * 0x56) + SLOTS)    # 0x416eba-0x416ec5
        m.set_u16(slot_record + 0x42, 0)                                     # 0x416ecb
    return None


def cases(random, runs):
    for player in (0, 6):
        yield {'arguments': {'player': player}, 'note': 'player %d' % player,
               'globals': [[SLOTS + 0x25e * player + 0x56 * s + 0x42, 'u16', 0xffff] for s in range(6)]}
    yield {'arguments': {'player': -1}, 'note': 'player -1: the record before player 0 (signed product)'}
    for _ in range(runs):
        player = random.randrange(7)
        yield {'arguments': {'player': player},
               'globals': [[SLOTS + 0x25e * player + 0x56 * s + 0x42, 'u16', random.getrandbits(16)] for s in range(6)]}
