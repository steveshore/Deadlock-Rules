# Formula of 0x42e5ab BattleUnitMoveStep, from
# rewrite\pseudocode\09_battles\0x42e5ab_BattleUnitMoveStep.md
# Run as the exe's own code and as their formula files: BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e3da
# (with UnitMoveToTerritory 0x422886 and its list routines), BattleUnitDestinationCell 0x42e4ba (with
# BuildingFootprintNearestCell 0x42cefa), RangeSquaredOfBattleUnit 0x423f6e, JuggernautRaceValueOfBattleUnit
# 0x424132, BattleUnitFaceTargetCell 0x42e55a, MoveDelayOfBattleUnit 0x423eab, BattleWarheadFlightStep 0x42e1b5,
# AircraftFlightStepTowardCell 0x42e049, BattlePathCostMapFloodFromTarget 0x42ded8 (with 0x42dd0c, 0x42de4b,
# 0x42de83) and BattleGroundOrShipStepToLowestPathCost 0x42e239.
# BattleUnitTargetChooseOnMoveOrFire 0x42da92 also runs as the exe's own code and as its formula file, with all its
# callees (0x42d7ae, 0x42d619, 0x42d423, 0x423d6c, 0x423c2d, 0x42cf85, 0x42d137 and theirs).
# Stubbed on both sides (calls and arguments logged and compared):
#   BattleViewWarriorSpritePlace 0x4521dc (view): answers None.
#   The stubs of 0x42e3da's formula file: 0x421841 and 0x452995 (sprite and sound) None; 0x422f9c None;
#     0x422521 (0, 1, 1, territory address)[unit type % 4]; 0x42243d, 0x422029 and 0x430287 0.
#   The stubs of 0x42da92's formula file (sound and view, reached through 0x42d7ae, 0x42d619 and 0x42cf85):
#     0x45254c, 0x4218ad, 0x452b50, 0x452a38, 0x45287b None.
# The exe passes the addresses of its locals target_column, target_row to 0x42e4ba; the formula keeps them at a
# scratch heap address (DESTINATION); the flood 0x42ded8 keeps its arguments 1 and 2 at its own scratch address,
# and 0x42d423, 0x42d7ae and 0x42d619 keep theirs at scratch places at the bottom of the machine's stack.
# All are left out of the comparison (IGNORE_WRITES; the exe's stack bytes are never compared).
ADDRESS = 0x42e5ab
KEEP = 16
STUBS = {0x4521dc: None,
         0x421841: None,
         0x452995: None,
         0x422f9c: None,
         0x422521: lambda a: (0, 1, 1, a[0])[a[1] % 4],
         0x42243d: 0,
         0x422029: 0,
         0x430287: 0,
         0x45254c: None,
         0x4218ad: None,
         0x452b50: None,
         0x452a38: None,
         0x45287b: None}
DESTINATION = 0x203fe810        # scratch: + 0 target_column (local [ebp-4]), + 4 target_row (local [ebp-8])
FLOOD_ARGUMENTS = 0x203fe800    # the flood's scratch (0x42ded8 formula file)
IGNORE_WRITES = [(DESTINATION, 8), (FLOOD_ARGUMENTS, 8), (0x0FE00000, 0x100000)]
SHARE_LEVEL = 0x4bfdc8
BATTLE_SEED = 0x4d1864
USED_HEAD = 0x4bf918
FREE_HEAD = 0x4bf914
PLAYER_RACE = 0x4ed50e          # i8, player records + 2 race (0x25e-byte records)
JUGGERNAUT_ROW = 0x4b8788       # i16, race table row 28 Juggernaut switch, word per race
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 (24-byte records); 9 warhead, 10 defense unit
UNIT_MOVE_TYPE = 0x498551       # i8, unit table byte 17
MOVEMENT_TYPE = 0x4d186c        # u32, movement type of the unit acting
BATTLE = 0x4d10c4               # ptr, current battle record
STRIP = 0x478f4c                # u8, approach strip table (18 rows of 9 bytes, columns 18 to 26)
SQUARED = 0x4d1868              # u32, squared distance to the target
REPLAY = 0x478f44               # u32, watched battle replay flag
ATTACKER_MOVING = 0x478f48      # u32, attacker-moving flag
FIELD = 0x4d10cc                # u8, battle field cells (27 x 18)
COVER = 0x4d12b2
MOVE_CHANGE = 0x478f28          # u8, terrain move change, first byte of 4-byte entries by cell type
END_TICK = 0x4bfdc4
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
TERRITORIES = 0x4f241e
TERRITORY_SIZE = 0x6ce
BATTLE_UNIT_SIZE = 0x38
MAP_UNIT_SIZE = 0x60


def formula(m, unit):
    # unit = argument 1; the destination cell is kept at DESTINATION            0x42e5b4-0x42e5b7
    if unit == 0:                                                            # 0x42e5ba-0x42e5bc
        return None
    is_defense_unit = 1 if m.i8(u32(UNIT_CLASS + 24 * m.u32(unit + 0x4))) == 10 else 0   # 0x42e5c2-0x42e5d9
    m.set_u32(MOVEMENT_TYPE, m.i8(u32(UNIT_MOVE_TYPE + 24 * m.u32(unit + 0x4))))         # 0x42e5dc-0x42e5ea
    if (m.i16(unit + 0x1e) >= m.i16(unit + 0x12) and m.i16(unit + 0x14) != -1
            and m.u8(unit + 0x18) == m.u8(unit + 0x8)):                     # 0x42e5ef-0x42e60e
        target_row = m.i8(unit + 0x1a)                                       # 0x42e614-0x42e618
        if m.u8(unit + 0x18) == m.i16(m.u32(BATTLE) + 0x6):                  # 0x42e61b-0x42e634
            target_column = 0                                                # 0x42e636-0x42e63a
        else:
            target_column = 26                                               # 0x42e63c
            while True:                                                      # 0x42e642
                if u32(target_row) >= 18:                                    # 0x42e646-0x42e64e
                    cell_exists = 0
                elif u32(target_column) < 18:                                # 0x42e650-0x42e65a
                    cell_exists = 1
                elif u32(target_column) >= 27:                               # 0x42e65c-0x42e663
                    cell_exists = 0
                else:
                    cell_exists = m.u8(u32(STRIP + 9 * target_row + target_column - 18))   # 0x42e665-0x42e672
                if cell_exists != 0:                                         # 0x42e677-0x42e679
                    break
                if target_column <= 17:                                      # 0x42e67b-0x42e67e
                    break
                target_column = target_column - 1                           # 0x42e644
        m.set_u32(DESTINATION, target_column)                                # locals [ebp-4], [ebp-8]
        m.set_u32(DESTINATION + 4, target_row)
        column_difference = m.i8(unit + 0x19) - target_column                # 0x42e680-0x42e691
        row_difference = m.i8(unit + 0x1a) - target_row                      # 0x42e694-0x42e69b
        m.set_u32(SQUARED, i32(column_difference * column_difference) + i32(row_difference * row_difference))   # 0x42e69e-0x42e6ab
        if not m.u32(SQUARED) > 2:                                           # 0x42e6b0-0x42e6b7
            m.call(0x42e3da, unit, site=0x42e6be)                            # BattleUnitLeaveFieldAndMoveToRetreatTerritory
            return None                                                      # 0x42e6c3
    else:
        m.call(0x42da92, unit, 0, site=0x42e6cb)                             # BattleUnitTargetChooseOnMoveOrFire 0x42e6c8-0x42e6cb
        if m.u8(unit + 0x17) == 0:                                           # 0x42e6d0-0x42e6d4
            return None
        if m.i8(unit + 0x19) == 127:                                         # 0x42e6da-0x42e6e1
            return None
        if m.call(0x42e4ba, unit, DESTINATION, DESTINATION + 4, site=0x42e6ed) == 0:   # BattleUnitDestinationCell 0x42e6e7-0x42e6f4
            if m.u32(REPLAY) != 0:                                           # 0x42e6f6-0x42e706
                m.call(0x4521dc, unit, 0, site=0x42e706)                     # BattleViewWarriorSpritePlace (stub)
            return None                                                      # 0x42e70b
        if m.u32(MOVEMENT_TYPE) != 3 and m.u32(MOVEMENT_TYPE) != 2:          # 0x42e710-0x42e720
            if (m.u32(SQUARED) <= 2
                    or u32(m.call(0x423f6e, unit, site=0x42e72c)) > m.u32(SQUARED)):   # RangeSquaredOfBattleUnit 0x42e722-0x42e737
                if m.call(0x424132, unit, site=0x42e73a) == 0:               # JuggernautRaceValueOfBattleUnit 0x42e739-0x42e741
                    if m.u32(REPLAY) == 0:                                   # 0x42e743-0x42e74a
                        return None
                    m.call(0x42e55a, unit, m.i32(DESTINATION), m.i32(DESTINATION + 4), site=0x42e756)   # BattleUnitFaceTargetCell
                    m.call(0x4521dc, unit, 0, site=0x42e75e)                 # BattleViewWarriorSpritePlace (stub)
                    return None                                              # 0x42e763
    target_column = m.i32(DESTINATION)
    target_row = m.i32(DESTINATION + 4)
    # move:
    if is_defense_unit != 0 or (m.u8(unit + 0x9) == 19 and m.u32(unit + 0x28) != 0
                                and u32(m.call(0x423f6e, m.u32(unit + 0x28), site=0x42e77d)) < m.u32(SQUARED)):   # 0x42e768-0x42e788
        m.call(0x42e55a, unit, target_column, target_row, site=0x42e790)     # BattleUnitFaceTargetCell 0x42e78a-0x42e790
        m.set_u8(unit + 0x20, m.call(0x423eab, unit, site=0x42e796) & 0xff)  # MoveDelayOfBattleUnit 0x42e795-0x42e79b
        if m.u32(REPLAY) != 0:                                               # 0x42e79e-0x42e7ae
            m.call(0x4521dc, unit, 0, site=0x42e7ae)
        return None                                                          # 0x42e7b3
    old_column = m.u8(unit + 0x19)                                           # 0x42e7b8
    old_row = m.u8(unit + 0x1a)                                              # 0x42e7bb-0x42e7be
    if m.u32(MOVEMENT_TYPE) == 3:                                            # 0x42e7c1-0x42e7c8
        if m.i8(u32(UNIT_CLASS + 24 * m.u32(unit + 0x4))) == 9:              # 0x42e7ca-0x42e7e3
            m.call(0x42e1b5, unit, target_column, target_row, site=0x42e7eb)   # BattleWarheadFlightStep 0x42e7e5-0x42e7f0
        else:
            m.call(0x42e049, unit, u32(target_column), u32(target_row), site=0x42e7f8)   # AircraftFlightStepTowardCell 0x42e7f2-0x42e7fd
    else:
        m.set_u32(ATTACKER_MOVING, 1 if m.u8(unit + 0x18) == m.i16(m.u32(BATTLE) + 0x8) else 0)   # 0x42e7ff-0x42e816
        m.call(0x42ded8, u32(target_column), u32(target_row), m.i8(unit + 0x19), m.i8(unit + 0x1a),
               site=0x42e82a)                                                # BattlePathCostMapFloodFromTarget 0x42e81b-0x42e82a
        m.call(0x42e239, unit, site=0x42e830)                                # BattleGroundOrShipStepToLowestPathCost 0x42e82f-0x42e830
    # moved test                                                             0x42e835-0x42e84c
    if old_column == m.i8(unit + 0x19) and old_row == m.i8(unit + 0x1a):
        # not_moved:
        m.set_u8(unit + 0x20, 0)                                             # 0x42e951
        m.set_u8(unit + 0x22, (m.u8(unit + 0x22) + 1) & 0xff)                # 0x42e955
        if m.u32(REPLAY) != 0:                                               # 0x42e958-0x42e964
            m.call(0x4521dc, unit, 0, site=0x42e964)
        if m.u8(unit + 0x22) > 100:                                          # 0x42e969-0x42e96d
            m.call(0x42e3da, unit, site=0x42e970)                            # BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e96f-0x42e970
            m.set_u8(unit + 0x22, 0)                                         # 0x42e975
        return None
    if m.u32(MOVEMENT_TYPE) != 3:                                            # 0x42e852-0x42e859
        cell = u32(FIELD + 27 * m.i8(unit + 0x1c) + m.i8(unit + 0x1b))
        m.set_u8(cell, m.u8(cell) & 0xfe)                                    # 0x42e85b-0x42e86e
        m.set_u8(unit + 0x1b, old_column)                                    # 0x42e872
        m.set_u8(unit + 0x1c, old_row)                                       # 0x42e875-0x42e878
        cell = u32(FIELD + 27 * m.i8(unit + 0x1c) + m.i8(unit + 0x1b))
        m.set_u8(cell, m.u8(cell) | 1)                                       # 0x42e87b-0x42e88e
        cell = u32(FIELD + 27 * m.i8(unit + 0x1a) + m.i8(unit + 0x19))
        m.set_u8(cell, m.u8(cell) | 1)                                       # 0x42e892-0x42e8a9
    else:
        m.set_u8(unit + 0x1b, old_column)                                    # 0x42e8ab
        m.set_u8(unit + 0x1c, old_row)                                       # 0x42e8ae-0x42e8b1
    m.set_u8(unit + 0x20, m.call(0x423eab, unit, site=0x42e8b5) & 0xff)      # MoveDelayOfBattleUnit 0x42e8b4-0x42e8ba
    if m.u32(MOVEMENT_TYPE) == 1:                                            # 0x42e8bd-0x42e8c4
        if m.u8(FIELD + 27 * old_row + old_column) & 4 != 0:                 # 0x42e8c6-0x42e8e7
            m.set_u8(unit + 0x20, (m.u8(unit + 0x20) - 1) & 0xff)            # 0x42e8e9-0x42e8ec
        else:
            cell_left = m.u8(FIELD + 27 * old_row + old_column)              # 0x42e8ee-0x42e903
            m.set_u8(unit + 0x20, (m.u8(unit + 0x20) + m.u8(MOVE_CHANGE + 4 * (cell_left >> 4))) & 0xff)   # 0x42e907-0x42e911
    if m.u32(REPLAY) != 0:                                                   # 0x42e914-0x42e91b
        new_column = m.u8(unit + 0x19)                                       # 0x42e91d-0x42e920
        new_row = m.u8(unit + 0x1a)                                          # 0x42e923-0x42e926
        m.set_u8(unit + 0x19, old_column)                                    # 0x42e929
        m.set_u8(unit + 0x1a, old_row)                                       # 0x42e92c-0x42e92f
        m.call(0x4521dc, unit, m.u8(unit + 0x20) + 1, site=0x42e93a)         # BattleViewWarriorSpritePlace (stub)
        m.set_u8(unit + 0x19, new_column)                                    # 0x42e93f-0x42e942
        m.set_u8(unit + 0x1a, new_row)                                       # 0x42e945-0x42e948
    m.set_u8(unit + 0x22, 0)                                                 # 0x42e94b
    return None                                                              # 0x42e94f -> done


GROUND, SEA, AIR, WARHEAD, DEFENSE = (1, 2, 3, 4, 5, 6, 7, 8, 15, 22, 23, 24), (12, 13, 14), (9, 10, 11), (16, 17, 18), (19, 20, 21)
HEADINGS = (1, 2, 4, 8, 3, 6, 12, 9)


def U(unit_type, side, column, row, alive=1, previous=None, heading=0, damage=0, experience=0, targets=False, order=0):
    """Another battle unit of the list: targets is True when its unit target is the moving unit."""
    return (unit_type, side, column, row, alive, previous or (column, row), heading, damage, experience, targets, order)


def case(random, unit_type, column, row, side=1, first_side=None, defending=2, attacking=1, damage=0,
         retreat_damage=100, retreat=-1, alive=1, order=0, units=(), place=None, buildings=(), unit_target=None,
         building_target=None, end_tick=-1, squared=None, replay=0, failed=0, cells=(), covers=(), previous=None,
         map_unit=False, heading=None, null=False, juggernaut=None, experience=0):
    """units: U(...) battle units of the list; the moving unit goes in at `place` (None: last). buildings:
    (type, left, top, damage, hit points) battle buildings. unit_target, building_target: indexes of the
    unit's targets before the target choice. cells, covers: ((column, row), byte). juggernaut: None, else the
    race-table Juggernaut value of race 1 (players 0 to 3 are set to race 1)."""
    first_side = side if first_side is None else first_side
    previous = (column, row) if previous is None else previous
    square = random.randrange(36)
    records = {'battle': {'size': 0x68, 'fields': [[0x6, 'i16', defending], [0x8, 'i16', attacking],
                                                   [0x2, 'ptr', {'record': 'territory'}]]},
               'territory': {'size': TERRITORY_SIZE, 'fields': [[0x154 + square * 32, 'ptr', {'record': 'brec'}]]},
               'brec': {'size': 0x114, 'fields': [[0x4, 'i8', random.randrange(1, 35)], [0x7, 'i8', square]]},
               'free0': {'size': 0x114, 'fields': []},
               'sprite': {'size': 0x40, 'fields': [[0x2c, 'u16', random.choice([0, 1])]]}}
    bnames = ['building%d' % k for k in range(len(buildings))]
    for k, (bt, x, y, hit, hp) in enumerate(buildings):
        fields = [[0x0, 'ptr', {'record': 'brec'}], [0x4, 'i16', bt], [0x6, 'u8', x], [0x7, 'u8', y],
                  [0x8, 'u16', hit & 0xffff], [0xe, 'i16', hp]]
        if k + 1 < len(buildings):
            fields.append([0x10, 'ptr', {'record': bnames[k + 1]}])
        records[bnames[k]] = {'size': 0x14, 'fields': fields}
    if bnames:
        records['battle']['fields'].append([0x60, 'ptr', {'record': bnames[0]}])
    if map_unit:
        first = {'record': 'map_unit'}
    elif unit_type in DEFENSE:
        first = {'record': 'brec'}           # a fortification's building record
    else:
        first = 0
    fields = [[0x0, 'ptr', first], [0x4, 'u32', unit_type], [0x8, 'u8', first_side], [0x9, 'u8', order],
              [0xa, 'u16', experience], [0x12, 'i16', retreat_damage], [0x14, 'i16', retreat],
              [0x17, 'u8', alive], [0x18, 'u8', side],
              [0x19, 'u8', column & 0xff], [0x1a, 'u8', row & 0xff],
              [0x1b, 'u8', previous[0] & 0xff], [0x1c, 'u8', previous[1] & 0xff],
              [0x1d, 'u8', random.choice(HEADINGS) if heading is None else heading],
              [0x1e, 'i16', damage], [0x20, 'u8', 0], [0x22, 'u8', failed], [0x24, 'ptr', {'record': 'sprite'}]]
    unames = ['u%d' % k for k in range(len(units))]
    if unit_target is not None and unames:
        fields.append([0x28, 'ptr', {'record': unames[unit_target % len(unames)]}])
    if building_target is not None and bnames:
        fields.append([0x2c, 'ptr', {'record': bnames[building_target % len(bnames)]}])
    records['unit'] = {'size': BATTLE_UNIT_SIZE, 'fields': fields}
    for name, (t, s, x, y, a, (px, py), h, hit, exp, targets, uorder) in zip(unames, units):
        ufields = [[0x0, 'ptr', {'record': 'brec'}], [0x4, 'u32', t], [0x9, 'u8', uorder], [0xa, 'u16', exp & 0xffff],
                   [0x17, 'u8', a], [0x18, 'u8', s], [0x19, 'u8', x & 0xff], [0x1a, 'u8', y & 0xff],
                   [0x1b, 'u8', px & 0xff], [0x1c, 'u8', py & 0xff], [0x1d, 'u8', h], [0x1e, 'u16', hit & 0xffff],
                   [0x24, 'ptr', {'record': 'sprite'}]]
        if targets:
            ufields.append([0x28, 'ptr', {'record': 'unit'}])
        records[name] = {'size': BATTLE_UNIT_SIZE, 'fields': ufields}
    order_ = list(unames)
    order_.insert(len(order_) if place is None else min(place, len(order_)), 'unit')
    for k, name in enumerate(order_):
        if k + 1 < len(order_):
            records[name]['fields'].append([0x30, 'ptr', {'record': order_[k + 1]}])
    records['battle']['fields'].append([0x58, 'ptr', {'record': order_[0]}])
    g = [[BATTLE, 'ptr', {'record': 'battle'}], [REPLAY, 'u32', replay], [END_TICK, 'i32', end_tick],
         [SQUARED, 'u32', random.getrandbits(32) if squared is None else squared],
         [ATTACKERS_ALIVE, 'u32', 10], [DEFENDERS_ALIVE, 'u32', 10],
         [SHARE_LEVEL, 'u32', random.randrange(3)], [BATTLE_SEED, 'u32', random.getrandbits(32)],
         [USED_HEAD, 'ptr', {'record': 'brec'}], [FREE_HEAD, 'ptr', {'record': 'free0'}]]
    if juggernaut is not None:
        g += [[PLAYER_RACE + p * 0x25e, 'i8', 1] for p in range(4)]
        g.append([JUGGERNAUT_ROW + 2, 'i16', juggernaut])
    for (x, y), value in cells:
        if 0 <= x < 27 and 0 <= y < 18:
            g.append([FIELD + 27 * y + x, 'u8', value])
    for (x, y), value in covers:
        if 0 <= x < 27 and 0 <= y < 18:
            g.append([COVER + 27 * y + x, 'u8', value])
    if map_unit:
        records['here'] = {'size': TERRITORY_SIZE, 'fields': [[0x20, 'u8', side], [0x21, 'u8', 1],
                                                              [0x76, 'ptr', {'record': 'map_unit'}]]}
        records['map_unit'] = {'size': MAP_UNIT_SIZE, 'fields': [
            [0x0, 'u16', random.randrange(1, 400)], [0x6, 'i8', unit_type], [0x8, 'i8', side],
            [0x38, 'u32', random.getrandbits(32)], [0x3c, 'ptr', {'record': 'here'}]]}
        if retreat != -1:
            t = u32(TERRITORIES + retreat * TERRITORY_SIZE)
            g += [[t + 0x20, 'u8', side], [t + 0x21, 'u8', 1], [t + 0x662 + side * 2, 'i16', random.choice([1, 2, 1000])]]
    return {'arguments': {'unit': 0 if null else {'record': 'unit'}}, 'globals': g, 'records': records}


def random_cells(random, column, row, count, water=False):
    out = {}
    for _ in range(count):
        x = min(26, max(0, column + random.randrange(-4, 5)))
        y = min(17, max(0, row + random.randrange(-4, 5)))
        out[(x, y)] = random.choice([0x60, 0x60, 0x61] if water else
                                    [0x00, 0x04, 0x10, 0x20, 0x30, 0x40, 0x50, 0x02, 0x01, 0x14, random.randrange(256)])
    return sorted(out.items())


def cases(random, runs):
    farm = [(4, 14, 3, 0, 10)]
    c = case(random, 1, 5, 5, null=True)
    c['note'] = 'unit argument 0: nothing'
    yield c
    # retreating (no target choice)
    for side, defending, column, row, note in ((2, 2, 1, 5, 'defender at column 1: leaves'),
                                               (2, 2, 2, 5, 'defender at column 2: moves west'),
                                               (1, 2, 17, 0, 'attacker at row 0 (east end column 17): leaves'),
                                               (1, 2, 25, 9, 'attacker at (25, 9): leaves'),
                                               (1, 2, 20, 9, 'attacker at (20, 9): moves east'),
                                               (1, 2, 16, 4, 'attacker row 4 (east end 20)'),
                                               (1, 2, 5, -1, 'attacker row -1: east end column 17')):
        c = case(random, 1, column, row, side=side, defending=defending, damage=10, retreat_damage=10, retreat=7,
                 units=[U(1, 3 - side, 9, 9)])
        c['note'] = 'retreating ' + note
        yield c
    c = case(random, 1, 1, 5, side=2, defending=2, damage=10, retreat_damage=10, retreat=7, map_unit=True)
    c['note'] = 'retreating defender leaves, with a map unit moved to territory 7'
    yield c
    enemy = [U(1, 1, 3, 5)]
    for damage, first_side, retreat, note in ((9, 2, 7, 'damage one below the retreat damage'),
                                              (10, 3, 7, 'side changed (Mind Control)'),
                                              (10, 2, -1, 'no retreat territory')):
        c = case(random, 1, 1, 5, side=2, first_side=first_side, defending=2, damage=damage, retreat_damage=10,
                 retreat=retreat, units=enemy)
        c['note'] = note + ': not retreating, chooses the enemy at (3, 5)'
        yield c
    # target choice outcomes
    c = case(random, 1, 5, 5, alive=0, units=[U(1, 2, 9, 9)])
    c['note'] = 'not alive'
    yield c
    c = case(random, 16, 127, 9, units=[U(1, 2, 9, 9)])
    c['note'] = 'warhead at column 127: off the field'
    yield c
    for unit_type, replay in ((1, 0), (1, 1), (12, 1), (9, 0)):
        c = case(random, unit_type, 5, 5, side=2, defending=2, end_tick=100, replay=replay, units=[U(1, 2, 9, 9)])
        c['note'] = 'no enemy, end tick set, unit type %d, replay %d: no destination' % (unit_type, replay)
        yield c
    c = case(random, 1, 5, 5, side=2, defending=2, end_tick=-1, units=[U(1, 2, 9, 9)])
    c['note'] = 'no enemy, end tick -1: heads for the centre'
    yield c
    c = case(random, 9, 5, 5, side=2, defending=1, end_tick=100, units=[])
    c['note'] = 'aircraft attacker alone after the end tick: heads for column 27'
    yield c
    # ground stop checks (defender: unit search only)
    for x, y, replay, note in ((6, 6, 0, 'adjacent'), (6, 6, 1, 'adjacent, replay: faces'),
                               (7, 5, 1, 'two cells east'), (15, 5, 1, 'ten cells east')):
        c = case(random, 1, 5, 5, side=2, defending=2, units=[U(1, 1, x, y)], replay=replay)
        c['note'] = 'ground defender, enemy ' + note
        yield c
    for x in (7, 9, 12):
        c = case(random, 4, 5, 5, side=2, defending=2, units=[U(1, 1, x, 5)], replay=1)
        c['note'] = 'unit type 4 defender, enemy at column %d (its range)' % x
        yield c
    c = case(random, 1, 5, 5, side=1, defending=2, order=2, units=[U(1, 2, 6, 6)], buildings=farm, juggernaut=1,
             replay=1)
    c['note'] = 'Juggernaut (order 2, race value 1): the building choice 0x42d619, keeps closing in'
    yield c
    c = case(random, 1, 5, 5, side=1, defending=2, order=2, units=[U(1, 2, 6, 6)], buildings=farm, juggernaut=0)
    c['note'] = 'order 2 with race value 0: stops when adjacent'
    yield c
    # attacker building choice
    c = case(random, 1, 5, 5, side=1, defending=2, order=4, units=[U(1, 2, 9, 9)], buildings=farm)
    c['note'] = 'attacker on Attack Buildings: heads for the building'
    yield c
    c = case(random, 1, 13, 3, side=1, defending=2, order=4, units=[U(1, 2, 9, 9)], buildings=farm, replay=1)
    c['note'] = 'attacker on Attack Buildings next to the building'
    yield c
    # defense unit and order 19
    for unit_type in DEFENSE:
        c = case(random, unit_type, 5, 5, side=2, defending=2, units=[U(1, 1, 9, 9)], replay=1)
        c['note'] = 'defense unit type %d: only faces' % unit_type
        yield c
    for target_type, x in ((1, 15), (5, 6), (9, 20), (12, 25)):
        c = case(random, 12, 5, 5, side=2, defending=2, order=19, units=[U(target_type, 1, x, 5, targets=True)])
        c['note'] = 'ship on order 19, enemy type %d at column %d' % (target_type, x)
        yield c
    # air
    for unit_type in AIR + WARHEAD:
        c = case(random, unit_type, 10, 8, side=2, defending=2, replay=1,
                 units=[U(unit_type, 2, 9, 7, previous=(10, 8), heading=9), U(16, 2, 9, 8), U(1, 1, 3, 3)])
        c['note'] = 'air unit type %d' % unit_type
        yield c
    c = case(random, 16, 4, 3, side=1, defending=2, units=[U(1, 2, 3, 3)], buildings=farm)
    c['note'] = 'warhead next to an enemy: the warhead choice may detonate'
    yield c
    # ground and ships with the path flood
    c = case(random, 1, 5, 5, side=2, defending=2, units=[U(1, 1, 12, 5)], cells=[((4, 5), 0x04), ((5, 5), 0x31)])
    c['note'] = 'ground moves east toward the enemy; leaves a cell of type 3'
    yield c
    c = case(random, 1, 5, 5, side=2, defending=2, units=[U(1, 1, 12, 5)], cells=[((5, 5), 0x05)], replay=1)
    c['note'] = 'ground leaves a road cell, replay'
    yield c
    c = case(random, 1, 5, 5, side=2, defending=2, units=[U(1, 1, 12, 5)], previous=(4, 4), cells=[((4, 4), 0x01)])
    c['note'] = 'previous cell (4, 4) occupied bit cleared'
    yield c
    walled = [((5 + dx, 5 + dy), 0x02) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]
    for failed in (0, 99, 100, 255):
        c = case(random, 1, 5, 5, side=2, defending=2, units=[U(1, 1, 12, 5)], cells=walled, failed=failed,
                 replay=failed & 1, retreat=3, map_unit=failed == 100)
        c['note'] = 'ground walled in by buildings, failed-move count %d' % failed
        yield c
    for unit_type in SEA:
        c = case(random, unit_type, 5, 5, side=2, defending=2, units=[U(1, 1, 12, 5)], heading=2,
                 cells=[((x, y), 0x60) for x in range(4, 13) for y in (4, 5, 6)])
        c['note'] = 'ship type %d on water heading east' % unit_type
        yield c
    c = case(random, 12, 26, 9, side=2, defending=2, units=[U(1, 1, 12, 5)], heading=2)
    c['note'] = 'ship at the east edge heading east: steers toward (9, 9)'
    yield c
    c = case(random, 1, 5, 5, side=1, defending=2, attacking=1, units=[U(1, 2, 12, 12)], buildings=[(4, 10, 10, 0, 10)],
             covers=[((6, 6), 7), ((6, 5), 3)])
    c['note'] = 'attacker with a building found: cover layer costs'
    yield c
    c = case(random, 0, 5, 5, side=2, defending=2, units=[U(1, 1, 12, 5)])
    c['note'] = 'unit type 0 (movement type 0): costs 50 everywhere'
    yield c
    for _ in range(runs):
        kind = random.choice(['ground'] * 4 + ['sea'] * 2 + ['air', 'warhead', 'defense'])
        unit_type = random.choice({'ground': GROUND, 'sea': SEA, 'air': AIR, 'warhead': WARHEAD,
                                   'defense': DEFENSE}[kind])
        column, row = random.randrange(27), random.randrange(18)
        if kind == 'warhead':
            column = random.choice([random.randrange(1, 27), 127])
        side = random.randrange(1, 4)
        defending = random.choice([side, random.randrange(1, 4)])
        attacking = random.choice([side, random.randrange(1, 4)])
        retreating = random.random() < 0.15 and kind != 'defense'
        units = []
        for _ in range(random.randrange(0, 5)):
            t = random.choice([random.randrange(1, 25), unit_type, 1, 6])
            units.append(U(t, random.choice([side, random.randrange(1, 4)]), random.randrange(27), random.randrange(18),
                           alive=random.choice([1, 1, 1, 0]),
                           previous=random.choice([None, (column, row)]), heading=random.choice(HEADINGS),
                           damage=random.choice([0, 0, random.randrange(30)]), experience=random.randrange(100),
                           targets=random.random() < 0.2, order=random.choice([0, 0, 3])))
        buildings = []
        for _ in range(random.choice([0, 0, 1, 2])):
            buildings.append((random.choice([random.randrange(1, 35), 4]), random.randrange(26), random.randrange(17),
                              random.choice([0, random.randrange(30)]), random.choice([random.randrange(40), 10])))
        map_unit = random.random() < 0.2 and kind != 'defense'
        yield case(random, unit_type, column, row, side=side, defending=defending, attacking=attacking,
                   damage=10 if retreating else random.randrange(0, 5), retreat_damage=10,
                   retreat=(random.randrange(100) if retreating or random.random() < 0.3 else -1) if kind != 'defense' else -1,
                   alive=random.choice([1, 1, 1, 1, 0]), order=random.choice([0, 0, 2, 3, 4, 19, 0x12, random.randrange(20)]),
                   units=units, place=random.choice([None, None, random.randrange(len(units) + 1)]),
                   buildings=buildings, unit_target=random.choice([None, 0, 1]),
                   building_target=random.choice([None, None, 0]), end_tick=random.choice([-1, -1, 300]),
                   squared=random.choice([None, 0, 1, 2, 3, random.randrange(800)]), replay=random.choice([0, 0, 1]),
                   failed=random.choice([0, 0, 100, random.randrange(256)]),
                   cells=random_cells(random, column, row, random.randrange(0, 20), water=kind == 'sea'),
                   covers=[((random.randrange(27), random.randrange(18)), random.randrange(10)) for _ in range(random.randrange(3))],
                   previous=random.choice([None, (random.randrange(27), random.randrange(18))]),
                   map_unit=map_unit, juggernaut=random.choice([None, None, 1, 0]),
                   experience=random.choice([0, random.randrange(3000), 0x56ce]))
