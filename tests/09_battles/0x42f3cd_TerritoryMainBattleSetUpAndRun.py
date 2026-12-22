# Formula of 0x42f3cd TerritoryMainBattleSetUpAndRun, from
# rewrite\pseudocode\09_battles\0x42f3cd_TerritoryMainBattleSetUpAndRun.md
# Whole main battles from the territory's lists to the results: UnitIsOnCovertMission 0x422ff1, the square refresh
# 0x42f361, the record and field 0x42ee56 (with the settlement fill 0x42c2bd), the buildings 0x42c024 (with
# 0x42b830, 0x4295cd, 0x449ed5), the unit order 0x42ef3b, the unit adds 0x42bcbc (start cells 0x42b985, retreat
# territories 0x42bb67), the Militia 0x42c62a, the cover layer 0x42b876 and the battle 0x42c88a run as the exe's
# own code and as their formula files. Stubbed on both sides: the boundary routines of 0x42f5ee's file (messages
# 0x437021 and 0x437118 (their calls and arguments are compared), sound, sprites, view, route search, room test).
# The Militia template of 0x42c62a is a stack local whose address each Militia battle unit keeps (+ 0); the
# formula sets 0x42c62a's TEMPLATE to the exe's address for this depth: 0x42f3cd is entered with esp =
# ENTRY_STACK, calls 0x42c62a with esp = ENTRY_STACK - 32, whose template is at its ebp - 0x78. 0x42f5ee's
# formula sets ENTRY_STACK for its own depth.
import importlib.util as _importlib_util
import os as _os

ADDRESS = 0x42f3cd
KEEP = 12

_spec = _importlib_util.spec_from_file_location(
    'battle_world_for_0x42f3cd', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                                               '0x42f5ee_TerritoryBorderBattlesThenMainBattle.py'))
world = _importlib_util.module_from_spec(_spec)
world.__dict__.update({k: globals()[k] for k in ('u32', 'i32', 'sx8', 'sx16', 'quotient', 'remainder', 'ANY')})
_spec.loader.exec_module(world)

STUBS = dict(world.STUBS)
IGNORE_WRITES = list(world.IGNORE_WRITES)
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 class
MOVEMENT_TYPE = 0x498551        # i8, unit table byte 17 movement type
BATTLE = 0x4d10c4
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
RECORD_COUNT = 0x4bfdb8
STACK_ENTRY = 0x0FE00000 + 0x100000 - 0x1000
ENTRY_STACK = STACK_ENTRY


def formula(m, territory):
    territory = u32(territory)
    m.harness.formula_module(0x42c62a).TEMPLATE = ENTRY_STACK - 32 - 4 - 0x78   # see the head comment
    all_aircraft = 1                                                    # 0x42f3d9
    warhead_owner = -1                                                  # 0x42f3de
    attacker = -1                                                       # 0x42f3e5
    unit = m.u32(territory + 0x7a)                                      # 0x42f3ec
    while unit != 0:                                                    # 0x42f3ef-0x42f3f1, 0x42f442-0x42f444
        if m.call(0x422ff1, unit, site=0x42f3f4) == 0:                  # 0x42f3f3-0x42f3fb
            is_warhead = 1 if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) == 9 else 0   # 0x42f3fd-0x42f412
            if is_warhead != 0:                                         # 0x42f415-0x42f417
                warhead_owner = m.i8(unit + 0x8)                        # 0x42f419-0x42f420
            else:
                if m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) != 3:    # 0x42f422-0x42f434
                    all_aircraft = 0                                    # 0x42f436
                attacker = m.i8(unit + 0x8)                             # 0x42f438-0x42f43c
        unit = m.u32(unit + 0x54)                                       # 0x42f43f
    if attacker == -1:                                                  # 0x42f446-0x42f44a
        if warhead_owner == -1:                                         # 0x42f44c-0x42f450
            return None
        attacker = warhead_owner                                        # 0x42f456-0x42f459
    if m.i8(territory + 0x20) + 1 == 0 and warhead_owner == -1:         # 0x42f45c-0x42f467
        if all_aircraft != 0:                                           # 0x42f469-0x42f46b
            return None
        m.call(0x437021, attacker, 42, territory, 0, 0, 0, site=0x42f47d)   # EventMessagePost, message 42
        return None                                                     # 0x42f482
    at_sea = 1 if m.u8(territory + 0x21) == 0 else 0                    # 0x42f487-0x42f491
    if at_sea == 0:                                                     # 0x42f493-0x42f495
        m.call(0x42f361, territory, site=0x42f498)                      # TerritorySquaresBuildingTypeAndRaceRefresh
    land_battle = 1 if at_sea == 0 else 0                               # 0x42f49d-0x42f4a4
    m.call(0x42ee56, territory, m.i8(territory + 0x20), attacker, land_battle, site=0x42f4b0)
    if at_sea == 0:                                                     # 0x42f4b5-0x42f4b7
        square = 0                                                      # 0x42f4b9
        while True:                                                     # tested at the end of each pass
            if m.u32(territory + 0x154 + square * 32) != 0:             # 0x42f4bb-0x42f4c8
                m.call(0x42c024, m.u32(territory + 0x154 + square * 32), site=0x42f4d6)   # 0x42f4ca-0x42f4d6
            square = square + 1                                         # 0x42f4db
            if not square < 36:                                         # 0x42f4dc-0x42f4df
                break
    unit = m.call(0x42ef3b, m.u32(territory + 0x76), -1, site=0x42f4e6)   # 0x42f4e1-0x42f4eb
    while unit != 0:                                                    # 0x42f4ed-0x42f4ef, 0x42f51b-0x42f51d
        if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) - 1 != 0:   # 0x42f4f1-0x42f505
            m.call(0x42bcbc, unit, site=0x42f508)                       # BattleUnitAddFromMapUnit
        unit = m.call(0x42ef3b, m.u32(territory + 0x76), m.u16(unit), site=0x42f514)   # 0x42f50d-0x42f519
    unit = m.call(0x42ef3b, m.u32(territory + 0x7a), -1, site=0x42f524)   # 0x42f51f-0x42f529
    while unit != 0:                                                    # 0x42f52b-0x42f52d, 0x42f57e-0x42f580
        if m.i8(unit + 0x8) == attacker or m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) == 9:   # 0x42f52f-0x42f552
            if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) - 1 != 0:   # 0x42f554-0x42f568
                m.call(0x42bcbc, unit, site=0x42f56b)                   # BattleUnitAddFromMapUnit
        unit = m.call(0x42ef3b, m.u32(territory + 0x7a), m.u16(unit), site=0x42f577)   # 0x42f570-0x42f57c
    if at_sea == 0:                                                     # 0x42f582-0x42f584
        entry = m.u32(m.u32(BATTLE) + 0x60)                             # 0x42f586-0x42f58b
        while entry != 0:                                               # 0x42f58e-0x42f590, 0x42f59b-0x42f59d
            m.call(0x42c62a, entry, site=0x42f593)                      # BattleMilitiaPlaceAroundBuilding
            entry = m.u32(entry + 0x10)                                 # 0x42f598
    if m.u32(DEFENDERS_ALIVE) == 0 and m.u32(ATTACKERS_ALIVE) > 0 and warhead_owner == -1:   # 0x42f59f-0x42f5b5
        m.call(0x437021, m.i16(m.u32(BATTLE) + 0x8), 42, territory, 0, 0, 0, site=0x42f5ca)   # message 42
        m.set_u32(RECORD_COUNT, m.u32(RECORD_COUNT) - 1)                # 0x42f5cf
        return None                                                     # 0x42f5d5
    if at_sea == 0:                                                     # 0x42f5d7-0x42f5d9
        m.call(0x42b876, site=0x42f5db)                                 # BattleFortificationCoverLayerFill
    m.call(0x42c88a, site=0x42f5e0)                                     # BattleTicksRunAndAfterEffectsApply
    return None


# ---------------------------------------------------------------- cases

HERE = 40


def main_case(random, invaders, defenders=(), owner=2, terrain=None, buildings=None, note=None, **given):
    """buildings: {square: (type, people, labor left, switched on)}"""
    terrain = random.choice([0, 1, 1, 2, 3]) if terrain is None else terrain
    territories = {HERE: {'owner': owner, 'terrain': terrain, 'invaders': list(invaders), 'defenders': list(defenders),
                          'neighbours': [41, 42, 43], 'squares': terrain != 0, 'buildings': buildings or {}},
                   41: {'owner': 1}, 42: {'owner': owner & 0xff}, 43: {}}
    c = world.world_case(random, territories, arguments={'territory': world.T(HERE)}, **given)
    if note:
        c['note'] = note
    return c


def random_main(random):
    """A small main battle. Ground units and ships flood their path costs at every move, and one that cannot reach
    its enemy (aircraft) runs to the tick limit, past the harness's 2,000,000 blocks; so a case is either aircraft
    and warheads only, or a duel of one ground unit a side (on land) with aircraft and warheads besides; buildings
    have no people (a duel with Militia passed the limit at tick 41; Militia are in the noted cases). A sea duel of two ships passed the limit
    at tick 111, so ships fight only in the noted cases."""
    owner = random.choice([2, 2, 2, 0, -1])
    attacker = random.choice([1, 3, 5])
    numbers = iter(random.sample(range(1, 400), 12))
    mode = random.choice(['air', 'air', 'air', 'ground'])     # a sea duel of two ships may pass the block limit
    terrain = {'air': random.choice([0, 1, 1, 2, 3]), 'ground': random.choice([1, 2, 3]), 'sea': 0}[mode]

    def army(count, owners, origins):
        return [world.random_unit(random, next(numbers), random.choice(owners), random.choice(origins),
                                  ['air'] * 4 + ['warhead']) for _ in range(count)]
    defender_owner = owner & 0xff if owner >= 0 else 6
    invaders = army(random.randrange(0, 4 if mode == 'air' else 2), [attacker, attacker, attacker, 4, 6], [41, 43, None])
    defenders = army(random.randrange(0, 3 if mode == 'air' else 2), [defender_owner], [None])
    if mode != 'air':
        kinds = ['fighting ground'] if mode == 'ground' else ['fighting sea']
        invaders.append(world.random_unit(random, next(numbers), attacker, 41, kinds))
        if random.random() < 0.8:
            defenders.append(world.random_unit(random, next(numbers), defender_owner, None, kinds))
        random.shuffle(invaders)
    buildings = {}
    if terrain != 0:
        for s in random.sample(range(36), random.randrange(0, 4)):
            btype = random.choice([6, 8, 9, 10, 14, 28, 29, 30, random.randrange(1, 35)])
            buildings[s] = (btype, 0,
                            random.choice([0, 0, 0, random.randrange(1, 300)]), random.choice([1, 1, 0]))
    return main_case(random, invaders, defenders, owner=owner, terrain=terrain, buildings=buildings)


def cases(random, runs):
    U = world.unit
    D, A = 2, 1
    yield main_case(random, [], [U(3, 10, D)], note='no invaders: nothing')
    yield main_case(random, [U(5, 10, A, 41, mission=1)], [U(3, 10, D)], note='only covert invaders: nothing')
    yield main_case(random, [U(5, 10, A, 41)], owner=-1, terrain=1, note='unowned, only aircraft: nothing')
    yield main_case(random, [U(5, 10, A, 41), U(6, 3, A, 41)], owner=-1, terrain=1,
                    note='unowned, a ground unit: message 42 to the attacker, no battle')
    yield main_case(random, [U(5, 10, A, 41), U(6, 3, 3, 41)], owner=-1, terrain=1,
                    note='unowned: the last invader in list order (colony 3) is the attacker')
    yield main_case(random, [U(5, 16, A, 41)], [U(3, 10, D)], terrain=1,
                    note='only a warhead: its owner attacks, a missile battle')
    yield main_case(random, [U(5, 17, A, 41), U(6, 16, 3, 43), U(7, 10, A, 41)], [U(3, 9, D, order=19)], terrain=2,
                    note='warheads of two colonies join with the attacker\'s aircraft')
    yield main_case(random, [U(5, 16, A, 41)], owner=-1, terrain=1,
                    note='unowned with a warhead: a battle with defender -1 (0xffff)')
    yield main_case(random, [U(5, 10, A, 41)], [], terrain=1,
                    note='no defender placed, attackers placed, no warhead: message 42, the record dropped')
    yield main_case(random, [U(5, 10, A, 41)], [U(3, 2, D, order=19)], terrain=0,
                    note='at sea: the ground defender stays out, so no defender: message 42, dropped')
    yield main_case(random, [U(5, 12, A, 41), U(6, 3, A, 41)], [U(3, 13, D), U(4, 1, D)], terrain=0,
                    note='at sea: open field of water, ships fight, ground units stay out')
    yield main_case(random, [U(5, 10, A, 41)], [U(3, 9, D, order=19)], terrain=1,
                    buildings={0: (8, 0, 0, 1), 14: (4, 0, 0, 1), 35: (10, 0, 0, 1)},
                    note='land: buildings in squares 0, 14 (2 x 2) and 35, no people: battle buildings, no Militia')
    yield main_case(random, [U(5, 11, A, 41), U(6, 11, A, 41)], [U(3, 9, D, order=19)], terrain=2,
                    buildings={7: (8, 2, 0, 1)},
                    note='land: a building with 2 people: two Militia around it (the spiral)')
    yield main_case(random, [U(5, 11, A, 41)], [], terrain=1, buildings={20: (6, 1, 0, 1)},
                    note='no defender units but a Militia: the battle runs')
    yield main_case(random, [U(5, 11, A, 41), U(6, 10, A, 41)], [U(3, 9, D, order=19)], terrain=3,
                    buildings={8: (28, 0, 0, 1), 9: (29, 0, 0, 0), 15: (30, 0, 120, 1)},
                    note='fortifications: finished and on (a battle unit), switched off (-2), unfinished (a site)')
    yield main_case(random, [U(5, 10, A, 41), U(6, 10, 3, 43), U(7, 10, A, 41)], [U(3, 9, D, order=19)], terrain=1,
                    note='an aircraft of a third colony stays out')
    yield main_case(random, [U(9, 10, A, 41), U(2, 9, A, 41)], [U(8, 10, D, order=19), U(1, 9, D, order=19)],
                    terrain=1, note='list order against unit-number order for both lists')
    # run with --runs 148 (session 180): random case 149, a ground duel, passes the block limit at tick 45
    for _ in range(runs):
        yield random_main(random)
