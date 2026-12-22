# Formula of 0x41bf98 ComputerTaskForceSlotOfLowestWeightClaim, from
# rewrite\pseudocode\12_computer_players\0x41bf98_ComputerTaskForceSlotOfLowestWeightClaim.md
# ComputerTaskForceEnd 0x41cf43 runs as the exe's own code and as its formula file.
ADDRESS = 0x41bf98
KEEP = 30
TASK_FORCES = 0x4b6904          # 7 players x 8 records of 0x84 bytes
UNIT_SIZE = 0x38


def formula(m, player, weight):
    lowest_weight = i32(weight + 1)                                          # 0x41bfa1-0x41bfa4
    chosen_slot = -1                                                         # 0x41bfa5
    slot = 0                                                                 # 0x41bfa8
    while True:
        place = u32(0x4b6912 + player * 0x420 + slot * 0x84)
        slot_weight = m.i16(place)                                           # 0x41bfaa-0x41bfbe
        if lowest_weight > slot_weight:                                      # 0x41bfc2-0x41bfc4
            lowest_weight = m.i16(place)                                     # 0x41bfc6-0x41bfda
            chosen_slot = slot                                               # 0x41bfde
        slot += 1                                                            # 0x41bfe0
        if not slot < 8:                                                     # 0x41bfe1-0x41bfe4
            break
    if chosen_slot != -1:                                                    # 0x41bfe6-0x41bfe9
        m.call(0x41cf43, u32(TASK_FORCES + player * 0x420 + chosen_slot * 0x84), site=0x41c000)
    return chosen_slot                                                       # 0x41c005


def case(random, player, weight, slot_weights, members=2):
    """slot_weights: the 8 weights of the player's task-force records; each record gets a kind and
    `members` member pointers to unit records, so the ending of the chosen record shows."""
    globals_, records = [], {}
    for slot, slot_weight in enumerate(slot_weights):
        base = TASK_FORCES + player * 0x420 + slot * 0x84
        globals_.append([base + 0x0, 'u32', random.randrange(1, 15)])
        globals_.append([base + 0xe, 'i16', slot_weight])
        for k in range(members):
            name = 'unit%d_%d' % (slot, k)
            records[name] = {'size': UNIT_SIZE, 'fields': [[0x36, 'u16', slot + 1]]}
            globals_.append([base + 0x44 + 4 * random.randrange(16), 'ptr', {'record': name}])
    return {'arguments': {'player': player, 'weight': weight}, 'globals': globals_, 'records': records}


def cases(random, runs):
    for player in (0, 6):
        c = case(random, player, 0, [0] * 8)
        c['note'] = 'player %d: every slot weight 0, weight 0: the first slot' % player
        yield c
    c = case(random, 3, 5, [9, 8, 7, 6, 6, 9, 9, 9])
    c['note'] = 'every slot above the weight: -1, nothing ends'
    yield c
    c = case(random, 3, 6, [9, 8, 7, 6, 6, 9, 9, 9])
    c['note'] = 'two slots equal to the weight: the first of equals'
    yield c
    c = case(random, 2, 100, [50, 40, 30, 20, 10, 20, 30, 10])
    c['note'] = 'lowest twice (slots 4 and 7): slot 4'
    yield c
    c = case(random, 2, 100, [50, 40, 30, 20, 10, 20, 30, -32768])
    c['note'] = 'the last slot at -32768'
    yield c
    c = case(random, 1, 0x7fffffff, [0] * 8)
    c['note'] = 'weight 0x7fffffff: weight + 1 wraps to -0x80000000, no slot'
    yield c
    c = case(random, 1, -32769, [-32768] * 8)
    c['note'] = 'weight below every 16-bit weight'
    yield c
    c = case(random, 5, 32767, [32767] * 8)
    c['note'] = 'all at 32767, weight 32767'
    yield c
    c = case(random, 4, 1, [1, 2, 3, 4, 5, 6, 7, 8], members=0)
    c['note'] = 'records with no members'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        pick = random.random()
        if pick < 0.5:
            weights = [random.randrange(0, 12) for _ in range(8)]
            weight = random.randrange(-1, 14)
        else:
            weights = [sx16(random.getrandbits(16)) for _ in range(8)]
            weight = random.choice([sx16(random.getrandbits(16)), i32(random.getrandbits(32))])
        yield case(random, player, weight, weights, members=random.randrange(4))
