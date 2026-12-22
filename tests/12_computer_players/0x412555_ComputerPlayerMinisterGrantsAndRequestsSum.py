# Formula of 0x412555 ComputerPlayerMinisterGrantsAndRequestsSum, from
# rewrite\pseudocode\12_computer_players\0x412555_ComputerPlayerMinisterGrantsAndRequestsSum.md
# (written in session 180 lot C as a callee of 0x412aa2 ComputerPlayerBudgetAllocate)
# Callee run as its formula file: the memset 0x45f34c. The two totals are heap records here; a calling formula
# passes scratch addresses for its stack arrays.
ADDRESS = 0x412555
KEEP = 20
SLOTS = 0x4ed566                        # player records + 0x5a: minister slots (0x56 bytes each)


def formula(m, player, granted_totals, requested_totals):
    m.call(0x45f34c, granted_totals, 0, 0x30, site=0x412566)                 # 0x412561-0x41256b
    m.call(0x45f34c, requested_totals, 0, 0x30, site=0x412573)               # 0x41256e-0x412578
    for minister in range(6):                                                # 0x41257b-0x41257d, 0x4125ae-0x4125b2
        slot = u32(SLOTS + i32(player * 0x25e) + i32(minister * 0x56))       # 0x412580-0x41258d
        for amount in range(12):                                             # 0x412593, 0x4125a6-0x4125a9
            g = u32(granted_totals + amount * 4)
            m.set_u32(g, u32(m.i32(g) + m.i16(slot + 0xe + amount * 2)))     # 0x412595-0x41259a
            r = u32(requested_totals + amount * 4)
            m.set_u32(r, u32(m.i32(r) + m.i16(slot + 0x26 + amount * 2)))    # 0x41259d-0x4125a2
    return None


def case(player, grants, requests):
    g = []
    for s in range(6):
        base = SLOTS + 0x25e * player + 0x56 * s
        g += [[base + 0xe + 2 * k, 'i16', v] for k, v in enumerate(grants[s])]
        g += [[base + 0x26 + 2 * k, 'i16', v] for k, v in enumerate(requests[s])]
    return {'arguments': {'player': player, 'granted_totals': {'record': 'granted'}, 'requested_totals': {'record': 'requested'}},
            'globals': g,
            'records': {'granted': {'size': 0x30, 'fields': [[0, 'u32', [0x11111111] * 12, 4]]},
                        'requested': {'size': 0x30, 'fields': [[0, 'u32', [0x22222222] * 12, 4]]}}}


def cases(random, runs):
    c = case(0, [[0] * 12] * 6, [[0] * 12] * 6)
    c['note'] = 'all zero: the totals cleared'
    yield c
    c = case(6, [[-32768] * 12] * 6, [[32767] * 12] * 6)
    c['note'] = 'the 16-bit limits, sign-extended'
    yield c
    c = case(3, [[k + 10 * s for k in range(12)] for s in range(6)], [[-k for k in range(12)]] * 6)
    c['note'] = 'player 3, each amount distinct'
    yield c
    for _ in range(runs):
        yield case(random.randrange(7), [[random.choice([0, 5, 100, random.randrange(-32768, 32768)]) for _ in range(12)] for _ in range(6)],
                   [[random.choice([0, 5, 100, random.randrange(-32768, 32768)]) for _ in range(12)] for _ in range(6)])
