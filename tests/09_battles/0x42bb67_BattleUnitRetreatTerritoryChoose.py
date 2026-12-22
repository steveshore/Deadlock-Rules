# Formula of 0x42bb67 BattleUnitRetreatTerritoryChoose, from
# rewrite\pseudocode\09_battles\0x42bb67_BattleUnitRetreatTerritoryChoose.md
# Stubbed on both sides (calls and arguments logged and compared):
#   TerritoryHasRoomForUnitType 0x422521 (309 bytes, four callees of its own, not of this lot): the answer is built
#   from its arguments: territory number n = (territory - 0x4f241e) / 0x6ce, then 0 (no room) when
#   (n + unit type) % 4 == 0, 1 when it is 1 or 2, the territory address when it is 3 (a not-0 transport answer).
# BerserkRaceValueOfBattleUnit 0x4240f3 and UnitIsOnCovertMission 0x422ff1 run as the exe's own code and as their
# formula files.
ADDRESS = 0x42bb67
KEEP = 40
TERRITORIES = 0x4f241e          # territory records, 0x6ce bytes each
TERRITORY_SIZE = 0x6ce


def room_answer(a):
    n = (a[0] - TERRITORIES) // TERRITORY_SIZE
    return (0, 1, 1, a[0])[(n + a[1]) % 4]


STUBS = {0x422521: room_answer}
BATTLE = 0x4d10c4               # ptr, current battle record
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 (24-byte records)
PLAYER_RACE = 0x4ed50e          # i8, player records + 2 race (0x25e-byte records)
RACE_BERSERK = 0x4b877a         # i16, race table row 27 Berserk switch, word per race
BATTLE_UNIT_SIZE = 0x38
MAP_UNIT_SIZE = 0x60


def formula(m, unit):
    if (m.u32(unit + 0x4) == 0x16                                            # 0x42bb73-0x42bb77
            or m.i8(u32(UNIT_CLASS + m.u32(unit + 0x4) * 24)) == 0xa         # 0x42bb79-0x42bb8d
            or m.i8(u32(UNIT_CLASS + m.u32(unit + 0x4) * 24)) == 9           # 0x42bb8f-0x42bba3
            or m.call(0x4240f3, unit, site=0x42bbaa) != 0):                  # 0x42bba5-0x42bbaf
        return -1                                                            # 0x42bbb1-0x42bbb4
    battle_territory = m.u32(m.u32(BATTLE) + 0x2)                            # 0x42bbb9-0x42bbc1
    side = m.u8(unit + 0x18)                                                 # 0x42bbc4-0x42bbcb
    word = 0                                                                 # 0x42bbce-0x42bbd0
    while True:
        neighbour_bits = m.i16(u32(battle_territory + 0x5c0 + word * 2))     # 0x42bbd3-0x42bbd9
        bit = 0                                                              # 0x42bbe1-0x42bbe3
        while neighbour_bits != 0 and bit < 0x10:                            # 0x42bbe6, 0x42bc94-0x42bc9d
            if (neighbour_bits & 1) != 0:                                    # 0x42bbeb-0x42bbf0
                territory = u32(TERRITORIES + (word * 16 + bit) * 0x6ce)     # 0x42bbf6-0x42bc05
                if (m.i8(territory + 0x20) == side                           # 0x42bc0b-0x42bc12
                        and m.u8(territory + 0x7e) != 0                      # 0x42bc14-0x42bc18
                        and (m.u8(territory + 0x1d) & 1) == 0                # 0x42bc1a-0x42bc1e
                        and m.call(0x422521, territory, m.u32(unit + 0x4), site=0x42bc29) != 0):   # 0x42bc20-0x42bc2e
                    if (m.i8(u32(UNIT_CLASS + m.u32(unit + 0x4) * 24)) != 3  # 0x42bc30-0x42bc44
                            or m.i8(u32(territory + 0x6d + side)) <= i32(m.u32(unit + 0x4))):   # 0x42bc46-0x42bc58
                        open_invader_found = 0                               # 0x42bc5a-0x42bc5c
                        invader = m.u32(territory + 0x7a)                    # 0x42bc5f
                        while invader != 0 and open_invader_found == 0:      # 0x42bc62, 0x42bc78-0x42bc80
                            if m.call(0x422ff1, invader, site=0x42bc65) == 0:   # 0x42bc64-0x42bc6c
                                open_invader_found = 1                       # 0x42bc6e
                            invader = m.u32(invader + 0x54)                  # 0x42bc75
                        if open_invader_found == 0:                          # 0x42bc82-0x42bc86
                            return m.u16(territory + 0x1a)                   # 0x42bc88-0x42bc8c
            bit = bit + 1                                                    # 0x42bc8e
            neighbour_bits = sx16((neighbour_bits >> 1) & 0xffff)            # 0x42bc91 (sar, 16 bits)
        word = word + 1                                                      # 0x42bca3
        if not word < 7:                                                     # 0x42bca6-0x42bcaa
            break
    return -1                                                                # 0x42bcb0


def territory_address(n):
    return TERRITORIES + n * TERRITORY_SIZE


def case(random, unit_type, side, neighbours, order=0, race=None, unit_owner_race=True):
    """neighbours: list of dicts with keys n (territory number), owner, used, flag, refuel, invaders (list of
    missions), number (u16 at + 0x1a)."""
    records = {'battle': {'size': 0x68, 'fields': [[0x2, 'ptr', {'record': 'here'}]]},
               'unit': {'size': BATTLE_UNIT_SIZE, 'fields': [[0x4, 'u32', unit_type], [0x9, 'u8', order],
                                                             [0x18, 'u8', side]]}}
    words = [0] * 7
    g = [[BATTLE, 'ptr', {'record': 'battle'}]]
    if race is not None:
        g.append([PLAYER_RACE + side * 0x25e, 'i8', race])
    for k, t in enumerate(neighbours):
        n = t['n']
        if n < 112:
            words[n // 16] |= 1 << (n % 16)
        a = territory_address(n)
        g += [[a + 0x20, 'i8', t.get('owner', sx8(side))], [a + 0x7e, 'u8', t.get('used', 1)],
              [a + 0x1d, 'u8', t.get('flag', 0)], [a + 0x1a, 'u16', t.get('number', n)]]
        if 'refuel' in t and not 13 <= side <= 16:      # (sides 13 to 16 would overwrite the invader pointer + 0x7a)
            g.append([a + 0x6d + side, 'i8', t['refuel']])
        invaders = t.get('invaders', [])
        for j, mission in enumerate(invaders):
            name = 'invader_%d_%d' % (k, j)
            fields = [[0x25, 'i8', mission]]
            if j + 1 < len(invaders):
                fields.append([0x54, 'ptr', {'record': 'invader_%d_%d' % (k, j + 1)}])
            records[name] = {'size': MAP_UNIT_SIZE, 'fields': fields}
        if invaders:
            g.append([a + 0x7a, 'ptr', {'record': 'invader_%d_0' % k}])
    here = [[0x5c0 + 2 * w, 'u16', words[w]] for w in range(7) if words[w]]
    records['here'] = {'size': TERRITORY_SIZE, 'fields': here}
    return {'arguments': {'unit': {'record': 'unit'}}, 'globals': g, 'records': records}


def room(n, unit_type):
    return (n + unit_type) % 4 != 0


def free_territory(unit_type, start=0):
    """A territory number from start on whose room stub answers yes for unit_type."""
    n = start
    while not room(n, unit_type):
        n += 1
    return n


def cases(random, runs):
    for unit_type, note in ((22, 'Militia'), (19, 'fortification type 19'), (20, 'fortification 20'),
                            (21, 'fortification 21'), (16, 'warhead 16'), (17, 'warhead 17'), (18, 'warhead 18')):
        c = case(random, unit_type, 1, [{'n': free_territory(unit_type, 5)}])
        c['note'] = note + ': -1'
        yield c
    for race in range(7):
        c = case(random, 1, 1, [{'n': free_territory(1, 5)}], order=1, race=race)
        c['note'] = 'infantry, Berserk order, race %d (the exe\'s race table row 27)' % race
        yield c
    c = case(random, 5, 1, [{'n': free_territory(5, 5)}], order=1, race=0)
    c['note'] = 'Berserk order, not infantry: retreat allowed'
    yield c
    for n in (0, 15, 16, 31, 47, 63, 79, 95, 96, 111):
        unit_type = random.choice([1, 2, 3, 4, 5, 12])
        c = case(random, unit_type, 2, [{'n': n}])
        c['note'] = 'only neighbor territory %d (16-bit value %d bit %d), type %d, room %d' % (
            n, n // 16, n % 16, unit_type, room(n, unit_type))
        yield c
    c = case(random, 1, 2, [{'n': 15, 'number': 0xffff}, {'n': 14}])
    c['note'] = 'neighbor bit 15 (sar keeps it set); 14 found first'
    yield c
    c = case(random, 1, 2, [])
    c['note'] = 'no neighbors: -1'
    yield c
    for key, value, note in (('owner', 3, 'another owner'), ('owner', -1, 'owner -1'), ('used', 0, 'not in use'),
                             ('flag', 1, 'flag bit 0 set'), ('flag', 0xfe, 'flag bits other than 0 set'),
                             ('number', 0x8000, 'number 0x8000 (upper half 0)')):
        n = free_territory(1, 10)
        t = {'n': n}
        t[key] = value
        c = case(random, 1, 2, [t, {'n': free_territory(1, 40)}])
        c['note'] = 'first neighbor ' + note
        yield c
    c = case(random, 1, 255, [{'n': free_territory(1, 3), 'owner': -1}])
    c['note'] = 'side 255, owner -1: not equal (zero-extended side)'
    yield c
    for unit_type in (9, 10, 11):
        for refuel in (unit_type - 1, unit_type, unit_type + 1, -128, 127):
            c = case(random, unit_type, 3, [{'n': free_territory(unit_type, 7), 'refuel': refuel},
                                            {'n': free_territory(unit_type, 60), 'refuel': 0}])
            c['note'] = 'aircraft type %d, refuel mark %d' % (unit_type, refuel)
            yield c
    for invaders, note in (([1], 'one covert invader'), ([0], 'one open invader'),
                           ([1, 2, 3, 4, 5, 6], 'six covert invaders'), ([3, 7], 'covert then mission 7'),
                           ([-1, 1], 'mission -1 first'), ([6, 6, 0], 'open invader third')):
        c = case(random, 1, 4, [{'n': free_territory(1, 20), 'invaders': invaders}, {'n': free_territory(1, 70)}])
        c['note'] = note
        yield c
    for _ in range(runs):
        unit_type = random.choice([random.randrange(25), 1, 4, 9, 10, 11, 12])
        side = random.choice([random.randrange(7), random.randrange(256)])
        neighbours = []
        for n in random.sample(range(112), random.randrange(0, 8)):
            t = {'n': n}
            if random.random() < 0.3:
                t['owner'] = random.choice([random.randrange(7), -1])
            if random.random() < 0.15:
                t['used'] = 0
            if random.random() < 0.15:
                t['flag'] = random.randrange(256)
            if random.random() < 0.5:
                t['refuel'] = random.randrange(-2, 14)
            if random.random() < 0.4:
                t['invaders'] = [random.choice([0, 1, 2, 3, 4, 5, 6, 7, 12]) for _ in range(random.randrange(1, 4))]
            if random.random() < 0.2:
                t['number'] = random.randrange(0x10000)
            neighbours.append(t)
        yield case(random, unit_type, side, neighbours, order=random.choice([0, 0, 1, 2]),
                   race=random.choice([None, random.randrange(7)]))
