# Formula of 0x450a29 ComputerTaskForceAttackFallbackDestinationSet, from
# rewrite\pseudocode\12_computer_players\0x450a29_ComputerTaskForceAttackFallbackDestinationSet.md
# Its callees run as the exe's own code and as their formula files: 0x45009c, 0x45054e, 0x4500ff (and under
# it 0x41cec4, 0x41bf98, 0x41cf43, 0x45f34c). ComputerTaskForceFill 0x41c2f8 is stubbed on both sides, as in
# the 0x41cec4 file.
ADDRESS = 0x450a29
KEEP = 20
STUBS = {0x41c2f8: None}
TASK_FORCES = 0x4b6904
TERRITORIES = 0x4f241e
COUNT = 0x47fb68
CONTINENT_LEVELS = 0x4b8f90
UNITS = 0x56545e


def formula(m, task_force):
    destination = m.call(0x45009c, m.i16(task_force + 0x8), m.i16(task_force + 0xa), site=0x450a3b)   # 0x450a31-0x450a3b
    m.set_u32(task_force + 0x10, destination)                                # 0x450a40
    if destination == 0:                                                     # 0x450a43-0x450a45
        return
    transport_slot = -1                                                      # 0x450a4b
    if m.i32(u32(CONTINENT_LEVELS + m.i8(m.u32(task_force + 0x10) + 0x22) * 0x14e
                 + m.i16(task_force + 0xa) * 4)) < 6:                        # 0x450a4e-0x450a6a
        if m.call(0x45054e, m.i16(task_force + 0xa), site=0x450a73) == 0:    # 0x450a6c-0x450a78
            slot = 0                                                         # 0x450a7a
            while True:
                if m.i16(task_force + 0x24 + slot * 2) == 0 and transport_slot == -1:   # 0x450a7c-0x450a87
                    transport_slot = slot                                    # 0x450a89
                if m.i16(task_force + 0x24 + slot * 2) == -4:                # 0x450a8b-0x450a91
                    transport_slot = -1                                      # 0x450aa7
                    break                                                    # 0x450aaa
                member = m.u32(task_force + 0x44 + slot * 4)                 # 0x450a93-0x450a98
                if member != 0 and m.i8(member + 0x6) == 12:                 # 0x450a9a-0x450aa5
                    transport_slot = -1                                      # 0x450aa7
                    break                                                    # 0x450aaa
                slot = slot + 1                                              # 0x450aac
                if not slot < 16:                                            # 0x450aad-0x450ab0
                    break
            if transport_slot != -1:                                         # 0x450ab2-0x450ab5
                m.set_u16(task_force + 0x24 + transport_slot * 2, 0xfffc)    # 0x450ab7
    if m.i8(u32(m.u32(task_force + 0x10) + 0x66 + m.i16(task_force + 0xa))) >= 3:   # 0x450abe-0x450acd
        if m.i16(m.u32(task_force + 0x10) + 0x5f6) > 0:                      # 0x450acf-0x450ada
            m.call(0x4500ff, m.i16(task_force + 0xa), m.i16(task_force + 0x8), m.u32(task_force + 0x10),
                   site=0x450ae9)                                            # 0x450adc-0x450ae9


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def make_case(random, player, enemy, members, territories, levels, transports, weights):
    """members: [(slot, word, unit type or None)]; territories: {n: (owner, terrain, continent, seen by the
    player, defenses)}; levels: {continent: level of the player}; transports: unit table entries
    [(index, class, owner)]; weights: + 0xe of the player's 8 task forces (all other fields 0)."""
    fields = [[0x8, 'i16', enemy], [0xa, 'i16', player], [0x10, 'u32', random.getrandbits(32)]]
    records = {}
    for slot, word, unit_type in members:
        fields.append([0x24 + 2 * slot, 'i16', word])
        if unit_type is not None:
            name = 'unit%d' % slot
            records[name] = {'size': 0x5c, 'fields': [[0x6, 'i8', unit_type]]}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    g = [[COUNT, 'i16', 111]]
    for n, (owner, terrain, continent, seen, defenses) in territories.items():
        a = territory_address(n)
        g += [[a + 0x20, 'i8', owner], [a + 0x21, 'u8', terrain], [a + 0x22, 'i8', continent],
              [a + 0x66 + player, 'i8', seen], [a + 0x5f6, 'i16', defenses]]
    for continent, level in levels.items():
        g.append([CONTINENT_LEVELS + continent * 0x14e + player * 4, 'i32', level])
    for k, unit_class, owner in transports:
        g += [[UNITS + k * 0x5c + 7, 'i8', unit_class], [UNITS + k * 0x5c + 8, 'i8', owner]]
    for k, w in enumerate(weights):
        g.append([TASK_FORCES + player * 0x420 + k * 0x84 + 0xe, 'i16', w])
    return {'arguments': {'task_force': {'record': 'task_force'}},
            'records': dict([('task_force', {'size': 0x84, 'fields': fields})] + list(records.items())),
            'globals': g}


def cases(random, runs):
    t = {5: (4, 1, 2, 3, 2), 6: (4, 1, 3, 1, 0)}
    heavy = [95] * 8
    c = make_case(random, 1, 4, [], {}, {}, [], heavy)
    c['note'] = 'the enemy holds no land: destination 0'
    yield c
    c = make_case(random, 1, 4, [(0, 5, 1), (1, -1, None)], t, {2: 6}, [], heavy)
    c['note'] = 'level 6 on the destination\'s continent: no transport wanted; seen 3 with defenses: Soften request'
    yield c
    c = make_case(random, 1, 4, [(0, 5, 1), (1, -1, None)], t, {2: 2}, [], [95] * 4 + [10] + [95] * 3)
    c['note'] = 'no transport owned: slot 2 wants one (-4); a Soften task force made in slot 4'
    yield c
    c = make_case(random, 1, 4, [(0, 5, 1), (1, -4, None)], t, {2: 2}, [], heavy)
    c['note'] = 'a transport is already wanted'
    yield c
    c = make_case(random, 1, 4, [(3, 5, 12)], t, {2: 2}, [], heavy)
    c['note'] = 'a member is a Sea Transport (slot 3, after the empty slots 0 to 2)'
    yield c
    c = make_case(random, 1, 4, [(0, 5, 1)], t, {2: 2}, [(100, 4, 1)], heavy)
    c['note'] = 'the player owns a transport elsewhere'
    yield c
    c = make_case(random, 1, 4, [(s, 5, 1) for s in range(16)], t, {2: 2}, [], heavy)
    c['note'] = 'no empty slot'
    yield c
    for _ in range(runs):
        player, enemy = random.randrange(7), random.randrange(7)
        territories = {n: (random.choice([enemy, enemy, -1, random.randrange(7)]), random.choice([0, 1, 1, 2]),
                           random.randrange(4), random.randrange(5), random.choice([0, 0, 1, 3, -1]))
                       for n in random.sample(range(1, 112), random.randrange(0, 6))}
        members = []
        for s in random.sample(range(16), random.randrange(0, 10)):
            word = random.choice([random.randrange(1, 400), -random.randrange(1, 10), -4, 0])
            members.append((s, word, random.choice([1, 2, 12, 9]) if word > 0 or random.random() < 0.2 else None))
        yield make_case(random, player, enemy, members, territories, {cn: random.randrange(8) for cn in range(4)},
                        [(random.randrange(560), random.choice([4, 1]), random.randrange(7)) for _ in range(random.randrange(3))],
                        [random.choice([0, 50, 95, random.randrange(-5, 120)]) for _ in range(8)])
