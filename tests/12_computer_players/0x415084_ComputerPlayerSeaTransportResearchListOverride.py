# Formula of 0x415084 ComputerPlayerSeaTransportResearchListOverride, from
# rewrite\pseudocode\12_computer_players\0x415084_ComputerPlayerSeaTransportResearchListOverride.md
# No callees; nothing is stubbed. Units are small heap records (only + 0x7 is read).
ADDRESS = 0x415084
KEEP = 30
TASK_FORCES = 0x4b6904                  # 8 records of 0x84 bytes per player, player p's at 0x420 x p
SHOCKWAVE_KNOWN_BY = 0x498cd4           # i16, technology 6 known-by-player bits


def formula(m, player):
    records = TASK_FORCES                                                    # 0x41508e
    wants_transport = 0                                                      # 0x415093-0x415095
    force = 0                                                                # 0x415098
    while True:
        slot = 0                                                             # 0x41509a
        while True:
            if m.u16(u32(records + i32(player * 0x420) + 0x24 + force * 0x84 + slot * 2)) == 0xfffc:   # 0x41509c-0x4150b5
                wants_transport = 1                                          # 0x4150f1
                break                                                        # 0x4150f8
            unit = m.u32(u32(records + i32(player * 0x420) + 0x44 + force * 0x84 + slot * 4))
            if unit != 0 and m.i8(u32(unit + 0x7)) == 4:                     # 0x4150b7-0x4150ef
                wants_transport = 1                                          # 0x4150f1
                break                                                        # 0x4150f8
            slot = slot + 1                                                  # 0x4150fa
            if not slot < 16:                                                # 0x4150fb-0x4150fe
                break
        if wants_transport != 0:                                             # 0x415100-0x415104
            break
        force = force + 1                                                    # 0x415106
        if not force < 8:                                                    # 0x415107-0x41510a
            break
    if wants_transport != 0 and u32(1 << (player & 31)) & u32(m.i16(SHOCKWAVE_KNOWN_BY)) == 0:   # 0x41510c-0x41512b
        return 0x470c00
    return 0                                                                 # 0x41512d


def case(random, player, words, units, known_by):
    """words: {(force, slot): u16}; units: {(force, slot): class or None for a unit record}."""
    g = [[SHOCKWAVE_KNOWN_BY, 'i16', known_by]]
    records = {}
    base = TASK_FORCES + 0x420 * player
    for (force, slot), w in words.items():
        g.append([base + 0x84 * force + 0x24 + 2 * slot, 'u16', w])
    for k, ((force, slot), unit_class) in enumerate(units.items()):
        name = 'unit%d' % k
        records[name] = {'size': 0x10, 'fields': [[0x7, 'i8', unit_class]]}
        g.append([base + 0x84 * force + 0x44 + 4 * slot, 'ptr', {'record': name}])
    return {'arguments': {'player': player}, 'globals': g, 'records': records}


def cases(random, runs):
    c = case(random, 2, {}, {}, 0)
    c['note'] = 'no task forces: 0'
    yield c
    for known in (0, 1 << 2, 0x7f, -1):
        c = case(random, 2, {(3, 5): 0xfffc}, {}, known)
        c['note'] = 'slot word -4 (Sea Transport asked), Shockwave known-by bits 0x%x' % (known & 0xffff)
        yield c
    c = case(random, 6, {(7, 15): 0xfffc}, {}, 0)
    c['note'] = 'player 6, the last slot of the last task force asks'
    yield c
    c = case(random, 1, {}, {(0, 0): 4}, 0)
    c['note'] = 'a Sea Transport unit (class 4) in a slot'
    yield c
    c = case(random, 1, {}, {(0, 0): 3, (2, 9): 5, (4, 1): -4}, 0)
    c['note'] = 'units of classes 3, 5 and -4: no transport'
    yield c
    c = case(random, 1, {(1, 1): 0xfffb, (1, 2): 0x7ffc, (1, 3): 0xfffd}, {}, 0)
    c['note'] = 'slot words near -4: no transport'
    yield c
    c = case(random, 0, {(0, 0): 0xfffc}, {}, 1 << 1)
    c['note'] = 'player 0, only player 1 knows Shockwave'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        words = {(random.randrange(8), random.randrange(16)): random.choice([0xfffc, 0xfffb, 0, random.getrandbits(16)])
                 for _ in range(random.choice([0, 0, 1, 3]))}
        units = {(random.randrange(8), random.randrange(16)): random.choice([4, 3, 1, 0, -1, random.randrange(-128, 128)])
                 for _ in range(random.choice([0, 1, 4]))}
        known = random.choice([0, 0, 1 << player, random.getrandbits(16) - 0x8000])
        yield case(random, player, words, units, known)
