# Formula of 0x42306f TerritoryShrineAndArtifactCheck, from
# rewrite\pseudocode\06_buildings\0x42306f_TerritoryShrineAndArtifactCheck.md
# Stubbed on both sides: 0x437021 EventMessagePost and 0x437118 EventMessagePostWithLogValues (called by 0x441aea);
# the calls and their arguments are compared.
# Run as their formula files: 0x428d62 BuildingOfFamilyFind, 0x441aea ArtifactFind (0x440678, 0x44de3b with
# 0x44dd0e and the version limits routine 0x42fdf4 through the pointer 0x479338).
ADDRESS = 0x42306f
KEEP = 30
STUBS = {0x437021: 0, 0x437118: 0}
LIMITS_POINTER = 0x479338
TECHNOLOGIES = 0x498be4
PLAYER_RACE = 0x4ed50e
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x20


def formula(m, territory):
    if m.call(0x428d62, territory, 11, 0, site=0x42307b) != -1:      # 0x423076-0x423081 a Native Shrine
        m.call(0x437021, m.i8(territory + 0x20), 59, territory, 0, 0, 0, site=0x423091)  # 0x423083-0x423091
    if (m.u8(territory + 0x1c) & 0x10) != 0:                         # 0x423096-0x42309a
        m.call(0x441aea, territory, site=0x42309d)                   # 0x42309c-0x42309d
    return None


def case(random, owner, flags, families, known=None):
    """families: {square: family}"""
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': [[0x1c, 'u32', flags], [0x20, 'i8', owner]]}}
    for k, (square, family) in enumerate(families.items()):
        records['b%d' % k] = {'size': BUILDING_SIZE, 'fields': [[5, 'i8', family], [0x14, 'u16', random.choice([0, 30])]]}
        records['territory']['fields'].append([0x154 + square * 32, 'ptr', {'record': 'b%d' % k}])
    g = [[LIMITS_POINTER, 'u32', 0x42fdf4]] + [[PLAYER_RACE + p * 0x25e, 'i8', p] for p in range(7)]
    for t, bits in (known or {}).items():
        g.append([TECHNOLOGIES + t * 40, 'i16', bits])
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records, 'globals': g,
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    edges = [
        ('nothing', 2, 0, {}),
        ('a Native Shrine (family 11)', 2, 0, {7: 11}),
        ('a shrine at square 35', 2, 0, {35: 11}),
        ('other families', 2, 0, {3: 10, 4: 12, 5: 13}),
        ('the artifact flag', 2, 0x10, {}),
        ('shrine and artifact', 3, 0x10, {0: 11}),
        ('flags other than 0x10', 2, 0xffffffef, {}),
        ('artifact, owner knows technologies 1 to 10', 4, 0x10, {}, ),
        ('owner -1 with a shrine', -1, 0, {2: 11}),
    ]
    for k, (note, owner, flags, families) in enumerate(edges):
        known = {t: 1 << 4 for t in range(1, 11)} if k == 7 else None
        c = case(random, owner, flags, families, known)
        c['note'] = note
        yield c
    for _ in range(runs):
        owner = random.randrange(0, 7)
        families = {s: random.choice([11, 11, 13, random.randrange(0, 15)]) for s in random.sample(range(36), random.randrange(0, 4))}
        known = {t: random.getrandbits(7) for t in random.sample(range(1, 36), random.randrange(0, 20))}
        yield case(random, owner, random.choice([0, 0x10, 0x10, random.getrandbits(32)]), families, known)
