# Formula of 0x42f142 InvaderColoniesPairBattleFight, from
# rewrite\pseudocode\09_battles\0x42f142_InvaderColoniesPairBattleFight.md
# Whole battles: BattleRecordOpenAndPrepareField 0x42ee56, UnitListNextByUnitNumber 0x42ef3b,
# BattleUnitAddFromMapUnit 0x42bcbc (with its start cells 0x42b985 and retreat territories 0x42bb67) and the
# battle 0x42c88a run as the exe's own code and as their formula files; the stubs and the world builder are
# those of 0x42f5ee's file (the boundary routines only: messages, sound, sprites, view, route search, room test).
import importlib.util as _importlib_util
import os as _os

ADDRESS = 0x42f142
KEEP = 14

_spec = _importlib_util.spec_from_file_location(
    'battle_world_for_0x42f142', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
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


def formula(m, territory, first_colony, second_colony):
    territory = u32(territory)
    m.call(0x42ee56, territory, second_colony, first_colony, 0, site=0x42f154)   # 0x42f14b-0x42f154
    at_sea = 1 if m.u8(territory + 0x21) == 0 else 0                    # 0x42f159-0x42f163
    unit = m.call(0x42ef3b, m.u32(territory + 0x7a), -1, site=0x42f16a)   # 0x42f165-0x42f16f
    while unit != 0:                                                    # 0x42f171-0x42f173, 0x42f1c5-0x42f1c7
        if m.i8(unit + 0x8) == m.i16(m.u32(BATTLE) + 0x6):             # 0x42f175-0x42f185
            if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) != 9:           # 0x42f187-0x42f199
                if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) != 1:   # 0x42f19b-0x42f1af
                    m.call(0x42bcbc, unit, site=0x42f1b2)               # BattleUnitAddFromMapUnit
        unit = m.call(0x42ef3b, m.u32(territory + 0x7a), m.u16(unit + 0x0), site=0x42f1be)   # 0x42f1b7-0x42f1c3
    unit = m.call(0x42ef3b, m.u32(territory + 0x7a), -1, site=0x42f1ce)   # 0x42f1c9-0x42f1d3
    while unit != 0:                                                    # 0x42f1d5-0x42f1d7, 0x42f229-0x42f22b
        if m.i8(unit + 0x8) == m.i16(m.u32(BATTLE) + 0x8):             # 0x42f1d9-0x42f1e9
            if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) != 9:           # 0x42f1eb-0x42f1fd
                if at_sea == 0 or m.i8(MOVEMENT_TYPE + m.i8(unit + 0x6) * 24) != 1:   # 0x42f1ff-0x42f213
                    m.call(0x42bcbc, unit, site=0x42f216)               # BattleUnitAddFromMapUnit
        unit = m.call(0x42ef3b, m.u32(territory + 0x7a), m.u16(unit + 0x0), site=0x42f222)   # 0x42f21b-0x42f227
    m.call(0x42c88a, site=0x42f22d)                                     # BattleTicksRunAndAfterEffectsApply
    if m.u32(ATTACKERS_ALIVE) != 0:                                     # 0x42f232-0x42f239
        return first_colony                                             # 0x42f23b-0x42f23e
    return second_colony                                                # 0x42f240


# ---------------------------------------------------------------- cases

HERE = 21


def pair_case(random, invaders, first, second, terrain=None, note=None, **given):
    territories = {HERE: {'owner': random.choice([-1, 0, 3]), 'terrain': random.choice([0, 1, 1, 2]) if terrain is None else terrain,
                          'invaders': invaders, 'neighbours': [22, 23]},
                   22: {'owner': first & 0xff}, 23: {'owner': second & 0xff}}
    c = world.world_case(random, territories,
                         arguments={'territory': world.T(HERE), 'first_colony': first & 0xffffffff,
                                    'second_colony': second & 0xffffffff}, **given)
    if note:
        c['note'] = note
    return c


def cases(random, runs):
    U = world.unit
    F, S = 1, 2                         # first colony (attacking side), second colony (defending side)
    yield pair_case(random, [U(5, 10, F, 22), U(6, 9, S, 23)], F, S, terrain=1,
                    note='one aircraft each: a whole battle, the winner by the attackers left')
    yield pair_case(random, [U(5, 11, F, 22), U(6, 11, F, 22), U(7, 9, S, 23)], F, S, terrain=2,
                    note='two strong aircraft against one weak: the first colony likely wins')
    yield pair_case(random, [U(5, 9, F, 22), U(7, 11, S, 23), U(8, 11, S, 23)], F, S, terrain=2,
                    note='one weak aircraft against two strong: the second colony likely wins')
    yield pair_case(random, [U(5, 3, F, 22), U(6, 2, S, 23)], F, S, terrain=1, note='ground against ground on land')
    yield pair_case(random, [U(5, 3, F, 22), U(6, 12, F, 22), U(7, 13, S, 23), U(8, 2, S, 23)], F, S, terrain=0,
                    note='at sea: the land units stay out, the ships fight')
    yield pair_case(random, [U(5, 16, F, 22), U(6, 10, F, 22), U(7, 17, S, 23), U(8, 9, S, 23)], F, S, terrain=1,
                    note='warheads of both colonies stay out')
    yield pair_case(random, [U(5, 10, F, 22)], F, S, note='no unit of the second colony: skipped (no ticks), the attackers stay counted, the first wins')
    yield pair_case(random, [U(6, 9, S, 23)], F, S, note='no unit of the first colony: skipped, no attackers, the second wins')
    yield pair_case(random, [], F, S, note='no invaders at all')
    yield pair_case(random, [U(5, 10, F, 22, mission=3), U(6, 9, S, 23)], F, S,
                    note='the only first-colony unit is covert: refused by 0x42bcbc, the second wins')
    yield pair_case(random, [U(5, 10, F, 22), U(6, 9, S, 23), U(7, 10, 3, 22), U(4, 11, 4, 23)], F, S,
                    note='units of two other colonies stay out')
    yield pair_case(random, [U(5, 10, 0x7f, 22), U(6, 9, 0, 23)], 0x7f, 0,
                    note='colonies 127 and 0 (the owner byte as a signed number)')
    yield pair_case(random, [U(5, 10, 0xff, 22), U(6, 9, 1, 23)], -1, 1,
                    note='first colony -1: owner byte 0xff matches the 16-bit -1 of the record')
    yield pair_case(random, [U(9, 10, F, 22), U(3, 11, F, 22), U(7, 9, S, 23), U(1, 10, S, 23)], F, S,
                    note='list order differs from unit-number order: the adds follow the numbers')
    for _ in range(runs):
        first, second = random.sample(range(7), 2)
        player_count = random.choice([max(first, second) + 1, 7])
        units, slow = [], {first: 0, second: 0}
        for number in random.sample(range(1, 300), random.randrange(1, 6)):
            owner = random.choice([first, first, second, second, random.randrange(7)])
            kinds = ['air'] * 4 + ['warhead'] + (['ground', 'sea'] if slow.get(owner, 0) == 0 else [])
            u = world.random_unit(random, number, owner, random.choice([22, 23, None]), kinds)
            if u['type'] not in world.AIR + world.WARHEAD and owner in slow:
                slow[owner] += 1
            units.append(u)
        yield pair_case(random, units, first, second, player_count=player_count)
