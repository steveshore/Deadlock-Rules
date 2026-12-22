# Formula of 0x44dfdc TechnologyTableReset, from rewrite\pseudocode\07_research\0x44dfdc_TechnologyTableReset.md
# PlayersWithTwoLevelTechnologyView 0x44dd0e and the memory fill 0x45f34c run as their own formula files.
ADDRESS = 0x44dfdc
KEEP = 40
TECHNOLOGIES = 0x498be4                 # 36 records of 40 bytes: + 0 known-by, + 2 visible-to, + 6 progress x 7, + 0x1c level
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
RACE_ROW_49 = 0x4b88ae                  # u16 per race: two-level technology view; 0 in the exe image


def formula(m):
    technology = TECHNOLOGIES                                        # 0x44dfe2
    two_level_players = m.call(0x44dd0e, site=0x44dfe7)              # 0x44dfe7-0x44dfec
    index = 0                                                        # 0x44dfee
    while True:
        if m.u16(technology + 0x1c) == 1:                            # 0x44dff0-0x44dff5
            m.set_u16(technology + 0x2, 0x7f)                        # 0x44dff7-0x44dffd
        elif m.u16(technology + 0x1c) == 2:                          # 0x44dfff-0x44e004
            m.set_u16(technology + 0x2, two_level_players & 0xffff)  # 0x44e006-0x44e00a
        else:
            m.set_u16(technology + 0x2, 0)                           # 0x44e00c
        m.set_u16(technology + 0, 0)                                 # 0x44e012
        m.call(0x45f34c, technology + 0x6, 0, 0xe, site=0x44e01f)    # 0x44e017-0x44e024 memset
        index = index + 1                                            # 0x44e027
        technology = technology + 0x28                               # 0x44e028
        if not index < 0x24:                                         # 0x44e02b-0x44e02e
            break
    return None


def case(random, levels=None, races=None, view_races=(), junk=0):
    g = []
    for t, level in (levels or {}).items():
        g.append([TECHNOLOGIES + t * 40 + 0x1c, 'u16', level])
    for p, race in enumerate(races or []):
        g.append([PLAYER_RACE + p * 0x25e, 'i8', race])
    for race in view_races:
        g.append([RACE_ROW_49 + race * 2, 'u16', random.choice([1, 0x8000, 0xffff])])
    for _ in range(junk):
        t = random.randrange(36)
        g.append([TECHNOLOGIES + t * 40 + random.choice([0, 2, 6, 8, 0x12, 0x14]), 'u16', random.getrandbits(16)])
    return {'globals': g}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    yield noted(case(random), 'the exe image levels, every race of view 0')
    yield noted(case(random, races=list(range(7)), view_races=[2, 5], junk=60),
                'races 0 to 6, races 2 and 5 with the two-level view; junk in known, visible and progress')
    yield noted(case(random, levels={t: t % 4 for t in range(36)}, races=[3] * 7, view_races=[3]),
                'levels 0 to 3 in turn; every player of a two-level race (mask 0x7f)')
    yield noted(case(random, levels={t: 0x10001 & 0xffff for t in range(36)}), 'level 1 everywhere')
    yield noted(case(random, levels={0: 2, 1: 2, 35: 2}, races=[0, 1, 2, 3, 4, 5, 6], view_races=[6]),
                'level 2 with only player 6 two-level (mask 0x40)')
    yield noted(case(random, levels={t: random.choice([0xffff, 0x8001, 0x101, 0x201, 3]) for t in range(36)}),
                'levels whose low byte or high bits look like 1 or 2 (a 16-bit compare)')
    for _ in range(runs):
        levels = {t: random.choice([0, 1, 2, 3, 4, random.getrandbits(16)]) for t in random.sample(range(36), random.randrange(37))}
        races = [random.choice([random.randrange(7), random.randrange(-128, 128)]) for _ in range(7)]
        views = random.sample(range(7), random.randrange(4))
        yield case(random, levels, races, views, random.randrange(0, 20))
