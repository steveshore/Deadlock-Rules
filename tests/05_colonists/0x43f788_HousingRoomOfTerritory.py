# Formula of 0x43f788 HousingRoomOfTerritory, from
# rewrite\pseudocode\05_colonists\0x43f788_HousingRoomOfTerritory.md
ADDRESS = 0x43f788
KEEP = 40
PLAYER_RACE = 0x4ed50e                  # i8, player records of 0x25e bytes + 2
RACE_HOUSING = 0x4b86fc                 # i16, race table row 18 housing %, word per race
TERRITORY_SIZE = 0x154 + 36 * 32


def formula(m, territory):
    finished_room = 0                                                # 0x43f793
    unfinished_room = 0                                              # 0x43f795
    square = 0                                                       # 0x43f797
    while True:
        building = m.u32(territory + 0x154 + square * 32)            # 0x43f799-0x43f79e
        if building != 0:                                            # 0x43f7a5-0x43f7a7
            if (m.u8(building + 2) & 2) != 0 and m.u16(building + 0x14) == 0:     # 0x43f7a9-0x43f7b4
                kind = m.u8(building + 4)                            # 0x43f7b6
                if kind == 1:                                        # 0x43f7b9-0x43f7bb
                    finished_room = finished_room + 500              # 0x43f7c7-0x43f7cd
                elif kind == 2:                                      # 0x43f7bd-0x43f7bf
                    finished_room = finished_room + 1000             # 0x43f7cf-0x43f7d5
                elif kind == 3:                                      # 0x43f7c1-0x43f7c3
                    finished_room = finished_room + 1500             # 0x43f7d7-0x43f7dd
            else:
                if m.i8(building + 5) == 13:                         # 0x43f7df-0x43f7e8
                    unfinished_room = unfinished_room + 400
        square = square + 1                                          # 0x43f7ee
        if not square < 36:                                          # 0x43f7ef-0x43f7f2
            break
    if m.i8(territory + 0x20) != -1:                                 # 0x43f7f4-0x43f7f9
        race = m.i8(PLAYER_RACE + m.i8(territory + 0x20) * 0x25e)    # 0x43f7fb-0x43f805
        factor = m.i16(RACE_HOUSING + race * 2)                      # 0x43f80d
        finished_room = quotient(i32(factor * finished_room), 100)   # 0x43f815-0x43f81f
    room = i32(unfinished_room + finished_room)                      # 0x43f821-0x43f823
    limit = 5000                                                     # 0x43f826
    return room if limit >= room else limit                          # 0x43f82d-0x43f83d


def case(random, owner, race, factor, buildings):
    """buildings: {square: (flags, type, family, labor_left)}."""
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': [[0x20, 'i8', owner]]}}
    for square, (flags, kind, family, labor) in sorted(buildings.items()):
        name = 'building%d' % square
        records[name] = {'size': 0x20, 'fields': [[2, 'u8', flags], [4, 'u8', kind], [5, 'i8', family],
                                                  [0x14, 'u16', labor]]}
        records['territory']['fields'].append([0x154 + square * 32, 'ptr', {'record': name}])
    g = []
    if owner != -1:
        g = [[PLAYER_RACE + owner * 0x25e, 'i8', race], [RACE_HOUSING + race * 2, 'i16', factor]]
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records, 'globals': g,
            'second_seed': random.getrandbits(64)}


def random_building(random):
    return (random.choice([0, 2, 3, 0xff, random.randrange(256)]), random.choice([1, 2, 3, 1, 2, 3, random.randrange(256)]),
            random.choice([13, 13, random.randrange(-128, 128)]), random.choice([0, 0, 1, random.randrange(65536)]))


def cases(random, runs):
    c = case(random, -1, 0, 100, {})
    c['note'] = 'no owner, no building'
    yield c
    c = case(random, 2, 1, 100, {})
    c['note'] = 'owner, no building'
    yield c
    for kind in (0, 1, 2, 3, 4, 0x81):
        c = case(random, 1, 2, 100, {5: (2, kind, 13, 0)})
        c['note'] = 'one finished building of type %d' % kind
        yield c
    for flags, labor in ((0, 0), (2, 1), (0, 1), (0xfd, 0), (2, 0x8000)):
        c = case(random, 1, 2, 100, {0: (flags, 1, 13, labor), 35: (flags, 3, 12, labor)})
        c['note'] = 'unfinished: flags 0x%x, labor left %d; families 13 and 12' % (flags, labor)
        yield c
    for factor in (0, 50, 100, 150, -100, 32767, -32768):
        c = case(random, 3, 4, factor, {k: (2, 3, 0, 0) for k in range(36)})
        c['note'] = 'housing factor %d, 36 Luxury Housing' % factor
        yield c
    c = case(random, -1, 0, 0, {k: (2, 3, 0, 0) for k in range(36)})
    c['note'] = 'no owner, 36 Luxury Housing: the factor is not applied, room capped at 5000'
    yield c
    for count in (12, 13):
        c = case(random, -1, 0, 0, {k: (0, 1, 13, 5) for k in range(count)})
        c['note'] = '%d unfinished housing (400 each), around the 5000 cap' % count
        yield c
    c = case(random, 0, 0, 100, {k: (2, 1, 13, 0) for k in range(10)})
    c['note'] = 'ten Housing, room exactly 5000'
    yield c
    for _ in range(runs):
        owner = random.choice([-1, random.randrange(0, 7), random.randrange(0, 7)])
        race = random.randrange(0, 7)
        factor = random.choice([100, 150, 50, random.randrange(-200, 400)])
        squares = random.sample(range(36), random.randrange(0, 37))
        yield case(random, owner, race, factor, {k: random_building(random) for k in squares})
