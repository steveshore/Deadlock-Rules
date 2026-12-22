# Formula of 0x43f579 TaxLevelOfTerritory, from rewrite\pseudocode\04_economy\0x43f579_TaxLevelOfTerritory.md
ADDRESS = 0x43f579
KEEP = 40
PLAYER_TAX_LEVEL = 0x4ed517             # i8, player records (0x25e bytes from 0x4ed50c) + 0xb


def formula(m, player, territory):
    # argument 1 (player) is never read
    level = m.i8(PLAYER_TAX_LEVEL + m.i8(territory + 0x20) * 0x25e)  # 0x43f582-0x43f58c
    level = level + m.i8(territory + 0x26)                           # 0x43f594-0x43f59a
    low = 0                                                          # 0x43f59d-0x43f59f
    if low > level:                                                  # 0x43f5a2-0x43f5b4 (signed)
        level = low
    high = 5                                                         # 0x43f5b7
    if high < level:                                                 # 0x43f5be-0x43f5d0 (signed)
        level = high
    return level                                                     # 0x43f5d3


def case(random, owner, colony_level, adjustment):
    return {'arguments': {'player': random.getrandbits(32), 'territory': {'record': 'territory'}},
            'records': {'territory': {'size': 0x30, 'fields': [[0x20, 'i8', owner], [0x26, 'i8', adjustment]]}},
            'globals': [[PLAYER_TAX_LEVEL + owner * 0x25e, 'i8', colony_level]]}


def cases(random, runs):
    for colony_level in (-128, -1, 0, 1, 2, 3, 4, 5, 6, 127):
        for adjustment in (-1, 0, 1):
            c = case(random, 2, colony_level, adjustment)
            c['note'] = 'colony tax level %d, adjustment %d' % (colony_level, adjustment)
            yield c
    for owner in (-1, 0, 6, 7, -128, 127):
        c = case(random, owner, 3, 1)
        c['note'] = 'owner %d' % owner
        yield c
    c = case(random, 1, 127, 127)
    c['note'] = 'both bytes 127: the sum 254 is held to 5'
    yield c
    c = case(random, 1, -128, -128)
    c['note'] = 'both bytes -128: the sum -256 is held to 0'
    yield c
    for _ in range(runs):
        yield case(random, random.choice([random.randrange(-1, 8), random.randrange(-128, 128)]),
                   random.choice([random.randrange(0, 6), random.randrange(-128, 128)]),
                   random.choice([-1, 0, 1, random.randrange(-128, 128)]))
