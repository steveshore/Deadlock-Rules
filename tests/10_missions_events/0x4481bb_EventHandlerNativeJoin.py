# Formula of 0x4481bb EventHandlerNativeJoin, from
# rewrite\pseudocode\10_missions_events\0x4481bb_EventHandlerNativeJoin.md
# Stubbed on both sides (each logs its call and arguments, answers 0): EventMessagePost 0x437021,
# TerritoryWorkersAssignAutomatically 0x4281d3 (407 bytes with two callees of its own).
# HousingRoomOfTerritory 0x43f788, EventRecordClear 0x447efd and RandomBelowLimit 0x440678 run as their own formula files.
ADDRESS = 0x4481bb
KEEP = 40
STUBS = {0x437021: 0, 0x4281d3: 0}
TERRITORY_COUNT = 0x47fb68              # i16
TERRITORIES = 0x4f241e                  # territory records of 0x6ce bytes
TERRITORY_SIZE = 0x6ce
PLAYER_RACE = 0x4ed50e                  # i8, player records of 0x25e bytes + 2
RACE_HOUSING = 0x4b86fc                 # i16, race table row 18 housing %


def formula(m, record):
    if m.u32(record + 4) != 0:                                                       # 0x4481c7-0x4481cb
        territory = m.u32(record + 4)                                                # 0x4481cd-0x4481d0
    else:
        pick = m.call(0x440678, m.i16(TERRITORY_COUNT), 0x480998, site=0x4481df)    # 'Natives' 0x4481d2-0x4481df
        territory = u32(TERRITORIES + i32((pick + 1) * TERRITORY_SIZE))             # 0x4481e4-0x4481eb
    if m.u16(territory + 0x30) != 0:                                                 # 0x4481f1-0x4481f6
        housing = m.call(0x43f788, territory, site=0x4481f9)                         # 0x4481f8-0x4481f9
        if housing > m.i16(territory + 0x30):                                        # 0x4481fe-0x448204
            if m.i8(territory + 0x27) > 80:                                          # 0x448206-0x44820d
                factor = m.call(0x440678, 10, 0x4809a0, site=0x448216) + 1           # 'Natives2' 0x44820f-0x44821b
                arrivals = i32(factor * m.i8(territory + 0x27))                      # 0x44821c-0x448222
                housing = m.call(0x43f788, territory, site=0x448226)                 # 0x448225-0x448226
                room = i32(housing - m.i16(territory + 0x30))                        # 0x44822b-0x448234
                if room < arrivals:                                                  # 0x448237-0x44823a
                    joined = room                                                    # 0x44823c-0x44823f, 0x448244
                else:
                    joined = arrivals                                                # 0x448241-0x448244
                m.set_u16(territory + 0x30, m.u16(territory + 0x30) + (joined & 0xffff))   # 0x448246
                m.call(0x4281d3, territory, site=0x44824b)                           # 0x44824a-0x44824b
                m.call(0x437021, m.i8(territory + 0x20), 0x56, joined, territory, 0, 0, site=0x44825d)   # 0x448250-0x44825d
    m.call(0x447efd, record, site=0x448263)                                          # 0x448262-0x448263
    return None


def case(random, count, territories, placed=None, housing_count=None):
    """territories: {number: (owner, colonists, morale)} (None fields random). Each territory gets
    `housing_count` finished Housing (500 each before the race factor) in its first squares."""
    g = [[TERRITORY_COUNT, 'i16', count]]
    records = {'event': {'size': 0x1c, 'fields': [[0, 'u32', 8], [4, 'u32', 0 if placed is None else
                                                                  TERRITORIES + placed * TERRITORY_SIZE],
                                                  [8, 'u32', random.getrandbits(32)]]},
               'housing': {'size': 0x20, 'fields': [[2, 'u8', 2], [4, 'u8', 1], [5, 'i8', 13], [0x14, 'u16', 0]]},
               'site': {'size': 0x20, 'fields': [[2, 'u8', 0], [4, 'u8', 1], [5, 'i8', 13], [0x14, 'u16', 7]]}}
    for number in range(0, max(count, 0) + 2):
        owner, colonists, morale = territories.get(number, (None, None, None))
        owner = random.randrange(-1, 7) if owner is None else owner
        t = TERRITORIES + number * TERRITORY_SIZE
        g += [[t + 0x20, 'i8', owner],
              [t + 0x27, 'i8', random.choice([80, 81, 100, 127, -128, random.randrange(-128, 128)]) if morale is None else morale],
              [t + 0x30, 'i16', random.choice([0, 1, 500, 999, 1000, 4999, random.randrange(0, 5000), random.randrange(-32768, 32768)])
               if colonists is None else colonists]]
        n = random.randrange(0, 11) if housing_count is None else housing_count
        for square in range(n):
            g.append([t + 0x154 + square * 32, 'ptr', {'record': 'housing'}])
        if random.random() < 0.3:
            g.append([t + 0x154 + 35 * 32, 'ptr', {'record': 'site'}])          # unfinished housing: 400
    for player in range(0, 7):
        race = random.randrange(0, 7)
        g += [[PLAYER_RACE + player * 0x25e, 'i8', race]]
    for race in range(0, 7):
        g += [[RACE_HOUSING + race * 2, 'i16', random.choice([100, 100, 150, 50])]]
    return {'arguments': {'record': {'record': 'event'}}, 'records': records, 'globals': g,
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for owner, colonists, morale, houses in ((2, 0, 100, 4), (2, 2000, 100, 4), (2, 1999, 100, 4), (2, 1000, 80, 4),
                                             (2, 1000, 81, 4), (2, 1000, 127, 4), (2, 1000, -128, 4), (2, 1, 100, 10),
                                             (2, -1, 100, 4), (2, -32768, 100, 4), (2, 4999, 90, 10), (-1, 300, 90, 2),
                                             (2, 1999, 81, 4), (2, 1900, 100, 4)):
        c = case(random, 1, {1: (owner, colonists, morale)}, housing_count=houses)
        c['note'] = 'new event, one territory: owner %d, colonists %d, morale %d, %d Housing' % (owner, colonists, morale, houses)
        yield c
    c = case(random, 3, {2: (1, 600, 95)}, placed=2, housing_count=6)
    c['note'] = 'territory already in the record: no territory draw'
    yield c
    c = case(random, 0, {1: (1, 600, 95)}, housing_count=6)
    c['note'] = 'territory count 0'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 6)
        yield case(random, count, {}, placed=random.randrange(0, count + 1) if random.random() < 0.1 else None)
