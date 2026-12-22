# Formula of 0x43c420 ArtifactsAndNativeShrinesPlacement, from
# rewrite\pseudocode\06_buildings\0x43c420_ArtifactsAndNativeShrinesPlacement.md
# AutomaticBuildingPlace 0x4294c2 is stubbed on both sides (answer 0; its calls and arguments are compared).
# RandomBelowLimit 0x440678 runs as its formula file.
ADDRESS = 0x43c420
KEEP = 30
STUBS = {0x4294c2: 0}
TERRITORIES = 0x4f241e                  # territory records, 0x6ce bytes each
TERRITORY_SIZE = 0x6ce
TERRITORY_COUNT = 0x47fb68              # i16
COLOUR_MAP = 0x4dd87c
SHRINE_COUNT = 0x4dd7f0
LABEL = 0x47f39c                        # 'Place'


def formula(m):
    label = LABEL                                                    # 0x43c426
    number = 0                                                       # 0x43c42b
    while number <= m.i16(TERRITORY_COUNT):                          # 0x43c494-0x43c49d
        territory = u32(TERRITORIES + number * TERRITORY_SIZE)       # 0x43c42f-0x43c435
        if m.call(0x440678, 8, label, site=0x43c43e) == 0:           # 0x43c43b-0x43c445
            if m.u8(territory + 0x7e) != 0:                          # 0x43c447-0x43c44b
                if m.u32(COLOUR_MAP) != 0:                           # 0x43c44d-0x43c454
                    if (m.u8(territory + 0x1d) & 1) == 0:            # 0x43c456-0x43c45a
                        if m.u8(territory + 0x21) != 0:              # 0x43c45c-0x43c460
                            if m.i8(territory + 0x20) == -1:         # 0x43c462-0x43c467
                                m.set_u32(territory + 0x1c, m.u32(territory + 0x1c) | 0x10)   # 0x43c469
                                if m.u32(SHRINE_COUNT) == 0 or \
                                        m.call(0x440678, 10, label + 6, site=0x43c47c) == 0:  # 0x43c46d-0x43c483
                                    m.call(0x4294c2, territory, 34, site=0x43c488)            # 0x43c485-0x43c488
                                    m.set_u32(SHRINE_COUNT, u32(m.u32(SHRINE_COUNT) + 1))     # 0x43c48d
        number = number + 1                                          # 0x43c493
    return None


def territory_fields(random, number, used, terrain, owner, flags):
    t = TERRITORIES + number * TERRITORY_SIZE
    return [[t + 0x1c, 'u32', flags], [t + 0x20, 'i8', owner], [t + 0x21, 'u8', terrain], [t + 0x7e, 'u8', used]]


def case(random, count, colour_map, shrines, territories):
    g = [[TERRITORY_COUNT, 'i16', count], [COLOUR_MAP, 'u32', colour_map], [SHRINE_COUNT, 'u32', shrines]]
    for number, fields in territories.items():
        g += territory_fields(random, number, *fields)
    return {'globals': g, 'second_seed': random.getrandbits(64)}


def random_territory(random):
    return (random.choice([0, 1, 1, 5, 255]), random.choice([0, 1, 1, 3]), random.choice([-1, -1, -1, 0, 3]),
            random.choice([0, 0, 0x100, 0x10, random.getrandbits(32)]))


def cases(random, runs):
    free = (1, 1, -1, 0)
    edges = [
        ('territory count 0: record 0 only', 0, 1, 0, {0: free}),
        ('territory count -1: no record, no draw', -1, 1, 0, {0: free}),
        ('no colour map: no artifact anywhere', 6, 0, 0, {n: free for n in range(7)}),
        ('six free land territories, no shrine yet', 6, 1, 0, {n: free for n in range(7)}),
        ('six free land territories, shrine count 3: the 1-in-10 draws', 6, 1, 3, {n: free for n in range(7)}),
        ('not in use, ocean, owned, out of play', 4, 1, 0, {0: (0, 1, -1, 0), 1: (1, 0, -1, 0), 2: (1, 1, 2, 0),
                                                            3: (1, 1, -1, 0x100), 4: (1, 1, -1, 0xfffffeef)}),
        ('owner 0x7f is not -1', 3, 1, 0, {n: (1, 1, 0x7f, 0) for n in range(4)}),
        ('shrine count 0xffffffff wraps to 0', 8, 1, 0xffffffff, {n: free for n in range(9)}),
        ('territory count 104', 104, 1, 1, {n: free for n in range(105)}),
    ]
    for note, count, colour_map, shrines, territories in edges:
        c = case(random, count, colour_map, shrines, territories)
        c['note'] = note
        yield c
    for _ in range(runs):
        count = random.choice([random.randrange(0, 12), random.randrange(0, 12), random.randrange(0, 105)])
        territories = {n: random_territory(random) for n in range(count + 1)}
        yield case(random, count, random.choice([1, 1, 1, 0, 0x20000000]), random.choice([0, 0, 1, 2, random.getrandbits(32)]),
                   territories)
