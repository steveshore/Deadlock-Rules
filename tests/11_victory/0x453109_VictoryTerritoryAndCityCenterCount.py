# Formula of 0x453109 VictoryTerritoryAndCityCenterCount, from
# rewrite\pseudocode\11_victory\0x453109_VictoryTerritoryAndCityCenterCount.md
# The memory fill 0x45f34c and FinishedBuildingOfFamilyFind 0x428d9a run as their formula files.
ADDRESS = 0x453109
KEEP = 30
TERRITORIES, TERRITORY_SIZE = 0x4f241e, 0x6ce
TERRITORY_COUNTS, CITY_CENTERS = 0x4a7590, 0x57e854


def formula(m):
    m.call(0x45f34c, CITY_CENTERS, 0, 0x1c, site=0x453116)
    m.call(0x45f34c, TERRITORY_COUNTS, 0, 0x1c, site=0x453127)
    t = TERRITORIES
    while t <= u32(TERRITORIES + m.i16(0x47fb68) * TERRITORY_SIZE):          # 0x453172-0x453187
        if m.u8(t + 0x7e) != 0 and (m.u8(t + 0x1d) & 1) == 0 and m.i8(t + 0x20) != -1:   # 0x453136-0x453147
            owner = m.i8(t + 0x20)
            m.set_u32(TERRITORY_COUNTS + owner * 4, u32(m.u32(TERRITORY_COUNTS + owner * 4) + 1))
            if m.call(0x428d9a, t, 9, 0, site=0x453157) not in (-1, 0xffffffff):
                m.set_u32(CITY_CENTERS + owner * 4, u32(m.u32(CITY_CENTERS + owner * 4) + 1))
        t = t + TERRITORY_SIZE
    return None


def world(random, territories):
    """territories: [(number, owner, cells, flag byte, [(square, family, labor left)])]; the fields a case needs."""
    records, out = {}, []
    for number, owner, cells, flag, buildings in territories:
        t = TERRITORIES + number * TERRITORY_SIZE
        out += [[hex(t + 0x20), 'i8', owner], [hex(t + 0x7e), 'u8', cells], [hex(t + 0x1d), 'u8', flag]]
        for square, family, labor in buildings:
            name = 'b%d_%d' % (number, square)
            records[name] = {'size': 0x20, 'fields': [[5, 'i8', family], [0x14, 'u16', labor]]}
            out.append([hex(t + 0x154 + square * 32), 'ptr', {'record': name}])
    return records, out


def random_territories(random, count, owners=range(-1, 7)):
    out = []
    for n in range(0, count + 1):
        b = [(s, random.choice([9, 9, 9, 1, 13]), random.choice([0, 0, 0, 1, 600])) for s in random.sample(range(36), random.randrange(0, 4))]
        out.append((n, random.choice(list(owners)), random.choice([0, 1, 20, 48]) if random.random() < .3 else 12,
                    random.choice([0, 0, 0, 0, 1, 2, 0xfe, 0xff]), b))
    return out


def case(random, count, territories, note=None):
    records, g = world(random, territories)
    c = {'records': records, 'globals': [['0x47fb68', 'i16', count]] + g
         + [[hex(TERRITORY_COUNTS + 4 * k), 'u32', random.getrandbits(32)] for k in range(7)]
         + [[hex(CITY_CENTERS + 4 * k), 'u32', random.getrandbits(32)] for k in range(7)]}
    if note:
        c['note'] = note
    return c


def cases(random, runs):
    cc = [(3, 9, 0)]
    yield case(random, 0, [], 'no territories')
    yield case(random, 3, [(1, 0, 5, 0, cc), (2, 0, 5, 0, [(3, 9, 1)]), (3, 1, 5, 0, [])], 'finished and unfinished City Center')
    yield case(random, 3, [(1, 0, 0, 0, cc), (2, 0, 5, 1, cc), (3, 6, 5, 0xfe, cc)], 'no cells; not in play; other flag bits')
    yield case(random, 2, [(0, 2, 5, 0, cc), (1, 2, 5, 0, cc), (2, -1, 5, 0, cc), (3, 2, 5, 0, cc)], 'record 0 counts, neutral and past the count do not')
    yield case(random, 1, [(1, 4, 5, 0, [(0, 9, 0), (9, 9, 0)])], 'two City Centers in one territory count once')
    yield case(random, -1, [(0, 2, 5, 0, cc)], 'count -1')
    for _ in range(runs // 3):
        n = random.randrange(1, 12)
        yield case(random, n, random_territories(random, n))
