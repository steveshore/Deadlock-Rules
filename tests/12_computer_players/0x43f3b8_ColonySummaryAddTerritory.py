# Formula of 0x43f3b8 ColonySummaryAddTerritory, from
# rewrite\pseudocode\12_computer_players\0x43f3b8_ColonySummaryAddTerritory.md
# Stubbed on both sides: 0x42a312 TerritoryProductionBarsApply (about 1,500 bytes with 14 callees; it has its own
# vectors). The stub answers 0 and writes nothing, so the forecast + 0x69c stays as the memset left it (0) and the
# territory's trade (+ 0x2a) and research points (+ 0x2e) are the case's; its two calls (territory, 0, 1 and 2)
# are compared.
# Run as their formula files: 0x45f34c memory fill, 0x43f5dc TaxOfTerritory (0x43f579, 0x43f2bc, 0x428d9a),
# 0x43fb03 FoodNeedOfTerritory, 0x43fa9a EnergyNeedOfTerritory, 0x43f2f2 WantedLevelsAddMissingSiteMaterials
# (0x429641, 0x4295cd with 0x42958a, 0x443684).
# 0x43f2f2 keeps its price array at the scratch address 0x203fe000 (IGNORE_WRITES).
ADDRESS = 0x43f3b8
KEEP = 24
STUBS = {0x42a312: 0}
IGNORE_WRITES = [(0x203fe000, 0x34)]
PLAYER_RECORDS = 0x4ed50c
LOCAL_PLAYER = 0x4dd920
TIME_DILATION = 0x49915c                # i16 known-by bits of technology 35
FAST_PRODUCTION = 0x47fb54
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x60


def formula(m, territory, summary):
    owner_record = u32(PLAYER_RECORDS + i32(m.i32(LOCAL_PLAYER) * 0x25e))    # 0x43f3c4-0x43f3ce
    if m.i8(territory + 0x20) + 1 != 0:                              # 0x43f3d4-0x43f3d9
        owner_record = u32(PLAYER_RECORDS + m.i8(territory + 0x20) * 0x25e)  # 0x43f3db-0x43f3e5
    m.call(0x45f34c, territory + 0x670, 0, 0x2c, site=0x43f3f6)      # 0x43f3eb-0x43f3fb
    m.call(0x45f34c, territory + 0x69c, 0, 0x2c, site=0x43f409)      # 0x43f3fe-0x43f40e
    m.set_u32(summary + 0, m.u32(summary + 0) + 1)                   # 0x43f411
    m.set_u32(summary + 4, m.u32(summary + 4) + m.i16(territory + 0x30))     # 0x43f413-0x43f417
    tax = m.call(0x43f5dc, owner_record, territory, site=0x43f41c)
    m.set_u32(summary + 0xc, m.u32(summary + 0xc) + tax)             # 0x43f41a-0x43f421
    food = m.call(0x43fb03, territory, site=0x43f425)
    m.set_u32(summary + 0x50, m.u32(summary + 0x50) - food)          # 0x43f424-0x43f42a
    energy = m.call(0x43fa9a, territory, site=0x43f42e)
    m.set_u32(summary + 0x54, m.u32(summary + 0x54) - energy)        # 0x43f42d-0x43f433
    m.call(0x42a312, territory, 0, 1, site=0x43f43b)                 # 0x43f436-0x43f43b (stubbed)
    m.call(0x42a312, territory, 0, 2, site=0x43f445)                 # 0x43f440-0x43f445 (stubbed)
    m.call(0x43f2f2, territory, site=0x43f44b)                       # 0x43f44a-0x43f44b
    m.set_u32(summary + 0x20, m.u32(summary + 0x20) + m.i16(territory + 0x2a))   # 0x43f450-0x43f454
    m.set_u32(summary + 0x10, m.u32(summary + 0x10) + m.i16(territory + 0x2e))   # 0x43f457-0x43f45b
    resource = 1                                                     # 0x43f45e
    while True:
        stock = summary + 0x20 + resource * 4
        m.set_u32(stock, m.u32(stock) + m.u32(territory + 0x3a + resource * 4))  # 0x43f463-0x43f467
        change = summary + 0x4c + resource * 4
        m.set_u32(change, m.u32(change) + m.u32(territory + 0x69c + resource * 4))   # 0x43f46b-0x43f472
        m.set_u32(change, m.u32(change) - m.u32(territory + 0x670 + resource * 4))   # 0x43f476-0x43f47d
        if m.u8(territory + 0x21) != 0 and m.u16(territory + 0x30) != 0:     # 0x43f481-0x43f48c
            if ((1 << (m.u8(territory + 0x20) & 31)) & m.i16(TIME_DILATION)) != 0:   # 0x43f48e-0x43f4a1
                m.set_u32(change, m.u32(change) + 100)               # 0x43f4a3
        resource = resource + 1                                      # 0x43f4a8
        if not resource < 11:                                        # 0x43f4a9-0x43f4ac
            break
    return None


# ---------------------------------------------------------------- cases (also used by 0x43f4b5 ColonySummaryBuild)

def territory_fields(random, owner, terrain, population, buildings_names, adjustment=0, trade=0, research=0,
                     stocks=None, junk=True):
    """Fields of a territory record; buildings_names: [(square, record name)]."""
    fields = [[0x20, 'i8', owner], [0x21, 'i8', terrain], [0x26, 'i8', adjustment], [0x30, 'i16', population],
              [0x2a, 'i16', trade], [0x2e, 'i16', research]]
    if stocks is not None:
        fields.append([0x3a + 4, 'i32', stocks, 4])
    if junk:                                  # the wanted levels and forecast hold old values before the memsets
        fields.append([0x670, 'u32', [random.getrandbits(32) for _ in range(22)], 4])
    for square, name in buildings_names:
        fields.append([0x154 + square * 32, 'ptr', {'record': name}])
    return fields


def random_building(random):
    type_ = random.choice([random.randrange(1, 35), 0x21, 33])
    return {'size': BUILDING_SIZE, 'fields': [
        [2, 'u8', random.choice([4, 4, 6, 0])], [4, 'i8', type_],
        [5, 'i8', random.choice([9, 9, 13, 1])], [0xc, 'i16', random.choice([0, 1, 2])],
        [0x14, 'u16', random.choice([0, 0, 0, random.randrange(1, 300)])],
        [0x30, 'i32', [random.choice([0, random.randrange(0, 300)]) for _ in range(11)], 4]]}


def player_globals(number, race, tax_level, treasury=None, research=None, points=None):
    base = PLAYER_RECORDS + number * 0x25e
    out = [[base + 0, 'u8', number & 0xff], [base + 2, 'i8', race], [base + 0xb, 'i8', tax_level]]
    if treasury is not None:
        out.append([base + 0xc, 'i32', treasury])
    if research is not None:
        out.append([base + 0x3a, 'i8', research])
    if points is not None:
        out.append([base + 0x3c, 'u16', points])
    return out


def case(random, owner, terrain, population, buildings=0, local=0, known=0, fast=0, summary=None, **more):
    records = {'territory': None, 'summary': {'size': 0x78, 'fields': []}}
    names = []
    squares = random.sample(range(36), buildings)
    for k, square in enumerate(squares):
        records['building%d' % k] = random_building(random)
        names.append((square, 'building%d' % k))
    records['territory'] = {'size': TERRITORY_SIZE, 'fields': territory_fields(random, owner, terrain, population, names, **more)}
    if summary is not None:
        records['summary']['fields'].append([0, 'u32', summary, 4])
    globals_ = [[LOCAL_PLAYER, 'i32', local], [TIME_DILATION, 'i16', known], [FAST_PRODUCTION, 'u32', fast]]
    for number in range(7):
        globals_ += player_globals(number, number, random.randrange(0, 6))
    return {'arguments': {'territory': {'record': 'territory'}, 'summary': {'record': 'summary'}},
            'records': records, 'globals': globals_}


def cases(random, runs):
    edges = [
        ('owner 2, land, 1600 colonists, no buildings', dict(owner=2, terrain=1, population=1600)),
        ('owner -1: the local player record (local 4)', dict(owner=-1, terrain=1, population=900, local=4)),
        ('owner -1, local player -1', dict(owner=-1, terrain=1, population=900, local=-1)),
        ('Time Dilation known by the owner: +100 per resource', dict(owner=3, terrain=1, population=500, known=8)),
        ('Time Dilation known, ocean: no +100', dict(owner=3, terrain=0, population=500, known=8)),
        ('Time Dilation known, no colonists: no +100', dict(owner=3, terrain=2, population=0, known=8)),
        ('Time Dilation bit 15 (sign-extended to bits 16 to 31), owner -1',
         dict(owner=-1, terrain=1, population=10, known=-0x8000, local=0)),
        ('population -1 (u16 test not 0)', dict(owner=1, terrain=1, population=-1, known=2)),
        ('five buildings, Fast Production', dict(owner=5, terrain=3, population=3000, buildings=5, fast=1)),
        ('trade and research -1', dict(owner=0, terrain=1, population=100, trade=-1, research=-1)),
        ('summary not empty', dict(owner=6, terrain=1, population=200, trade=30, research=20,
                                   summary=[0xffffffff] * 30)),
    ]
    for note, kw in edges:
        c = case(random, **kw)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case(random, random.choice([random.randrange(0, 7), -1]), random.randrange(0, 6),
                   random.choice([0, random.randrange(0, 5000), sx16(random.getrandbits(16))]),
                   buildings=random.randrange(0, 5), local=random.randrange(0, 7),
                   known=random.choice([0, sx16(random.getrandbits(16))]), fast=random.choice([0, 0, 1]),
                   trade=random.choice([0, random.randrange(-50, 300)]), research=random.choice([0, random.randrange(0, 300)]),
                   stocks=random.choice([None, [random.randrange(-100, 5000) for _ in range(10)]]),
                   summary=random.choice([None, [random.getrandbits(32) for _ in range(30)]]))
