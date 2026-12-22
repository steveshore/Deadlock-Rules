# Formula of 0x412795 ComputerPlayerPowerShareDistribute, from
# rewrite\pseudocode\12_computer_players\0x412795_ComputerPlayerPowerShareDistribute.md
# No callees. The cases set the six minister slots of the player (weight + 0x1, upkeep grant + 0x24, upkeep request
# + 0x3c, power share + 0x3e), the player's six power-share counters and the pending winner.
ADDRESS = 0x412795
KEEP = 40
PENDING_WINNER = 0x4b53bc               # i32
COUNTERS = 0x4b5368                     # i16, 6 per player (player x 12 + slot x 2)
SLOTS = 0x4ed566                        # player records + 0x5a: minister slots (0x56 bytes each)


def trunc16(x):
    return x & 0xffff


def formula(m, player, spare_power):
    m.set_u32(PENDING_WINNER, u32(-1))                                       # 0x4127a1
    if spare_power <= 0:                                                     # 0x4127ab-0x4127af
        return None
    keep_sharing = 0                                                         # 0x4127b5
    if m.i32(PENDING_WINNER) != -1:                                          # 0x4127b7-0x4127be (never true)
        keep_sharing = 1                                                     # 0x4127c0-0x4127c5
    else:
        slot_index = 0                                                       # 0x4127c7
        while True:
            slot = u32(i32(player * 0x25e) + i32(slot_index * 0x56) + SLOTS)  # 0x4127c9-0x4127d4
            weight = m.i8(slot + 0x1)                                        # 0x4127da-0x4127de
            if weight > 1 and m.i16(slot + 0x24) + m.i16(slot + 0x3e) < m.i16(slot + 0x3c):   # 0x4127e1-0x4127f7
                keep_sharing = 1                                             # 0x4127f9
                break                                                        # 0x4127fe
            slot_index = slot_index + 1                                      # 0x412800
            if not slot_index < 6:                                           # 0x412801-0x412804
                break
    if keep_sharing == 0:                                                    # 0x412806-0x412808
        return None
    while True:
        best_counter = 0                                                     # 0x41280e-0x412810
        winner = -1                                                          # 0x412813
        if m.i32(PENDING_WINNER) != -1:                                      # 0x41281a-0x412821 (never true)
            winner = m.i32(PENDING_WINNER)                                   # 0x412823-0x41282b
        else:
            keep_sharing = 0                                                 # 0x412830
            slot_index = 0                                                   # 0x412832
            while True:
                slot = u32(i32(player * 0x25e) + i32(slot_index * 0x56) + SLOTS)   # 0x412834-0x41283f
                weight = m.i8(slot + 0x1)                                    # 0x412845-0x412849
                if m.i16(slot + 0x24) + m.i16(slot + 0x3e) < m.i16(slot + 0x3c):   # 0x41284c-0x41285c
                    keep_sharing = 1                                         # 0x41285e
                    one = 1                                                  # 0x412863
                    step = trunc16(weight) if one <= weight else trunc16(one)   # 0x41286a-0x41287a
                    counters = u32(i32(player * 12) + COUNTERS)              # 0x41287d-0x412880
                    place = u32(counters + slot_index * 2)
                    m.set_u16(place, trunc16(m.i16(place) + step))           # 0x412887
                    if m.i16(place) >= 100 and m.i16(place) > best_counter:  # 0x41288b-0x4128ad
                        best_counter = m.i16(place)                          # 0x4128af-0x4128bd
                        winner = slot_index                                  # 0x4128c0
                slot_index = slot_index + 1                                  # 0x4128c3
                if not slot_index < 6:                                       # 0x4128c4-0x4128c7
                    break
        if winner != -1:                                                     # 0x4128cd-0x4128d1
            winner_slot = u32(i32(player * 0x25e) + i32(winner * 0x56) + SLOTS)   # 0x4128d3-0x4128df
            shortfall = m.i16(winner_slot + 0x3c) - (m.i16(winner_slot + 0x24) + m.i16(winner_slot + 0x3e))   # 0x4128e5-0x4128f5
            if shortfall <= spare_power:                                     # 0x4128f7-0x4128fa
                place = u32(COUNTERS + i32(player * 12) + winner * 2)
                m.set_u16(place, trunc16(m.i16(place) - 100))                # 0x4128fc-0x412909
                spare_power = i32(spare_power - shortfall)                   # 0x41290e
                m.set_u16(winner_slot + 0x3e, trunc16(m.i16(winner_slot + 0x3e) + shortfall))   # 0x412911
                if spare_power <= 0:                                         # 0x412915-0x41291b
                    keep_sharing = 0
                m.set_u32(PENDING_WINNER, u32(-1))                           # 0x41291d-0x412927
            else:
                m.set_u32(PENDING_WINNER, u32(winner))                       # 0x412929-0x41292c
                keep_sharing = 0                                             # 0x412931
        if keep_sharing == 0:                                                # 0x412933-0x412935
            break
    return None


# ---------------------------------------------------------------- cases

def case(random, player, spare, slots, counters, pending=None):
    """slots: 6 x (weight, grant, request, share); counters: 6 values."""
    g = [[PENDING_WINNER, 'i32', pending if pending is not None else random.choice([-1, 0, 3, 5])]]
    for k, (weight, grant, request, share) in enumerate(slots):
        base = SLOTS + 0x25e * player + 0x56 * k
        g += [[base + 0x1, 'i8', weight], [base + 0x24, 'i16', grant], [base + 0x3c, 'i16', request],
              [base + 0x3e, 'i16', share]]
    g += [[COUNTERS + 12 * player + 2 * k, 'i16', v] for k, v in enumerate(counters)]
    return {'arguments': {'player': player, 'spare_power': spare}, 'globals': g}


def random_slots(random):
    out = []
    for _ in range(6):
        weight = random.choice([0, 1, 2, 5, 10, 30, -1, random.randrange(-128, 128)])
        request = random.choice([0, 10, 50, 200, random.randrange(0, 1000)])
        grant = random.choice([0, request // 2, request, random.randrange(0, 1000)])
        share = random.choice([0, 0, random.randrange(0, 100)])
        out.append((weight, grant, request, share))
    return out


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    short = [(5, 10, 50, 0)] * 6
    full = [(5, 50, 50, 0)] * 6
    zero = [0] * 6
    yield noted(case(random, 2, 0, short, zero), 'spare power 0: only the pending winner set to -1')
    yield noted(case(random, 2, -5, short, zero), 'spare power negative: nothing shared')
    yield noted(case(random, 2, 100, full, zero), 'no minister short: nothing shared')
    yield noted(case(random, 2, 100, [(1, 10, 50, 0)] * 6, zero),
                'every short minister has weight 1: the start test needs a weight above 1')
    yield noted(case(random, 2, 100, [(1, 10, 50, 0)] * 5 + [(2, 10, 50, 0)], zero),
                'one short minister of weight 2 starts it; weights 1 step by 1')
    yield noted(case(random, 0, 1000, short, zero), 'all short by 40, spare 1000: rounds until each is covered')
    yield noted(case(random, 0, 100, short, zero), 'all short by 40, spare 100: two covered, the third stops sharing')
    yield noted(case(random, 6, 40, short, zero), 'spare exactly one shortfall: covered, spare 0, stops')
    yield noted(case(random, 6, 39, short, zero), 'spare one less than the shortfall: the winner stays pending')
    yield noted(case(random, 1, 500, [(5, 10, 50, 0), (5, 10, 50, 0), (5, 0, 0, 0), (5, 0, 0, 0), (5, 0, 0, 0), (5, 0, 0, 0)],
                     [99, 99, 0, 0, 0, 0]), 'tie at 104: the earlier slot wins')
    yield noted(case(random, 1, 500, [(5, 10, 50, 0), (5, 10, 50, 0), (5, 0, 0, 0), (5, 0, 0, 0), (5, 0, 0, 0), (5, 0, 0, 0)],
                     [90, 99, 0, 0, 0, 0]), 'the higher counter wins')
    yield noted(case(random, 3, 300, [(-5, 10, 50, 0), (0, 10, 50, 0), (40, 10, 50, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)],
                     zero), 'weights -5 and 0 step by 1; weight 40 wins first')
    yield noted(case(random, 3, 300, [(5, 10, 50, 0)] + [(0, 0, 0, 0)] * 5, [32760, 0, 0, 0, 0, 0]),
                'a counter at 32760 wraps negative and climbs back to 100')
    yield noted(case(random, 3, 300, [(5, 10, 50, 0)] + [(0, 0, 0, 0)] * 5, [-32768, 0, 0, 0, 0, 0]),
                'a counter at -32768: many rounds to reach 100')
    yield noted(case(random, 4, 0x7fffffff, [(30, -32768, 32767, 0)] + [(0, 0, 0, 0)] * 5, zero),
                'shortfall 65535 (grant -32768, request 32767): the share wraps to 16 bits')
    yield noted(case(random, 4, 70000, [(30, 0, 32767, 32767)] + [(3, 0, 10, 0)] * 5, zero),
                'grant plus share 32767 is not below the request 32767')
    yield noted(case(random, 5, 200, [(127, 0, 100, 0), (-128, 0, 100, 0)] + [(0, 5, 5, 5)] * 4, [100, 100, 0, 0, 0, 0]),
                'weights 127 and -128; counters start at 100')
    for pending in (-1, 0, 5, 0x7fffffff):
        yield noted(case(random, 5, 150, short, zero, pending=pending), 'pending winner %d at entry: set to -1' % pending)
    for _ in range(runs):
        player = random.randrange(7)
        spare = random.choice([0, 1, 50, 200, 1000, random.randrange(-100, 5000), i32(random.getrandbits(32))])
        counters = [random.choice([0, 0, 50, 99, 100, random.randrange(-200, 300), sx16(random.getrandbits(16))])
                    for _ in range(6)]
        yield case(random, player, spare, random_slots(random), counters)
