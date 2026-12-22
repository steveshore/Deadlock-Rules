# Formula of 0x4176bd ComputerPlayerBuildingSiteChoose, from
# rewrite\pseudocode\12_computer_players\0x4176bd_ComputerPlayerBuildingSiteChoose.md
# ComputerPlayerBuildingSiteScore 0x412f75 (1,550 bytes, many callees) is stubbed on both sides: its score is
# made from its arguments (the territory address, the building type and the purpose) by score_stub, and it
# writes neither the best square nor the site value. So local_0xc keeps the stack's never-written value
# 0xcdcdcdcd, and that is what square_out receives (the harness notes the read of a never-written stack byte).
# BuildingOfFamilyFind 0x428d62 runs its own formula file.
ADDRESS = 0x4176bd
KEEP = 30
BUILDING_FAMILY = 0x4979ab              # i8, building table byte 7 (40-byte records)
TERRITORY_SIZE = 0x5d8
BUILDING_SIZE = 0x10
NEVER_WRITTEN_STACK = 0xcdcdcdcd        # local_0xc as the stubbed score routine leaves it
SCORES = [-10001, -10000, -9999, 0, 0, 7, 7, 250, -5, 0x7fffffff, -0x80000000, 3, 250, -10000, 12]


def score_stub(arguments):
    territory, type, purpose = arguments[0], arguments[1], arguments[2]
    return u32(SCORES[((territory >> 4) * 7 + type + purpose * 3) % len(SCORES)])


STUBS = {0x412f75: score_stub}


def formula(m, type, purpose, list, square_out, continent):
    entry = list                                                             # 0x4176c6
    first_entry = entry                                                      # 0x4176c9
    best_territory = 0                                                       # 0x4176cc-0x4176ce
    best_score = -10000                                                      # 0x4176d1
    while True:
        territory = m.u32(entry + 0)                                         # 0x4176d6
        if m.call(0x428d62, territory, 13, 0, site=0x4176de) != -1:          # 0x4176d8-0x4176e3
            score = i32(m.call(0x412f75, territory, type, purpose, ANY, ANY, site=0x4176ef))   # 0x4176e5-0x4176f4
            if best_score < score:                                           # 0x4176f9-0x4176fb
                bit = u32(1 << (continent & 31))
                if (continent == -1 or sx8(m.i8(territory + 0x22)) == continent or
                        (sx8(m.i8(BUILDING_FAMILY + type * 40)) == 7 and
                         ((bit & m.u32(territory + 0x5d0)) != 0 or (bit & m.u32(territory + 0x5d4)) != 0))):   # 0x4176fd-0x417741
                    best_score = score                                       # 0x417743
                    if square_out is not ANY:     # a caller's stack local (WarMinisterWantedBuildingChoose) is not compared
                        m.set_u32(square_out, NEVER_WRITTEN_STACK)           # 0x417745-0x41774b (local_0xc)
                    best_territory = territory                               # 0x41774d
        entry = m.u32(entry + 4)                                             # 0x417750
        if not entry != first_entry:                                         # 0x417753-0x417756
            break
    if best_score > -10000:                                                  # 0x41775c-0x417762
        return best_territory                                                # 0x417768
    return 0                                                                 # 0x417764-0x417766


def make_case(random, type, purpose, continent, territories, padding=None, square=0x11223344):
    """territories: list of (housing square or None, continent, neighbour mask, across-sea mask)."""
    records = {'pad': {'size': padding if padding is not None else 16 * random.randrange(1, 40)}}
    n = len(territories)
    ring = []
    for k in range(n):
        ring.append([8 * k, 'u32', {'record': 'territory%d' % k}])
        ring.append([8 * k + 4, 'u32', {'record': 'ring', 'offset': 8 * ((k + 1) % n)}])
    records['ring'] = {'size': 8 * n, 'fields': ring}
    for k, (housing, cont, near, across) in enumerate(territories):
        fields = [[0x22, 'i8', cont], [0x5d0, 'u32', near], [0x5d4, 'u32', across]]
        if housing is not None:
            fields.append([0x154 + 32 * housing, 'u32', {'record': 'housing'}])
        records['territory%d' % k] = {'size': TERRITORY_SIZE, 'fields': fields}
    records['housing'] = {'size': BUILDING_SIZE, 'fields': [[0x5, 'i8', 13]]}
    records['square'] = {'size': 4, 'fields': [[0, 'u32', square]]}
    return {'arguments': {'type': type, 'purpose': purpose, 'list': {'record': 'ring'},
                          'square_out': {'record': 'square'}, 'continent': continent},
            'records': records}


def cases(random, runs):
    one = [(0, 3, 0, 0)]
    c = make_case(random, 13, 9, -1, [(None, 3, 0, 0)])
    c['note'] = 'one territory without Housing: no site'
    yield c
    for pad in range(1, 16):
        c = make_case(random, 13, 9, -1, one, padding=16 * pad)
        c['note'] = 'one territory with Housing on square 0, any continent, score table entry by address (padding %d)' % pad
        yield c
    c = make_case(random, 13, 9, 3, [(35, 3, 0, 0)])
    c['note'] = 'Housing on square 35, the territory on the asked continent 3'
    yield c
    c = make_case(random, 13, 9, 4, [(0, 3, 0xffffffff, 0xffffffff)])
    c['note'] = 'a Factory on another continent: the masks do not count'
    yield c
    for type in (23, 24):
        for near, across in ((1 << 4, 0), (0, 1 << 4), (0, 0)):
            c = make_case(random, type, 4, 4, [(0, 3, near, across)])
            c['note'] = 'family 7 (type %d) on continent 3, asking 4: neighbour mask 0x%x, across-sea mask 0x%x' % (type, near, across)
            yield c
    c = make_case(random, 23, 4, 31, [(0, 3, 0x80000000, 0)])
    c['note'] = 'continent 31: the top mask bit'
    yield c
    c = make_case(random, 23, 4, 36, [(0, 3, 0x10, 0)])
    c['note'] = 'continent 36, which no caller passes: the shift count is taken modulo 32 (bit 4)'
    yield c
    c = make_case(random, 33, 0, -1, [(0, k % 4, 0, 0) for k in range(6)])
    c['note'] = 'six territories, any continent: a tie keeps the earlier one'
    yield c
    c = make_case(random, 33, 0, 2, [(k, k % 4, 0, 0) for k in range(8)])
    c['note'] = 'eight territories, continent 2'
    yield c
    for _ in range(runs):
        n = random.randrange(1, 9)
        territories = [(random.choice([None, 0, random.randrange(36), random.randrange(36)]),
                        random.choice([0, 1, 2, 3, random.randrange(32), -1]),
                        random.choice([0, 0, random.getrandbits(32), 1 << random.randrange(32)]),
                        random.choice([0, 0, random.getrandbits(32), 1 << random.randrange(32)])) for _ in range(n)]
        type = random.choice([13, 23, 24, 25, 31, 33, random.randrange(40)])
        purpose = random.choice([0, 9, 4, -1, random.randrange(32)])
        continent = random.choice([-1, -1, 0, 1, 2, 3, random.randrange(32)])
        yield make_case(random, type, purpose, continent, territories, square=random.getrandbits(32))
