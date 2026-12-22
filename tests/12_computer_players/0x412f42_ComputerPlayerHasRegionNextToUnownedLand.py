# Formula of 0x412f42 ComputerPlayerHasRegionNextToUnownedLand, from
# rewrite\pseudocode\12_computer_players\0x412f42_ComputerPlayerHasRegionNextToUnownedLand.md
# No callees.
ADDRESS = 0x412f42
KEEP = 30
REGIONS = 0x4bb938                      # region records, 32 of 0x6a bytes
REGIONS_END = 0x4bc678


def formula(m, player):
    region = REGIONS                                                         # 0x412f48
    while region < REGIONS_END:                                              # 0x412f4d, 0x412f68-0x412f6d
        if m.i16(region + 0x4) == player and m.u16(region + 0x12) != 0:      # 0x412f4f-0x412f5c
            return 1                                                         # 0x412f5e-0x412f63
        region = region + 0x6a                                               # 0x412f65
    return 0                                                                 # 0x412f6f


def regions(owners_and_neighbours):
    """{region number: (owner, unowned land neighbours)}"""
    g = []
    for n, (owner, unowned) in owners_and_neighbours.items():
        g += [[REGIONS + 0x6a * n + 0x4, 'i16', owner], [REGIONS + 0x6a * n + 0x12, 'u16', unowned]]
    return g


def case(player, table):
    # every region's owner is set (-1 unless named), so the image's values do not decide
    full = {n: (-1, 0) for n in range(32)}
    full.update(table)
    return {'arguments': {'player': player}, 'globals': regions(full)}


def cases(random, runs):
    c = case(2, {})
    c['note'] = 'no region owned: 0'
    yield c
    c = case(2, {5: (2, 0)})
    c['note'] = 'an owned region with no unowned land next to it: 0'
    yield c
    c = case(2, {5: (2, 3)})
    c['note'] = 'an owned region with unowned land next to it: 1'
    yield c
    c = case(2, {31: (2, 0x8000)})
    c['note'] = 'the last region record (31), count 0x8000: 1'
    yield c
    c = case(2, {0: (3, 4), 1: (-1, 4)})
    c['note'] = 'unowned land next to other players\' regions only: 0'
    yield c
    c = case(-1, {3: (-1, 1)})
    c['note'] = 'player -1 matches an unowned region with neighbours: 1'
    yield c
    c = case(0, {7: (0, 1)})
    c['note'] = 'player 0'
    yield c
    c = case(0x10002, {7: (2, 1)})
    c['note'] = 'player 0x10002: the owner is sign-extended, no match: 0'
    yield c
    c = case(-2, {7: (0xfffe, 1)})
    c['note'] = 'owner 0xfffe read as -2 matches player -2: 1'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        table = {n: (random.choice([-1, -1, player, random.randrange(7)]), random.choice([0, 0, 1, random.randrange(65536)]))
                 for n in random.sample(range(32), random.randrange(0, 12))}
        yield case(player, table)
