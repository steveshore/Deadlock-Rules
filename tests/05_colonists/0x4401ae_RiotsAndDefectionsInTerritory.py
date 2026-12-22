# Formula of 0x4401ae RiotsAndDefectionsInTerritory, from
# rewrite\pseudocode\05_colonists\0x4401ae_RiotsAndDefectionsInTerritory.md
# Callees that run as their own formula files: HappyAndUnhappyColonistIcons 0x440114, RandomBelowLimit 0x440678,
# SuppressionMoraleOfTerritory 0x43fcd5, DefectionTargetTerritory 0x43ff99, TechnologyToStealPick 0x450fc8,
# TechnologyLearn 0x44de3b (with 0x44dd0e and the version limit routine 0x42fdf4 the case puts in 0x479338),
# MoraleForecastOfTerritory 0x43fd2c (with 0x45f34c, 0x43f579, 0x43fd06) and RiotEffectsOnTerritory 0x440045
# (with 0x4295cd and 0x42958a).
# Stubbed on both sides (calls and arguments compared):
#   EventMessagePost 0x437021 and EventMessagePostWithLogValues 0x437118 (answer 0; the message boundary);
#   AttackOfMapUnit 0x423b25 (answer made from the unit's address, as in 0x43fcd5's file);
#   ReachableTerritoriesSearch 0x422f48 (answer 0, as in 0x43ff99's file: the cases set the reached marks and
#   route costs it would leave).
# The territory that riots is the heap record 'territory'; the receiving territories are records of the exe's
# territory table (0x4f241e), as 0x43ff99 walks that table.
ADDRESS = 0x4401ae
KEEP = 40
# The stack is left out of the comparison: 0x440045's formula keeps its locals at the stack addresses of a call
# from the harness (its own file), not at the deeper ones of a call from here. Stack bytes are not outputs.
IGNORE_WRITES = [(0x0FE00000, 0x100000)]


def attack_of_unit(arguments):
    return (arguments[0] >> 5) % 37 + 1


STUBS = {0x437021: 0, 0x437118: 0, 0x423b25: attack_of_unit, 0x422f48: 0}
PLAYER_RACE = 0x4ed50e                  # i8, player records (0x25e bytes from 0x4ed50c) + 2
PLAYER_TAX_LEVEL = 0x4ed517             # i8, player records + 0xb
RACE_ROW_21 = 0x4b8726                  # i16 per race: riot threshold (0 for Cyth)
RACE_ROW_18 = 0x4b86fc                  # i16 per race: housing %
RACE_NAMES = 0x4a1068                   # ptr per race
TECHNOLOGY_RECORDS = 0x498be4           # 40-byte records: + 0 known-by bits
TECHNOLOGY_NAMES = 0x498bf8             # ptr, technology table + 0x14
COMPONENTS = 0x4dd898                   # i32 x 9, the morale components (0 current, 8 total)
LIMITS_POINTER = 0x479338
TERRITORIES = 0x4f241e
TERRITORY_COUNT = 0x47fb68
TERRITORY_SIZE = 0x6ce
UNIT_STRIDE = 0x60
HAPPY = 0x0FEFF000 - 4 - 4              # local_0x4 of the frame (ebp = entry esp less the pushed ebp)
UNHAPPY = 0x0FEFF000 - 4 - 8            # local_0x8


def formula(m, territory):
    if m.u16(territory + 0x30) == 0:                                 # 0x4401ba-0x4401bf
        return None
    if m.i8(territory + 0x20) + 1 == 0:                              # 0x4401c5-0x4401ca
        return None
    m.call(0x440114, territory, HAPPY, UNHAPPY, site=0x4401d9)       # 0x4401d0-0x4401d9
    unhappy = m.i32(UNHAPPY)
    defection_roll = m.call(0x440678, 100, 0x47f9b3, site=0x4401e5)  # 0x4401de-0x4401ea "Revolt"
    suppression = m.call(0x43fcd5, territory, site=0x4401ed)         # 0x4401ec-0x4401ed
    if u32(defection_roll) < u32(suppression):                       # 0x4401f2-0x4401f4
        icons_times_100 = i32(unhappy * 100)                         # 0x4401fa-0x4401fe
        hundred = 100                                                # 0x440201
        group_limit = hundred if hundred > icons_times_100 else icons_times_100     # 0x440208-0x440218
        group = i32(m.call(0x440678, group_limit, 0x47f9ba, site=0x440220) + 1)    # 0x44021a-0x440226 "Revolt2"
        most_that_may_leave = i32(m.i16(territory + 0x30) - 50)      # 0x440229-0x440230
        group = group if group < most_that_may_leave else most_that_may_leave       # 0x440233-0x440245
        receiver = m.call(0x43ff99, territory, site=0x440249)        # 0x440248-0x44024e
        if group <= 0:                                               # 0x440250-0x440254
            return None
        if receiver == 0:                                            # 0x44025a-0x44025c
            return None
        loser_race = m.i8(u32(PLAYER_RACE + m.i8(territory + 0x20) * 0x25e))          # 0x440262-0x440274
        technology = m.call(0x450fc8, m.i8(receiver + 0x20), m.i8(territory + 0x20), site=0x440281)   # 0x440277-0x440286
        m.set_u16(territory + 0x30, m.u16(territory + 0x30) - (group & 0xffff))       # 0x440288-0x44028c
        m.set_u16(receiver + 0x30, m.u16(receiver + 0x30) + (group & 0xffff))         # 0x440290-0x440294
        receiver_race = m.i8(u32(PLAYER_RACE + m.i8(receiver + 0x20) * 0x25e))        # 0x44029a-0x4402a4
        m.call(0x437021, m.i8(territory + 0x20), 63, group, territory,
               m.u32(u32(RACE_NAMES + receiver_race * 4)), 0, site=0x4402be)          # 0x440298, 0x4402ac-0x4402be
        m.call(0x437021, m.i8(receiver + 0x20), 65, group, m.u32(u32(RACE_NAMES + loser_race * 4)),
               receiver, 0, site=0x4402da)                                            # 0x4402c3-0x4402da
        if technology != 0:                                          # 0x4402df-0x4402e1
            m.call(0x437118, m.i8(receiver + 0x20), 64, m.u32(u32(RACE_NAMES + loser_race * 4)),
                   m.u32(u32(TECHNOLOGY_NAMES + technology * 40)), 0, 0, technology, 0, site=0x440305)   # 0x4402e3-0x440305
        technology_record = u32(TECHNOLOGY_RECORDS + technology * 40)                 # 0x44030a-0x440312
        m.call(0x44de3b, m.i8(receiver + 0x20), technology_record, site=0x44031e)     # 0x440318-0x44031e
        return None                                                  # 0x440323
    m.call(0x43fd2c, territory, site=0x440329)                       # 0x440328-0x440329
    if m.i32(COMPONENTS + 0x20) > m.i32(COMPONENTS + 0):             # 0x44032e-0x440339
        return None
    morale = m.i8(territory + 0x27)                                  # 0x44033f
    race = m.i8(u32(PLAYER_RACE + m.i8(territory + 0x20) * 0x25e))
    threshold = m.i16(u32(RACE_ROW_21 + race * 2))                   # 0x440343-0x440355
    if morale < threshold:                                           # 0x44035d-0x44035f
        riot_chance = i32(m.i16(u32(RACE_ROW_21 + race * 2)) - m.i8(territory + 0x27))   # 0x440361-0x44037f
        riot_roll = m.call(0x440678, 100, 0x47f9c2, site=0x440388)   # 0x440381-0x440388 "Revolt3"
        if u32(riot_roll) < u32(riot_chance):                        # 0x44038d-0x44038f
            killed = i32(unhappy * 50)                               # 0x440391
            m.call(0x437021, m.i8(territory + 0x20), 62, territory, killed, 0, 0, site=0x4403a2)   # 0x440395-0x4403a2
            m.call(0x440045, territory, killed, site=0x4403a9)       # 0x4403a7-0x4403a9
        else:
            m.call(0x437021, m.i8(territory + 0x20), 67, territory, 0, 0, 0, site=0x4403be)        # 0x4403b0-0x4403be
        return None                                                  # 0x4403c3
    if m.i8(territory + 0x27) < i32(m.i16(u32(RACE_ROW_21 + race * 2)) * 2):      # 0x4403c5-0x4403e7
        m.call(0x437021, m.i8(territory + 0x20), 66, territory, 0, 0, 0, site=0x4403f7)            # 0x4403e9-0x4403f7
    return None                                                      # 0x4403fc-0x440402


def case(random, owner=2, race=1, threshold=60, morale=50, population=1000, missions=(), receivers=(), count=40,
         known=None, buildings=0, tax_level=2, row18=100, terrain=1, culture=0, starvation=0, art=0, adjustment=0):
    """missions: the mission of each unit in the territory's list (12 = Suppress Population, 9 = Patrol);
    receivers: [(index in the exe's table, owner, race of that owner, reached, cost, population)];
    known: {technology: known-by bits}."""
    missions = list(missions)
    unit_fields = [[k * UNIT_STRIDE + 0x25, 'i8', mission] for k, mission in enumerate(missions)]
    for k in range(len(missions)):
        following = {'record': 'units', 'offset': (k + 1) * UNIT_STRIDE} if k + 1 < len(missions) else 0
        unit_fields.append([k * UNIT_STRIDE + 0x54, 'ptr', following])
    first = {'record': 'units', 'offset': 0} if missions else 0
    fields = [[0x20, 'i8', owner], [0x21, 'i8', terrain], [0x26, 'i8', adjustment], [0x27, 'i8', morale],
              [0x29, 'i8', starvation], [0x2c, 'i16', culture], [0x30, 'i16', population], [0x62, 'i32', art],
              [0x76, 'ptr', first]]
    records = {'territory': {'size': TERRITORY_SIZE, 'fields': fields},
               'units': {'size': max(1, len(missions)) * UNIT_STRIDE, 'fields': unit_fields}}
    for s in random.sample(range(36), buildings):
        name = 'b%d' % s
        records[name] = {'size': 0x18, 'fields': [[4, 'i8', random.randrange(36)], [0x14, 'i16', random.randrange(400)]]}
        fields.append([0x154 + 32 * s, 'ptr', {'record': name}])
    g = [[LIMITS_POINTER, 'u32', 0x42fdf4], [TERRITORY_COUNT, 'i16', count]]
    if 0 <= owner < 7:
        g += [[PLAYER_RACE + owner * 0x25e, 'i8', race], [PLAYER_TAX_LEVEL + owner * 0x25e, 'i8', tax_level]]
    g += [[RACE_ROW_21 + race * 2, 'i16', threshold], [RACE_ROW_18 + race * 2, 'i16', row18]]
    g += [[COMPONENTS + 4 * k, 'u32', random.getrandbits(32)] for k in range(9)]
    for index, r_owner, r_race, reached, cost, r_population in receivers:
        base = TERRITORIES + index * 0x6ce
        marks = random.getrandbits(32) & ~0x100 & ~(0x1000 << (owner & 31))
        if reached:
            marks |= 0x1000 << (owner & 31)
        g += [[base + 0x20, 'i8', r_owner], [base + 0x7e, 'u8', 1], [base + 0x1c, 'u32', marks],
              [base + 0x30, 'u16', r_population]]
        if 0 <= owner < 7:
            g.append([base + 0x662 + owner * 2, 'i16', cost])
        if 0 <= r_owner < 7 and r_owner != owner:
            g.append([PLAYER_RACE + r_owner * 0x25e, 'i8', r_race])
    for t, bits in (known or {}).items():
        g.append([TECHNOLOGY_RECORDS + t * 40, 'i16', bits])
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records, 'globals': g,
            'second_seed': random.getrandbits(64)}


def noted(c, note):
    c['note'] = note
    return c


SUPPRESS = [12] * 9                     # nine units on Suppress Population: S is about 170, a defection is all but sure
RECEIVER = [(5, 4, 3, True, 30, 500)]


def cases(random, runs):
    yield noted(case(random, population=0, missions=SUPPRESS, receivers=RECEIVER), 'no colonists: nothing')
    yield noted(case(random, owner=-1, missions=SUPPRESS, receivers=RECEIVER), 'no owner: nothing')
    yield noted(case(random, morale=10, population=3000, missions=SUPPRESS, receivers=RECEIVER,
                     known={7: 0b100, 9: 0b10100}), 'defection with a technology to steal (message 64)')
    yield noted(case(random, morale=10, population=3000, missions=SUPPRESS, receivers=RECEIVER, known={}),
                'defection with no technology to steal: TechnologyLearn with record 0')
    yield noted(case(random, morale=100, population=3000, missions=SUPPRESS, receivers=RECEIVER),
                'defection with 0 unhappy icons: group limit 100')
    yield noted(case(random, morale=-128, population=32767, missions=SUPPRESS, receivers=RECEIVER),
                'defection with many unhappy icons: group limit 100 x icons')
    for population in (1, 50, 51, 52, 60, 150):
        yield noted(case(random, morale=0, population=population, missions=SUPPRESS, receivers=RECEIVER),
                    'defection, population %d: group cut to population - 50' % population)
    yield noted(case(random, morale=0, population=3000, missions=SUPPRESS, receivers=[]),
                'defection with no receiving territory: nothing moves')
    yield noted(case(random, morale=0, population=3000, missions=SUPPRESS, receivers=[(5, 4, 3, True, 30, 65500)]),
                'receiver population 65500: the sum wraps at 16 bits')
    yield noted(case(random, morale=0, population=-200, missions=SUPPRESS, receivers=RECEIVER),
                'population -200 (65336 as 16 bits): not 0, most that may leave -250')
    for morale, threshold in ((59, 60), (60, 60), (61, 60), (0, 60), (-128, 60), (119, 60), (120, 60), (121, 60),
                              (10, 0), (-1, 0), (50, -5), (50, 32767), (50, -32768)):
        yield noted(case(random, morale=morale, threshold=threshold, tax_level=5, starvation=7),
                    'no defection, morale %d, threshold %d, tax level 5, starving (total below current)' % (morale, threshold))
    yield noted(case(random, morale=20, threshold=60, culture=25, art=5, tax_level=0),
                'morale total above current morale: no riot or warning')
    yield noted(case(random, morale=10, threshold=90, population=2000, tax_level=5, starvation=7, buildings=6),
                'riot chance 80 with buildings: RiotEffectsOnTerritory draws per building')
    yield noted(case(random, morale=10, threshold=90, population=2000, tax_level=5, starvation=7, race=6, owner=6),
                'owner 6, race 6')
    yield noted(case(random, morale=10, threshold=90, population=2000, tax_level=5, starvation=7, race=0, owner=0),
                'owner 0, race 0')
    for _ in range(runs):
        owner = random.choice([random.randrange(7)] * 8 + [-1])
        n = random.choice([0, 0, random.randrange(0, 4), random.randrange(0, 12)])
        missions = [random.choice([12, 12, 9, 0, 1]) for _ in range(n)]
        receivers = []
        for _ in range(random.choice([0, 1, 1, 2, random.randrange(0, 6)])):
            r_owner = random.choice([random.randrange(7), random.randrange(7), -1])
            receivers.append((random.randrange(1, 41), r_owner, random.randrange(7), random.random() < 0.8,
                              random.choice([random.randrange(0, 1100), random.randrange(-20, 20)]),
                              random.getrandbits(16)))
        known = {t: random.getrandbits(7) for t in random.sample(range(36), random.randrange(0, 20))}
        yield case(random, owner=owner, race=random.randrange(7),
                   threshold=random.choice([0, random.randrange(1, 100), random.randrange(30, 80), sx16(random.getrandbits(16))]),
                   morale=random.choice([random.randrange(0, 101), random.randrange(-128, 128)]),
                   population=random.choice([0, random.randrange(1, 200), random.randrange(0, 5000), sx16(random.getrandbits(16))]),
                   missions=missions, receivers=receivers, count=random.choice([40, random.randrange(-1, 112)]),
                   known=known, buildings=random.choice([0, 0, 0, random.randrange(0, 8)]),
                   tax_level=random.randrange(6), row18=random.choice([100, 75, 125, random.randrange(-50, 200)]),
                   terrain=random.randrange(5), culture=random.choice([0, random.randrange(-20, 30)]),
                   starvation=random.randrange(8), art=random.randrange(0, 4), adjustment=random.choice([-1, 0, 1]))
