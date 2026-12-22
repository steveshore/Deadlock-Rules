# Formula of 0x43f4b5 ColonySummaryBuild, from rewrite\pseudocode\12_computer_players\0x43f4b5_ColonySummaryBuild.md
# Stubbed on both sides (each answers 0 and writes nothing; the calls and their arguments are compared):
#   0x42a312 TerritoryProductionBarsApply (about 1,500 bytes, 14 callees; called twice by 0x43f3b8 per territory;
#     it has its own vectors): the territories' trade (+ 0x2a) and research points (+ 0x2e) are the case's;
#   0x442be2 UnitOrderListBuild (the C runtime QuickSort of the 560 record numbers; called by 0x43f9c8):
#     the unit order list is the case's.
# Run as their formula files: 0x45f34c memory fill, 0x43f9c8 UnitUpkeepOfPlayer, 0x43f3b8 ColonySummaryAddTerritory
# (0x43f5dc with 0x43f579, 0x43f2bc, 0x428d9a; 0x43fb03; 0x43fa9a; 0x43f2f2 with 0x429641, 0x4295cd, 0x42958a,
# 0x443684), 0x44dd4f TechnologyResearchTurnsToComplete (0x44dd41).
# 0x43f2f2 keeps its price array at the scratch address 0x203fe000 (IGNORE_WRITES).
ADDRESS = 0x43f4b5
KEEP = 16
STUBS = {0x42a312: 0, 0x442be2: 0}
IGNORE_WRITES = [(0x203fe000, 0x34)]
PLAYER_RECORDS = 0x4ed50c
TERRITORIES = 0x4f241e
TERRITORY_COUNT = 0x47fb68
TIME_DILATION = 0x49915c
LOCAL_PLAYER = 0x4dd920
FAST_PRODUCTION = 0x47fb54
ORDER_LIST = 0x4de8e8
UNITS = 0x56545e
TECHNOLOGIES = 0x498be4
BUILDING_SIZE = 0x60


def formula(m, summary, player):
    territory = TERRITORIES                                          # 0x43f4bf
    player_record = u32(PLAYER_RECORDS + i32(player * 0x25e))        # 0x43f4c4-0x43f4d1
    m.call(0x45f34c, summary, 0, 0x78, site=0x43f4d9)                # 0x43f4d4-0x43f4de
    upkeep = m.call(0x43f9c8, player, site=0x43f4e4)                 # 0x43f4e1-0x43f4e4
    m.set_u32(summary + 0x20, m.u32(player_record + 0xc) - upkeep)  # 0x43f4e9-0x43f4f1
    if ((1 << (player & 31)) & m.i16(TIME_DILATION)) != 0:           # 0x43f4f4-0x43f507
        m.set_u32(summary + 0x20, m.u32(summary + 0x20) + 500)       # 0x43f509
    number = 1                                                       # 0x43f510
    while number <= m.i16(TERRITORY_COUNT):                          # 0x43f515, 0x43f534-0x43f53d (signed)
        if (m.u8(territory + 0x1d) & 1) == 0 and m.i8(territory + 0x20) == player:   # 0x43f517-0x43f524
            m.call(0x43f3b8, territory, summary, site=0x43f528)      # 0x43f526-0x43f528
        number = number + 1                                          # 0x43f52d
        territory = territory + 0x6ce                                # 0x43f52e
    m.set_u32(summary + 8, m.i8(player_record + 0xb))                # 0x43f53f-0x43f546
    m.set_u16(player_record + 0x3c, m.u16(summary + 0x10))           # 0x43f549-0x43f550
    m.set_u32(summary + 0x14, m.i8(player_record + 0x3a))            # 0x43f554-0x43f55b
    turns = m.call(0x44dd4f, player_record, m.i8(player_record + 0x3a), site=0x43f569)   # 0x43f55e-0x43f569
    m.set_u32(summary + 0x1c, turns)                                 # 0x43f56e
    return None


# ---------------------------------------------------------------- cases

def flat(base, fields):
    """Record fields at a fixed address as single globals."""
    out = []
    for field in fields:
        offset, kind, value = field[:3]
        if isinstance(value, list):
            stride = field[3]
            for k, v in enumerate(value):
                out.append([base + offset + k * stride, kind, v])
        else:
            out.append([base + offset, kind, value])
    return out


def random_building(random):
    return {'size': BUILDING_SIZE, 'fields': [
        [2, 'u8', random.choice([4, 4, 6, 0])], [4, 'i8', random.choice([random.randrange(1, 35), 0x21])],
        [5, 'i8', random.choice([9, 9, 13, 1])], [0xc, 'i16', random.choice([0, 1, 2])],
        [0x14, 'u16', random.choice([0, 0, 0, random.randrange(1, 300)])],
        [0x30, 'i32', [random.choice([0, random.randrange(0, 300)]) for _ in range(11)], 4]]}


def case(random, player, count, territories, treasury=1000, known=0, research=5, points=0, units=(), local=0,
         fast=0, tax_levels=None, junk_summary=True, progress=None, cost=None):
    """territories: {number: dict(owner, unusable, terrain, population, trade, research, buildings, stocks)}"""
    records = {'summary': {'size': 0x78, 'fields': []}}
    if junk_summary:
        records['summary']['fields'].append([0, 'u32', [random.getrandbits(32) for _ in range(30)], 4])
    globals_ = [[TERRITORY_COUNT, 'i16', count], [TIME_DILATION, 'i16', known], [LOCAL_PLAYER, 'i32', local],
                [FAST_PRODUCTION, 'u32', fast]]
    for number in range(7):
        base = PLAYER_RECORDS + number * 0x25e
        globals_ += [[base + 0, 'u8', number], [base + 2, 'i8', number],
                     [base + 0xb, 'i8', tax_levels[number] if tax_levels else random.randrange(0, 6)]]
    if -128 <= player < 128:
        base = u32(PLAYER_RECORDS + player * 0x25e)
        globals_ += [[base + 0xc, 'i32', treasury], [base + 0x3a, 'i8', research], [base + 0x3c, 'u16', points]]
        if progress is not None and 0 <= research < 36:
            globals_.append([TECHNOLOGIES + research * 40 + 6 + player * 2, 'i16', progress])
        if cost is not None and 0 <= research < 36:
            globals_.append([TECHNOLOGIES + research * 40 + 0x1e, 'i16', cost])
    for n, t in territories.items():
        base = TERRITORIES + n * 0x6ce
        fields = [[0x1c, 'u16', 0x100 if t.get('unusable') else 0], [0x20, 'i8', t['owner']],
                  [0x21, 'i8', t.get('terrain', 1)], [0x26, 'i8', t.get('adjustment', 0)],
                  [0x30, 'i16', t.get('population', 0)], [0x2a, 'i16', t.get('trade', 0)],
                  [0x2e, 'i16', t.get('research', 0)]]
        if t.get('stocks'):
            fields.append([0x3e, 'i32', t['stocks'], 4])
        for k in range(t.get('buildings', 0)):
            name = 't%db%d' % (n, k)
            records[name] = random_building(random)
            fields.append([0x154 + random.randrange(36) * 32, 'ptr', {'record': name}])
        globals_ += flat(base, fields)
    for k, (number, owner, type_) in enumerate(units):
        globals_ += [[ORDER_LIST + 4 * k, 'i32', number], [UNITS + number * 0x5c + 6, 'i8', type_],
                     [UNITS + number * 0x5c + 8, 'i8', owner]]
    return {'arguments': {'summary': {'record': 'summary'}, 'player': player}, 'records': records, 'globals': globals_}


def territory(random, owner, buildings=None):
    return dict(owner=owner, unusable=random.random() < 0.15, terrain=random.choice([0, 1, 2, 3, 4, 5]),
                population=random.choice([0, random.randrange(0, 4000), sx16(random.getrandbits(16))]),
                trade=random.choice([0, random.randrange(-20, 200)]), research=random.choice([0, random.randrange(0, 200)]),
                adjustment=random.choice([0, 0, 1, -1]),
                stocks=random.choice([None, [random.randrange(-50, 3000) for _ in range(10)]]),
                buildings=random.randrange(0, 3) if buildings is None else buildings)


def cases(random, runs):
    def world(player, count, owners):
        return {n: territory(random, o) for n, o in zip(range(count), owners)}
    simple = {0: dict(owner=2, population=1000, research=30, trade=10), 1: dict(owner=2, population=400, research=12),
              2: dict(owner=3, population=900, research=99)}
    edges = [
        ('no territories (count 0)', dict(player=2, count=0, territories={})),
        ('count -1', dict(player=2, count=-1, territories=simple)),
        ('count 1: only record 0 is visited', dict(player=2, count=1, territories=simple)),
        ('count 3: records 0 to 2 (record 3 owned but not visited)',
         dict(player=2, count=3, territories={**simple, 3: dict(owner=2, population=5000, research=77)})),
        ('an unusable territory of the player', dict(player=2, count=2,
                                                     territories={0: dict(owner=2, unusable=True, population=1000, research=40),
                                                                  1: dict(owner=2, population=100, research=3)})),
        ('Time Dilation known: credits + 500', dict(player=2, count=3, territories=simple, known=4)),
        ('Time Dilation bit 15 known, player 2 (bits 16 to 31 set by the sign)', dict(player=2, count=3, territories=simple, known=-0x8000)),
        ('current research -1', dict(player=2, count=3, territories=simple, research=-1)),
        ('research done: progress equals the cost', dict(player=2, count=3, territories=simple, research=1, progress=250, cost=250)),
        ('no research points (no territory)', dict(player=4, count=3, territories=simple)),
        ('research points 0x10000 + 5 summed (low word kept)',
         dict(player=1, count=3, territories={0: dict(owner=1, research=32767), 1: dict(owner=1, research=32767),
                                              2: dict(owner=1, research=7)})),
        ('player -1 owns the unowned territories',
         dict(player=-1, count=3, territories={0: dict(owner=-1, population=300, research=4), 1: dict(owner=0),
                                               2: dict(owner=-1, research=5)}, local=3)),
        ('player 0 with units: upkeep', dict(player=0, count=2, territories={0: dict(owner=0, population=600, research=20),
                                                                              1: dict(owner=1)},
                                             units=[(5, 0, 3), (6, 0, 10), (7, 1, 3)], treasury=50)),
        ('treasury -2^31 less upkeep wraps', dict(player=0, count=1, territories={0: dict(owner=0)},
                                                  units=[(5, 0, 3)], treasury=-2 ** 31)),
    ]
    for note, kw in edges:
        c = case(random, **kw)
        c['note'] = note
        yield c
    for _ in range(runs):
        player = random.randrange(0, 7)
        count = random.choice([random.randrange(0, 8), random.randrange(0, 14)])
        owners = [random.choice([player, player, -1, random.randrange(0, 7)]) for _ in range(count + 2)]
        territories = world(player, count + 2, owners)
        units = [(n, random.choice([player, player, random.randrange(0, 7)]), random.randrange(1, 40))
                 for n in random.sample(range(1, 560), random.randrange(0, 6))]
        yield case(random, player, count, territories, treasury=random.choice([random.randrange(-500, 20000), i32(random.getrandbits(32))]),
                   known=random.choice([0, 0, sx16(random.getrandbits(16))]),
                   research=random.choice([random.randrange(0, 36), -1]), points=random.getrandbits(16),
                   units=units, local=random.randrange(0, 7), fast=random.choice([0, 0, 1]),
                   progress=random.choice([None, 0, random.randrange(0, 2000)]))
