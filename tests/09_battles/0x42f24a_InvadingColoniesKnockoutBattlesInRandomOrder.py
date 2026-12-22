# Formula of 0x42f24a InvadingColoniesKnockoutBattlesInRandomOrder, from
# rewrite\pseudocode\09_battles\0x42f24a_InvadingColoniesKnockoutBattlesInRandomOrder.md
# Whole knockouts: UnitIsOnCovertMission 0x422ff1 and every pair battle InvaderColoniesPairBattleFight 0x42f142
# (with the record and field 0x42ee56, the unit order 0x42ef3b, the unit adds 0x42bcbc and the battle 0x42c88a)
# run as the exe's own code and as their formula files, so the colony order, each pair, each battle seed and
# each winner are compared. The stubs (boundary routines only) and the world builder are those of 0x42f5ee's file.
# The three 7-entry local tables are stack locals (not compared); colony_list is a longer Python list here:
# with five or more colonies the winners written past entry 6 land on colony_present (ebp - 0x1c), which is no
# longer read by then.
import importlib.util as _importlib_util
import os as _os

ADDRESS = 0x42f24a
KEEP = 12

_spec = _importlib_util.spec_from_file_location(
    'battle_world_for_0x42f24a', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                                               '0x42f5ee_TerritoryBorderBattlesThenMainBattle.py'))
world = _importlib_util.module_from_spec(_spec)
world.__dict__.update({k: globals()[k] for k in ('u32', 'i32', 'sx8', 'sx16', 'quotient', 'remainder', 'ANY')})
_spec.loader.exec_module(world)

STUBS = dict(world.STUBS)
IGNORE_WRITES = list(world.IGNORE_WRITES)
UNIT_CLASS = 0x49854b           # i8, unit table byte 11 class
BATTLE_SEED = 0x4d1864
TURN = 0x4bfdbc
PLAYER_COUNT = 0x47fb48


def formula(m, territory):
    territory = u32(territory)
    colony_count = 0                                                    # 0x42f253
    colony_present = [m.u32(0x479114 + 4 * k) for k in range(7)]       # 0x42f255-0x42f265 (all 0)
    unit = m.u32(territory + 0x7a)                                      # 0x42f269
    while unit != 0:                                                    # 0x42f26c-0x42f26e, 0x42f2a9-0x42f2ab
        if colony_present[m.i8(unit + 0x8)] == 0:                       # 0x42f270-0x42f279
            if m.call(0x422ff1, unit, site=0x42f27c) == 0:              # 0x42f27b-0x42f283
                if m.i8(UNIT_CLASS + m.i8(unit + 0x6) * 24) != 9:       # 0x42f285-0x42f297
                    colony_present[m.i8(unit + 0x8)] = 1                # 0x42f299-0x42f29d
                    colony_count = colony_count + 1                     # 0x42f2a5
        unit = m.u32(unit + 0x54)                                       # 0x42f2a6
    colony_count = colony_count - 1                                     # 0x42f2ad
    if colony_count <= 0:                                               # 0x42f2ae
        return None
    list_read = 0                                                       # 0x42f2b4
    list_end = 0                                                        # 0x42f2b6
    player_used = [m.u32(0x479130 + 4 * k) for k in range(7)]          # 0x42f2b8-0x42f2c8 (all 0)
    colony_list = [0] * 16
    m.set_u32(BATTLE_SEED, m.u32(TURN))                                 # 0x42f2c9-0x42f2ce
    pick = 0                                                            # 0x42f2d3
    while pick < m.i32(PLAYER_COUNT):                                   # 0x42f2d5, 0x42f329-0x42f32f
        count = m.u32(PLAYER_COUNT)                                     # 0x42f2d7
        m.set_u32(BATTLE_SEED, m.u32(BATTLE_SEED) * 0x41c64e6d + 0x3039)   # 0x42f2dd-0x42f2ec
        random_number = m.u32(BATTLE_SEED) >> 16                        # 0x42f2f1-0x42f2f6
        player = random_number % count                                  # 0x42f2f9-0x42f2fd (unsigned)
        while player_used[player] != 0:                                 # 0x42f2ff, 0x42f30d-0x42f312
            player = remainder(player + 1, m.i32(PLAYER_COUNT))         # 0x42f301-0x42f30b (signed)
        player_used[player] = 1                                         # 0x42f314
        if colony_present[player] != 0:                                 # 0x42f31c-0x42f321
            colony_list[list_end] = player                              # 0x42f323
            list_end = list_end + 1                                     # 0x42f327
        pick = pick + 1                                                 # 0x42f328
    if list_end == list_read:                                           # 0x42f331-0x42f333
        return None
    while True:                                                         # tested at the end of each pass
        earlier = colony_list[list_read]                                # 0x42f335-0x42f338
        list_read = list_read + 1                                       # 0x42f337
        later = colony_list[list_read]                                  # 0x42f33c-0x42f33f
        list_read = list_read + 1                                       # 0x42f33e
        winner = m.call(0x42f142, territory, later, earlier, site=0x42f346)   # 0x42f343-0x42f346
        if list_end != list_read:                                       # 0x42f34b-0x42f34d
            colony_list[list_end] = winner                              # 0x42f34f
            list_end = list_end + 1                                     # 0x42f353
        if not list_end != list_read:                                   # 0x42f354-0x42f356
            break
    return None


# ---------------------------------------------------------------- cases

HERE = 30


def knockout_case(random, invaders, player_count=7, turn=None, note=None, **given):
    territories = {HERE: {'owner': random.choice([-1, 0, 6]), 'terrain': random.choice([1, 1, 2, 3, 0]),
                          'invaders': invaders, 'neighbours': [31, 32]}}
    c = world.world_case(random, territories, player_count=player_count, turn=turn,
                         arguments={'territory': world.T(HERE)}, **given)
    if note:
        c['note'] = note
    return c


def air_army(random, owners, numbers=None):
    numbers = numbers or random.sample(range(1, 300), len(owners))
    return [world.unit(n, random.choice(world.AIR), o, random.choice([31, 32, None])) for n, o in zip(numbers, owners)]


def cases(random, runs):
    U = world.unit
    yield knockout_case(random, [], note='no invaders: nothing')
    yield knockout_case(random, air_army(random, [2, 2, 2]), note='one colony: nothing, the seed is not touched')
    yield knockout_case(random, [U(5, 10, 1), U(6, 9, 2, mission=5)],
                        note='the second colony only covert: one colony, nothing')
    yield knockout_case(random, [U(5, 10, 1), U(6, 16, 2)], note='the second colony only a warhead: nothing')
    yield knockout_case(random, [U(5, 9, 1), U(6, 16, 2), U(7, 10, 2)],
                        note='a warhead first in the list, then an aircraft of the same colony: it counts')
    for turn in (0, 1, 0xffffffff):
        yield knockout_case(random, air_army(random, [1, 4]), turn=turn,
                            note='two colonies, turn %d: one battle' % (turn if turn < 0x80000000 else -1))
    yield knockout_case(random, air_army(random, [0, 3, 5]), note='three colonies: two battles, the winner fights the third')
    yield knockout_case(random, air_army(random, [6, 1, 2, 4]), note='four colonies: three battles')
    yield knockout_case(random, air_army(random, [0, 1, 2, 3, 4]),
                        note='five colonies: four battles, a winner written past the 7-entry list')
    yield knockout_case(random, air_army(random, [0, 1]), player_count=2, note='player count 2')
    yield knockout_case(random, air_army(random, [0, 2]), player_count=3, note='player count 3')
    yield knockout_case(random, air_army(random, [5, 6]), player_count=5,
                        note='colonies 5 and 6 above the player count 5: never picked, no battle')
    yield knockout_case(random, air_army(random, [1, 3]), player_count=0, note='player count 0: no picks, no battle')
    # Left out (finding of session 180, lot B): two colonies of which only one is below the player count. Only
    # that one is picked, list_end is 1, and the battle loop (tested at its end) still runs once, with
    # colony_list[1] never written (the exe reads a stack value it never wrote at 0x42f33f), against the
    # pseudocode's remark at 0x42f331 that list_end is at least 2.
    for _ in range(runs):
        player_count = random.choice([2, 3, 4, 5, 6, 7, 7, 7])
        colonies = random.sample(range(player_count), min(player_count, random.choice([1, 2, 2, 2, 3, 3, 4])))
        invaders = []
        for number in random.sample(range(1, 300), random.randrange(len(colonies), len(colonies) + 4)):
            invaders.append(world.random_unit(random, number, random.choice(colonies),
                                              random.choice([31, 32, None]), ['air'] * 6 + ['warhead']))
        if random.random() < 0.3 and invaders:
            invaders[0] = world.random_unit(random, invaders[0]['number'], invaders[0]['owner'], 31, ['ground'])
        yield knockout_case(random, invaders, player_count=player_count)
