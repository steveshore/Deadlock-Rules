# Formula of 0x41b376 WarMinisterWantedBuildingChoose, from
# rewrite\pseudocode\12_computer_players\0x41b376_WarMinisterWantedBuildingChoose.md
# Stubbed on both sides:
# - ComputerPlayerBuildingSiteScore 0x412f75 (1,550 bytes, many callees), inside ComputerPlayerBuildingSiteChoose
#   0x4176bd: the score is made from its arguments by score_stub (as in 0x4176bd's formula file);
# - WarMinisterWarheadLaunchSiteFind 0x41a076 (816 bytes, four callees): launch_stub gives the launch site from
#   the destination it is passed; the cases make every destination a territory record address plus 0, 4 or 8:
#   plus 4 gives no launch site (0), plus 0 or 8 gives that territory record.
# Run as their own formula files: ComputerPlayerBuildingSiteChoose 0x4176bd, BuildingOfFamilyFind 0x428d62,
# WarMinisterWarheadTaskForceDestinationNext 0x419fb8, FirstGeneratorNext 0x440696.
ADDRESS = 0x41b376
KEEP = 16                               # a case is about 3 KB (needs, counts, ring, task forces)
NEEDS = 0x4b59ec                        # i16, 33 rows of 11 classes (22 bytes a row)
COUNTS = 0x4b6048                       # u32, 60 bytes a row, 4 bytes a family
SITE = 0x4b6804                         # ptr per player
COLONY_LIST = 0x4b4d60                  # first entry of the colony's territory list ring (+ 0 territory, + 4 next)
CREDITS = 0x4ed518                      # i32, player records + 0xc (0x25e bytes a player)
CURSORS = 0x4b68e8                      # ptr per player
TASK_FORCES = 0x4b6904                  # 0x420 bytes per player, 8 records of 0x84 bytes
TERRITORY_SIZE = 0x5d8
UNIT_SIZE = 0x5c
SCORES = [-10001, -10000, -9999, 0, 0, 7, 7, 250, -5, 0x7fffffff, -0x80000000, 3, 250, -10000, 12]


def score_stub(arguments):
    territory, type, purpose = arguments[0], arguments[1], arguments[2]
    return u32(SCORES[((territory >> 4) * 7 + type + purpose * 3) % len(SCORES)])


def launch_stub(arguments):
    destination = arguments[1]
    return 0 if destination & 4 else destination & ~0xf


STUBS = {0x412f75: score_stub, 0x41a076: launch_stub}


def formula(m, player, slot):
    needs = NEEDS                                                            # 0x41b382
    airport_wanted_without_site = 0                                          # 0x41b387-0x41b389
    row = 0                                                                  # 0x41b38c
    while True:
        need = lambda offset: m.i16(needs + row * 22 + offset)
        # City Center                                                          0x41b38e-0x41b3be
        if m.u32(COUNTS + 0x24 + row * 60) == 0 and (need(0x10) != 0 or need(0xc) != 0 or need(0xe) != 0):
            continent = row if row < 32 else -1                              # 0x41b3c0-0x41b3c9
            m.set_u32(SITE + player * 4, m.call(0x4176bd, 33, 0, COLONY_LIST, ANY, continent, site=0x41b3da))   # 0x41b3cc-0x41b3df
            if m.u32(SITE + player * 4) != 0:                                # 0x41b3e6-0x41b3ee
                return 33                                                    # 0x41b3f0-0x41b3f5
        # Factory                                                              0x41b3fa-0x41b409
        if m.i32(COUNTS + 0x10 + row * 60) < 2:
            factories_wanted = quotient(sx16(need(0x2)) + sx16(need(0x4)) + 3, 4)   # 0x41b40b-0x41b427
            if factories_wanted > m.i32(COUNTS + 0x10 + row * 60):           # 0x41b42a-0x41b438
                continent = row if row < 32 else -1                          # 0x41b43a-0x41b443
                m.set_u32(SITE + player * 4, m.call(0x4176bd, 13, 9, COLONY_LIST, ANY, continent, site=0x41b454))   # 0x41b446-0x41b459
                if m.u32(SITE + player * 4) != 0:                            # 0x41b460-0x41b468
                    return 13                                                # 0x41b46a-0x41b46f
        # Airport                                                              0x41b474-0x41b48e
        if m.u32(COUNTS + 0x20 + row * 60) == 0 and need(0x6) != 0:
            continent = row if row < 32 else -1                              # 0x41b490-0x41b499
            m.set_u32(SITE + player * 4, m.call(0x4176bd, 25, 0, COLONY_LIST, ANY, continent, site=0x41b4aa))   # 0x41b49c-0x41b4af
            if m.u32(SITE + player * 4) != 0:                                # 0x41b4b6-0x41b4be
                return 25                                                    # 0x41b4c0-0x41b4c5
            airport_wanted_without_site = 1                                  # 0x41b4ca
        # Shipyard                                                             0x41b4d1-0x41b4f6
        if m.u32(COUNTS + 0x1c + row * 60) == 0 and (need(0xa) != 0 or need(0x8) != 0):
            continent = row if row < 32 else -1                              # 0x41b4f8-0x41b501
            sea_continent = row if row < 32 else sx8(m.i8(m.u32(COLONY_LIST) + 0x22))   # 0x41b50e-0x41b51c
            m.set_u32(SITE + player * 4, m.call(0x4176bd, 23, sea_continent, COLONY_LIST, ANY, continent, site=0x41b523))   # 0x41b504-0x41b528
            if m.u32(SITE + player * 4) != 0:                                # 0x41b52f-0x41b537
                return 23                                                    # 0x41b539-0x41b53e
        row = row + 1                                                        # 0x41b543
        if not row <= 32:                                                    # 0x41b544-0x41b547
            break
    # Missile Base                                                             0x41b54d-0x41b555
    if m.i16(needs + 0x2d2) != 0:
        while True:
            destination = m.call(0x419fb8, player, site=0x41b585)            # 0x41b584-0x41b58e
            if destination == 0:
                break
            launch_site = m.call(0x41a076, player, destination, site=0x41b55b)   # 0x41b559-0x41b560
            if launch_site != 0 and m.call(0x428d62, launch_site, 10, 0, site=0x41b56b) == -1:   # 0x41b562-0x41b571
                m.set_u32(SITE + player * 4, launch_site)                    # 0x41b573
                return 31                                                    # 0x41b57a-0x41b57f
        if m.u32(0x4b67f0) == 0:                                             # 0x41b590-0x41b597
            return 31                                                        # 0x41b599-0x41b59e
    # Airport anywhere                                                         0x41b5a3-0x41b5b0
    if airport_wanted_without_site != 0 and m.u32(0x4b67e8) == 0:
        m.set_u32(SITE + player * 4, m.call(0x4176bd, 25, 0, COLONY_LIST, ANY, -1, site=0x41b5c1))   # 0x41b5b2-0x41b5c6
        if m.u32(SITE + player * 4) != 0:                                    # 0x41b5cd-0x41b5d5
            return 25                                                        # 0x41b5d7-0x41b5dc
    if m.i16(slot + 0x44) != 0:                                              # 0x41b5de-0x41b5e6
        return sx16(m.i16(slot + 0x44))                                      # 0x41b5e8-0x41b5ef
    m.set_u32(SITE + player * 4, 0)                                          # 0x41b5f1-0x41b5f3
    if (m.i32(CREDITS + player * 0x25e) >= 50 and m.u32(0x4b67d8) == 0 and m.u32(0x4b67e8) == 0
            and m.u32(0x4b67e4) == 0):                                       # 0x41b5fa-0x41b623
        draw = m.call(0x440696, site=0x41b625) & 7                           # 0x41b625-0x41b62a
        if draw < 2:
            return 13                                                        # 0x41b639-0x41b63e
        if draw == 2:
            return 23                                                        # 0x41b640-0x41b645
        if draw == 3:
            return 25                                                        # 0x41b647-0x41b64c
        return 0                                                             # 0x41b637
    return 0                                                                 # 0x41b64e


# ---------------------------------------------------------------- cases

def make_case(random, player, needs, counts, territories, credits=0, wish=0, site=0, forces=(), cursor=None,
              classes=(9, 1), padding=None):
    """needs: {(row, class): value}; counts: {(row, family offset): value};
    territories: list of (housing square or None, missile base square or None, continent, neighbour mask, across mask);
    forces: list of (record number, weight, territory index or None, flag 0/4/8, words {slot: word}, members {slot: unit})."""
    g = []
    def put(address, kind, value):
        if value != 0:          # this whole area starts as 0 in the exe (past the file's DATA bytes)
            g.append([address, kind, value])
    for (row, cls), value in sorted(needs.items()):
        put(NEEDS + row * 22 + cls * 2, 'i16', value)
    for (row, family_offset), value in sorted(counts.items()):
        put(COUNTS + row * 60 + family_offset, 'u32', value)
    put(CREDITS + player * 0x25e, 'i32', credits)
    put(SITE + player * 4, 'u32', site)
    first_record = TASK_FORCES + player * 0x420
    put(CURSORS + player * 4, 'u32', first_record if cursor is None else cursor)
    for number, weight, target, flag, words, members in forces:
        base = first_record + number * 0x84
        put(base + 0xe, 'i16', weight)
        if target is not None:
            put(base + 0x10, 'u32', {'record': 'territory%d' % target, 'offset': flag})
        for s, w in sorted(words.items()):
            put(base + 0x24 + 2 * s, 'i16', w)
        for s, u in sorted(members.items()):
            put(base + 0x44 + 4 * s, 'u32', {'record': 'unit%d' % u})
    records = {'pad': {'size': padding if padding is not None else 16 * random.randrange(1, 40)}}
    n = len(territories)
    g.append([COLONY_LIST, 'u32', {'record': 'territory0'}])
    g.append([COLONY_LIST + 4, 'u32', {'record': 'ring', 'offset': 0} if n > 1 else COLONY_LIST])
    ring = []
    for k in range(1, n):
        ring.append([8 * (k - 1), 'u32', {'record': 'territory%d' % k}])
        ring.append([8 * (k - 1) + 4, 'u32', {'record': 'ring', 'offset': 8 * k} if k < n - 1 else COLONY_LIST])
    records['ring'] = {'size': max(8, 8 * (n - 1)), 'fields': ring}
    for k, (housing, missile, cont, near, across) in enumerate(territories):
        fields = [[0x22, 'i8', cont], [0x5d0, 'u32', near], [0x5d4, 'u32', across]]
        if housing is not None:
            fields.append([0x154 + 32 * housing, 'u32', {'record': 'housing'}])
        if missile is not None and missile != housing:
            fields.append([0x154 + 32 * missile, 'u32', {'record': 'missile'}])
        records['territory%d' % k] = {'size': TERRITORY_SIZE, 'fields': fields}
    records['housing'] = {'size': 16, 'fields': [[0x5, 'i8', 13]]}
    records['missile'] = {'size': 16, 'fields': [[0x5, 'i8', 10]]}
    for k, c in enumerate(classes):
        records['unit%d' % k] = {'size': UNIT_SIZE, 'fields': [[0x7, 'i8', c]]}
    records['slot'] = {'size': 0x56, 'fields': [[0x44, 'i16', wish]]}
    return {'arguments': {'player': player, 'slot': {'record': 'slot'}}, 'globals': g, 'records': records,
            'first_seed': random.getrandbits(32)}


CITY, FACTORY, SHIPYARD, AIRPORT, MISSILE = 0x24, 0x10, 0x1c, 0x20, 0x28
GOOD = [(0, None, 0, 0, 0), (0, None, 1, 0, 0), (3, None, 2, 0, 0)]   # Housing everywhere, continents 0, 1, 2


def cases(random, runs):
    c = make_case(random, 0, {}, {}, GOOD)
    c['note'] = 'nothing needed, no wish, no credits'
    yield c
    for credits in (49, 50):
        c = make_case(random, 1, {}, {}, GOOD, credits=credits, site=0x12345678)
        c['note'] = 'nothing needed, credits %d (the random pick needs 50)' % credits
        yield c
    for seed_note in range(8):
        c = make_case(random, 2, {}, {}, GOOD, credits=1000)
        c['note'] = 'the random pick (%d)' % seed_note
        yield c
    for family_offset in (FACTORY, AIRPORT, SHIPYARD):
        c = make_case(random, 2, {}, {(32, family_offset): 1}, GOOD, credits=1000)
        c['note'] = 'no random pick: the whole colony owns one of family offset 0x%x' % family_offset
        yield c
    c = make_case(random, 3, {}, {}, GOOD, credits=1000, wish=25, site=0x12345678)
    c['note'] = 'a kept wish (25): the site is not written'
    yield c
    c = make_case(random, 3, {}, {}, GOOD, wish=-2)
    c['note'] = 'a kept wish of -2 (sign extension)'
    yield c
    for cls in (8, 6, 7):
        for row in (0, 1, 31, 32):
            c = make_case(random, 4, {(row, cls): 1}, {}, GOOD, padding=16 * (row + cls))
            c['note'] = 'City Center wanted on row %d (class %d)' % (row, cls)
            yield c
    c = make_case(random, 4, {(1, 8): 1}, {(1, CITY): 1}, GOOD)
    c['note'] = 'colonizers needed on row 1 but a City Center is there'
    yield c
    for infantry, artillery, have in ((1, 0, 0), (0, 0, 0), (4, 1, 1), (5, 0, 1), (8, 1, 2), (-1, 0, 0), (-4, -3, -2),
                                      (-5, 0, -1), (32767, 32767, 1), (-32768, -32768, -0x80000000)):
        c = make_case(random, 5, {(2, 1): infantry, (2, 2): artillery}, {(2, FACTORY): u32(have)}, GOOD, padding=48)
        c['note'] = 'Factory on row 2: infantry %d, artillery %d, factories %d' % (infantry, artillery, have)
        yield c
    for row in (0, 2, 32):
        c = make_case(random, 6, {(row, 3): 1}, {}, GOOD, padding=16 * (row + 1))
        c['note'] = 'Airport wanted on row %d' % row
        yield c
    c = make_case(random, 6, {(5, 3): 2}, {}, GOOD, credits=60)
    c['note'] = 'Airport wanted on row 5, no territory there: the try anywhere'
    yield c
    c = make_case(random, 6, {(5, 3): 2}, {(32, AIRPORT): 1}, GOOD, credits=60)
    c['note'] = 'Airport wanted on row 5 with no site; the colony owns an Airport: no try anywhere'
    yield c
    for cls in (5, 4):
        for row in (1, 4, 32):
            for cont in (1, 2, 7):
                terr = [(0, None, cont, 1 << 4, 0), (2, None, 4, 0, 1 << 1)]
                c = make_case(random, 0, {(row, cls): 3}, {}, terr, padding=16 * (cont + row))
                c['note'] = 'Shipyard on row %d (class %d), first territory on continent %d' % (row, cls, cont)
                yield c
    # Missile Base
    terr = [(0, None, 0, 0, 0), (1, 5, 1, 0, 0), (None, None, 2, 0, 0)]
    c = make_case(random, 1, {(32, 9): 1}, {}, terr)
    c['note'] = 'warheads needed, no task force, the colony owns no Missile Base'
    yield c
    c = make_case(random, 1, {(32, 9): 1}, {(32, MISSILE): 1}, terr, credits=100)
    c['note'] = 'warheads needed, no task force, the colony owns a Missile Base'
    yield c
    for target, flag in ((2, 0), (2, 8), (1, 0), (2, 4)):
        c = make_case(random, 1, {(32, 9): 1}, {(32, MISSILE): 1}, terr,
                      forces=[(0, 1, target, flag, {5: -9}, {})])
        c['note'] = 'a warhead task force; destination territory %d plus %d' % (target, flag)
        yield c
    c = make_case(random, 1, {(32, 9): 1}, {(32, MISSILE): 1}, terr,
                  forces=[(0, 1, 1, 0, {}, {2: 0}), (3, 2, 1, 4, {0: -9}, {}), (7, 1, 2, 8, {}, {15: 0})])
    c['note'] = 'three warhead task forces: a base there, no launch site, then a launch site without one'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        density = random.choice([0.0, 0.003, 0.01, 0.03, 0.1])
        needs = {}
        for row in range(33):
            for cls in range(1, 10):
                if random.random() < density:
                    needs[(row, cls)] = random.choice([1, 2, 3, 5, 8, -1, sx16(random.getrandbits(16))])
        if random.random() < 0.4:
            needs[(32, 9)] = random.choice([1, 2, -1])
        counts = {}
        fill = random.choice([0.0, 0.3, 0.7, 1.0])
        for row in range(33):
            for family_offset in (CITY, FACTORY, SHIPYARD, AIRPORT):
                if random.random() < fill:
                    counts[(row, family_offset)] = random.choice([1, 1, 2, 3, 0xffffffff])
        if random.random() < 0.5:
            counts[(32, MISSILE)] = random.choice([0, 1, 2])
        n = random.randrange(1, 7)
        territories = [(random.choice([None, 0, random.randrange(36)]) if random.random() < 0.3 else random.randrange(36),
                        random.choice([None, None, random.randrange(36)]),
                        random.choice([0, 1, 2, random.randrange(32)]),
                        random.choice([0, random.getrandbits(32)]), random.choice([0, random.getrandbits(32)]))
                       for _ in range(n)]
        forces = []
        for number in random.sample(range(8), random.randrange(0, 4)):
            words = {s: random.choice([-9, -9, 3, 0]) for s in random.sample(range(16), random.randrange(0, 3))}
            members = {s: random.randrange(3) for s in random.sample(range(16), random.randrange(0, 3))}
            forces.append((number, random.choice([1, 1, 0, -1, 5]), random.choice([None] + list(range(n)) * 3),
                           random.choice([0, 4, 8]), words, members))
        yield make_case(random, player, needs, counts, territories,
                        credits=random.choice([0, 49, 50, 100, 1000, -5, i32(random.getrandbits(32))]),
                        wish=random.choice([0, 0, 0, 13, 23, 25, 31, 33]),
                        site=random.choice([0, random.getrandbits(32)]), forces=forces,
                        classes=(9, random.choice([1, 9, 3])) + (random.randrange(-1, 10),))
