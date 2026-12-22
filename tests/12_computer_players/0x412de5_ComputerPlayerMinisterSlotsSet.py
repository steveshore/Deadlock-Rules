# Formula of 0x412de5 ComputerPlayerMinisterSlotsSet, from
# rewrite\pseudocode\12_computer_players\0x412de5_ComputerPlayerMinisterSlotsSet.md
# The C runtime memset 0x45f34c runs as the exe's code and as its formula file. Nothing is stubbed.
ADDRESS = 0x412de5
KEEP = 30
PLAYERS = 0x4ed50c                      # player records, 0x25e bytes each
MINISTERS = 0x470b88                    # minister table, 16 bytes per id


def formula(m, player, minister_list, clear):
    player_record = u32(i32(player * 0x25e) + PLAYERS)                       # 0x412dec-0x412df9
    position = 0                                                             # 0x412dfc
    while True:
        slot = u32(position * 0x56 + player_record + 0x5a)                   # 0x412dfe-0x412e04
        minister = u32((m.u32(u32(minister_list + position * 8)) << 4) + MINISTERS)   # 0x412e07-0x412e10
        if clear != 0:                                                       # 0x412e16-0x412e1a
            m.call(0x45f34c, slot, 0, 0x56, site=0x412e21)                   # memset
        m.set_u8(slot + 0x1, m.u8(u32(minister_list + position * 8 + 0x4)))  # 0x412e29-0x412e30
        m.set_u8(slot + 0x0, position & 0xff)                                # 0x412e33-0x412e35
        m.set_u32(slot + 0x2, m.u32(u32(minister + 0x4)))                    # 0x412e37-0x412e3a
        m.set_u32(slot + 0x6, m.u32(u32(minister + 0x8)))                    # 0x412e3d-0x412e40
        m.set_u32(slot + 0xa, m.u32(u32(minister + 0xc)))                    # 0x412e43-0x412e46
        position = position + 1                                              # 0x412e49
        if not position < 6:                                                 # 0x412e4a-0x412e4d
            break
    return None


# the exe's own lists: Senator Bob 0x4707b4 and rich 0x4707e4, William the Cool 0x4708b0, war 0x4708e0, rich 0x470910
EXE_LISTS = (0x4707b4, 0x4707e4, 0x4708b0, 0x4708e0, 0x470910)


def case(random, player, minister_list, clear, entries=None, slot_bytes=False):
    c = {'arguments': {'player': player, 'list': minister_list, 'clear': clear}, 'globals': [], 'records': {}}
    if entries is not None:
        fields = []
        for k, (minister, weight) in enumerate(entries):
            fields += [[8 * k, 'u32', minister], [8 * k + 4, 'u32', weight]]
        c['records']['list'] = {'size': 48, 'fields': fields}
        c['arguments']['list'] = {'record': 'list'}
    if slot_bytes:
        base = PLAYERS + player * 0x25e + 0x5a
        c['globals'] += [[base + k, 'u8', random.getrandbits(8)] for k in range(0, 6 * 0x56, 3)]
    return c


def cases(random, runs):
    for minister_list in EXE_LISTS:
        for clear in (0, 1):
            c = case(random, 3, minister_list, clear, slot_bytes=True)
            c['note'] = 'the exe list 0x%x, clear %d' % (minister_list, clear)
            yield c
    c = case(random, 0, 0, 0, entries=[(5, 0x1ff), (0, 0), (1, 255), (2, 7), (3, 9), (4, 0x80)])
    c['note'] = 'player 0; weight 0x1ff: only the low byte'
    yield c
    c = case(random, 6, 0, -1, entries=[(0x0fffffff, 1), (6, 2), (7, 3), (0x10000000, 4), (2, 5), (1, 6)], slot_bytes=True)
    c['note'] = 'player 6, clear -1; large ids: the shift wraps (0x10000000 << 4 is 0)'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        if random.random() < 0.5:
            yield case(random, player, random.choice(EXE_LISTS), random.choice([0, 0, 1, random.getrandbits(32)]),
                       slot_bytes=random.random() < 0.5)
        else:
            entries = [(random.choice([random.randrange(6), random.randrange(40)]), random.getrandbits(random.choice([8, 32])))
                       for _ in range(6)]
            yield case(random, player, 0, random.choice([0, 1]), entries=entries, slot_bytes=random.random() < 0.5)
