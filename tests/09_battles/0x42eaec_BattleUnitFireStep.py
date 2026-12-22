# Formula of 0x42eaec BattleUnitFireStep, from
# rewrite\pseudocode\09_battles\0x42eaec_BattleUnitFireStep.md
# Stubbed on both sides (calls and arguments compared):
#   the sound and view routines 0x45232f, 0x452ab9, 0x452709, 0x452778, 0x4527e7, 0x4527fe, and also the two
#   sound routines the routine reaches as well, SoundEffectJuggernautLoopStop 0x452995 and
#   SoundEffectBattleUnitHit 0x4525df (all answer None, eax kept);
#   BattleUnitTargetChooseOnMoveOrFire 0x42da92 (large, another helper's; answer 0, no caller reads it):
#   the case sets the target fields + 0x28, + 0x2c and the distance 0x4d1868 it would set.
#   See STUB_NOTES below for the damage routines.
# The rest runs as formula files: 0x423f6e, 0x423f19, 0x42cefa, 0x42e982, 0x423c2d, 0x42402a, 0x42408a, 0x424132
# (and their callees). The battle seed 0x4d1864 is stepped inline: compared through the writes.
# The nearest cell of 0x42cefa goes to two stack locals; the formula keeps them at LOCALS, low in the stack,
# which the exe never touches, and IGNORE_WRITES leaves them out of the comparison.
ADDRESS = 0x42eaec
KEEP = 16
LOCALS = 0x0FE00100
IGNORE_WRITES = [(LOCALS, 8)]
UNIT_SIZE = 0x38
BUILDING_SIZE = 0x14
BATTLE_SIZE = 0x68
FIELD = 0x4d10cc
BATTLE_SEED = 0x4d1864
DISTANCE_SQUARED = 0x4d1868
BATTLE_POINTER = 0x4d10c4
REPLAY_FLAG = 0x478f44
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
PLAYER_RACE = 0x4ed50e
RACE_ROWS = {23: 0x4b8742, 25: 0x4b875e, 26: 0x4b876c, 28: 0x4b8788, 29: 0x4b8796, 31: 0x4b87b2,
             33: 0x4b87ce, 35: 0x4b87ea, 37: 0x4b8806, 39: 0x4b8822}

STUBS = {0x45232f: None, 0x452ab9: None, 0x452709: None, 0x452778: None, 0x4527e7: None, 0x4527fe: None,
         0x452995: None, 0x4525df: None, 0x42da92: 0,
         # reached through the damage routines: sound and view routines (None), DebugLogMessageWrite (0)
         0x452b50: None, 0x421841: None, 0x45254c: None, 0x430287: 0}
# The damage routines BattleUnitDamageAddAndDestroy 0x42cf85 and BattleBuildingHitDamageAdd 0x42d137 run as
# their formula files (with 0x423d6c, 0x42b876, 0x428c4a and theirs).


def formula(m, shooter):
    if shooter == 0:                                                         # 0x42eaf7-0x42eaf9
        return None
    if m.u8(shooter + 0x21) > 0:                                             # 0x42eaff-0x42eb03
        return None
    m.call(0x42da92, shooter, 1, site=0x42eb0c)                              # 0x42eb09-0x42eb0c
    if m.u8(shooter + 0x17) == 0:                                            # 0x42eb11-0x42eb15
        return None
    if u32(m.call(0x423f6e, shooter, site=0x42eb1c)) < m.u32(DISTANCE_SQUARED):   # 0x42eb1b-0x42eb27
        m.set_u8(shooter + 0x21, 0)                                          # 0x42eb29
        return None                                                          # 0x42eb2d
    fire_delay = m.call(0x423f19, shooter, site=0x42eb33)                    # 0x42eb32-0x42eb38
    m.set_u32(BATTLE_SEED, u32(m.u32(BATTLE_SEED) * 0x41c64e6d + 0x3039))    # 0x42eb3a-0x42eb49
    random_number = m.u32(BATTLE_SEED) >> 16                                 # 0x42eb4e-0x42eb53
    jitter = random_number % 3                                               # 0x42eb56-0x42eb5d
    m.set_u8(shooter + 0x21, (fire_delay + jitter) & 0xff)                   # 0x42eb5f-0x42eb61
    if m.u16(shooter + 0xa) == 0x56ce:                                       # 0x42eb64-0x42eb6c
        m.set_u8(shooter + 0x21, 1)
    if m.u32(shooter + 0x28) == 0:                                           # 0x42eb70-0x42eb74
        if m.u32(shooter + 0x2c) == 0:                                       # 0x42eb76-0x42eb7a
            m.set_u8(shooter + 0x21, 0)                                      # 0x42eb7c
            return None                                                      # 0x42eb80
        building = m.u32(shooter + 0x2c)                                     # 0x42eb85
        nearest_column, nearest_row = LOCALS, LOCALS + 4                     # local_0x4, local_0x8
        m.call(0x42cefa, building, m.i8(shooter + 0x19), m.i8(shooter + 0x1a),
               ANY if 0x42cefa in m.stubs else nearest_column,
               ANY if 0x42cefa in m.stubs else nearest_row, site=0x42eb9b)   # 0x42eb88-0x42eb9b
        if m.u32(REPLAY_FLAG) != 0:                                          # 0x42eba0-0x42eba7
            m.call(0x45232f, shooter, site=0x42ebaa)                         # 0x42eba9-0x42ebaa
        if m.call(0x42e982, shooter, m.i32(nearest_column), m.i32(nearest_row), site=0x42ebb6) == 0:
            return None                                                      # 0x42ebaf-0x42ebbd
        if m.u32(REPLAY_FLAG) != 0:                                          # 0x42ebc3-0x42ebca
            m.call(0x452ab9, building, m.u32(shooter + 0x4), site=0x42ebd0)  # 0x42ebcc-0x42ebd0
        attack = m.call(0x423c2d, shooter, site=0x42ebd6)                    # 0x42ebd5-0x42ebd6
        m.call(0x42d137, building, attack, site=0x42ebdd)                    # 0x42ebd5-0x42ebdd
        return None                                                          # 0x42ebe2
    target = m.u32(shooter + 0x28)                                           # 0x42ebe7
    if m.u32(REPLAY_FLAG) != 0:                                              # 0x42ebea-0x42ebf1
        if m.call(0x42402a, shooter, site=0x42ebf4) != 0:                    # 0x42ebf3-0x42ebfb
            m.call(0x452709, shooter, site=0x42ebfe)                         # 0x42ebfd-0x42ebfe
        elif m.call(0x42408a, shooter, site=0x42ec06) != 0:                  # 0x42ec05-0x42ec0d
            m.call(0x452778, shooter, site=0x42ec10)                         # 0x42ec0f-0x42ec10
        else:
            m.call(0x45232f, shooter, site=0x42ec18)                         # 0x42ec17-0x42ec18
    if m.call(0x42e982, shooter, m.i8(target + 0x19), m.i8(target + 0x1a), site=0x42ec28) == 0:
        return None                                                          # 0x42ec1d-0x42ec2f
    if m.call(0x42402a, shooter, site=0x42ec36) != 0:                        # 0x42ec35-0x42ec3d
        if m.u32(REPLAY_FLAG) != 0:                                          # 0x42ec3f-0x42ec46
            m.call(0x4527e7, target, shooter, site=0x42ec4a)                 # 0x42ec48-0x42ec4a
        value = m.call(0x42402a, shooter, site=0x42ec52)
        m.call(0x42cf85, target, value, 1, site=0x42ec59)                    # 0x42ec4f-0x42ec59
        return None                                                          # 0x42ec5e
    if m.call(0x42408a, shooter, site=0x42ec64) != 0:                        # 0x42ec63-0x42ec6b
        if m.call(0x424132, shooter, site=0x42ec72) != 0:                    # 0x42ec71-0x42ec7c
            m.call(0x452995, shooter, site=0x42ec7c)
        battle = m.u32(BATTLE_POINTER)                                       # 0x42ec86
        target_was_defender = m.u8(target + 0x18) == m.i16(battle + 0x6)     # 0x42ec81-0x42ec98
        if target_was_defender:                                              # 0x42ec9a
            m.set_u8(target + 0x18, m.u8(m.u32(BATTLE_POINTER) + 0x8))       # 0x42ec9c-0x42eca4
            m.set_u32(DEFENDERS_ALIVE, u32(m.u32(DEFENDERS_ALIVE) - 1))      # 0x42eca7
            m.set_u32(ATTACKERS_ALIVE, u32(m.u32(ATTACKERS_ALIVE) + 1))      # 0x42ecad, 0x42ecb3
        else:
            m.set_u8(target + 0x18, m.u8(m.u32(BATTLE_POINTER) + 0x6))       # 0x42ecb5-0x42ecbd
            m.set_u32(DEFENDERS_ALIVE, u32(m.u32(DEFENDERS_ALIVE) + 1))      # 0x42ecc0
            m.set_u32(ATTACKERS_ALIVE, u32(m.u32(ATTACKERS_ALIVE) - 1))      # 0x42ecc6
        added_delay = i32(m.call(0x423f19, shooter, site=0x42eccd) - 2)      # 0x42eccc-0x42ecd5
        zero = 0                                                             # 0x42ecd8-0x42ecda
        if zero > added_delay:                                               # 0x42ecdd-0x42ecea
            added_delay = zero
        m.set_u8(target + 0x21, (m.u8(target + 0x21) + (added_delay & 0xff)) & 0xff)   # 0x42eced-0x42ecef
        if m.u32(REPLAY_FLAG) != 0:                                          # 0x42ecf2-0x42ecf9
            m.call(0x4527fe, target, shooter, site=0x42ecfd)                 # 0x42ecfb-0x42ecfd
        m.call(0x42cf85, target, 2, 1, site=0x42ed07)                        # 0x42ed02-0x42ed07
        return None                                                          # 0x42ed0c
    if m.u16(shooter + 0xa) == 0x56ce:                                       # 0x42ed0e-0x42ed14
        m.call(0x42cf85, target, 42, 0, site=0x42ed1b)                       # 0x42ed16-0x42ed1b
    else:
        attack = m.call(0x423c2d, shooter, site=0x42ed25)                    # 0x42ed22-0x42ed26
        m.call(0x42cf85, target, attack, 0, site=0x42ed2c)                   # 0x42ed22-0x42ed2c
    if m.u32(REPLAY_FLAG) != 0:                                              # 0x42ed31-0x42ed38
        m.call(0x4525df, target, shooter, 0x8c, site=0x42ed41)               # 0x42ed3a-0x42ed41
    return None


def race_globals(random, sides, plain_races=False):
    out, races = [], set()
    for side in sides:
        race = random.randrange(7)
        races.add(race)
        out.append([PLAYER_RACE + side * 0x25e, 'i8', race])
    for race in sorted(races):
        for number, base in RACE_ROWS.items():
            if number in (25, 26, 28):
                value = 0 if plain_races or random.random() < 0.5 else random.choice([1, 2, 3, 5, 9])
            elif number == 39:
                value = random.choice([0, 0, 5, -5, 10, -10, random.randrange(-60, 60)])
            else:
                value = random.choice([0, 0, 1, -1, 2, random.randrange(-5, 6)])
            out.append([base + race * 2, 'i16', value])
    return out


def case(random, kind=None, countdown=0, alive=1, shooter_type=None, target_type=None, order=None,
         experience=None, distance=None, replay=None, target_side=None, building_type=None, plain_races=False):
    """kind: 'unit' (a unit target), 'building' (a building target), 'none' (neither)."""
    kind = random.choice(['unit', 'unit', 'unit', 'building', 'none']) if kind is None else kind
    side = random.randrange(7)
    other = (side + random.randrange(1, 7)) % 7
    attacking = random.choice([side, other])
    defending = other if attacking == side else side
    column, row = random.randrange(27), random.randrange(18)
    fields = [[0x4, 'u32', random.randrange(25) if shooter_type is None else shooter_type],
              [0x9, 'u8', random.randrange(5) if order is None else order],
              [0xa, 'i16', random.choice([0, 100, 401, 22222, random.randrange(0, 1000)])
               if experience is None else experience],
              [0x17, 'u8', alive], [0x18, 'u8', side], [0x19, 'i8', column], [0x1a, 'i8', row],
              [0x21, 'u8', countdown]]
    records = {'shooter': {'size': UNIT_SIZE, 'fields': fields}}
    cells = set()
    if kind == 'unit':
        target_column, target_row = random.randrange(27), random.randrange(18)
        fields.append([0x28, 'ptr', {'record': 'target'}])
        records['target'] = {'size': UNIT_SIZE, 'fields': [
            [0x4, 'u32', random.randrange(25) if target_type is None else target_type], [0x17, 'u8', 1],
            [0x18, 'u8', other if target_side is None else target_side],
            [0x19, 'i8', target_column], [0x1a, 'i8', target_row], [0x21, 'u8', random.choice([0, 1, 5, 250, 255])],
            # read by the damage routine 0x42cf85 when it runs as its formula file
            [0x0, 'ptr', {'record': 'site'}], [0x9, 'u8', random.randrange(5)],
            [0xa, 'i16', random.choice([0, 22222, random.randrange(0, 1000)])],
            [0x16, 'u8', random.choice([0, 0, 0xff])], [0x1b, 'i8', target_column], [0x1c, 'i8', target_row],
            [0x1e, 'u16', random.choice([0, 1, 5, 10, 30, random.randrange(0, 100)])],
            [0x24, 'u32', random.getrandbits(32)]]}
        fields.append([0x30, 'ptr', {'record': 'target'}])
        cells.add((target_column, target_row))
    elif kind == 'building':
        left, top = random.randrange(0, 24), random.randrange(0, 15)
        fields.append([0x2c, 'ptr', {'record': 'building'}])
        records['building'] = {'size': BUILDING_SIZE, 'fields': [
            [0x4, 'i16', random.randrange(1, 40) if building_type is None else building_type],
            [0x6, 'u8', left], [0x7, 'u8', top], [0x8, 'u16', random.randrange(0, 50)], [0xe, 'u16', random.randrange(1, 200)],
            [0x0, 'ptr', {'record': 'site'}]]}
        for dc in range(5):
            for dr in range(5):
                if left + dc < 27 and top + dr < 18:
                    cells.add((left + dc, top + dr))
    records['battle'] = {'size': BATTLE_SIZE,
                         'fields': [[0x6, 'i16', defending], [0x8, 'i16', attacking],
                                    [0xc, 'u8', random.randrange(2)], [0xd, 'u8', random.randrange(2)],
                                    [0x2, 'ptr', {'record': 'territory'}], [0x58, 'ptr', {'record': 'shooter'}]]}
    # the battle's territory (no building anchored on any square, so BuildingOnSquareRemove 0x428c4a removes
    # nothing) and the building record of a fortification or building target (+ 0x7 its square slot)
    records['territory'] = {'size': 0x6ce, 'fields': []}
    records['site'] = {'size': 0x114, 'fields': [[0x7, 'i8', random.randrange(36)]]}
    if distance is None:
        distance = random.choice([0, 1, 2, 4, 5, 6, 9, 16, 25, 36, random.randrange(100), random.getrandbits(32)])
    c = {'arguments': {'shooter': {'record': 'shooter'}}, 'records': records,
         'globals': [[BATTLE_POINTER, 'ptr', {'record': 'battle'}],
                     [DISTANCE_SQUARED, 'u32', distance],
                     [BATTLE_SEED, 'u32', random.getrandbits(32)],
                     [REPLAY_FLAG, 'u32', random.choice([0, 1]) if replay is None else replay],
                     [ATTACKERS_ALIVE, 'u32', random.randrange(0, 40)],
                     [DEFENDERS_ALIVE, 'u32', random.randrange(0, 40)]]
         + [[FIELD + r * 27 + col, 'u8', random.choice([0, 0, 4, 0x10, 0x14, 0x30, random.getrandbits(8)])]
            for col, r in sorted(cells)]
         + race_globals(random, sorted({side, other}), plain_races)}
    return c


def cases(random, runs):
    edge = [
        (dict(countdown=1), 'fire countdown 1: nothing done'),
        (dict(countdown=255), 'fire countdown 255: nothing done'),
        (dict(alive=0), 'not alive after the target choice'),
        (dict(kind='unit', distance=0xffffffff), 'distance beyond any range: countdown 0'),
        (dict(kind='none', distance=0), 'in range but no target: countdown 0 after the seed step'),
        (dict(kind='unit', distance=0, experience=22222, replay=1), 'experience 22222: countdown 1, 42 damage'),
        (dict(kind='unit', distance=0, shooter_type=15, order=0, replay=1),
         'Command Corps: Mind Blast or Mind Control when its race has it'),
        (dict(kind='unit', distance=0, shooter_type=15, order=0, replay=0, target_type=3),
         'Command Corps, no replay'),
        (dict(kind='unit', distance=0, shooter_type=1, order=2, replay=1), 'infantry with battle order 2 (Juggernaut)'),
        (dict(kind='building', distance=0, replay=1), 'building target, replay'),
        (dict(kind='building', distance=0, replay=0, experience=22222), 'building target, experience 22222'),
        (dict(kind='unit', distance=1, replay=1, shooter_type=8, target_type=8), 'aircraft at aircraft'),
    ]
    for arguments, note in edge:
        c = case(random, **arguments)
        c['note'] = note
        yield c
    c = {'arguments': {'shooter': 0}, 'note': 'shooter 0: nothing done'}
    yield c
    for _ in range(runs):
        if random.random() < 0.25:
            yield case(random, shooter_type=15, order=random.choice([0, 2]), distance=random.choice([0, 1, 4]))
        else:
            yield case(random, countdown=random.choice([0, 0, 0, 0, 0, 1]), alive=random.choice([1, 1, 1, 1, 0]))
