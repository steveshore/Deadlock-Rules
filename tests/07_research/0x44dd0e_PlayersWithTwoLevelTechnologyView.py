# Formula of 0x44dd0e PlayersWithTwoLevelTechnologyView, from
# rewrite\pseudocode\07_research\0x44dd0e_PlayersWithTwoLevelTechnologyView.md
ADDRESS = 0x44dd0e
KEEP = 40
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
RACE_ROW_49 = 0x4b88ae                  # u16 per race: two-level technology view; 0 in the exe image


def formula(m):
    mask = 0                                                         # 0x44dd0f
    player = 0                                                       # 0x44dd11
    while True:
        race = m.i8(PLAYER_RACE + player * 0x25e)                    # 0x44dd13-0x44dd19
        if m.u16(RACE_ROW_49 + race * 2) != 0:                       # 0x44dd21-0x44dd2a
            bit = 1 << (player & 31)                                 # 0x44dd2c-0x44dd33
            mask = mask | bit                                        # 0x44dd35
        player = player + 1                                          # 0x44dd37
        if not player < 7:                                           # 0x44dd38-0x44dd3b
            break
    return mask                                                      # 0x44dd3d


def case(races, rows):
    """races: the race of player slots 0 to 6; rows: {race: row 49 value}."""
    g = [[PLAYER_RACE + p * 0x25e, 'i8', race] for p, race in enumerate(races)]
    g += [[RACE_ROW_49 + race * 2, 'u16', value] for race, value in rows.items()]
    return {'globals': g}


def cases(random, runs):
    c = case([0, 1, 2, 3, 4, 5, 6], {})
    c['note'] = 'the exe image: row 49 is 0 for every race'
    yield c
    c = case([0, 1, 2, 3, 4, 5, 6], {3: 1})
    c['note'] = 'races 0 to 6 in slots 0 to 6, race 3 alone has the view'
    yield c
    c = case([3] * 7, {3: 1})
    c['note'] = 'every slot of race 3, which has the view: 127'
    yield c
    c = case([0, 1, 2, 3, 4, 5, 6], {r: 0x100 for r in range(7)})
    c['note'] = 'row 49 is 0x100 for every race (only the high byte set): 127'
    yield c
    c = case([-1, 0, 0, 0, 0, 0, 7], {-1: 1, 7: 0x8000})
    c['note'] = 'races -1 and 7 (outside 0 to 6)'
    yield c
    c = case([1] * 7, {1: 1})
    c['note'] = 'slot 7 is not looked at'
    c['globals'].append([PLAYER_RACE + 7 * 0x25e, 'i8', 1])
    yield c
    for _ in range(runs):
        races = [random.choice([random.randrange(7), random.randrange(7), random.randrange(-128, 128)]) for _ in range(7)]
        rows = {race: random.choice([0, 0, 1, random.getrandbits(16)]) for race in set(races) | set(range(7))}
        yield case(races, rows)
