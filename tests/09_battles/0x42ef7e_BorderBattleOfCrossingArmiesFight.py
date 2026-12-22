# Formula of 0x42ef7e BorderBattleOfCrossingArmiesFight, from
# rewrite\pseudocode\09_battles\0x42ef7e_BorderBattleOfCrossingArmiesFight.md
# UnitListNextByUnitNumber 0x42ef3b, BattleRecordOpenAndPrepareField 0x42ee56 (with the memory fill) and the
# battle 0x42c88a run as the exe's own code and as their formula files; BattleUnitAddFromMapUnit 0x42bcbc (lot A)
# runs as its formula file when one exists, else it is stubbed (answer 0; its calls show which units join, in
# order). The stubs and the world builder are those of 0x42f5ee's file (see there).
import importlib.util as _importlib_util
import os as _os

ADDRESS = 0x42ef7e
KEEP = 14

_spec = _importlib_util.spec_from_file_location(
    'battle_world_for_0x42ef7e', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                                               '0x42f5ee_TerritoryBorderBattlesThenMainBattle.py'))
world = _importlib_util.module_from_spec(_spec)
world.__dict__.update({k: globals()[k] for k in ('u32', 'i32', 'sx8', 'sx16', 'quotient', 'remainder', 'ANY')})
_spec.loader.exec_module(world)

STUBS = dict(world.STUBS)
IGNORE_WRITES = list(world.IGNORE_WRITES)
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 class
MOVEMENT_TYPE = 0x498551        # i8, unit table byte 17 movement type


def joins(m, unit, at_sea):
    if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) != 9:                  # not a warhead
        if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) != 1:   # not a land unit at sea
            return True
    return False


def formula(m, territory, neighbour):
    territory, neighbour = u32(territory), u32(neighbour)
    at_sea = 1 if m.u8(territory + 0x21) == 0 else 0                    # 0x42ef8d-0x42ef97
    defending_player = -1                                               # 0x42ef9a
    unit = m.call(0x42ef3b, m.u32(neighbour + 0x7a), -1, site=0x42efa6)   # 0x42efa1-0x42efab
    while unit != 0:                                                    # 0x42efad-0x42efaf, 0x42eff9-0x42effb
        if m.u32(unit + 0x40) == territory:                             # 0x42efb1-0x42efb4
            if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) != 9:           # 0x42efb6-0x42efc8
                if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) != 1:   # 0x42efca-0x42efe0
                    defending_player = m.i8(unit + 0x8)                 # 0x42efe2-0x42efe6
                    break                                               # 0x42efe9
        unit = m.call(0x42ef3b, m.u32(neighbour + 0x7a), m.u16(unit + 0x0), site=0x42eff2)   # 0x42efeb-0x42eff7
    attacking_player = -1                                               # 0x42effd
    unit = m.call(0x42ef3b, m.u32(territory + 0x7a), -1, site=0x42f009)   # 0x42f004-0x42f00e
    while unit != 0:                                                    # 0x42f010-0x42f012, 0x42f05c-0x42f05e
        if m.u32(unit + 0x40) == neighbour:                             # 0x42f014-0x42f017
            if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) != 9:           # 0x42f019-0x42f02b
                if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) != 1:   # 0x42f02d-0x42f043
                    attacking_player = m.i8(unit + 0x8)                 # 0x42f045-0x42f049
                    break                                               # 0x42f04c
        unit = m.call(0x42ef3b, m.u32(territory + 0x7a), m.u16(unit + 0x0), site=0x42f055)   # 0x42f04e-0x42f05a
    if attacking_player == -1:                                          # 0x42f060-0x42f064
        return None
    if defending_player == -1:                                          # 0x42f06a-0x42f06e
        return None
    m.call(0x42ee56, territory, defending_player, attacking_player, 0, site=0x42f07d)   # open field
    unit = m.call(0x42ef3b, m.u32(neighbour + 0x7a), -1, site=0x42f087)   # 0x42f082-0x42f08c
    while unit != 0:                                                    # 0x42f08e-0x42f090, 0x42f0d7-0x42f0d9
        if m.u32(unit + 0x40) == territory:                             # 0x42f092-0x42f095
            if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) != 9:           # 0x42f097-0x42f0a9
                if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) != 1:   # 0x42f0ab-0x42f0c1
                    m.call(0x42bcbc, unit, site=0x42f0c4)               # BattleUnitAddFromMapUnit
        unit = m.call(0x42ef3b, m.u32(neighbour + 0x7a), m.u16(unit + 0x0), site=0x42f0d0)   # 0x42f0c9-0x42f0d5
    unit = m.call(0x42ef3b, m.u32(territory + 0x7a), -1, site=0x42f0e0)   # 0x42f0db-0x42f0e5
    while unit != 0:                                                    # 0x42f0e7-0x42f0e9, 0x42f130-0x42f132
        if m.u32(unit + 0x40) == neighbour:                             # 0x42f0eb-0x42f0ee
            if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) != 9:           # 0x42f0f0-0x42f102
                if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) != 1:   # 0x42f104-0x42f11a
                    m.call(0x42bcbc, unit, site=0x42f11d)               # BattleUnitAddFromMapUnit
        unit = m.call(0x42ef3b, m.u32(territory + 0x7a), m.u16(unit + 0x0), site=0x42f129)   # 0x42f122-0x42f12e
    m.call(0x42c88a, site=0x42f134)                                     # BattleTicksRunAndAfterEffectsApply
    return None


# ---------------------------------------------------------------- cases

HERE, THERE = 12, 13


def crossing_case(random, here_invaders, there_invaders, terrain=None, here_owner=None, there_owner=None,
                  note=None, **given):
    """here_invaders: units invading the battle territory (HERE); there_invaders: units invading the neighbor."""
    territories = {
        HERE: {'owner': random.choice([-1, 0, 3]) if here_owner is None else here_owner,
               'terrain': random.choice([0, 1, 1, 2]) if terrain is None else terrain,
               'invaders': here_invaders, 'neighbours': [THERE, 14]},
        THERE: {'owner': random.choice([-1, 0, 3]) if there_owner is None else there_owner,
                'terrain': random.choice([1, 2]), 'invaders': there_invaders, 'neighbours': [HERE]}}
    c = world.world_case(random, territories, arguments={'territory': world.T(HERE), 'neighbor': world.T(THERE)},
                         **given)
    if note:
        c['note'] = note
    return c


def cases(random, runs):
    U = world.unit
    A, D = 1, 2                         # A crossed from THERE into HERE; D crossed from HERE into THERE
    # the basic crossing pair
    for terrain in (1, 0):
        here = [U(5, 3, A, THERE), U(9, 12, A, THERE)]
        there = [U(7, 2, D, HERE), U(4, 13, D, HERE)]
        yield crossing_case(random, here, there, terrain=terrain,
                            note='one crossing pair, terrain %d: ground and sea units on both sides' % terrain)
    yield crossing_case(random, [U(5, 3, A, THERE)], [], note='no neighbor invaders: no battle')
    yield crossing_case(random, [], [U(7, 2, D, HERE)], note='no invaders here: no battle')
    yield crossing_case(random, [U(5, 3, A, 14)], [U(7, 2, D, HERE)],
                        note='the invader here came from another territory: no attacker, no battle')
    yield crossing_case(random, [U(5, 3, A, THERE)], [U(7, 2, D, 14)],
                        note='the neighbor invader came from another territory: no defender, no battle')
    yield crossing_case(random, [U(5, 16, A, THERE), U(6, 3, A, THERE)], [U(7, 17, D, HERE), U(8, 2, D, HERE)],
                        note='warheads passed over on both sides; the next units in number order decide')
    yield crossing_case(random, [U(5, 16, A, THERE)], [U(7, 2, D, HERE)], note='only a warhead crossed in: no battle')
    yield crossing_case(random, [U(5, 3, A, THERE), U(6, 12, A, THERE)], [U(7, 2, D, HERE), U(8, 13, D, HERE)],
                        terrain=0, note='at sea: land units passed over, the ships fight')
    yield crossing_case(random, [U(5, 3, A, THERE)], [U(7, 2, D, HERE), U(8, 13, D, HERE)], terrain=0,
                        note='at sea, only a land unit crossed in: no attacker, no battle')
    yield crossing_case(random, [U(9, 3, 4, THERE), U(3, 5, A, THERE), U(20, 3, 5, THERE)],
                        [U(30, 2, 6, HERE), U(2, 8, D, HERE), U(1, 13, 0, 14)],
                        note='several owners: the lowest unit number decides each side; units of any owner join')
    yield crossing_case(random, [U(5, 3, A, THERE, mission=2), U(6, 3, A, THERE)], [U(7, 2, D, HERE, mission=4)],
                        note='covert units: they decide a side here (no covert test), then 0x42bcbc refuses them')
    yield crossing_case(random, [U(0xffff, 3, A, THERE), U(0, 4, A, THERE)], [U(7, 2, D, HERE)],
                        note='unit numbers 0 and 65535')
    yield crossing_case(random, [U(5, 3, A, THERE), U(5, 4, A, THERE)], [U(7, 2, D, HERE), U(7, 6, 3, HERE)],
                        note='equal unit numbers: the second of each pair is never reached')
    yield crossing_case(random, [U(5, 3, A, THERE)], [U(7, 2, A, HERE)],
                        note='the same owner on both sides: a battle all the same')
    yield crossing_case(random, [U(5, 3, 0xff, THERE)], [U(7, 2, 0x80, HERE)],
                        note='owners 0xff and 0x80 (signed bytes -1 and -128): attacker -1 means no battle')
    # random crossings: whole battles run. A ground unit or ship floods its path costs at every move (about
    # 300,000 blocks a battle when it meets its enemy, but it runs to the tick limit when the enemy are aircraft
    # it cannot reach, past the harness's 2,000,000 blocks). So a case is either aircraft and warheads only, or
    # (one in four) a duel of one ground unit (on land) or one ship (at sea) a side.
    for _ in range(runs):
        here, there = [], []
        numbers = random.sample(range(1, 400), 8)
        duel = random.random() < 0.25
        terrain = random.choice([0, 1, 1, 2])
        for side_list, count, owners, origins, first in (
                (here, random.randrange(0, 4), [A, A, A, 3, 5], [THERE, THERE, THERE, 14, None], 0),
                (there, random.randrange(0, 4), [D, D, D, 3, 6], [HERE, HERE, HERE, 14, None], 4)):
            if duel:
                kinds = ['sea'] if terrain == 0 else ['ground']
                side_list.append(world.random_unit(random, numbers[first], owners[0], origins[0], kinds))
                continue
            for k in range(count):
                side_list.append(world.random_unit(random, numbers[first + k], random.choice(owners),
                                                   random.choice(origins), ['air'] * 4 + ['warhead']))
        yield crossing_case(random, here, there, terrain=terrain)
