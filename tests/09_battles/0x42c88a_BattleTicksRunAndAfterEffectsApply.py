# Formula of 0x42c88a BattleTicksRunAndAfterEffectsApply, from
# rewrite\pseudocode\09_battles\0x42c88a_BattleTicksRunAndAfterEffectsApply.md
# The whole battle runs as the exe's own code and as the formula files: the ticks BattleTickMoveAndFirePhases
# 0x42fa99 and the end test BattleEndCheckWithTickLimit 0x42f9eb with every routine they reach (acting order
# 0x42ed4e, move step 0x42e5ab with the path flood, fire step 0x42eaec with the hit roll and the battle seed,
# target choice 0x42da92, warheads, Juggernauts, damage 0x42cf85 and 0x42d137, the retreat 0x42e3da with
# UnitMoveToTerritory 0x422886, the unit values 0x423c2d to 0x424132), so the battle seed steps, the units'
# fates and the field are compared; then the after-effects with BattleIsSkipped 0x42b7cd, BattleIsMissileOnly
# 0x42b768, PriceOfBuildingType 0x4295cd, DefenseOfBattleUnit 0x423d6c, UnitExperienceGain 0x451067 (its
# second-generator draws, credited to the call site 0x42cc10), UnitListMoveUnit 0x422318, UnitMoveToTerritory
# 0x422886 and UnitRemoveWithCargo 0x4227fb (with UnitLeaveShip, UnitListContainsUnit and
# UnitListRemoveRecordToFreeList). lstrcmpA (through 0x4658b1) is the harness's fake: the formula compares
# the two texts.
# Stubbed on both sides (calls and arguments logged and compared), the boundary routines only:
#   EventMessagePostWithLogValues 0x437118 (None) and EventMessagePost 0x437021 (0): the messages;
#   the stubs of the tick's formula file 0x42fa99: the sound, sprite and view routines (None), RouteSearchToTarget
#   0x422f9c (None), TerritoryHasRoomForUnitType 0x422521 ((0, 1, 1, territory address)[unit type % 4]),
#   UnitBoardSeaTransport 0x42243d (0), UnitListValidateAll 0x422029 (0), DebugLogMessageWrite 0x430287 (0).
# The two price records (locals at ebp-0x48 and ebp-0x7c, filled by 0x4295cd) are kept at scratch places low in
# the machine's stack; with the callees' scratch places they are left out (IGNORE_WRITES).
import importlib.util as _importlib_util
import os as _os

ADDRESS = 0x42c88a
KEEP = 12

_path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '0x42fa99_BattleTickMoveAndFirePhases.py')
_spec = _importlib_util.spec_from_file_location('battle_tick_cases', _path)
tick = _importlib_util.module_from_spec(_spec)
tick.__dict__.update({k: globals()[k] for k in ('u32', 'i32', 'sx8', 'sx16', 'quotient', 'remainder', 'ANY')})
_spec.loader.exec_module(tick)

STUBS = dict(tick.STUBS)
STUBS.update({0x437118: None, 0x437021: 0})
PRICE_A = 0x0FE00400            # local_0x48: 13 numbers, + 0 full labor
PRICE_B = 0x0FE00480            # local_0x7c
IGNORE_WRITES = list(tick.IGNORE_WRITES)

BATTLE = 0x4d10c4
RECORD_COUNT = 0x4bfdb8
REPLAY = 0x478f44
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
PLAYER_COUNT = 0x47fb48
PLAYER_RECORDS = 0x4ed50c
PLAYER_RACE = 0x4ed50e
RACE_NAMES = 0x4a1068
UNIT_DEFENSE = 0x498554         # i8, unit table byte 20 (24-byte records from 0x498540)
BUILDING_FAMILY = 0x4979ab      # i8, building table byte 7 (40-byte records from 0x4979a4)
BUILDING_HIT_POINTS = 0x4979ca  # i8, building table byte 38
SPECIAL_NAME = 0x4792e7


def race_name(m, player):
    return m.u32(RACE_NAMES + m.i8(PLAYER_RACE + player * 0x25e) * 4)


def trunc16(x):
    return x & 0xffff


def formula(m):
    battle_pointer_address = BATTLE                                       # 0x42c893
    if m.call(0x42b7cd, site=0x42c898) != 0:                              # 0x42c898-0x42c89f BattleIsSkipped
        m.set_u32(RECORD_COUNT, m.u32(RECORD_COUNT) - 1)                  # 0x42c8a1
        return None                                                       # 0x42c8a7
    while m.call(0x42f9eb, site=0x42c8b1) == 0:                           # 0x42c8b1-0x42c8b8 BattleEndCheckWithTickLimit
        m.call(0x42fa99, site=0x42c8ac)                                   # BattleTickMoveAndFirePhases
    if m.u32(REPLAY) != 0:                                                # 0x42c8ba-0x42c8c1
        return None
    battle = m.u32(battle_pointer_address)                                # 0x42c8c7
    territory = m.u32(battle + 0x2)                                       # 0x42c8c9
    defending = m.i16(battle + 0x6)
    attacking = m.i16(battle + 0x8)

    # messages to the two sides
    if m.call(0x42b768, site=0x42c8cc) != 0:                              # 0x42c8cc-0x42c8d3 BattleIsMissileOnly
        if u32(defending) < m.u32(PLAYER_COUNT):                          # 0x42c8d5-0x42c8e1 (unsigned)
            m.call(0x437118, defending, 0x26, race_name(m, attacking), territory, 0, 0, attacking,
                   m.i16(territory + 0x1a), site=0x42c91d)                # message 38 to the defender
        m.call(0x437021, attacking, 0x27, territory, 0, 0, 0, site=0x42c932)   # message 39 to the attacker
    else:
        if m.u32(ATTACKERS_ALIVE) == 0:                                   # 0x42c93c-0x42c943
            m.call(0x437118, defending, 0x20, territory, race_name(m, attacking), 0, 0, attacking,
                   m.i16(territory + 0x1a), site=0x42c983)                # message 32 to the defender
            m.call(0x437118, attacking, 0x22, race_name(m, defending), territory, 0, 0, defending,
                   m.i16(territory + 0x1a), site=0x42c9c2)                # message 34 to the attacker
        else:
            m.call(0x437118, defending, 0x21, race_name(m, attacking), territory, 0, 0, attacking,
                   m.i16(territory + 0x1a), site=0x42ca03)                # message 33 to the defender
            m.call(0x437118, attacking, 0x1f, race_name(m, defending), territory, 0, 0, defending,
                   m.i16(territory + 0x1a), site=0x42ca42)                # message 31 to the attacker
    # message 39 to every other colony in the battle's player mask
    player = 0                                                            # 0x42ca47-0x42ca49
    while player < m.i32(PLAYER_COUNT):                                   # 0x42ca82-0x42ca88 (signed)
        if (((1 << player) & m.u8(battle + 0xa)) != 0 and player != m.i16(battle + 0x6)
                and player != m.i16(battle + 0x8)):                       # 0x42ca4b-0x42ca70
            m.call(0x437021, player, 0x27, territory, 0, 0, 0, site=0x42ca7c)   # message 39
        player = player + 1                                               # 0x42ca81

    # the units, in battle list order
    taken_by_defender = 0                                                 # 0x42ca8a-0x42ca8c
    taken_by_attacker = 0                                                 # 0x42ca8f-0x42ca91
    unit = m.u32(battle + 0x58)                                           # 0x42ca94-0x42ca96
    while unit != 0:                                                      # 0x42ca99-0x42ca9b, 0x42cd1f-0x42cd21
        unit_type = m.u32(unit + 0x4)                                     # 0x42caa1
        if unit_type == 22:                                               # Militia; 0x42caa4-0x42cab5
            if m.u32(DEFENDERS_ALIVE) == 0:                               # 0x42cabb-0x42cac2
                if m.u8(unit + 0x17) != 0:                                # 0x42cac4-0x42cac8
                    t = m.u32(battle + 0x2)
                    m.set_u16(t + 0x30, trunc16(m.u16(t + 0x30) + 100))   # 0x42cace-0x42cad8
            else:
                if m.u8(unit + 0x17) == 0:                                # 0x42cadd-0x42cae1
                    t = m.u32(battle + 0x2)
                    reduced = m.i16(t + 0x30) - 100                       # 0x42cae7-0x42caf3
                    zero = 0                                              # 0x42caf6-0x42caf8
                    m.set_u16(t + 0x30, trunc16(reduced if zero <= reduced else zero))   # 0x42cafb-0x42cb17
        elif 19 <= unit_type <= 21:                                       # fortification unit; 0x42cab3
            building = m.u32(unit + 0x0)                                  # 0x42cb1c
            if m.i16(unit + 0x1e) > 0 and m.i16(unit + 0x1e) < m.i16(unit + 0x12):   # 0x42cb1e-0x42cb31
                m.call(0x4295cd, PLAYER_RECORDS + m.u8(unit + 0x8) * 0x25e, m.i8(building + 0x4),
                       m.i8(m.u32(battle + 0x2) + 0x21), PRICE_A, site=0x42cb5c)   # PriceOfBuildingType
                if i32(m.call(0x423d6c, unit, site=0x42cb62)) > 0:        # 0x42cb61-0x42cb69 DefenseOfBattleUnit
                    defense = i32(m.call(0x423d6c, unit, site=0x42cb70))  # 0x42cb6f-0x42cb7e
                    labor_product = i32(m.i16(unit + 0x1e) * m.i32(PRICE_A))   # 0x42cb76-0x42cb7a
                    m.set_u16(building + 0x14, trunc16(m.u16(building + 0x14)
                                                       + trunc16(quotient(labor_product, defense))))   # 0x42cb80-0x42cb87
        else:
            if 16 <= unit_type <= 18:                                     # warhead; 0x42caaa, 0x42cb8c
                m.set_u8(unit + 0x17, 0)
            if ((m.u8(unit + 0x17) != 0 and m.u8(unit + 0x9) != 1)
                    or (m.i8(unit + 0x19) == 0x7f and m.i8(unit + 0x1a) == 0x7f)):   # 0x42cb90-0x42cbb0
                damage_limit = sx16(trunc16(m.i8(UNIT_DEFENSE + m.u32(unit + 0x4) * 24) - 1))   # 0x42cbb6-0x42cbc5
                damage = m.i16(unit + 0x1e)
                m.set_u16(m.u32(unit + 0x0) + 0x2c, trunc16(damage_limit if damage_limit < damage else damage))   # 0x42cbc9-0x42cbe0
                if (m.i16(unit + 0x1e) != m.i16(unit + 0x10) or m.i8(unit + 0x19) != 0x7f
                        or m.i8(unit + 0x1a) != 0x7f):                    # 0x42cbe4-0x42cbfe
                    if u32(m.i16(battle + 0x6)) < m.u32(PLAYER_COUNT):    # 0x42cc00-0x42cc0c (unsigned)
                        m.call(0x451067, m.u32(unit + 0x0), site=0x42cc10)   # UnitExperienceGain
                if m.u8(unit + 0x18) != m.u8(unit + 0x8):                 # 0x42cc15-0x42cc1b
                    if m.u8(unit + 0x18) == m.i16(battle + 0x6):          # 0x42cc21-0x42cc36
                        taken_by_defender = taken_by_defender + 1         # 0x42cc38-0x42cc3b
                    else:
                        taken_by_attacker = taken_by_attacker + 1         # 0x42cc3d
                    m.set_u8(m.u32(unit + 0x0) + 0x8, m.u8(unit + 0x18))  # 0x42cc40-0x42cc45
                    if m.u8(battle + 0xb) != 0:                           # 0x42cc48-0x42cc4e
                        t = m.u32(battle + 0x2)
                        if m.u8(unit + 0x18) == m.i16(battle + 0x8):      # 0x42cc54-0x42cc69
                            m.call(0x422318, m.u32(unit + 0x0), t, t + 0x76, t + 0x7a, site=0x42cc84)   # UnitListMoveUnit
                        else:
                            m.call(0x422318, m.u32(unit + 0x0), t, t + 0x7a, t + 0x76, site=0x42cca7)
            else:
                dead_unit = unit                                          # 0x42ccae
                if ((m.u32(dead_unit + 0x4) == 1 or m.u32(dead_unit + 0x4) == 5)
                        and m.text(m.u32(dead_unit + 0x0) + 0xb) == m.text(SPECIAL_NAME)       # lstrcmpA 0x42ccc7
                        and m.i8(m.u32(m.u32(dead_unit + 0x0) + 0x40) + 0x20) == m.u8(dead_unit + 0x18)):   # 0x42ccb0-0x42cce0
                    m.set_u8(m.u32(dead_unit + 0x0) + 0xa, 0x7f)          # 0x42cce2-0x42cce4
                    m.set_u32(m.u32(dead_unit + 0x0) + 0x44, 0)           # 0x42cce8-0x42ccec
                    if m.call(0x422886, m.u32(dead_unit + 0x0), m.u32(m.u32(dead_unit + 0x0) + 0x40), 0,
                              site=0x42ccf8) == 0:                        # 0x42ccef-0x42ccff UnitMoveToTerritory
                        remove = 1                                        # 0x42cd01-0x42cd03
                    else:
                        map_unit = m.u32(dead_unit + 0x0)
                        m.set_u8(map_unit + 0x6, (m.u8(map_unit + 0x6) + 3) & 0xff)   # 0x42cd05-0x42cd07
                        remove = 0                                        # 0x42cd0b-0x42cd0d
                else:
                    remove = 1                                            # 0x42cd0f
                if remove != 0:
                    m.call(0x4227fb, m.u32(unit + 0x0), site=0x42cd17)    # UnitRemoveWithCargo
        unit = m.u32(unit + 0x30)                                         # 0x42cd1c

    # a battle on the settlement field with no defenders left, in a territory the defending player still owns
    if (m.u32(DEFENDERS_ALIVE) == 0 and m.u8(battle + 0xb) != 0
            and m.i8(m.u32(battle + 0x2) + 0x20) == m.i16(battle + 0x6)):   # 0x42cd27-0x42cd49
        m.set_u16(m.u32(battle + 0x2) + 0x30, 0)                          # 0x42cd4b-0x42cd50

    # mind control messages
    if taken_by_defender != 0:                                            # 0x42cd56-0x42cd5a
        m.call(0x437021, m.i16(battle + 0x6), 0x28, taken_by_defender,
               0x479311 if taken_by_defender == 1 else 0x479316, 0, 0, site=0x42cd7f)   # message 40 to the defender
        m.call(0x437021, m.i16(battle + 0x8), 0x29, race_name(m, m.i16(battle + 0x6)), taken_by_defender,
               0x47931c if taken_by_defender == 1 else 0x479324, 0, site=0x42cdc0)      # message 41 to the attacker
    if taken_by_attacker != 0:                                            # 0x42cdc5-0x42cdc9
        m.call(0x437021, m.i16(battle + 0x8), 0x28, taken_by_attacker,
               0x479311 if taken_by_defender == 1 else 0x479316, 0, 0, site=0x42cdee)   # message 40 to the attacker
        m.call(0x437021, m.i16(battle + 0x6), 0x29, race_name(m, m.i16(battle + 0x8)), taken_by_attacker,
               0x47931c if taken_by_defender == 1 else 0x479324, 0, site=0x42ce2f)      # message 41 to the defender

    # the buildings, in battle building list order
    entry = m.u32(battle + 0x60)                                          # 0x42ce34-0x42ce36
    while entry != 0:                                                     # 0x42ce39-0x42ce3b, 0x42cedb-0x42cedd
        building_type = m.i16(entry + 0x4)
        if m.i16(entry + 0x8) > 0 and (m.i16(entry + 0x8) < m.i16(entry + 0xe)
                                       or m.i8(BUILDING_FAMILY + building_type * 40) == 13):   # 0x42ce41-0x42ce68
            m.call(0x4295cd, PLAYER_RECORDS + m.i16(battle + 0x6) * 0x25e, building_type,
                   m.i8(m.u32(battle + 0x2) + 0x21), PRICE_B, site=0x42ce90)   # PriceOfBuildingType
            hit_points = m.i8(BUILDING_HIT_POINTS + building_type * 40)
            if hit_points > 0:                                            # 0x42ce95-0x42cea4
                damage, battle_hit_points = m.i16(entry + 0x8), m.i16(entry + 0xe)
                counted_damage = damage if damage < battle_hit_points else battle_hit_points   # 0x42cea6-0x42ceb8
                building_product = i32(counted_damage * m.i32(PRICE_B))   # 0x42cebb
                record = m.u32(entry + 0x0)
                m.set_u16(record + 0x14, trunc16(m.u16(record + 0x14)
                                                 + trunc16(quotient(building_product, hit_points))))   # 0x42cebe-0x42ced4
        entry = m.u32(entry + 0x10)                                       # 0x42ced8
    if m.u32(RECORD_COUNT) >= 0x20:                                       # 0x42cee3-0x42ceee (unsigned)
        m.set_u32(RECORD_COUNT, 0)
    return None


# ---------------------------------------------------------------- cases (the builder is in 0x42fa99's file)

def spec(random, side, column, row, **given):
    return tick.unit_spec(random, side, column, row, **given)


def cases(random, runs):
    B = tick.battle_case
    D, A = 2, 1
    near = dict(tick=745)
    # skipped battles
    c = B(random, [spec(random, D, 5, 5, kind='ground', alive=1)], defending=D, attacking=A, record_count=5, **near)
    c['note'] = 'no attacker alive: skipped, the battle record count goes from 5 to 4'
    yield c
    c = B(random, [], defending=D, attacking=A, record_count=0, **near)
    c['note'] = 'no units at all: skipped, record count 0 wraps to 0xffffffff'
    yield c
    # replay: ticks only
    c = tick.random_battle(random, replay=1, tick=745)
    c['note'] = 'watched replay: returns after the ticks'
    yield c
    # missile-only
    for defending, note in ((D, 'the defender a colony'), (7, 'the defender not a colony (7 of 4 players)')):
        units = [spec(random, A, 20, 5, kind='warhead', alive=1, move=0, fire=0),
                 spec(random, A, 21, 7, kind='warhead', alive=1)]
        c = B(random, units, defending=defending, attacking=A, player_count=4, mask=0xff, **near)
        c['note'] = 'missile-only battle, ' + note + ': messages 38 and 39; warheads set dead'
        yield c
    # the defenses hold / the attack goes on
    units = [spec(random, D, 5, 5, kind='ground', alive=1), spec(random, A, 20, 5, kind='ground', alive=0)]
    c = B(random, units, defending=D, attacking=A, tick=749)
    c['note'] = 'no attacker alive after the ticks: messages 32 and 34'
    yield c
    # Militia
    for defenders_alive, alive, colonists in ((1, 0, 150), (1, 0, 50), (1, 0, 0), (1, 1, 300)):
        units = [spec(random, D, 3, 3, kind='ground', type=22, alive=alive, move=255, fire=255),
                 spec(random, D, 4, 3, kind='ground', alive=defenders_alive, move=255, fire=255),
                 spec(random, A, 20, 9, kind='ground', alive=1, move=255, fire=255)]
        c = B(random, units, defending=D, attacking=A, colonists=colonists, tick=751)
        c['note'] = 'Militia alive %d with defenders left, colonists %d' % (alive, colonists)
        yield c
    units = [spec(random, D, 3, 3, kind='ground', type=22, alive=0, move=255, fire=255),
             spec(random, A, 20, 9, kind='warhead', alive=1, move=255, fire=255)]
    c = B(random, units, defending=D, attacking=A, colonists=65530, tick=751, settlement=1, owner=D)
    c['note'] = 'dead Militia, no defenders: settlement battle in the defender\'s territory, colonists 0'
    yield c
    # fortifications
    for damage, retreat_damage, labor in ((5, 10, 0), (10, 10, 0), (0, 10, 0), (-3, 10, 0), (9, 10, 0xfff0)):
        units = [spec(random, D, 3, 3, kind='defense', damage=damage, retreat_damage=retreat_damage, move=255, fire=255),
                 spec(random, A, 20, 9, kind='ground', alive=1, move=255, fire=255)]
        c = B(random, units, defending=D, attacking=A, tick=751)
        c['note'] = 'fortification damage %d, retreat damage %d' % (damage, retreat_damage)
        yield c
    # survivors and mind control
    for settlement in (0, 1):
        units = [spec(random, D, 3, 3, kind='ground', alive=1, side_start=A, move=255, fire=255, order=0),
                 spec(random, A, 4, 3, kind='ground', alive=1, side_start=D, move=255, fire=255, order=0),
                 spec(random, D, 20, 9, kind='ground', alive=1, side_start=A, move=255, fire=255, order=0),
                 spec(random, A, 21, 9, kind='ground', alive=1, move=255, fire=255, order=1)]
        c = B(random, units, defending=D, attacking=A, tick=751, settlement=settlement)
        c['note'] = 'units changed sides (2 to the defender, 1 to the attacker), a Berserk unit; settlement flag %d' % settlement
        yield c
    units = [spec(random, D, 3, 3, kind='ground', alive=1, side_start=A, move=255, fire=255, order=0),
             spec(random, A, 21, 9, kind='ground', alive=1, move=255, fire=255, order=0)]
    c = B(random, units, defending=D, attacking=A, tick=751)
    c['note'] = 'one unit taken by the defender: the singular words'
    yield c
    units = [spec(random, D, 127, 127, kind='ground', alive=0, damage=4, damage_start=4, move=255, fire=255),
             spec(random, D, 127, 127, kind='ground', alive=0, damage=5, damage_start=4, move=255, fire=255),
             spec(random, A, 21, 9, kind='ground', alive=1, move=255, fire=255, order=0)]
    c = B(random, units, defending=D, attacking=A, tick=751)
    c['note'] = 'units that left the field (127, 127) with and without new damage: experience only for the second'
    yield c
    # the special name
    for owner, retreat_room, note in ((A, None, 'came-from owned by its side'), (5, None, 'came-from owned by another')):
        units = [spec(random, D, 4, 3, kind='ground', alive=1, move=255, fire=255, order=0),
                 spec(random, A, 21, 9, kind='ground', type=1, alive=0, special=True, came_from_owner=owner, move=255, fire=255),
                 spec(random, A, 22, 9, kind='ground', type=5, alive=0, special=True, move=255, fire=255),
                 spec(random, A, 23, 9, kind='ground', type=2, alive=0, special=True, move=255, fire=255)]
        c = B(random, units, defending=D, attacking=A, tick=751)
        c['note'] = 'dead units with the special name, ' + note
        yield c
    # buildings
    blist = [(4, 2, 2, 5, 10), (4, 6, 2, 10, 10), (13, 2, 8, 30, 10), (8, 8, 8, 0, 10), (4, 10, 10, -2, 10), (13, 12, 2, 12, 20)]
    units = [spec(random, D, 0, 0, kind='ground', alive=1, move=255, fire=255), spec(random, A, 21, 9, kind='ground', alive=1, move=255, fire=255)]
    c = B(random, units, blist, defending=D, attacking=A, tick=751)
    c['note'] = 'battle buildings: damaged, destroyed, Housing destroyed, undamaged, negative damage'
    yield c
    for count in (31, 32, 0xffffffff):
        c = B(random, units, defending=D, attacking=A, tick=751, record_count=count)
        c['note'] = 'battle record count %d at the end' % (count & 0xffffffff)
        yield c
    # whole battles from earlier ticks
    for start in (700, 720):
        c = tick.random_battle(random, count=4, tick=start, replay=0)
        c['note'] = 'a battle of 4 units from tick %d' % start
        yield c
    for _ in range(runs):
        if random.random() < 0.5:
            yield tick.random_battle(random, close=True, tick=random.choice([690, 710, 730, 740, 745]),
                                     end_tick=random.choice([None, None, random.randrange(700, 760)]),
                                     replay=random.choice([0, 0, 0, 0, 0, 1]))
            continue
        yield tick.random_battle(random, tick=random.choice([735, 740, 745, 748, 749, 750, 751]),
                                 end_tick=random.choice([None, None, None, random.randrange(735, 760)]),
                                 replay=random.choice([0, 0, 0, 0, 0, 1]))
