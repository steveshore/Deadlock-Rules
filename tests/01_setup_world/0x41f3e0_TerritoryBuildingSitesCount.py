# Formula of 0x41f3e0 TerritoryBuildingSitesCount, from
# rewrite\pseudocode\01_setup_world\0x41f3e0_TerritoryBuildingSitesCount.md
ADDRESS = 0x41f3e0
KEEP = 30
TERRITORY_SIZE = 0x6ce


def formula(m, territory):
    sites = 0                                                        # 0x41f3e7
    square = 0                                                       # 0x41f3e9
    while True:
        if m.u16(territory + 0x142 + square * 32) != 0xfff:          # 0x41f3eb-0x41f3fc (whole word)
            sites = sites + 1
        square = square + 1                                          # 0x41f3fd
        if not square < 36:                                          # 0x41f3fe-0x41f401
            break
    return sites                                                     # 0x41f403


def case(words):
    """words: {square: type word}; squares not named hold 0"""
    return {'arguments': {'territory': {'record': 'territory'}},
            'records': {'territory': {'size': TERRITORY_SIZE,
                                      'fields': [[0x142 + s * 32, 'u16', w] for s, w in words.items()]}}}


def cases(random, runs):
    edges = [
        ('all words 0: 36 sites', {}),
        ('all 0xfff: 0 sites', {s: 0xfff for s in range(36)}),
        ('35 of 0xfff, square 35 a site', {s: 0xfff for s in range(35)}),
        ('0x1fff, 0xffff, 0x0fff with flags (whole word)', {0: 0x1fff, 1: 0xffff, 2: 0x8fff, 3: 0xfff}),
        ('square 0 only 0xfff', {0: 0xfff}),
    ]
    for note, words in edges:
        c = case(words)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case({s: random.choice([0xfff, 0xfff, 0, random.randrange(0, 0x40), random.getrandbits(16)])
                    for s in range(36)})
