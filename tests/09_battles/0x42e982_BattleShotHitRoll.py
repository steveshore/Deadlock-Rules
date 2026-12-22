# Formula of 0x42e982 BattleShotHitRoll, from
# rewrite\pseudocode\09_battles\0x42e982_BattleShotHitRoll.md
# The callees BaseHitChanceOfBattleUnit 0x423fdc, RangeSquaredOfBattleUnit 0x423f6e and
# MindBlastRaceValueOfBattleUnit 0x42402a run as their formula files (and theirs: 0x424132, 0x42408a, 0x4239d9).
# The battle seed 0x4d1864 is stepped inline: it is compared through the writes.
ADDRESS = 0x42e982
KEEP = 30
UNIT_SIZE = 0x38
BATTLE_SIZE = 0x68
FIELD = 0x4d10cc
BATTLE_SEED = 0x4d1864
DISTANCE_SQUARED = 0x4d1868
BATTLE_POINTER = 0x4d10c4
UNIT_TABLE_MOVE_TYPE = 0x498551      # i8, unit table byte 17 (24-byte records)
UNIT_TABLE_CLASS = 0x49854b          # i8, unit table byte 11
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_ROWS = {23: 0x4b8742, 25: 0x4b875e, 26: 0x4b876c, 28: 0x4b8788, 29: 0x4b8796, 31: 0x4b87b2,
             33: 0x4b87ce, 35: 0x4b87ea, 37: 0x4b8806, 39: 0x4b8822}


def formula(m, shooter, column, row):
    chance = m.call(0x423fdc, shooter, site=0x42e98f)                        # 0x42e98e-0x42e994
    range_squared = m.call(0x423f6e, shooter, site=0x42e997)                 # 0x42e996-0x42e997
    distance = m.u32(DISTANCE_SQUARED)
    if distance == 0:                                                        # 0x42e99c-0x42e9a3
        chance = i32(chance + 25)                                            # 0x42e9a5-0x42e9a8
    elif distance <= 5 and i32(range_squared) > 5:                           # 0x42e9aa-0x42e9b6
        chance = i32(chance + 10)                                            # 0x42e9b8-0x42e9bb
    elif distance > u32(range_squared):                                      # 0x42e9bd-0x42e9c5
        return 0                                                             # 0x42e9c7-0x42e9c9
    side = m.u8(shooter + 0x18)                                              # 0x42e9ce-0x42e9d0
    battle = m.u32(BATTLE_POINTER)                                           # 0x42e9d3
    is_attacker = side == sx16(m.i16(battle + 0x8))                          # 0x42e9d9-0x42e9e5
    if is_attacker:                                                          # 0x42e9e7
        if m.u8(m.u32(BATTLE_POINTER) + 0xd) != 0:                           # 0x42e9e9-0x42e9f7
            chance = i32(chance + 20)
    else:
        if m.u8(m.u32(BATTLE_POINTER) + 0xc) != 0:                           # 0x42e9f9-0x42ea04
            chance = i32(chance + 20)
    if m.call(0x42402a, shooter, site=0x42ea08) != 0:                        # 0x42ea07-0x42ea11
        chance = i32(chance - 20)
    cell = m.u8(u32(FIELD + row * 27 + column))                              # 0x42ea17-0x42ea2e
    if cell & 4 != 0:
        chance = i32(chance + 25)                                            # 0x42ea30-0x42ea33
    else:
        cell_type = m.u8(u32(FIELD + row * 27 + column)) >> 4                # 0x42ea35-0x42ea47
        if cell_type & 0xff != 0:                                            # 0x42ea4a-0x42ea4e
            chance = i32(chance - 25)
    if m.u32(shooter + 0x28) != 0:                                           # 0x42ea51-0x42ea55
        target = m.u32(shooter + 0x28)                                       # 0x42ea57
        target_move_type = m.i8(u32(UNIT_TABLE_MOVE_TYPE + m.u32(target + 0x4) * 24))   # 0x42ea5a-0x42ea60
        if (target_move_type == 3 and m.u32(shooter + 0x4) != 2
                and m.i8(u32(UNIT_TABLE_CLASS + m.u32(shooter + 0x4) * 24)) != 3):     # 0x42ea68-0x42ea84
            chance = i32(chance - 20)                                        # 0x42ea86
            shooter_type = m.u32(shooter + 0x4)                              # 0x42ea89
            if shooter_type in (1, 22, 23, 24):                              # 0x42ea89-0x42ea9f
                chance = i32(chance - 15)                                    # 0x42eaa1
    if chance <= 0:                                                          # 0x42eaa4-0x42eaa6
        return 0
    if chance >= 100:                                                        # 0x42eaac-0x42eaaf
        return 1
    m.set_u32(BATTLE_SEED, u32(m.u32(BATTLE_SEED) * 0x41c64e6d + 0x3039))    # 0x42eab8-0x42eac7
    random_number = m.u32(BATTLE_SEED) >> 16                                 # 0x42eacc-0x42ead1
    remainder_ = random_number % 100                                         # 0x42ead4-0x42eadb
    return 1 if remainder_ < u32(chance) else 0                              # 0x42eadd-0x42eae2


def race_globals(random, sides, plain_races=False):
    """The race of each side's player and the race table rows the callees read, for those races."""
    out, races = [], set()
    for side in sides:
        race = random.randrange(7)
        races.add(race)
        out.append([PLAYER_RACE + side * 0x25e, 'i8', race])
    for race in sorted(races):
        for number, base in RACE_ROWS.items():
            if number in (25, 26, 28):                       # Mind Blast, Mind Control, Juggernaut switches
                value = 0 if plain_races or random.random() < 0.5 else random.choice([1, 2, 3, 5, 9])
            elif number == 39:                               # hit chance change
                value = random.choice([0, 0, 5, -5, 10, -10, random.randrange(-60, 60)])
            else:                                            # attack changes
                value = random.choice([0, 0, 1, -1, 2, random.randrange(-5, 6)])
            out.append([base + race * 2, 'i16', value])
    return out


def case(random, shooter_type=None, target_type=None, order=None, experience=None, side=None, attacking=None,
         corps=None, distance=None, cell=None, column=None, row=None, seed=None, plain_races=False):
    shooter_type = random.randrange(25) if shooter_type is None else shooter_type
    side = random.randrange(7) if side is None else side
    other = (side + random.randrange(1, 7)) % 7
    attacking = random.choice([side, other]) if attacking is None else attacking
    fields = [[0x4, 'u32', shooter_type], [0x9, 'u8', random.randrange(5) if order is None else order],
              [0xa, 'i16', random.choice([0, 50, 99, 100, 400, 401, 22222, random.randrange(0, 1000)])
               if experience is None else experience], [0x18, 'u8', side]]
    records = {'shooter': {'size': UNIT_SIZE, 'fields': fields}}
    if target_type is not False:
        target_type = random.randrange(25) if target_type is None else target_type
        fields.append([0x28, 'ptr', {'record': 'target'}])
        records['target'] = {'size': UNIT_SIZE, 'fields': [[0x4, 'u32', target_type], [0x18, 'u8', other]]}
    corps = (random.randrange(2), random.randrange(2)) if corps is None else corps
    records['battle'] = {'size': BATTLE_SIZE,
                         'fields': [[0x6, 'i16', other if attacking == side else side], [0x8, 'i16', attacking],
                                    [0xc, 'u8', corps[0]], [0xd, 'u8', corps[1]]]}
    column = random.randrange(27) if column is None else column
    row = random.randrange(18) if row is None else row
    if cell is None:
        cell = random.choice([0, 4, 0x10, 0x14, 0x30, 0xf0, 0x01, 0x02, random.getrandbits(8)])
    if distance is None:
        distance = random.choice([0, 1, 2, 4, 5, 6, 8, 9, 10, 16, 25, 36, 49, 64, 100, random.randrange(200),
                                  random.getrandbits(32)])
    c = {'arguments': {'shooter': {'record': 'shooter'}, 'column': column, 'row': row},
         'records': records,
         'globals': [[BATTLE_POINTER, 'ptr', {'record': 'battle'}],
                     [DISTANCE_SQUARED, 'u32', distance],
                     [BATTLE_SEED, 'u32', random.getrandbits(32) if seed is None else seed],
                     [FIELD + row * 27 + column, 'u8', cell]] + race_globals(random, {side}, plain_races)}
    return c


def cases(random, runs):
    edge = [
        (dict(distance=0, cell=4, experience=500, shooter_type=0, target_type=0, corps=(1, 1), plain_races=True),
         'same cell, road, Command Corps: a sure hit (no seed step)'),
        (dict(distance=6, shooter_type=0, target_type=0, plain_races=True),
         'distance 6 beyond a short range: a miss before the side test'),
        (dict(distance=5, shooter_type=13, target_type=0, cell=0, plain_races=True), 'distance 5, range above 5: + 10'),
        (dict(distance=0xffffffff, shooter_type=13, plain_races=True), 'distance 0xffffffff (unsigned): a miss'),
        (dict(distance=2, shooter_type=1, target_type=8, cell=0x30, experience=0, corps=(0, 0)),
         'Laser Squad at an air target on cover'),
        (dict(distance=1, shooter_type=2, target_type=8, cell=0), 'SAM Trooper at an air target: no penalty'),
        (dict(distance=1, shooter_type=22, target_type=9, cell=0x10), 'Militia at an air target'),
        (dict(distance=1, shooter_type=24, target_type=10, cell=0x10), 'Colonizer at an air target'),
        (dict(distance=1, shooter_type=15, target_type=3, cell=0), 'Command Corps with a target'),
        (dict(distance=1, target_type=False, cell=0x14, column=0, row=0), 'building target (no unit target), corner cell 0, 0'),
        (dict(distance=1, target_type=False, cell=0x20, column=26, row=17), 'building target, corner cell 26, 17'),
        (dict(distance=1, order=2, shooter_type=1), 'battle order 2 (Juggernaut when the race has it)'),
        (dict(distance=0, cell=0, seed=0, experience=0, corps=(0, 0)), 'seed 0'),
        (dict(distance=0, cell=0, seed=0xffffffff, experience=0, corps=(0, 0)), 'seed 0xffffffff'),
    ]
    for arguments, note in edge:
        c = case(random, **arguments)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case(random)
