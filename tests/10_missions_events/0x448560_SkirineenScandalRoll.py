# Formula of 0x448560 SkirineenScandalRoll, from
# rewrite\pseudocode\10_missions_events\0x448560_SkirineenScandalRoll.md
# Stubbed on both sides (each logs its call and arguments, answers 0): EventMessagePost 0x437021,
# TerritoryWorkersAssignAutomatically 0x4281d3 (407 bytes with two callees of its own) and
# RiotEffectsOnTerritory 0x440045 (a routine of another lot; its draws are therefore not in these vectors).
# SkirineenDealLogClear 0x448525 and RandomBelowLimit 0x440678 run as their own formula files.
ADDRESS = 0x448560
KEEP = 40
STUBS = {0x437021: 0, 0x4281d3: 0, 0x440045: 0}
LOG = 0x574c5c                          # deal log: 7 rows of 25 entries of 8 bytes
PLAYERS = 0x4ed50c                      # player records of 0x25e bytes: + 2 i8 race, + 0xa i8 scandal count
DEAL_BASE_CHANCE = 0x4808b4             # i16 by kind of deal, 4 bytes a kind
DEAL_SEVERITY = 0x4808b6                # i16 by kind of deal
RACE_SCANDAL = 0x4b8876                 # i16, race table row 45, by race
SEVERITY_HERE = 0x4808c4                # i16, 6 bytes a severity
SEVERITY_ELSEWHERE = 0x4808c6
SEVERITY_RIOT = 0x4808c8
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
TERRITORY_SIZE = 0x6ce


def formula(m):
    colony = 0                                                                       # 0x448569-0x44856b
    while True:
        entry_index = 0                                                              # 0x44856e-0x448570
        while True:
            entry = LOG + colony * 200 + entry_index * 8                             # 0x448573-0x448582
            if m.u16(entry + 0) != 0xffff:                                           # 0x448588-0x44858c
                player = u32(PLAYERS + i32(m.i16(entry + 0) * 0x25e))                # 0x448592-0x4485a1
                kind = m.i16(entry + 4)                                              # 0x4485a4
                base_chance = m.i16(u32(DEAL_BASE_CHANCE + kind * 4))                # 0x4485a8
                race_factor = m.i16(u32(RACE_SCANDAL + m.i8(player + 2) * 2))        # 0x4485b0-0x4485b7
                chance = quotient(i32(base_chance * race_factor), 100)               # 0x4485bf-0x4485c9
                chance = i32(chance + quotient(m.i16(entry + 6), 20))                # 0x4485cb-0x4485d7
                if m.i16(entry + 2) > 0 and m.i16(entry + 2) <= m.i16(TERRITORY_COUNT):   # 0x4485d9-0x4485ef
                    territory = u32(TERRITORIES + m.i16(entry + 2) * TERRITORY_SIZE) # 0x4485f5-0x4485ff
                    if u32(m.call(0x440678, 100, 0x4809e2, site=0x44860c)) < u32(chance):   # 'Scandal' 0x448605-0x448613
                        severity_sum = m.i8(player + 0xa) + m.i16(u32(DEAL_SEVERITY + kind * 4))   # 0x448619-0x44862e
                        severity_cap = 4                                             # 0x448631
                        severity = severity_sum                                      # 0x448638-0x448648
                        if severity_cap < severity_sum:                              # 0x44863b-0x448643
                            severity = severity_cap
                        loss_here = m.i16(u32(SEVERITY_HERE + severity * 6))         # 0x44864a-0x44864d
                        loss_elsewhere = m.i16(u32(SEVERITY_ELSEWHERE + severity * 6))   # 0x448655-0x448660
                        riot_chance = m.i16(u32(SEVERITY_RIOT + severity * 6))       # 0x448663-0x44866e
                        cut = m.call(0x440678, loss_here, 0x4809ea, site=0x448677)   # 'Scandal2' 0x448671-0x448677
                        m.set_u8(territory + 0x27, m.u8(territory + 0x27) - ((cut + loss_here) & 0xff))   # 0x44867c-0x448680
                        morale = m.i8(territory + 0x27)                              # 0x448683-0x448687
                        zero = 0                                                     # 0x44868a-0x44868c
                        kept = morale                                                # 0x44868f-0x44869f
                        if zero > morale:                                            # 0x448692-0x44869a
                            kept = zero
                        m.set_u8(territory + 0x27, kept)                             # 0x4486a1
                        m.call(0x437021, m.i16(entry + 0), 70, territory, 0, 0, 0, site=0x4486b1)   # 0x4486a4-0x4486b1
                        if u32(m.call(0x440678, 100, 0x4809f3, site=0x4486bd)) < u32(riot_chance):   # 'Scandal3' 0x4486b6-0x4486c5
                            killed = u32(m.call(0x440678, m.i16(territory + 0x30) + 3, 0, site=0x4486d4)) >> 2   # 'Scandal4' 0x4486c7-0x4486db
                            m.call(0x437021, m.i8(territory + 0x20), 62, territory, killed, 0, 0, site=0x4486eb)   # 0x4486de-0x4486eb
                            m.call(0x440045, territory, killed, site=0x4486f2)       # 0x4486f0-0x4486f2
                        if loss_elsewhere != 0:                                      # 0x4486f7-0x4486fb
                            other_index = 0                                          # 0x4486fd-0x4486ff
                            while m.i16(TERRITORY_COUNT) >= other_index:             # 0x448702, 0x44873c-0x448746
                                other = u32(TERRITORIES + other_index * TERRITORY_SIZE)   # 0x448704-0x44870b
                                if other != territory and m.i8(other + 0x20) == m.i16(entry + 0):   # 0x448711-0x44871e
                                    other_cut = m.call(0x440678, loss_elsewhere, 0x480a05, site=0x448728)   # 'Scandal5'
                                    m.set_u8(other + 0x27, m.u8(other + 0x27) - ((other_cut + loss_elsewhere) & 0xff))   # 0x44872d-0x448730
                                    m.call(0x4281d3, other, site=0x448734)           # 0x448733-0x448734
                                other_index = other_index + 1                        # 0x448739
                        m.call(0x4281d3, territory, site=0x448749)                   # 0x448748-0x448749
            entry_index = entry_index + 1                                            # 0x44874e
            if not entry_index < 25:                                                 # 0x44874e-0x448755
                break
        colony = colony + 1                                                          # 0x44875b
        if not colony < 7:                                                           # 0x44875b-0x448762
            break
    m.call(0x448525, site=0x448768)                                                  # SkirineenDealLogClear
    return None


def case(random, count, entries, players=None, territories=None, race_factors=None):
    """entries: {(colony, index): (player word, territory number, kind, credits word)};
    players: {player: (race, scandal count)}; territories: {number: (owner, morale, population)}; None: random."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    for (colony, index), (player, number, kind, credits) in sorted(entries.items()):
        e = LOG + colony * 200 + index * 8
        g += [[e, 'u16', player], [e + 2, 'i16', number], [e + 4, 'i16', kind], [e + 6, 'i16', credits]]
    players = players or {}
    for p in range(0, 7):
        race, scandals = players.get(p, (random.randrange(0, 7), 0))
        g += [[PLAYERS + p * 0x25e + 2, 'i8', race], [PLAYERS + p * 0x25e + 0xa, 'i8', scandals]]
    race_factors = race_factors or {}
    for race in range(0, 7):
        g.append([RACE_SCANDAL + race * 2, 'i16', race_factors.get(race, random.choice([100, 100, 150]))])
    territories = territories or {}
    for number in range(0, max(count, 0) + 2):
        owner, morale, population = territories.get(number, (None, None, None))
        t = TERRITORIES + number * TERRITORY_SIZE
        g += [[t + 0x20, 'i8', random.randrange(-1, 7) if owner is None else owner],
              [t + 0x27, 'i8', random.choice([0, 1, 5, 50, 100, 127, -128, random.randrange(-128, 128)]) if morale is None else morale],
              [t + 0x30, 'i16', random.choice([0, 1, 100, random.randrange(0, 3000), random.randrange(-32768, 32768)])
               if population is None else population]]
    return {'globals': g, 'second_seed': random.getrandbits(64)}


def random_entries(random, count, n):
    out = {}
    for _ in range(n):
        out[(random.randrange(7), random.randrange(25))] = (
            random.choice([0, 1, 2, 3, 4, 5, 6, 0xffff, random.randrange(0, 7)]),
            random.choice([random.randrange(1, count + 1)] * 4 + [0, -1, count + 1]),
            random.choice([0, 1, 2, 3]), random.choice([0] * 8 + [random.randrange(-32768, 32768)]))
    return out


def cases(random, runs):
    c = case(random, 3, {})
    c['note'] = 'the deal log as the exe image holds it'
    yield c
    for kind in (0, 1, 2, 3):
        for race_factor in (100, 150):
            c = case(random, 4, {(0, 0): (2, 1, kind, 0), (6, 24): (2, 4, kind, 0)},
                     players={2: (1, 0)}, race_factors={1: race_factor},
                     territories={1: (2, 50, 400), 2: (2, 90, 100), 3: (5, 60, 50), 4: (2, 3, 7)})
            c['note'] = 'kind %d, race factor %d, rows 0 and 6, entries 0 and 24' % (kind, race_factor)
            yield c
    for credits in (2000, 20, 19, -20, -2000, -32768, 32767):
        c = case(random, 2, {(1, 3): (1, 2, 1, credits)}, players={1: (0, 0)}, race_factors={0: 100})
        c['note'] = 'credits word %d' % credits
        yield c
    for scandals in (1, 2, 3, 10, -1, -5, 127, -128):
        c = case(random, 3, {(3, 7): (3, 2, 3, 2000)}, players={3: (4, scandals)},
                 territories={1: (3, 100, 500), 2: (3, 100, 1000), 3: (3, 100, 30)})
        c['note'] = 'scandal count %d (severity cap and negative severities), chance raised by credits' % scandals
        yield c
    for number in (0, -1, 3, 4, -32768):
        c = case(random, 3, {(2, 2): (4, number, 2, 2000)})
        c['note'] = 'territory number %d with count 3' % number
        yield c
    for morale in (0, 1, 2, 127, -128, -1):
        c = case(random, 2, {(0, 5): (0, 1, 3, 3000)}, players={0: (2, 2)},
                 territories={0: (0, morale, 10), 1: (0, morale, 300), 2: (0, morale, -3)})
        c['note'] = 'morale %d everywhere, severity 4, chance raised by credits' % morale
        yield c
    for population in (-3, -4, -2, 0, 32767, -32768):
        c = case(random, 1, {(0, 0): (1, 1, 3, 3000)}, players={1: (3, 3)}, territories={1: (1, 50, population)})
        c['note'] = 'population %d on a riot path' % population
        yield c
    c = case(random, 2, {(0, 0): (0xffff, 1, 3, 3000), (0, 1): (7, 1, 3, 3000), (0, 2): (0xfffe, 2, 3, 3000)})
    c['note'] = 'player words 0xffff (free), 7 and 0xfffe (-2)'
    yield c
    c = case(random, 0, {(0, 0): (1, 1, 1, 3000)})
    c['note'] = 'territory count 0'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 7)
        yield case(random, count, random_entries(random, count, random.randrange(1, 8)),
                   players={p: (random.randrange(0, 7), random.choice([0, 0, 0, 1, 2, -1])) for p in range(7)})
