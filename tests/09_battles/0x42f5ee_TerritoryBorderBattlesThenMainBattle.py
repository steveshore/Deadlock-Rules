# Formula of 0x42f5ee TerritoryBorderBattlesThenMainBattle, from
# rewrite\pseudocode\09_battles\0x42f5ee_TerritoryBorderBattlesThenMainBattle.md
# Whole battles from the territory's lists to the results (cold reading of system 9, C2): the border battles
# 0x42ef7e, the knockout 0x42f24a and the main battle 0x42f3cd run as the exe's own code and as their formula
# files, with the set-up (record and field 0x42ee56, 0x42c2bd, buildings 0x42c024, units 0x42bcbc with the start
# cells 0x42b985 and retreat territories 0x42bb67, Militia 0x42c62a, cover 0x42b876, the square refresh 0x42f361,
# the unit order 0x42ef3b) and the battle itself (0x42c88a: the ticks 0x42fa99, the end test 0x42f9eb and all
# they reach, the results with UnitExperienceGain 0x451067, UnitMoveToTerritory 0x422886, UnitRemoveWithCargo
# 0x4227fb). Stubbed on both sides: the boundary routines of 0x42c88a's file (messages 0x437021 and 0x437118, the
# sound, sprite and view routines, RouteSearchToTarget 0x422f9c, TerritoryHasRoomForUnitType 0x422521,
# UnitBoardSeaTransport 0x42243d, UnitListValidateAll 0x422029, DebugLogMessageWrite 0x430287) and SETUP_STUBS
# below (the set-up callees that have no formula file).
# The file also holds the world builder `world_case` used by 0x42ef7e, 0x42f142, 0x42f24a and 0x42f3cd.
import glob as _glob
import importlib.util as _importlib_util
import os as _os

ADDRESS = 0x42f5ee
KEEP = 12
_here = _os.path.dirname(_os.path.abspath(__file__))
_tests = _os.path.dirname(_here)


def _load(name, filename):
    spec = _importlib_util.spec_from_file_location(name, _os.path.join(_here, filename))
    module = _importlib_util.module_from_spec(spec)
    module.__dict__.update({k: globals()[k] for k in ('u32', 'i32', 'sx8', 'sx16', 'quotient', 'remainder', 'ANY')})
    spec.loader.exec_module(module)
    return module


tick = _load('battle_tick_for_set_up', '0x42fa99_BattleTickMoveAndFirePhases.py')
results = _load('battle_results_for_set_up', '0x42c88a_BattleTicksRunAndAfterEffectsApply.py')


def has_formula(address):
    return bool(_glob.glob(_os.path.join(_tests, '*', '0x%x_*.py' % address)))


# the set-up callees of other lots (lot A of session 180) and theirs: stubbed when there is no formula file
SETUP_CALLEES = {0x42bcbc: 0, 0x42b985: None, 0x42bb67: 0xffffffff, 0x42c024: None, 0x42c62a: None,
                 0x42c2bd: None, 0x449ed5: 93, 0x42b830: None}
SETUP_STUBS = {a: answer for a, answer in SETUP_CALLEES.items() if not has_formula(a)}
BATTLE_STUBS = dict(results.STUBS)
STUBS = dict(BATTLE_STUBS)
STUBS.update(SETUP_STUBS)
IGNORE_WRITES = list(results.IGNORE_WRITES)

UNIT_CLASS = 0x49854b           # i8, unit table byte 11 class (24-byte records from 0x498540)
STACK_ENTRY = 0x0FE00000 + 0x100000 - 0x1000


def formula(m, territory):
    passes = 0
    while True:                                                         # scan_again
        invader = m.call(0x42ef3b, m.u32(territory + 0x7a), -1, site=0x42f5fc)   # 0x42f5f4-0x42f601
        found = None
        while invader != 0:                                             # 0x42f603-0x42f605, 0x42f6a8-0x42f6aa
            neighbour = m.u32(invader + 0x40)                           # 0x42f60b
            if (neighbour != 0 and neighbour != territory
                    and m.call(0x422ff1, invader, site=0x42f61c) == 0
                    and m.i8(UNIT_CLASS + m.i8(invader + 0x6) * 24) != 9):   # 0x42f60e-0x42f637
                other = m.call(0x42ef3b, m.u32(neighbour + 0x7a), -1, site=0x42f63e)   # 0x42f639-0x42f643
                while other != 0:                                       # 0x42f645-0x42f647, 0x42f693-0x42f695
                    if (m.u8(invader + 0x8) != m.u8(other + 0x8)
                            and m.call(0x422ff1, other, site=0x42f652) == 0
                            and m.i8(UNIT_CLASS + m.i8(other + 0x6) * 24) != 9
                            and m.u32(other + 0x40) == territory):      # 0x42f649-0x42f675
                        found = neighbour
                        break
                    other = m.call(0x42ef3b, m.u32(neighbour + 0x7a), m.u16(other + 0x0), site=0x42f68c)   # 0x42f685-0x42f691
                if found is not None:
                    break
            invader = m.call(0x42ef3b, m.u32(territory + 0x7a), m.u16(invader + 0x0), site=0x42f6a1)   # 0x42f697-0x42f6a6
        if found is None:
            break
        m.call(0x42ef7e, territory, found, site=0x42f67b)               # BorderBattleOfCrossingArmiesFight; 0x42f677-0x42f67b
        passes += 1                                                     # go to scan_again (0x42f680)
        if passes > 60:
            # not in the pseudocode: the scan has no end (the case is wrong); stop the formula, which the
            # harness shows as a difference with the exe's block limit
            raise ZeroDivisionError('border battles without end')
    m.call(0x42f24a, territory, site=0x42f6b3)                          # InvadingColoniesKnockoutBattlesInRandomOrder
    # 0x42f3cd is entered with esp = STACK_ENTRY - 24 here (push ebp, ebx, esi, edi, the argument, the return
    # address); its formula places 0x42c62a's Militia template from that (see its head comment)
    m.harness.formula_module(0x42f3cd).ENTRY_STACK = STACK_ENTRY - 24
    m.call(0x42f3cd, territory, site=0x42f6bb)                          # TerritoryMainBattleSetUpAndRun
    return None


# ---------------------------------------------------------------- the world builder

TERRITORIES = 0x4f241e
TERRITORY_SIZE = 0x6ce
MAP_UNIT_SIZE = 0x60
BUILDING_RECORD_SIZE = 0x114
PLAYER_RECORDS = 0x4ed50c
PLAYER_SIZE = 0x25e
PLAYER_COUNT = 0x47fb48
TURN = 0x4bfdbc
RECORD_COUNT = 0x4bfdb8
RECORDS = 0x4d03c4
UNIT_INDEX, UNIT_INDEX_LIMIT = 0x4cb594, 0x4cb598
BUILDING_INDEX, BUILDING_INDEX_LIMIT = 0x4d03bc, 0x4d03c0
REPLAY = 0x478f44
BUILDING_TABLE = 0x4979a4       # 40-byte records: byte 7 family, byte 9 size, byte 38 hit points
GROUND, SEA, AIR, WARHEAD = (1, 2, 3, 4, 5, 6, 7, 8, 15, 23, 24), (12, 13, 14), (9, 10, 11), (16, 17, 18)
FIGHTING_GROUND, FIGHTING_SEA = (1, 2, 3, 4, 5, 6, 7, 8), (13, 14)     # for duels that end before the tick limit
BUILDING_FAMILY = {1: 13, 2: 13, 3: 13, 4: 1, 5: 1, 6: 1, 7: 2, 8: 2, 9: 2, 10: 3, 11: 3, 12: 3, 13: 4, 14: 4,
                   15: 4, 16: 4, 17: 5, 18: 5, 19: 5, 20: 6, 21: 6, 22: 3, 23: 7, 24: 7, 25: 8, 26: 8, 27: 12,
                   28: 14, 29: 14, 30: 14, 31: 10, 32: 10, 33: 9, 34: 11}
TWO_BY_TWO = (4, 5, 7, 13, 17, 22, 25, 26, 33, 34)


def T(number):
    return TERRITORIES + number * TERRITORY_SIZE


def unit(number, type, owner, came_from=None, **given):
    """A map unit: came_from is a territory number (None: 0, no territory)."""
    u = {'number': number, 'type': type, 'owner': owner, 'came_from': came_from, 'mission': 0, 'order': 0,
         'retreat': 50, 'experience': 0, 'damage': 0, 'name': 0}
    u.update(given)
    return u


def random_unit(random, number, owner, came_from=None, kinds=None):
    kind = random.choice(kinds or ['ground'] * 6 + ['air', 'sea', 'warhead'])
    type = random.choice({'ground': GROUND, 'sea': SEA, 'air': AIR, 'warhead': WARHEAD,
                          'fighting ground': FIGHTING_GROUND, 'fighting sea': FIGHTING_SEA}[kind])
    return unit(number, type, owner, came_from,
                mission=random.choice([0] * 12 + [1, 3, 6, 7, 10, -1]),
                order=random.choice([0, 0, 0, 1, 2, 3, 4, 19]),
                retreat=random.choice([0, 25, 50, 100, -10, 127]),
                experience=random.choice([0, 0, 100, 450, 600, random.randrange(1000)]),
                damage=random.choice([0, 0, 0, random.randrange(1, 12)]),
                name=random.choice([0] * 8 + [4, 5, 6]))


def world_case(random, territories, player_count=4, turn=None, record_count=None, unit_index=None,
               building_index=None, races=True, arguments=None):
    """territories: {number: {'owner', 'terrain', 'invaders': [unit], 'defenders': [unit], 'neighbours': [numbers],
    'squares': True for square records, 'buildings': {square: (type, people, labor left, switched on)},
    'colonists'}}. Territories are the game's own records (image addresses); map units and buildings are heap
    records."""
    g, records = [], {}
    numbers = set(territories)
    for t in territories.values():
        for u in t.get('invaders', []) + t.get('defenders', []):
            if u['came_from'] is not None:
                numbers.add(u['came_from'])
        numbers.update(t.get('neighbours', []))
    sides = set(range(min(player_count, 8)))
    k = 0
    for n in sorted(numbers):
        t = territories.get(n, {})
        base = T(n)
        owner = t.get('owner', random.choice([-1, 0, 1, 2, 3]))
        g += [[base + 0x1a, 'i16', n], [base + 0x20, 'u8', owner & 0xff],
              [base + 0x21, 'u8', t.get('terrain', random.choice([1, 1, 2, 3]))],
              [base + 0x30, 'u16', t.get('colonists', random.choice([0, 50, 100, 150, 1000]))],
              [base + 0x7e, 'u8', t.get('cells', random.choice([1, 1, 1, 0]))],
              [base + 0x1d, 'u8', t.get('flags', random.choice([0, 0, 0, 1]))]]
        words = [0] * 7
        for b in t.get('neighbours', []):
            words[b // 16] |= 1 << (b % 16)
        g += [[base + 0x5c0 + 2 * w, 'u16', v] for w, v in enumerate(words) if v]
        for side in sorted(sides):
            g.append([base + 0x6d + side, 'i8', random.choice([9, 10, 11, 12])])
            g.append([base + 0x662 + side * 2, 'i16', random.choice([1, 2, 100])])
        for head, key in ((0x76, 'defenders'), (0x7a, 'invaders')):
            members = t.get(key, [])
            names = []
            for u in members:
                name = 'm%d' % k
                k += 1
                names.append(name)
                fields = [[0x0, 'u16', u['number'] & 0xffff], [0x6, 'i8', u['type']], [0x8, 'u8', u['owner'] & 0xff],
                          [0xb, 'u8', u['name']], [0x24, 'i8', u['order']], [0x25, 'i8', u['mission']],
                          [0x26, 'i8', u['retreat']], [0x28, 'u16', u['experience'] & 0xffff],
                          [0x2c, 'u16', u['damage'] & 0xffff], [0x38, 'u32', random.getrandbits(32)],
                          [0x3c, 'u32', base],
                          [0x40, 'u32', T(u['came_from']) if u['came_from'] is not None else 0]]
                records[name] = {'size': MAP_UNIT_SIZE, 'fields': fields}
                sides.add(u['owner'] & 0xff)
            for j, name in enumerate(names):
                if j == 0:
                    g.append([base + head, 'ptr', {'record': name}])
                else:
                    records[name]['fields'].append([0x58, 'ptr', {'record': names[j - 1]}])
                if j + 1 < len(names):
                    records[name]['fields'].append([0x54, 'ptr', {'record': names[j + 1]}])
        if t.get('squares'):
            buildings = t.get('buildings', {})
            for s in range(36):
                q = base + 0x140 + s * 32
                g += [[q + 0x2, 'i16', random.choice([0, 1, 2, 3, 4, 5, 7, 8, 0xfff])],
                      [q + 0x10, 'i8', random.choice([0, 0, 0, 1, 2, 4, 8, 6, 15])]]
            for s, (btype, people, labor, switched) in sorted(buildings.items()):
                bname = 'b%d' % s
                records[bname] = {'size': BUILDING_RECORD_SIZE, 'fields': [
                    [0x2, 'u8', 4 if switched else 0], [0x4, 'i8', btype], [0x5, 'i8', BUILDING_FAMILY.get(btype, 0)],
                    [0x6, 'u8', random.randrange(7)], [0x7, 'i8', s], [0x14, 'u16', labor & 0xffff],
                    [0x18, 'i8', people]]}
                g.append([base + 0x140 + s * 32 + 0x14, 'ptr', {'record': bname}])
                if btype in TWO_BY_TWO and s >= 6:
                    g.append([base + 0x140 + (s - 5) * 32 + 0x3, 'u8', 0x80])
    # players: race and the paid flag (player + 9 bit 0)
    if races:
        chosen = set()
        for side in sorted(sides):
            race = random.randrange(7)
            chosen.add(race)
            g.append([PLAYER_RECORDS + 2 + side * PLAYER_SIZE, 'i8', race])
            g.append([PLAYER_RECORDS + 9 + side * PLAYER_SIZE, 'u8', random.choice([1, 1, 1, 0])])
        for race in sorted(chosen):
            for number, row in tick.RACE_ROWS.items():
                if number in (25, 26, 28):
                    value = 0 if random.random() < 0.6 else random.choice([1, 2, 3, 5])
                elif number == 39:
                    value = random.choice([0, 0, 5, -5, 10])
                else:
                    value = random.choice([0, 0, 1, -1, 2])
                g.append([row + race * 2, 'i16', value])
    count = random.choice([0, 0, 1, 5, 20]) if record_count is None else record_count
    g += [[PLAYER_COUNT, 'u32', player_count],
          [TURN, 'u32', random.choice([0, 1, 7, 250, random.getrandbits(32)]) if turn is None else turn],
          [RECORD_COUNT, 'u32', count],
          [UNIT_INDEX, 'u32', random.choice([0, 0, 100]) if unit_index is None else unit_index],
          [UNIT_INDEX_LIMIT, 'u32', 839],
          [BUILDING_INDEX, 'u32', random.choice([0, 0, 50]) if building_index is None else building_index],
          [BUILDING_INDEX_LIMIT, 'u32', 999],
          [REPLAY, 'u32', 0],
          [tick.SHARE_LEVEL, 'u32', random.randrange(3)], [tick.SQUARED, 'u32', random.getrandbits(32)],
          [tick.MOVEMENT_TYPE, 'u32', random.randrange(4)], [tick.ATTACKER_MOVING, 'u32', random.randrange(2)]]
    # the battle seeds of the records the battles may open
    g += [[RECORDS + r * 0x68, 'u16', random.getrandbits(16)] for r in range(count, min(count + 6, 32))]
    records['free_unit'] = {'size': MAP_UNIT_SIZE, 'fields': [[0x58, 'u32', random.getrandbits(32)]]}
    records['free_building'] = {'size': BUILDING_RECORD_SIZE, 'fields': []}
    g += [[tick.UNIT_FREE_HEAD, 'ptr', {'record': 'free_unit'}], [tick.BUILDING_FREE_HEAD, 'ptr', {'record': 'free_building'}]]
    return {'globals': g, 'records': records, 'arguments': arguments or {},
            'first_seed': random.getrandbits(32), 'second_seed': random.getrandbits(64)}


# ---------------------------------------------------------------- cases

HERE, NEXT, FAR = 50, 51, 52


def step_case(random, invaders, defenders=(), next_invaders=(), owner=2, terrain=None, buildings=None, note=None,
              **given):
    """invaders of the battle territory HERE; next_invaders: invaders of its neighbor NEXT (the crossing armies
    came from HERE); defenders of HERE. buildings: {square: (type, people, labor left, switched on)}."""
    terrain = random.choice([0, 1, 1, 2, 3]) if terrain is None else terrain
    territories = {HERE: {'owner': owner, 'terrain': terrain, 'invaders': list(invaders), 'defenders': list(defenders),
                          'neighbours': [NEXT, FAR], 'squares': terrain != 0, 'buildings': buildings or {}},
                   NEXT: {'owner': random.choice([1, 3, -1]), 'terrain': random.choice([1, 2]),
                          'invaders': list(next_invaders), 'neighbours': [HERE]},
                   FAR: {'owner': owner & 0xff}}
    c = world_case(random, territories, player_count=given.pop('player_count', 7), arguments={'territory': T(HERE)},
                   **given)
    if note:
        c['note'] = note
    return c


def cases(random, runs):
    # Whole battles run: a ground unit or ship floods its path costs at every move and runs to the tick limit
    # (past the harness's 2,000,000 blocks) when its enemy are aircraft it cannot reach, so the armies are
    # aircraft and warheads, with ground units only where both sides have one. Left out: an ocean territory
    # whose crossing units of one way are all land units, where the pseudocode says the scan never ends.
    # LEFT OUT as well (finding of session 180, lot B): a covert crossing unit with the lowest unit number among
    # this territory's units that came from the neighbor (or among the neighbor's that came from here).
    # 0x42ef7e takes its owner as the attacking (defending) player with no covert test, 0x42bcbc then refuses
    # it, so when no other unit of that owner crossed, the battle has no attacker (defender), 0x42c88a skips it,
    # nothing changes, and 0x42f5ee finds the same pair again without end (the exe reaches the block limit;
    # seen with HERE invaders 145 covert owner 1 and 347 owner 3, both from NEXT, against NEXT's 116 owner 2).
    U = unit
    D, A, B = 2, 1, 3
    yield step_case(random, [U(5, 10, A, NEXT), U(6, 11, A, NEXT)], [U(3, 10, D)], [U(7, 9, D, HERE)], terrain=1,
                    note='a crossing pair: the border battle, then the main battle with the survivors')
    yield step_case(random, [U(5, 10, A, NEXT)], [U(3, 10, D)], [U(7, 9, D, HERE, mission=2)], terrain=1,
                    note='the neighbor\'s crossing unit is covert: no border battle, the main battle only')
    yield step_case(random, [U(5, 10, A, NEXT, mission=6)], [U(3, 10, D)], [U(7, 9, D, HERE)], terrain=2,
                    note='this territory\'s crossing unit is covert: no pair; the main battle has no attacker')
    yield step_case(random, [U(5, 10, A, NEXT)], [U(3, 10, D)], [U(7, 9, A, HERE)], terrain=1,
                    note='the same owner both ways: no border battle')
    yield step_case(random, [U(5, 16, A, NEXT), U(6, 10, A, None)], [U(3, 10, D)], [U(7, 9, D, HERE)], terrain=1,
                    note='a warhead crossed: no pair; the main battle with the warhead')
    yield step_case(random, [U(5, 10, A, NEXT)], [U(3, 10, D)], [U(7, 17, D, HERE)], terrain=1,
                    note='the neighbor\'s crossing unit is a warhead: no pair')
    yield step_case(random, [U(5, 10, A, HERE), U(6, 10, A, None)], [U(3, 9, D)], [], terrain=1,
                    note='came-from this territory itself and 0: no pair')
    yield step_case(random, [U(5, 10, A, FAR), U(6, 11, B, FAR)], [U(3, 9, D)], [], terrain=2,
                    note='two invading colonies: the knockout battle, then the main battle with the winner')
    yield step_case(random, [U(5, 10, A, NEXT), U(6, 11, B, FAR), U(8, 9, 4, FAR)], [U(3, 9, D)], [U(7, 10, D, HERE)],
                    terrain=1, note='a border battle, a knockout of three colonies, the main battle')
    yield step_case(random, [U(5, 10, A, NEXT), U(6, 3, A, FAR)], [], [U(7, 9, D, HERE)], terrain=1,
                    buildings={14: (8, 1, 0, 1), 20: (28, 0, 0, 1)},
                    note='border battle of aircraft, then a land main battle: a ground attacker against a Militia and a fortification')
    yield step_case(random, [U(5, 3, A, NEXT)], [], [U(7, 4, D, HERE)], terrain=1,
                    note='ground units cross: a ground border battle, then the main battle without defenders')
    yield step_case(random, [U(5, 10, A, NEXT), U(6, 13, A, FAR)], [U(3, 14, D)], [U(7, 9, D, HERE)], terrain=0,
                    note='at sea: aircraft cross (border battle at sea), then the main battle of ships at sea')
    yield step_case(random, [U(5, 10, A, NEXT), U(6, 9, B, NEXT)], [U(3, 10, D)], [U(7, 9, D, HERE), U(8, 9, 4, HERE)],
                    terrain=3, note='two crossing colonies each way: one border battle takes them all')
    yield step_case(random, [], [U(3, 10, D)], [U(7, 9, D, HERE)], terrain=1, note='no invaders: nothing')
    for _ in range(runs):
        numbers = iter(random.sample(range(1, 400), 16))
        owner = random.choice([2, 2, 2, 0, -1])
        defender_owner = owner & 0xff if owner >= 0 else 6
        ground = random.random() < 0.2
        terrain = random.choice([1, 2, 3]) if ground else random.choice([0, 1, 1, 2, 3])
        kinds = ['air'] * 4 + ['warhead']
        invaders = [random_unit(random, next(numbers), random.choice([A, A, B, 4]),
                                random.choice([NEXT, NEXT, FAR, None]), kinds) for _ in range(random.randrange(1, 4))]
        crossing = [random_unit(random, next(numbers), random.choice([D, D, 5]), random.choice([HERE, HERE, None]), kinds)
                    for _ in range(random.randrange(0, 3))]
        defenders = [random_unit(random, next(numbers), defender_owner, None, ['air']) for _ in range(random.randrange(0, 3))]
        # crossing units are not covert: see LEFT OUT above
        for u in invaders + crossing:
            if u['came_from'] in (NEXT, HERE):
                u['mission'] = 0
        buildings = {}
        if ground:
            invaders.append(unit(next(numbers), random.choice(FIGHTING_GROUND), A, FAR))
            defenders.append(unit(next(numbers), random.choice(FIGHTING_GROUND), defender_owner, None, order=19))
            buildings = {s: (random.choice([6, 8, 10, 28]), 0, 0, 1)
                         for s in random.sample(range(36), random.randrange(0, 3))}
        elif terrain != 0:
            buildings = {s: (random.choice([6, 8, 10, 14, 28, 29]), 0, random.choice([0, 0, 50]), random.choice([0, 1]))
                         for s in random.sample(range(36), random.randrange(0, 3))}
        yield step_case(random, invaders, defenders, crossing, owner=owner, terrain=terrain, buildings=buildings)
