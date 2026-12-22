# Formula of 0x42c024 BattleBuildingOrFortificationAddFromBuilding, from
# rewrite\pseudocode\09_battles\0x42c024_BattleBuildingOrFortificationAddFromBuilding.md
# Stubbed on both sides: TerritoryHasRoomForUnitType 0x422521 (reached only through 0x42bcbc and 0x42bb67 when a
# family-14 building of a type other than 28 to 30 makes a unit that is not a fortification), with the answer of
# 0x42bb67's formula file.
# Run as the exe's own code and as their formula files: BattleFieldBuildingBlockMark 0x42b830, the memory fill
# 0x45f34c, PriceOfBuildingType 0x4295cd (with 0x42958a), BattleUnitAddFromMapUnit 0x42bcbc (and all it runs),
# ConstructionSitePictureGroup 0x449ed5.
# Stack locals (ebp = STACK_ENTRY - 4 = 0x0FEFEFFC): the fortification's map unit record at ebp - 0x60, the price
# records at ebp - 0x94 and ebp - 0xc8. The formula writes them in the model at those addresses; the stack is left
# out of the comparison (IGNORE_WRITES), since 0x449ed5's formula uses its own scratch place there. The template's
# address is not kept anywhere: the battle unit's + 0 is overwritten with the building.
ADDRESS = 0x42c024
KEEP = 30
TERRITORIES = 0x4f241e
TERRITORY_SIZE = 0x6ce


def room_answer(a):
    n = (a[0] - TERRITORIES) // TERRITORY_SIZE
    return (0, 1, 1, a[0])[(n + a[1]) % 4]


STUBS = {0x422521: room_answer}
STACK_ENTRY = 0x0FE00000 + 0x100000 - 0x1000
IGNORE_WRITES = [(STACK_ENTRY - 0x1000, 0x1000)]
EBP = STACK_ENTRY - 4
BATTLE = 0x4d10c4               # ptr, current battle record
BUILDING_SIZE = 0x4979ad        # i8, building table byte 9 (40-byte records)
BUILDING_HIT_POINTS = 0x4979ca  # u8 / i8, building table byte 38
UNIT_DEFENSE = 0x498554         # i8, unit table byte 20
PLAYERS = 0x4ed50c
BUILDING_INDEX = 0x4d03bc       # u32, next battle building index
BUILDING_LIMIT = 0x4d03c0       # u32, battle building index limit (999)
BUILDING_POOL = 0x4cb59c        # 1,000 entries of 20 bytes
VIEW_TERRITORY = 0x577f7c       # ptr, territory of the settlement view
POOL_INDEX = 0x4cb594
POOL_LIMIT = 0x4cb598
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
PLAYER_FLAGS = 0x4ed515
PLAYER_RACE = 0x4ed50e


def formula(m, building):
    column = remainder(m.i8(building + 0x7), 6) * 3 + 1                      # 0x42c033-0x42c043
    row = quotient(m.i8(building + 0x7), 6) * 3 + 1                          # 0x42c046-0x42c055
    size = m.i8(u32(BUILDING_SIZE + m.i8(building + 0x4) * 40))              # 0x42c056-0x42c05d
    row = row - (((size - 1) * 3) & 0xff)                                    # 0x42c065-0x42c071
    m.call(0x42b830, column, row, size, site=0x42c078)                       # 0x42c073-0x42c078
    if m.i8(building + 0x5) == 0xe and m.u16(building + 0x14) == 0 and (m.u8(building + 0x2) & 4) != 0:   # 0x42c07d-0x42c099
        fortification_unit = EBP - 0x60                                      # 0x42c0a3
        m.call(0x45f34c, fortification_unit, 0, 0x5c, site=0x42c0a7)         # 0x42c09f-0x42c0ac
        m.set_u8(fortification_unit + 0x8, m.u8(m.u32(BATTLE) + 0x6))        # 0x42c0af-0x42c0b7
        m.set_u8(fortification_unit + 0x6, (m.u8(building + 0x4) + 0xf7) & 0xff)   # 0x42c0ba-0x42c0bf
        m.set_u8(fortification_unit + 0x24, 0x13)                            # 0x42c0c2
        m.set_u8(fortification_unit + 0x25, 0)                               # 0x42c0c6
        m.set_u8(fortification_unit + 0x26, 0x64)                            # 0x42c0ca
        m.set_u16(fortification_unit + 0x28, 0)                              # 0x42c0ce
        battle_territory = m.u32(m.u32(BATTLE) + 0x2)                        # 0x42c0d4-0x42c0e0
        price = EBP - 0x94
        m.call(0x4295cd, u32(PLAYERS + m.i16(m.u32(BATTLE) + 0x6) * 0x25e), m.i8(building + 0x4),
               m.i8(battle_territory + 0x21), price, site=0x42c103)          # 0x42c0e3-0x42c103
        full_labor = m.i32(price)                                            # 0x42c108
        if full_labor == 0:                                                  # 0x42c108-0x42c10f
            m.set_u16(fortification_unit + 0x2c, 0)                          # 0x42c111-0x42c117
        else:
            defense = m.i8(u32(UNIT_DEFENSE + m.i8(fortification_unit + 0x6) * 24))   # 0x42c119-0x42c120
            m.set_u16(fortification_unit + 0x2c,
                      quotient(i32(defense * m.i16(building + 0x14)), full_labor) & 0xffff)   # 0x42c128-0x42c135
        battle_unit = m.call(0x42bcbc, fortification_unit, site=0x42c13d)    # 0x42c139-0x42c13d
        if battle_unit != 0:                                                 # 0x42c142-0x42c144
            m.set_u32(battle_unit + 0x0, building)                           # 0x42c14a
            column_byte = column & 0xff                                      # 0x42c14c
            m.set_u8(battle_unit + 0x1b, column_byte)                        # 0x42c14f
            m.set_u8(battle_unit + 0xc, column_byte)                         # 0x42c152
            m.set_u8(battle_unit + 0x19, column_byte)                        # 0x42c155
            row_byte = row & 0xff                                            # 0x42c158
            m.set_u8(battle_unit + 0x1c, row_byte)                           # 0x42c15a
            m.set_u8(battle_unit + 0xd, row_byte)                            # 0x42c15d
            m.set_u8(battle_unit + 0x1a, row_byte)                           # 0x42c160-0x42c163
    else:
        if m.u32(BUILDING_INDEX) != m.u32(BUILDING_LIMIT):                   # 0x42c168-0x42c173
            battle_building = u32(BUILDING_POOL + m.u32(BUILDING_INDEX) * 20)   # 0x42c179-0x42c185
            m.set_u32(BUILDING_INDEX, u32(m.u32(BUILDING_INDEX) + 1) % 0x3e8)   # 0x42c18b-0x42c19a
            if m.u32(m.u32(BATTLE) + 0x64) != 0:                             # 0x42c1a0-0x42c1a9
                m.set_u32(m.u32(m.u32(BATTLE) + 0x64) + 0x10, battle_building)   # 0x42c1ab-0x42c1b6
            else:
                m.set_u32(m.u32(BATTLE) + 0x60, battle_building)             # 0x42c1b8-0x42c1bd
            m.set_u32(m.u32(BATTLE) + 0x64, battle_building)                 # 0x42c1c0-0x42c1c5
            m.set_u32(battle_building + 0x10, 0)                             # 0x42c1c8-0x42c1ca
            m.set_u32(battle_building + 0x0, building)                       # 0x42c1cd
            m.set_u16(battle_building + 0x4, m.i8(building + 0x4) & 0xffff)  # 0x42c1cf-0x42c1d3
            m.set_u8(battle_building + 0x6, column & 0xff)                   # 0x42c1d7-0x42c1da
            m.set_u8(battle_building + 0x7, row & 0xff)                      # 0x42c1dd-0x42c1df
            m.set_u16(battle_building + 0x8, 0)                              # 0x42c1e2
            if m.u16(building + 0x14) != 0:                                  # 0x42c1e8-0x42c1ed
                saved_view_territory = m.u32(VIEW_TERRITORY)                 # 0x42c1ef
                m.set_u32(VIEW_TERRITORY, m.u32(m.u32(BATTLE) + 0x2))        # 0x42c1f5-0x42c1fd
                site_group = m.call(0x449ed5, building, site=0x42c203)       # 0x42c202-0x42c203
                m.set_u16(battle_building + 0xa, (site_group + site_group) & 0xffff)   # 0x42c208-0x42c20a
                m.set_u32(VIEW_TERRITORY, saved_view_territory)              # 0x42c20e-0x42c214
            else:
                if m.i8(building + 0x5) == 0xe:                              # 0x42c216-0x42c21d
                    m.set_u16(battle_building + 0xa, 0xfffe)                 # 0x42c21f-0x42c225
                else:
                    m.set_u16(battle_building + 0xa, 0)                      # 0x42c227
            m.set_u8(battle_building + 0xc, m.u8(building + 0x6))            # 0x42c22d-0x42c230
            battle_territory = m.u32(m.u32(BATTLE) + 0x2)                    # 0x42c233-0x42c23f
            price = EBP - 0xc8
            m.call(0x4295cd, u32(PLAYERS + m.i16(m.u32(BATTLE) + 0x6) * 0x25e), m.i8(building + 0x4),
                   m.i8(battle_territory + 0x21), price, site=0x42c262)      # 0x42c242-0x42c262
            full_labor = m.i32(price)                                        # 0x42c267
            if full_labor == 0:                                              # 0x42c267-0x42c26e
                m.set_u16(battle_building + 0xe,
                          m.u8(u32(BUILDING_HIT_POINTS + m.i16(battle_building + 0x4) * 40)))   # 0x42c270-0x42c283
            else:
                labor_done = i32(full_labor - m.i16(building + 0x14))        # 0x42c285-0x42c291
                table_hit_points = m.i8(u32(BUILDING_HIT_POINTS + m.i16(battle_building + 0x4) * 40))   # 0x42c293-0x42c29a
                m.set_u16(battle_building + 0xe,
                          quotient(i32(labor_done * table_hit_points), full_labor) & 0xff)   # 0x42c2a2-0x42c2b0
    return None                                                              # 0x42c2b4-0x42c2ba


def case(random, type, family, square, labor_left=0, flags=None, defending=3, attacking=2, index=None,
         limit=999, unit_index=None, last_building=None, last_unit=False, view=None, cells=()):
    battle_fields = [[0x2, 'ptr', {'record': 'here'}], [0x6, 'i16', defending], [0x8, 'i16', attacking],
                     [0xa, 'u8', random.randrange(256)], [0xb, 'u8', random.choice([0, 1])]]
    records = {'battle': {'size': 0x68, 'fields': battle_fields},
               'here': {'size': TERRITORY_SIZE, 'fields': [[0x20, 'i8', defending if -128 <= defending < 128 else 0],
                                                           [0x21, 'i8', random.randrange(4)]]},
               'building': {'size': 0x114, 'fields': [
                   [0x2, 'u8', random.randrange(256) if flags is None else flags], [0x4, 'i8', type],
                   [0x5, 'i8', family], [0x6, 'u8', random.randrange(256)], [0x7, 'i8', square],
                   [0x14, 'i16', labor_left]]}}
    if last_building is not None:
        records['last_building'] = {'size': 20, 'fields': [[0x10, 'u32', last_building]]}
        battle_fields.append([0x64, 'ptr', {'record': 'last_building'}])
    else:
        battle_fields.append([0x60, 'u32', random.getrandbits(32)])
    if last_unit:
        records['last_unit'] = {'size': 0x38, 'fields': []}
        battle_fields.append([0x5c, 'ptr', {'record': 'last_unit'}])
    owner = defending & 0xff
    g = [[BATTLE, 'ptr', {'record': 'battle'}],
         [BUILDING_INDEX, 'u32', random.randrange(999) if index is None else index], [BUILDING_LIMIT, 'u32', limit],
         [POOL_INDEX, 'u32', random.randrange(839) if unit_index is None else unit_index], [POOL_LIMIT, 'u32', 839],
         [ATTACKERS_ALIVE, 'u32', random.randrange(60)], [DEFENDERS_ALIVE, 'u32', random.randrange(60)],
         [VIEW_TERRITORY, 'u32', random.getrandbits(32) if view is None else view]]
    if owner < 8:
        g += [[PLAYER_FLAGS + owner * 0x25e, 'u8', random.randrange(256)],
              [PLAYER_RACE + owner * 0x25e, 'i8', random.randrange(7)]]
    for c, r, b in cells:
        g.append([0x4d10cc + r * 27 + c, 'u8', b])
    return {'arguments': {'building': {'record': 'building'}}, 'globals': g, 'records': records}


def cases(random, runs):
    for type in (28, 29, 30):
        for square in (0, 5, 6, 35):
            c = case(random, type, 14, square, flags=4, last_unit=square % 2 == 1)
            c['note'] = 'switched-on fortification type %d on square %d: battle unit %d' % (type, square, type - 9)
            yield c
        c = case(random, type, 14, 14, flags=0xfb)
        c['note'] = 'fortification type %d switched off: battle building, + 0xa = -2' % type
        yield c
        c = case(random, type, 14, 14, flags=4, labor_left=30)
        c['note'] = 'fortification type %d not finished (labor left 30): construction site building' % type
        yield c
        c = case(random, type, 14, 20, flags=4, unit_index=839)
        c['note'] = 'fortification type %d, battle unit pool full: no unit' % type
        yield c
    for type, note in ((25, 'type 25 as family 14: unit type 16, a warhead of the defending player: refused'),
                       (24, 'type 24 as family 14: unit type 15 Command Corps'),
                       (10, 'type 10 as family 14: unit type 1 infantry, start cell chosen'),
                       (9, 'type 9 as family 14: unit type 0 (full labor 350)'),
                       (0, 'type 0 as family 14: full labor 0, damage 0, unit type -9')):
        c = case(random, type, 14, 8, flags=4)
        c['note'] = note
        yield c
    for type in range(1, 35):
        full = None
        c = case(random, type, random.randrange(14), random.randrange(36), labor_left=0, last_building=random.getrandbits(32))
        c['note'] = 'finished building type %d after a last battle building' % type
        yield c
        c = case(random, type, random.randrange(14), random.randrange(6, 36), labor_left=random.randrange(1, 60),
                 flags=random.choice([0, 2]))
        c['note'] = 'construction site type %d, first battle building' % type
        yield c
    for left in (-1, -100, 0x7fff, -0x8000, 600, 601):
        c = case(random, 33, 3, 12, labor_left=left, flags=2)
        c['note'] = 'City Center, labor left %d' % left
        yield c
    for index, limit, note in ((999, 999, 'building index at the limit: nothing but the field cells'),
                               (998, 999, 'index 998 to 999'), (999, 1000, 'index 999 below a limit of 1000: wraps to 0'),
                               (0, 999, 'index 0')):
        c = case(random, 3, 2, 7, index=index, limit=limit)
        c['note'] = note
        yield c
    c = case(random, 0, 2, 7)
    c['note'] = 'type 0: full labor 0, hit points from the table unsigned'
    yield c
    c = case(random, 35, 2, 7)
    c['note'] = 'type 35: size 0, full labor 0'
    yield c
    for _ in range(runs):
        type = random.choice([28, 29, 30, random.randrange(1, 35), random.randrange(1, 35)])
        family = random.choice([14, 14, random.randrange(16)])
        # a 2 x 2 building on squares 0 to 5 would mark rows -2 and -1, which reach the battle record pointer
        # 0x4d10c4 (row -1, columns 19 and 20); the random cases keep such buildings on squares 6 to 35
        square = random.randrange(6, 36) if type in (4, 5, 7, 13, 17, 22, 25, 26, 33, 34) else random.randrange(36)
        if random.random() < 0.6:
            left = 0
        else:
            left = random.choice([random.randrange(1, 300), random.randrange(-50, 700)])
        defending = random.randrange(7)
        yield case(random, type, family, square, labor_left=left, flags=random.choice([4, 0, random.randrange(256)]),
                   defending=defending, attacking=random.choice([random.randrange(7), defending]),
                   index=random.choice([None, None, 998, 999]), unit_index=random.choice([None, None, 838, 839]),
                   last_building=random.choice([None, random.getrandbits(32)]), last_unit=random.random() < 0.5,
                   cells=[(random.randrange(27), random.randrange(18), random.randrange(256))
                          for _ in range(random.randrange(4))])
