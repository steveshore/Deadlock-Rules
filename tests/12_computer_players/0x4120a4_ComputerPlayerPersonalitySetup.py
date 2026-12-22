# Formula of 0x4120a4 ComputerPlayerPersonalitySetup, from
# rewrite\pseudocode\12_computer_players\0x4120a4_ComputerPlayerPersonalitySetup.md
# The five personality setup routines it calls through player + 0x46 (0x4115ba Senator Bob, 0x4117b0 William
# the Cool, 0x411c9d Psycho Psusie, 0x411ea8 Techademus, 0x411ce8 Spyder the Spoiler) are stubbed: they set the
# minister slots and the opening script (0x412de5, 0x417774) and draw; both sides log the call and answer 0.
# Types above 7 are not among the cases: the table has no bound, and type 8 would call 0x417f4b, which is
# not a setup routine.
# The C runtime memset 0x45f34c runs as the exe's own code; the formula writes its bytes directly.
ADDRESS = 0x4120a4
KEEP = 30
STUBS = {0x4115ba: 0, 0x4117b0: 0, 0x411c9d: 0, 0x411ea8: 0, 0x411ce8: 0}
PLAYERS = 0x4ed50c                      # player records, 0x25e bytes each
PERSONALITIES = 0x470ac8                # 24 bytes per type
POWER_SHARE_WAITING_MINISTER = 0x4b53bc


def memset(m, address, value, count):
    """The C runtime memset 0x45f34c: count bytes of value from address."""
    for k in range(count):
        m.set_u8(u32(address + k), value)


def formula(m, player):
    player_number = player                                           # 0x4120a9
    p = u32(PLAYERS + player_number * 0x25e)                         # 0x4120ac-0x4120b2
    if m.i8(p + 0x1) >= 3:                                           # 0x4120b8-0x4120bf
        personality = u32(PERSONALITIES + m.i8(p + 0x1) * 24)        # 0x4120c5-0x4120cf
        m.set_u32(p + 0x42, m.u32(personality + 0x0))                # 0x4120d5-0x4120d7
        m.set_u32(p + 0x46, m.u32(personality + 0x4))                # 0x4120da-0x4120dd
        m.set_u32(p + 0x4a, m.u32(personality + 0x8))                # 0x4120e0-0x4120e3
        m.set_u32(p + 0x4e, m.u32(personality + 0xc))                # 0x4120e6-0x4120e9
        m.set_u32(p + 0x52, m.u32(personality + 0x10))               # 0x4120ec-0x4120ef
        m.set_u32(p + 0x56, m.u32(personality + 0x14))               # 0x4120f2-0x4120f5
        memset(m, p + 0x5a, 0, 0x204)                                # 0x4120f8-0x412108
        slot_index = 0                                               # 0x41210b
        while True:
            slot = p + 0x5a + slot_index * 0x56
            m.set_u8(slot + 0x0, slot_index & 0xff)                  # 0x41210d-0x412110
            m.set_u32(slot + 0x2, 0x4121f9)                          # 0x412114-0x412117
            m.set_u32(slot + 0x6, 0x4121f9)                          # 0x41211f-0x412122
            m.set_u32(slot + 0xa, 0x4121f9)                          # 0x41212a-0x41212d
            slot_index += 1                                          # 0x412135
            if not slot_index < 6:                                   # 0x412136-0x412139
                break
        m.set_u32(POWER_SHARE_WAITING_MINISTER, 0xffffffff)          # 0x41213b
        m.call(m.u32(p + 0x46), player_number, site=0x412146)        # the personality's setup routine
    return None


def case(random, player, kind, fill=True):
    p = PLAYERS + player * 0x25e
    g = [[p + 0x1, 'i8', kind]]
    if fill:
        g.append([p + 0x42, 'bytes', ''.join('%02x' % random.randrange(256) for _ in range(0x25e - 0x42))])
        g.append([POWER_SHARE_WAITING_MINISTER, 'i32', random.randrange(-1, 6)])
    return {'arguments': {'player': player}, 'globals': g}


def cases(random, runs):
    for kind in (3, 4, 5, 6, 7):
        for player in (0, 6):
            c = case(random, player, kind)
            c['note'] = 'player %d, type %d, over random bytes' % (player, kind)
            yield c
    for kind in (-128, -1, 0, 1, 2):
        c = case(random, 2, kind)
        c['note'] = 'type %d: not a computer, nothing done' % kind
        yield c
    c = case(random, 4, 5, fill=False)
    c['note'] = 'type 5 over the exe initial bytes'
    yield c
    for _ in range(runs):
        yield case(random, random.randrange(7), random.choice([3, 4, 5, 6, 7, 3, 4, 5, 6, 7, random.randrange(-128, 3)]),
                   fill=random.random() < 0.7)
