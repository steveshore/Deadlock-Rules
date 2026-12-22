# Formula of 0x4155b6 ComputerPlayerDiplomaticTauntsSend, from
# rewrite\pseudocode\12_computer_players\0x4155b6_ComputerPlayerDiplomaticTauntsSend.md
# FirstGeneratorNext 0x440696 and DiplomacyMessageQueueAdd 0x42b204 run as their formula files.
# Stubbed on both sides (calls and arguments compared): the send routines 0x446924, 0x445617, 0x4455d8
# (answer 0) and the allocator 0x41f1a0 (a function stub handing out the fake-heap block 0x20200000;
# not reached here, kind -2 is never queued).
ADDRESS = 0x4155b6
KEEP = 40


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

TASK_FORCES = 0x4b6904
PLAYER_TYPE = 0x4ed50d
TERRITORY_COUNT = 0x47fb68
TERRITORIES = 0x4f241e           # territory n at TERRITORIES + 0x6ce x n
TERRITORY_SIZE = 0x6ce
LOCAL_PLAYER, HOST_PLAYER = 0x4dd920, 0x47fab8
WRITE_POSITION, READ_POSITION = 0x478eac, 0x478ea8
RING_FIRST = 0x4bf91c
BUILDING_SIZE = 0x20


def formula(m, player, chance):
    draw = m.call(0x440696, site=0x4155bf)                                   # FirstGeneratorNext
    if u32(draw) % 100 >= u32(chance):                                       # 0x4155c4-0x4155d0
        return None
    slot = 0                                                                 # 0x4155d6
    while True:                                                              # pass 1: task forces
        task_force = u32(player * 0x420 + slot * 0x84 + TASK_FORCES)         # 0x4155d8-0x4155e6
        kind = m.u32(task_force)
        if kind == 6 or kind == 3 or kind == 0xc:                            # 0x4155ec-0x4155f9
            destination = m.u32(u32(task_force + 0x10))
            if destination != 0:                                             # 0x4155fb-0x4155ff
                if m.i8(u32(destination + 0x20)) + 1 != 0:                   # 0x415601-0x415609
                    owner = m.i8(u32(destination + 0x20))                    # 0x41560b-0x41560e
                    owner_type = m.i8(u32((owner * 0x12f) * 2 + PLAYER_TYPE))   # 0x415612-0x415618
                    if owner_type < 3:                                       # 0x415620-0x415623
                        draw = m.call(0x440696, site=0x415625)               # FirstGeneratorNext
                        if u32(draw) % u32(chance) == 0:                     # 0x41562a-0x415631
                            territory_number = m.i16(u32(destination + 0x1a))            # 0x415633-0x41563e
                            recipients = u32(1 << (m.u8(u32(destination + 0x20)) & 31))  # 0x41563f-0x415650
                            m.call(0x42b204, player, recipients, -1, 7, territory_number, 0, 0,
                                   site=0x415652)                            # notice 7
                            return None                                      # 0x415657
        slot += 1                                                            # 0x41565c
        if not slot < 8:                                                     # 0x41565d-0x415660
            break
    territory = 0x4f2aec                                                     # 0x415666 (territory 1)
    while territory <= u32(TERRITORIES + m.i16(TERRITORY_COUNT) * TERRITORY_SIZE):   # 0x415705-0x41571a
        if m.i8(u32(territory + 0x20)) + 1 != 0:                             # 0x415670-0x415675
            territory_owner = m.i8(u32(territory + 0x20))                    # 0x41567b
            if player != territory_owner:                                    # 0x41567f-0x415681
                owner_type = m.i8(u32((m.i8(u32(territory + 0x20)) * 0x12f) * 2 + PLAYER_TYPE))   # 0x415683-0x41568d
                if owner_type < 3:                                           # 0x415695-0x415698
                    if m.i8(u32(territory + player + 0x66)) >= 3:            # 0x41569a-0x4156a2
                        draw = m.call(0x440696, site=0x4156a4)               # FirstGeneratorNext
                        if u32(draw) % u32(chance) == 0:                     # 0x4156a9-0x4156b0
                            square = 0                                       # 0x4156b2
                            while True:
                                if m.u32(u32(territory + (square << 5) + 0x154)) != 0:   # 0x4156b4-0x4156c1
                                    draw = m.call(0x440696, site=0x4156c3)   # FirstGeneratorNext
                                    if draw & 0xff & 7 == 0:                 # 0x4156c8-0x4156ca
                                        territory_number = m.i16(u32(territory + 0x1a))   # 0x4156cc-0x4156d2
                                        building = m.u32(u32(territory + (square << 5) + 0x154))   # 0x4156d3-0x4156d6
                                        building_type = m.i8(u32(building + 0x4))         # 0x4156dd-0x4156e1
                                        recipients = u32(1 << (m.u8(u32(territory + 0x20)) & 31))   # 0x4156e2-0x4156f0
                                        m.call(0x42b204, player, recipients, -1, 8, building_type, territory_number,
                                               0, site=0x4156f2)             # notice 8
                                        return None                          # 0x4156f7
                                square += 1                                  # 0x4156f9
                                if not square < 0x24:                        # 0x4156fa-0x4156fd
                                    break
        territory = u32(territory + TERRITORY_SIZE)                          # 0x4156ff
    return None


def case(random, player, chance, count, territories, task_forces, types):
    """territories: {n: (owner, seen levels list of 7, building squares {square: type})};
    task_forces: 8 entries, None or (kind, destination territory number or 0)."""
    c = {'arguments': {'player': player, 'chance': chance}, 'globals': [], 'records': {},
         'first_seed': random.getrandbits(32)}
    g = c['globals']
    g.append([TERRITORY_COUNT, 'i16', count])
    for p, t in enumerate(types):
        g.append([PLAYER_TYPE + 0x25e * p, 'i8', t])
    local = random.randrange(7)
    g.append([LOCAL_PLAYER, 'u32', local])
    g.append([HOST_PLAYER, 'u32', random.choice([local, random.randrange(7)])])
    write_entry = random.randrange(42)
    g.append([WRITE_POSITION, 'u32', RING_FIRST + 0x1c * write_entry])
    g.append([READ_POSITION, 'u32', RING_FIRST + 0x1c * random.choice([write_entry, write_entry, random.randrange(42)])])
    for n, (owner, seen, buildings) in sorted(territories.items()):
        base = TERRITORIES + TERRITORY_SIZE * n
        g.append([base + 0x20, 'i8', owner])
        g.append([base + 0x1a, 'i16', random.choice([n, random.randrange(-5, 400)])])
        for p, level in enumerate(seen):
            g.append([base + 0x66 + p, 'i8', level])
        for square, building_type in sorted(buildings.items()):
            name = 'building_%d_%d' % (n, square)
            c['records'][name] = {'size': BUILDING_SIZE, 'fields': [[0x4, 'i8', building_type]]}
            g.append([base + 0x154 + 32 * square, 'ptr', {'record': name}])
    for slot, task_force in enumerate(task_forces):
        if task_force is None:
            continue
        kind, destination = task_force
        base = TASK_FORCES + 0x420 * player + 0x84 * slot
        g.append([base, 'u32', kind])
        if destination:
            g.append([base + 0x10, 'ptr', TERRITORIES + TERRITORY_SIZE * destination])
    return c


def random_territories(random, count, player, building_chance=0.3):
    out = {}
    for n in range(1, count + 2):
        owner = random.choice([-1, player, random.randrange(7), random.randrange(7)])
        seen = [random.choice([0, 1, 2, 3, 4, -1]) for _ in range(7)]
        buildings = {}
        for square in range(36):
            if random.random() < building_chance:
                buildings[square] = random.randrange(-1, 40)
        out[n] = (owner, seen, buildings)
    return out


def cases(random, runs):
    humans = [1, 2, 3, 4, 1, 1, -1]
    for chance in (0, 1, 30, 99, 100, 101, 0xffffffff):
        c = case(random, 3, chance, 0, {}, [None] * 8, humans)
        c['note'] = 'chance %d, no task forces, no territories' % chance
        yield c
    # pass 1 edge cases
    for kind in (0, 1, 3, 6, 12, 13):
        c = case(random, 2, 1, 2, {1: (0, [3] * 7, {}), 2: (6, [3] * 7, {})}, [(kind, 1)] + [None] * 7, humans)
        c['note'] = 'chance 1, one task force of kind %d against a human territory' % kind
        yield c
    c = case(random, 2, 1, 2, {1: (-1, [3] * 7, {}), 2: (2, [3] * 7, {})}, [(3, 1), (6, 0), (12, 2)] + [None] * 5,
             humans)
    c['note'] = 'destinations: an unowned territory, none (0), a computer territory'
    yield c
    c = case(random, 2, 1, 1, {1: (35, [3] * 7, {})}, [(3, 1)] + [None] * 7, humans)
    c['note'] = 'owner 35 (type read past slot 6, 0): recipients bit 3'
    yield c
    c = case(random, 0, 1, 1, {1: (0, [3] * 7, {})}, [(3, 1)] + [None] * 7, [1] * 7)
    c['note'] = 'task force against its own territory (no owner test in pass 1)'
    yield c
    for chance in (2, 3, 8):
        c = case(random, 5, chance, 1, {1: (1, [3] * 7, {})}, [(6, 1)] * 8, humans)
        c['note'] = 'chance %d, eight task forces against one human territory' % chance
        yield c
    # pass 2 edge cases
    for level in (2, 3, 4, -1):
        c = case(random, 4, 1, 3, {1: (0, [level] * 7, {0: 5}), 2: (5, [level] * 7, {35: 7}),
                                   3: (4, [level] * 7, {10: 2})}, [None] * 8, humans)
        c['note'] = 'chance 1, seen level %d, buildings on squares 0 and 35' % level
        yield c
    c = case(random, 4, 1, 1, {1: (0, [3] * 7, {})}, [None] * 8, humans)
    c['note'] = 'a qualifying territory with no building: the roll passes, nothing queued'
    yield c
    c = case(random, 4, 1, 1, {1: (0, [3] * 7, {s: s for s in range(36)})}, [None] * 8, humans)
    c['note'] = 'all 36 squares with buildings'
    yield c
    c = case(random, 4, 1, 1, {1: (0, [3] * 7, {0: 1}), 2: (0, [3] * 7, {0: 1})}, [None] * 8, humans)
    c['note'] = 'territory count 1: territory 2 not visited'
    yield c
    c = case(random, 4, 1, 0, {1: (0, [3] * 7, {0: 1})}, [None] * 8, humans)
    c['note'] = 'territory count 0: no territory visited'
    yield c
    c = case(random, 4, 1, -1, {1: (0, [3] * 7, {0: 1})}, [None] * 8, humans)
    c['note'] = 'territory count -1: no territory visited'
    yield c
    c = case(random, 4, 1, 2, {1: (3, [3] * 7, {0: 1}), 2: (4, [3] * 7, {0: 1})}, [None] * 8, [1, 1, 1, 3, 1, 1, 1])
    c['note'] = 'a computer territory skipped, its own territory skipped'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        count = random.choice([random.randrange(0, 6), random.randrange(0, 25)])
        territories = random_territories(random, count, player, random.choice([0.0, 0.05, 0.3]))
        task_forces = [random.choice([None, (random.choice([3, 6, 12, 0, 1, 5]),
                                             random.choice([0] + list(territories)))]) for _ in range(8)]
        types = [random.choice([0, 1, 2, 3, 4, 5, 6, -1]) for _ in range(7)]
        chance = random.choice([1, 1, 2, 3, 20, 30, 40, 50, 70, 100, random.randrange(0, 200)])
        yield case(random, player, chance, count, territories, task_forces, types)
