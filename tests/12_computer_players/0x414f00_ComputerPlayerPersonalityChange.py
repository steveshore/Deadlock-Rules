# Formula of 0x414f00 ComputerPlayerPersonalityChange, from
# rewrite\pseudocode\12_computer_players\0x414f00_ComputerPlayerPersonalityChange.md
# Its callees ComputerTaskForceEnd 0x41cf43 and ComputerPlayerPersonalitySetup 0x4120a4 run as formulas (their own
# files). The personality setup routines that 0x4120a4 calls through player + 0x46 are stubbed (both sides log the
# call and answer 0): after a change only 0x4117b0 William the Cool and 0x411c9d Psycho Psusie can be reached;
# the other three are listed as well.
ADDRESS = 0x414f00
KEEP = 30
STUBS = {0x4115ba: 0, 0x4117b0: 0, 0x411c9d: 0, 0x411ea8: 0, 0x411ce8: 0}
PLAYERS = 0x4ed50c                      # player records, 0x25e bytes each
TERRITORIES = 0x4f241e                  # territory records, 0x6ce bytes each
CONTINENTS = 0x4b8f78                   # continent records, 0x14e bytes each
PLAYER_COUNT = 0x47fb48                 # i32
CITY_CENTERS_TO_WIN = 0x47fb4c          # i32
TASK_FORCES = 0x4b6904                  # 8 per player, 0x84 bytes each, 0x420 per player


def formula(m, player):
    player_number = player                                           # 0x414f09
    p = u32(PLAYERS + player_number * 0x25e)                         # 0x414f0c-0x414f12
    old_type = m.i8(p + 0x1)                                         # 0x414f18-0x414f1c
    if m.u16(p + 0x6) != 0:                                          # 0x414f1f-0x414f24
        home_territory = u32(TERRITORIES + m.i16(p + 0x6) * 0x6ce)   # 0x414f2a-0x414f34
    else:
        home_territory = 0                                           # 0x414f26-0x414f28
    if home_territory != 0:                                          # 0x414f3a-0x414f3c
        continent = u32(CONTINENTS + m.i8(home_territory + 0x22) * 0x14e)   # 0x414f42-0x414f4c
    else:
        continent = 0                                                # 0x414f3e-0x414f40
    case_index = u32(old_type - 3)                                   # 0x414f52-0x414f55
    if case_index <= 4:                                              # 0x414f58-0x414f5b
        if case_index == 2:                                          # type 5: psusie
            psusie(m, p, continent)
        elif case_index == 4:                                        # type 7: spyder
            spyder(m, p, player_number, continent)
    # changed_check
    if m.i8(p + 0x1) != old_type:                                    # 0x41504a-0x415051
        index = 0                                                    # 0x415053
        while True:
            m.call(0x41cf43, u32(TASK_FORCES + player_number * 0x420 + index * 0x84), site=0x41506a)   # 0x415055-0x41506a
            index += 1                                               # 0x41506f
            if not index < 8:                                        # 0x415070-0x415073
                break
        m.call(0x4120a4, player_number, site=0x415076)               # 0x415075-0x415076
    return None


def psusie(m, p, continent):
    if m.u16(p + 0x6) == 0:                                          # 0x414f81-0x414f86
        return
    if m.i16(continent + 0x12) + m.i16(continent + 0x14) != m.i16(continent + 0x6):   # 0x414f8c-0x414f9c
        return
    if m.i16(continent + 0x6) < m.i32(CITY_CENTERS_TO_WIN):          # 0x414fa2-0x414fac
        return
    roll = m.call(0x440696, site=0x414fb2)
    if u32(roll) % 100 < 10:                                         # 0x414fb7-0x414fc9
        m.set_u8(p + 0x1, 4)


def spyder(m, p, player_number, continent):
    if m.u16(p + 0x6) == 0:                                          # 0x414fcf-0x414fd4
        return
    strong_others = 0                                                # 0x414fd6-0x414fd8
    other = 0                                                        # 0x414fdb
    while other < m.i32(PLAYER_COUNT):                               # 0x414fdd, 0x414fee-0x414ff4
        if player_number != other and m.i32(u32(continent + 0x18 + other * 4)) >= 5:   # 0x414fdf-0x414fe8
            strong_others += 1                                       # 0x414fea
        other += 1                                                   # 0x414fed
    if (m.i16(continent + 0x12) + m.i16(continent + 0x14) + m.i16(continent + 0x10)
            != m.i16(continent + 0x6)):                              # 0x414ff6-0x41500c
        return
    if strong_others == 0:                                           # 0x41500e-0x415012
        roll_william = m.call(0x440696, site=0x415014)
        if u32(roll_william) % 100 < 10:                             # 0x415019-0x415025
            m.set_u8(p + 0x1, 4)                                     # 0x415027
            return
    if strong_others == 1:                                           # 0x41502d-0x415031
        roll_psusie = m.call(0x440696, site=0x415033)
        if u32(roll_psusie) % 100 < 50:                              # 0x415038-0x415046
            m.set_u8(p + 0x1, 5)


# ---------------------------------------------------------------- cases

def roll_of(seed):
    return (u32(seed * 1103515245 + 12345) >> 16) & 0x7fff


def seed_where(random, predicate):
    while True:
        seed = random.getrandbits(32)
        if predicate(roll_of(seed) % 100):
            return seed


def case(random, player, kind, home, continent_number, sizes, levels, player_count=7, need=5,
         seed=None, members=True):
    """sizes: (+0x6 on the continent, +0x10 others, +0x12 the player's seen, +0x14 seen unowned)."""
    p = PLAYERS + player * 0x25e
    g = [[p + 0x1, 'i8', kind], [p + 0x6, 'u16', home], [PLAYER_COUNT, 'i32', player_count],
         [CITY_CENTERS_TO_WIN, 'i32', need]]
    if home:
        t = TERRITORIES + sx16(home) * 0x6ce
        g.append([t + 0x22, 'i8', continent_number])
        c = CONTINENTS + continent_number * 0x14e
        total, others, own, unowned = sizes
        g += [[c + 0x6, 'i16', total], [c + 0x10, 'i16', others], [c + 0x12, 'i16', own], [c + 0x14, 'i16', unowned],
              [c + 0x18, 'bytes', b''.join(v.to_bytes(4, 'little', signed=True) for v in levels).hex()]]
    records = {}
    if members:
        for k in range(3):
            records['unit%d' % k] = {'size': 0x38, 'fields': [[0x36, 'u16', random.randrange(1, 9)]]}
        for index in range(8):
            tf = TASK_FORCES + player * 0x420 + index * 0x84
            g.append([tf + 0x0, 'u32', random.getrandbits(32)])
            g.append([tf + 0x40, 'u32', random.getrandbits(32)])     # the field before the 16 member slots
            if random.random() < 0.4:
                g.append([tf + 0x44 + random.randrange(16) * 4, 'ptr', {'record': 'unit%d' % random.randrange(3)}])
    c = {'arguments': {'player': player}, 'globals': g, 'records': records,
         'first_seed': seed if seed is not None else random.getrandbits(32)}
    return c


def psusie_sizes(random, total):
    own = random.randrange(0, total + 1)
    return (total, random.randrange(0, 5), own, total - own)


def spyder_sizes(random, total):
    others = random.randrange(0, total + 1)
    own = random.randrange(0, total - others + 1)
    return (total, others, own, total - others - own)


def cases(random, runs):
    win = lambda r: r < 10
    lose = lambda r: r >= 10
    half_win = lambda r: r < 50
    half_lose = lambda r: r >= 50
    quiet = [0] * 7
    # Psycho Psusie
    for name, pred in (('roll below 10: becomes William', win), ('roll 10 or more: stays', lose)):
        c = case(random, 2, 5, 12, 3, (6, 0, 4, 2), quiet, need=6, seed=seed_where(random, pred))
        c['note'] = 'Psusie, whole continent hers or unowned, 6 territories, 6 needed, %s' % name
        yield c
    c = case(random, 2, 5, 12, 3, (6, 0, 4, 2), quiet, need=7, seed=seed_where(random, win))
    c['note'] = 'Psusie, 6 territories, 7 needed: no draw'
    yield c
    c = case(random, 2, 5, 12, 3, (6, 1, 4, 1), quiet, need=5, seed=seed_where(random, win))
    c['note'] = 'Psusie, one territory not hers or unowned: no draw'
    yield c
    c = case(random, 2, 5, 0, 0, None, quiet, seed=seed_where(random, win))
    c['note'] = 'Psusie with no home territory'
    yield c
    # Spyder the Spoiler
    for strong in (0, 1, 2):
        levels = [0] * 7
        for k in range(strong):
            levels[k] = 5
        for pred, what in ((win, 'roll below 10'), (lose, 'roll 10 or more'),
                           (half_win, 'roll below 50'), (half_lose, 'roll 50 or more')):
            if strong == 0 and pred in (half_win, half_lose):
                continue
            if strong != 0 and pred in (win, lose):
                continue
            c = case(random, 6, 7, 40, 31, (9, 3, 4, 2), levels, seed=seed_where(random, pred))
            c['note'] = 'Spyder, continent all in use and seen, %d strong other players, %s' % (strong, what)
            yield c
    c = case(random, 6, 7, 40, 31, (9, 3, 4, 2), [5, 0, 0, 0, 0, 0, 4], seed=seed_where(random, half_win))
    c['note'] = 'Spyder, one other at level 5, his own level 4 (himself never counts)'
    yield c
    c = case(random, 1, 7, 40, 31, (9, 3, 4, 2), [0, 9, 0, 0, 0, 0, 0], seed=seed_where(random, win))
    c['note'] = 'Spyder, only his own level 9: no strong other, roll below 10'
    yield c
    c = case(random, 6, 7, 40, 31, (9, 3, 4, 1), quiet, seed=seed_where(random, win))
    c['note'] = 'Spyder, one territory not in use or not seen: no draw'
    yield c
    c = case(random, 6, 7, 40, 31, (9, 3, 4, 2), [0, 0, 0, 0, 5, 0, 0], player_count=4, seed=seed_where(random, win))
    c['note'] = 'Spyder, player count 4: the level-5 player 4 is not counted'
    yield c
    c = case(random, 6, 7, 40, 31, (9, 3, 4, 2), [0, 0, 0, 0, 5, 0, 0], player_count=0, seed=seed_where(random, win))
    c['note'] = 'Spyder, player count 0'
    yield c
    # the other types never change
    for kind in (-1, 0, 1, 2, 3, 4, 6, 8, 127, -128):
        c = case(random, 0, kind, 12, 3, (6, 0, 4, 2), quiet, need=1, seed=seed_where(random, win))
        c['note'] = 'type %d: never changes' % kind
        yield c
    for _ in range(runs):
        kind = random.choice([5, 7, 5, 7, 5, 7, 3, 4, 6, random.randrange(-128, 128)])
        home = random.choice([0, random.randrange(1, 110), random.randrange(1, 110), random.randrange(1, 110)])
        seed = random.choice([None, seed_where(random, lambda r: r < 10), seed_where(random, lambda r: r < 50)])
        total = random.randrange(0, 12)
        sizes = psusie_sizes(random, total) if (kind == 5) == (random.random() < 0.85) else spyder_sizes(random, total)
        if random.random() < 0.2:
            sizes = tuple(random.randrange(-3, 12) for _ in range(4))
        levels = [random.choice([0, 0, 0, 1, 4, 5, 6, random.randrange(-10, 20)]) for _ in range(7)]
        player_count = random.choice([7, 7, 7, random.randrange(0, 9)])
        yield case(random, random.randrange(7), kind, home, random.randrange(32), sizes, levels,
                   player_count=player_count, need=random.choice([random.randrange(0, total + 1), random.randrange(0, total + 1), random.randrange(0, 12)]),
                   seed=seed)
