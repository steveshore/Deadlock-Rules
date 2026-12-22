# Formula of 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose, from
# rewrite\pseudocode\12_computer_players\0x4140a9_ComputerPlayerEnemyAndTaskForceKindChoose.md
# Its callees SpyMissionAllowedForPlayerAndUnitType 0x455c5c and ComputerPlayerTerritoryNeighborRivalFind
# 0x41f30c run as formulas (their own files); nothing is stubbed.
ADDRESS = 0x4140a9
KEEP = 24
PLAYERS = 0x4ed50c                      # player records, 0x25e bytes each: + 0x1 type, + 0x2 race
PLAYER_COUNT = 0x47fb48                 # u32
COMPUTER_FLAGS = 0x47fb5c               # u8, bit 0x40: computers ally against humans
TERRITORY_COUNT = 0x47fb68              # i16
DIPLOMACY_ODDS = 0x4b526c               # i32, 7 x 7
CONTINENTS = 0x4b8f78                   # continent records, 0x14e bytes each
CONTINENT_COUNT = 0x571db4              # i32
TERRITORIES = 0x4f241e                  # territory records, 0x6ce bytes each
GHOSTS_FLAG = 0x4b85e4                  # u32 per player
RACE_SPY_ABILITY = 0x4b88a0             # u16 per race
ADVANCED_CLOAKING_KNOWN_BY = 0x4990e4   # i16


def counts_for_player(m, rival):
    """The computer flag test: (u8[0x47fb5c] & 0x40) == 0 or the rival's type is below 3."""
    return (m.u8(COMPUTER_FLAGS) & 0x40) == 0 or m.i8(u32(0x4ed50d + rival * 0x25e)) < 3


def formula(m, player, ghosts, kind, continent_out):
    best_player = -1                                                 # 0x4140b5
    best_odds = 10000                                                # 0x4140bc
    use_ghosts = 1 if ghosts != 0 else 0                             # 0x4140c3-0x4140c7
    if use_ghosts == 0 and m.call(0x455c5c, player, 1, site=0x4140ce) != 0:      # 0x4140c9-0x4140d3
        draw = m.call(0x440696, site=0x4140d5)
        use_ghosts = 1 if (draw & 3) == 0 else 0                     # 0x4140da-0x4140dc
    if use_ghosts != 0:                                              # 0x4140de
        m.set_u32(u32(GHOSTS_FLAG + player * 4), 1)
        attack_kind = 9                                              # 0x4140e9-0x4140f0
    else:
        m.set_u32(u32(GHOSTS_FLAG + player * 4), 0)                  # 0x4140f2-0x4140f4
        attack_kind = 3                                              # 0x4140fb
    kind_out = kind                                                  # 0x414102
    m.set_u32(kind_out, 0)                                           # 0x414105-0x414107

    # pass 1
    territory = 0x4f2aec                                             # 0x414109-0x41410e
    while territory <= u32(TERRITORIES + m.i16(TERRITORY_COUNT) * 0x6ce):      # 0x41417b-0x414190 (unsigned)
        if m.i8(territory + 0x20) == player and m.u8(territory + 0x7e) != 0:  # 0x414110-0x41411c
            rival = m.call(0x41f30c, player, territory, site=0x414120)        # 0x41411e-0x414125
            if rival != -1:                                          # 0x414127-0x41412a
                odds = m.i32(u32(DIPLOMACY_ODDS + player * 28 + rival * 4))
                if odds < best_odds:                                 # 0x41412c-0x414140
                    if counts_for_player(m, rival):                  # 0x414142-0x41415c
                        best_odds = odds                             # 0x41415e-0x41416f
                        best_player = rival                          # 0x414172
        territory = territory + 0x6ce                                # 0x414175
    if best_player != -1:                                            # 0x414196-0x41419a
        m.set_u32(kind, attack_kind)                                 # 0x41419c-0x4141a2
        return best_player

    # pass 2
    continent = CONTINENTS                                           # 0x4141ac-0x4141b1
    while m.i16(continent + 0x0) < m.i32(CONTINENT_COUNT):           # 0x41423e-0x414247
        if m.i16(continent + 0x12) > 0 and m.i16(continent + 0x10) > 0:       # 0x4141b6-0x4141c2
            draw = m.call(0x440696, site=0x4141c4)
            first_candidate = u32(draw) % m.u32(PLAYER_COUNT)        # 0x4141c9-0x4141d1
            candidate = first_candidate                              # 0x4141d3
            while True:
                if m.i32(u32(continent + 0x18 + candidate * 4)) >= 5 and candidate != player:   # 0x4141d5-0x4141de
                    odds = m.i32(u32(DIPLOMACY_ODDS + player * 28 + candidate * 4))
                    if odds < best_odds:                             # 0x4141e0-0x4141f4
                        if counts_for_player(m, candidate):          # 0x4141f6-0x414210
                            best_odds = odds                         # 0x414212-0x414223
                            best_player = candidate                  # 0x414226
                candidate = candidate + 1                            # 0x414229
                if candidate >= m.i32(PLAYER_COUNT):                 # 0x41422a-0x414232
                    candidate = 0
                if not candidate != first_candidate:                 # 0x414234-0x414236
                    break
        continent = continent + 0x14e                                # 0x414238
    if best_player != -1:                                            # 0x41424d-0x414251
        m.set_u32(kind, attack_kind)                                 # 0x414253-0x414259
        return best_player

    # pass 3
    result_kind = None                                               # not set before this pass
    continent_number = 0                                             # 0x414263-0x414265
    while continent_number < m.i32(CONTINENT_COUNT):                 # 0x414395-0x41439b
        if (m.i16(u32(0x4b8f88 + continent_number * 0x14e)) > 0
                and m.i32(u32(0x4b8f90 + continent_number * 0x14e + player * 4)) >= 1):  # 0x41426a-0x414290
            draw = m.call(0x440696, site=0x414296)
            first_candidate = u32(draw) % m.u32(PLAYER_COUNT)        # 0x41429b-0x4142a3
            candidate = first_candidate                              # 0x4142a5
            while True:
                if (m.i32(u32(0x4b8f90 + continent_number * 0x14e + candidate * 4)) >= 5
                        and candidate != player):                    # 0x4142a7-0x4142c0
                    odds = m.i32(u32(DIPLOMACY_ODDS + player * 28 + candidate * 4))
                    if m.u16(u32(0x4b8f8c + continent_number * 0x14e)) == 0:      # 0x4142c6-0x4142d5
                        if odds < best_odds:                         # 0x4142d7-0x4142eb
                            if counts_for_player(m, candidate):      # 0x4142f1-0x41430b
                                best_odds = odds                     # 0x41430d-0x41431e
                                best_player = candidate              # 0x414321
                                result_kind = attack_kind            # 0x414324-0x41432a
                    else:
                        if odds < best_odds:                         # 0x41432c-0x414340
                            if counts_for_player(m, candidate):      # 0x414342-0x41435c
                                best_odds = odds                     # 0x41435e-0x41436f
                                best_player = candidate              # 0x414372
                                result_kind = 4                      # 0x414375
                                m.set_u32(continent_out, continent_number)      # 0x41437c-0x41437f
                candidate = candidate + 1                            # 0x414381
                if candidate >= m.i32(PLAYER_COUNT):                 # 0x414382-0x41438a
                    candidate = 0
                if not candidate != first_candidate:                 # 0x41438c-0x41438e
                    break
        continent_number = continent_number + 1                      # 0x414394
    if best_player != -1:                                            # 0x4143a1-0x4143a5
        m.set_u32(kind, result_kind)                                 # 0x4143a7-0x4143ad
        return best_player
    return -1                                                        # 0x4143b4


# ---------------------------------------------------------------- cases

def i32_bytes(values):
    return b''.join((v & 0xffffffff).to_bytes(4, 'little') for v in values).hex()


def world(random, player, ghosts=0, race=0, ability=0, known_by=0, types=None, flags=0, player_count=7,
          odds=None, territories=(), continents=(), same_output=False, seed=None):
    """territories: list of (owner, cells, [7 neighbour words], [7 seen bytes]) for territory numbers 0, 1, ...;
    continents: list of (others +0x10, own +0x12, unowned +0x14, [7 levels]) for continents 0, 1, ...;
    the territory count is len(territories) - 1, the continent count len(continents)."""
    types = types if types is not None else [4] * 7
    odds = odds if odds is not None else [random.randrange(0, 12000) for _ in range(49)]
    g = [[PLAYERS + player * 0x25e + 0x2, 'i8', race], [RACE_SPY_ABILITY + race * 2, 'u16', ability],
         [ADVANCED_CLOAKING_KNOWN_BY, 'i16', known_by], [COMPUTER_FLAGS, 'u8', flags],
         [PLAYER_COUNT, 'u32', player_count], [DIPLOMACY_ODDS, 'bytes', i32_bytes(odds)],
         [TERRITORY_COUNT, 'i16', max(len(territories) - 1, 0)], [CONTINENT_COUNT, 'i32', len(continents)]]
    for q in range(7):
        g.append([PLAYERS + q * 0x25e + 0x1, 'i8', types[q]])
    for n, (owner, cells, words, seen) in enumerate(territories):
        t = TERRITORIES + n * 0x6ce
        g += [[t + 0x20, 'i8', owner], [t + 0x7e, 'u8', cells],
              [t + 0x5c0, 'bytes', b''.join((w & 0xffff).to_bytes(2, 'little') for w in words).hex()],
              [t + 0x66, 'bytes', bytes(seen).hex()]]
    for n, (others, own, unowned, levels) in enumerate(continents):
        c = CONTINENTS + n * 0x14e
        g += [[c + 0x0, 'i16', n], [c + 0x10, 'i16', others], [c + 0x12, 'i16', own], [c + 0x14, 'u16', unowned],
              [c + 0x18, 'bytes', i32_bytes(levels)]]
    g.append([CONTINENTS + len(continents) * 0x14e, 'i16', len(continents)])     # the record after the last ends pass 2
    records = {'kind': {'size': 4, 'fields': [[0, 'u32', random.getrandbits(32)]]}}
    arguments = {'player': player, 'ghosts': ghosts, 'kind': {'record': 'kind'}}
    if same_output:
        arguments['continent'] = {'record': 'kind'}
    else:
        records['continent'] = {'size': 4, 'fields': [[0, 'u32', random.getrandbits(32)]]}
        arguments['continent'] = {'record': 'continent'}
    return {'arguments': arguments, 'globals': g, 'records': records,
            'first_seed': seed if seed is not None else random.getrandbits(32)}


def neighbour_words(numbers):
    words = [0] * 7
    for n in numbers:
        words[n >> 4] |= 1 << (n & 15)
    return words


def random_world(random):
    player = random.randrange(7)
    player_count = random.choice([7, 7, 7, random.randrange(1, 8)])
    count = random.choice([0, 3, 6, 10, 16])
    territories = []
    for n in range(count + 1):
        owner = random.choice([-1, player, player, random.randrange(7)])
        cells = random.choice([0, 1, 1, random.randrange(256)])
        near = [k for k in range(count + 1) if k != n and random.random() < 0.25]
        seen = [random.choice([0, 0, 1]) for _ in range(7)]
        territories.append((owner, cells, neighbour_words(near), seen))
    continents = []
    for n in range(random.choice([0, 1, 3, 5, 8])):
        levels = [random.choice([0, 0, 1, 4, 5, 6, random.randrange(-3, 10)]) for _ in range(7)]
        continents.append((random.choice([0, 0, 1, 2, -1]), random.choice([0, 1, 2, -1]),
                           random.choice([0, 0, 1, 3]), levels))
    odds = [random.choice([random.randrange(0, 12000), 10000, 9999, 5000, random.randrange(-100, 100)])
            for _ in range(49)]
    types = [random.choice([1, 2, 3, 4, 5, 6, 7, -1]) for _ in range(7)]
    return world(random, player, ghosts=random.choice([0, 0, 0, 1, 2]), race=random.randrange(7),
                 ability=random.choice([0, 0, 1]), known_by=random.choice([0, 0, random.getrandbits(7)]),
                 types=types, flags=random.choice([0, 0x40, 0x40, random.getrandbits(8)]), player_count=player_count,
                 odds=odds, territories=territories, continents=continents, same_output=random.random() < 0.2)


def cases(random, runs):
    # Ghosts choice
    for ghosts in (0, 1, -1):
        for ability in (0, 1):
            for seed in (0, 1, 2, 3, 0xdeadbeef):
                c = world(random, 2, ghosts=ghosts, ability=ability, seed=seed)
                c['note'] = 'ghosts argument %d, Spy ability %d, seed %d, no territories or continents: -1' % (
                    ghosts, ability, seed)
                yield c
    c = world(random, 2, known_by=1 << 2, seed=0)
    c['note'] = 'Advanced Cloaking known lets Laser Squads spy: Ghosts on a draw & 3 of 0'
    yield c
    # pass 1
    odds = [5000] * 49
    odds[3 * 7 + 5] = 100
    odds[3 * 7 + 6] = 50
    t = [(-1, 0, [0] * 7, [0] * 7) for _ in range(6)]
    t[1] = (3, 1, neighbour_words([2, 4]), [0] * 7)
    t[2] = (5, 1, [0] * 7, [0] * 7)
    t[4] = (6, 1, [0] * 7, [0, 0, 0, 1, 0, 0, 0])
    t[2] = (5, 1, [0] * 7, [0, 0, 0, 1, 0, 0, 0])
    c = world(random, 3, odds=odds, territories=t)
    c['note'] = 'pass 1: territory 1 borders 2 (owner 5, odds 100) and 4 (owner 6, odds 50): the first seen is 5'
    yield c
    t5 = list(t)
    t5[5] = (3, 1, neighbour_words([4]), [0] * 7)
    c = world(random, 3, odds=odds, territories=t5)
    c['note'] = 'pass 1: a second own territory borders 4 (owner 6, lower odds): 6 wins'
    yield c
    t0 = list(t)
    t0[1] = (3, 0, neighbour_words([2, 4]), [0] * 7)
    c = world(random, 3, odds=odds, territories=t0)
    c['note'] = 'pass 1: the own territory has no world cells: not in use, -1'
    yield c
    for flags, types in ((0x40, [4] * 7), (0x40, [4, 4, 4, 4, 4, 2, 4]), (0x40, [4, 4, 4, 4, 4, -1, 4]), (0xbf, [4] * 7)):
        c = world(random, 3, odds=odds, territories=t, flags=flags, types=types)
        c['note'] = 'pass 1: computer flags 0x%x, type of player 5 is %d' % (flags, types[5])
        yield c
    o = list(odds)
    o[3 * 7 + 5] = 10000
    c = world(random, 3, odds=o, territories=t)
    c['note'] = 'pass 1: odds 10,000 never count'
    yield c
    o[3 * 7 + 5] = -0x80000000
    c = world(random, 3, odds=o, territories=t)
    c['note'] = 'pass 1: the lowest odds -2147483648'
    yield c
    # pass 2
    levels = [0, 5, 0, 5, 0, 7, 0]
    for seed in (0, 1, 2, 3, 4, 5, 6):
        c = world(random, 3, odds=[7] * 49, continents=[(0, 0, 0, [9] * 7), (2, 1, 0, levels)], seed=seed)
        c['note'] = 'pass 2: equal odds on continent 1, the circle start decides (seed %d)' % seed
        yield c
    c = world(random, 3, odds=[7] * 49, continents=[(2, 1, 0, levels)], player_count=0)
    c['note'] = 'pass 2: player count 0: division by zero'
    yield c
    c = world(random, 3, odds=[7] * 49, continents=[(2, 1, 0, levels)] * 3, player_count=3)
    c['note'] = 'pass 2: player count 3: only players 0 to 2 are looked at'
    yield c
    # pass 3
    for unowned in (0, 1):
        c = world(random, 3, odds=[7] * 49, continents=[(0, 1, 0, [0] * 7), (2, 0, unowned, [0, 0, 6, 1, 0, 0, 0])])
        c['note'] = 'pass 3: continent 1, own level 1, player 2 at level 6, unowned territories %d' % unowned
        yield c
    o = [9000] * 49
    o[3 * 7 + 2] = 100
    o[3 * 7 + 4] = 50
    c = world(random, 3, odds=o, continents=[(1, 0, 3, [0, 0, 6, 1, 0, 0, 0]), (1, 0, 0, [0, 0, 0, 2, 9, 0, 0])])
    c['note'] = 'pass 3: Colonize Cont. on continent 0, then a lower-odds Attack on continent 1 (the continent stays 0)'
    yield c
    c = world(random, 3, odds=o, continents=[(1, 0, 3, [0, 0, 6, 1, 0, 0, 0])], same_output=True)
    c['note'] = 'pass 3: kind and continent the same variable (as the personalities pass them)'
    yield c
    for _ in range(runs):
        yield random_world(random)
