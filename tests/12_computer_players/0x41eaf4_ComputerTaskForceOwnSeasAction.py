# Formula of 0x41eaf4 ComputerTaskForceOwnSeasAction, from
# rewrite\pseudocode\12_computer_players\0x41eaf4_ComputerTaskForceOwnSeasAction.md
# Every callee runs as the exe's own code and as its formula file: 0x41e2a8, 0x41d0d0, 0x41e8ff, 0x41d20c,
# 0x4350f5, 0x41e9c2 (with 0x41ff97, 0x422ff1), 0x41e13a, 0x422f15, 0x443d36 (recursive), 0x440696, 0x41e24f,
# 0x41c00e, 0x41c4b0.
# Stubbed on both sides (calls and arguments compared; answers built from the arguments, the same as in the
# callees' own files):
# - ComputerPlayerEnemyAndTaskForceKindChoose 0x4140a9 (under 0x41e2a8): a player -1 to 6 from the player and
#   the Ghosts flag; its draws are not in these runs;
# - SendUnitOrdersAndName 0x4463e1 (a send routine);
# - StrengthOfMapUnit 0x4239ff (under 0x41d20c) and StrengthOfNewUnitOfType 0x423a76 (called here and under
#   0x41d20c): strengths from the unit address, and from the player and the unit type;
# - UnitCanMoveToTerritory 0x41e1c4, UnitMoveTowardDestination 0x412293, ComputerPlayerAircraftRefuelSiteRequest
#   0x41bccf (under 0x41e24f and 0x41c4b0), as in the 0x41c4b0 file;
# - DebugLogMessageWrite 0x430287 (under 0x41c00e).
ADDRESS = 0x41eaf4
KEEP = 12
TERRITORIES = 0x4f241e
COUNT = 0x47fb68
FOUND = 0x5728bc
TECHNOLOGY_KNOWN_BY = 0x498be4  # technology table + 0, i16, 40-byte records


def strength_of_map_unit(arguments):
    return ((arguments[0] >> 2) * 2654435761 >> 13) % 400 + 1


def strength_of_new_unit(arguments):
    return ((arguments[0] & 0xff) * 37 + (arguments[1] & 0xff) * 11) % 300 + 10


def enemy_choose(arguments):
    return (arguments[0] + 2 + (arguments[1] & 1)) % 8 - 1


def can_move_answer(arguments):
    unit, destination = arguments[0], arguments[1]
    return 0 if ((unit >> 4) * 3 + destination // 0x6ce) % 4 == 0 else 1


def move_answer(arguments):
    unit, destination, route_mode = arguments[0], arguments[1], arguments[2]
    return 0 if ((unit >> 4) + destination // 0x6ce + route_mode) % 3 == 0 else 1


STUBS = {0x4140a9: enemy_choose, 0x4463e1: None, 0x4239ff: strength_of_map_unit, 0x423a76: strength_of_new_unit,
         0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None, 0x430287: None}


def technology_known(m, task_force, row_byte):
    """(1 << u16[task_force + 0xa]) & sx16(i16[0x498be4 + sx8(i8[row byte]) * 40]) != 0"""
    bit = u32(1 << (m.u16(task_force + 0xa) & 31))
    return bit & u32(m.i16(u32(TECHNOLOGY_KNOWN_BY + m.i8(row_byte) * 40))) != 0


def formula(m, task_force):
    enemy = m.i16(task_force + 0x8)                                          # 0x41eb00-0x41eb04
    m.set_u32(task_force + 0x18, 0)                                          # 0x41eb07-0x41eb09
    m.call(0x41e2a8, task_force, site=0x41eb0d)                              # 0x41eb0c-0x41eb0d
    slot = 0                                                                 # 0x41eb12
    while True:
        if m.u32(task_force + slot * 4 + 0x44) != 0:                         # 0x41eb14-0x41eb19
            member = m.u32(task_force + slot * 4 + 0x44)                     # 0x41eb1b
            m.set_u8(member + 0x26, 75)                                      # 0x41eb1f
            m.call(0x4463e1, member, 0, site=0x41eb29)                       # 0x41eb23-0x41eb29
        slot = slot + 1                                                      # 0x41eb2e
        if not slot < 16:                                                    # 0x41eb2e-0x41eb32
            break
    lead = m.call(0x41d0d0, task_force, site=0x41eb35)                       # 0x41eb34-0x41eb3a
    if lead == 0:                                                            # 0x41eb3c-0x41eb3e
        return None
    escort = m.call(0x41e8ff, task_force, lead, site=0x41eb46)               # 0x41eb44-0x41eb4b
    wanted_strength = [None]                                                 # 0x41eb4e (never read)
    own_strength = m.call(0x41d20c, task_force, wanted_strength, site=0x41eb53)   # 0x41eb51-0x41eb58
    m.call(0x4350f5, 0xe00, site=0x41eb60)                                   # 0x41eb5b-0x41eb60
    while True:                                                              # search:
        found = 0                                                            # 0x41eb65-0x41eb67
        best_value = 0x7fffffff                                              # 0x41eb6a
        player = m.i16(task_force + 0xa)                                     # 0x41eb71-0x41eb75
        lead_continent = m.i8(m.u32(lead + 0x38) + 0x22)                     # 0x41eb78-0x41eb7f
        target = m.call(0x41e9c2, task_force, enemy, lead, site=0x41eb87)    # 0x41eb82-0x41eb8c
        if target != 0:                                                      # 0x41eb8f-0x41eb93
            found = 1                                                        # 0x41eb95
            best_value = m.call(0x41e13a, target, site=0x41eb9f)             # 0x41eb9c-0x41eba7
        else:
            territory = 0x4f2aec                                             # 0x41eba9-0x41ebae
            while territory <= u32(TERRITORIES + m.i16(COUNT) * 0x6ce):      # 0x41ec0d-0x41ec22
                if m.u8(territory + 0x1d) & 4 != 0 and m.u8(territory + 0x1d) & 2 == 0:   # 0x41ebb0-0x41ebba
                    if m.i8(u32(territory + player + 0x66)) >= 2:            # 0x41ebbc-0x41ebc7
                        value = m.call(0x41e13a, territory, site=0x41ebca)   # 0x41ebc9-0x41ebcf
                    else:
                        value = m.call(0x423a76, m.i16(task_force + 0xa), 12, site=0x41ebd8)   # 0x41ebd1-0x41ebd8
                    if m.i8(territory + 0x22) == lead_continent or m.i8(lead + 0x7) == 3:   # 0x41ebdd-0x41ebed
                        if value < best_value or found == 0:                 # 0x41ebef-0x41ebf8
                            found = 1                                        # 0x41ebfa
                            best_value = value                               # 0x41ec01
                            target = territory                               # 0x41ec04
                territory = territory + 0x6ce                                # 0x41ec07
        m.set_u32(task_force + 0x10, 0)                                      # 0x41ec24-0x41ec26
        reachable_target = 0                                                 # 0x41ec29-0x41ec2b
        enemy_value = 0                                                      # 0x41ec2e
        if found != 0:                                                       # 0x41ec30-0x41ec34
            m.call(0x4350f5, u32(0x1000 << (m.u8(lead + 0x8) & 31)), site=0x41ec41)   # 0x41ec36-0x41ec41
            m.call(0x422f15, 0, m.i8(lead + 0x8), site=0x41ec4d)             # 0x41ec46-0x41ec4d
            m.set_u32(FOUND, 0)                                              # 0x41ec52-0x41ec54
            m.call(0x443d36, m.u32(lead + 0x38), target, 0, m.i8(lead + 0x8), 2, site=0x41ec68)   # 0x41ec59-0x41ec68
            if m.u32(FOUND) == 0:                                            # 0x41ec6d-0x41ec74
                m.set_u32(target + 0x1c, m.u32(target + 0x1c) | 0x200)       # 0x41ec81-0x41ec84
                continue                                                     # 0x41ec8b go to search
            enemy_value = best_value                                         # 0x41ec76
            reachable_target = target                                        # 0x41ec79-0x41ec7f
        enemy_value = i32(enemy_value + (enemy_value >> 1))                  # 0x41ec90-0x41ec94
        m.set_u32(task_force + 0x10, m.u32(lead + 0x38))                     # 0x41ec96-0x41ec99
        if escort == 0 or m.u8(m.u32(escort + 0x3c) + 0x1d) & 2 != 0:        # 0x41ec9c-0x41ecac
            escort_now = False
        elif reachable_target != 0:                                          # 0x41ecae-0x41ecb2
            if m.u32(task_force + 0x1c) == escort and m.call(0x440696, site=0x41ecbc) & 1 == 0:   # 0x41ecb4-0x41ecc3
                escort_now = True
            elif m.u32(task_force + 0x1c) != 0:                              # 0x41ecc5-0x41ecc9
                escort_now = False
            elif m.call(0x440696, site=0x41eccb) & 3 != 0:                   # 0x41eccb-0x41ecd2
                escort_now = False
            else:
                escort_now = True
        else:
            escort_now = True
        if escort_now:
            m.set_u32(task_force + 0x1c, escort)                             # 0x41ecd4-0x41ecd7
            m.set_u32(task_force + 0x10, m.u32(escort + 0x3c))               # 0x41ecda-0x41ece0
        else:
            escort = 0                                                       # 0x41ece8-0x41ecea no_escort
            m.set_u32(task_force + 0x1c, escort)                             # 0x41eced-0x41ecf0
            if enemy_value < own_strength:                                   # 0x41ecf3-0x41ecf6
                if enemy_value < m.call(0x423a76, m.i16(task_force + 0xa), m.i8(lead + 0x6), site=0x41ed02):   # 0x41ecf8-0x41ed09
                    m.set_u32(task_force + 0x18, 1)                          # 0x41ed0b
                    m.set_u32(task_force + 0x10, reachable_target)           # 0x41ed12-0x41ed18
                elif m.call(0x41e24f, task_force, site=0x41ed1b) != 0:       # 0x41ed1a-0x41ed22
                    m.set_u32(task_force + 0x18, 1)                          # 0x41ed24
                    m.set_u32(task_force + 0x10, reachable_target)           # 0x41ed2b-0x41ed31
            elif (enemy_value >> 1) <= own_strength:                         # 0x41ed33-0x41ed3a
                chance = i32(quotient(i32(own_strength * 5), enemy_value) + 5)   # 0x41ed3c-0x41ed48
                if u32(m.call(0x440696, site=0x41ed4a)) % 100 < u32(chance):  # 0x41ed4a-0x41ed5a
                    if m.call(0x41e24f, task_force, site=0x41ed5d) != 0:     # 0x41ed5c-0x41ed64
                        m.set_u32(task_force + 0x18, 1)                      # 0x41ed66
                        m.set_u32(task_force + 0x10, reachable_target)       # 0x41ed6d-0x41ed70
        # aircraft_types:
        if technology_known(m, task_force, 0x498657):                        # 0x41ed73-0x41ed92
            best_aircraft_type = 11                                          # 0x41ed94-0x41ed99
        elif technology_known(m, task_force, 0x49863f):                      # 0x41ed9b-0x41edba
            best_aircraft_type = 10                                          # 0x41edbc-0x41edc1
        else:
            best_aircraft_type = 9                                           # 0x41edc3
        warship_limit = 3                                                    # 0x41edc8, 0x41edd6
        if escort != 0:                                                      # 0x41edcd-0x41edd3
            warship_limit = 1
        aircraft_limit = 3                                                   # 0x41edd9, 0x41edf7
        if m.u32(task_force + 0x10) != 0:                                    # 0x41edde-0x41ede2
            destination = m.u32(task_force + 0x10)                           # 0x41ede4-0x41ede8
            if best_aircraft_type < m.i8(u32(destination + m.i16(task_force + 0xa) + 0x6d)):   # 0x41edeb-0x41edf4
                aircraft_limit = 0
        aircraft_count = 0                                                   # 0x41edfa-0x41edfc
        warship_count = 0                                                    # 0x41edff-0x41ee01
        if aircraft_limit == 0:                                              # 0x41ee04-0x41ee08
            if not technology_known(m, task_force, 0x498687):                # 0x41ee0a-0x41ee29
                if not technology_known(m, task_force, 0x49869f):            # 0x41ee2b-0x41ee4a
                    destination = m.u32(task_force + 0x10)
                    m.set_u32(destination + 0x1c, m.u32(destination + 0x1c) | 0x200)   # 0x41ee4c-0x41ee4f
                    continue                                                 # 0x41ee56 go to search
        break
    slot = 0                                                                 # 0x41ee5b
    while True:
        word = m.i16(task_force + slot * 2 + 0x24)
        if word != 0:                                                        # 0x41ee5d-0x41ee63
            if word < 0:                                                     # 0x41ee65-0x41ee6b
                unit_class = 0 - word                                        # 0x41ee6d-0x41ee74
            else:
                unit_class = m.i8(m.u32(task_force + slot * 4 + 0x44) + 0x7)   # 0x41ee76-0x41ee7a
            if unit_class == 3:                                              # 0x41ee7e-0x41ee81
                if aircraft_count < aircraft_limit:                          # 0x41eeaf-0x41eeb5
                    aircraft_count = aircraft_count + 1                      # 0x41eed1
                else:
                    if m.i16(task_force + slot * 2 + 0x24) > 0:              # 0x41eeb7-0x41eec3
                        m.call(0x41c00e, m.u32(task_force + slot * 4 + 0x44), site=0x41eec3)
                    m.set_u16(task_force + slot * 2 + 0x24, 0)               # 0x41eec8-0x41eecf
            elif unit_class == 5:                                            # 0x41ee83-0x41ee86
                if warship_count < warship_limit:                            # 0x41ee88-0x41ee8e
                    warship_count = warship_count + 1                        # 0x41eeaa-0x41eead
                else:
                    if m.i16(task_force + slot * 2 + 0x24) > 0:              # 0x41ee90-0x41ee9c
                        m.call(0x41c00e, m.u32(task_force + slot * 4 + 0x44), site=0x41ee9c)
                    m.set_u16(task_force + slot * 2 + 0x24, 0)               # 0x41eea1-0x41eea8
        slot = slot + 1                                                      # 0x41eed4
        if not slot < 16:                                                    # 0x41eed4-0x41eed8
            break
    slot = 0                                                                 # 0x41eeda
    while True:
        if m.i16(task_force + slot * 2 + 0x24) == 0:                         # 0x41eedc-0x41eee2
            if warship_count < warship_limit:                                # 0x41eee4-0x41eeea
                m.set_u16(task_force + slot * 2 + 0x24, (-5) & 0xffff)       # 0x41eeec
                warship_count = warship_count + 1                            # 0x41eef3-0x41eef6
            elif aircraft_count < aircraft_limit:                            # 0x41eef8-0x41eefe
                m.set_u16(task_force + slot * 2 + 0x24, (-3) & 0xffff)       # 0x41ef00
                aircraft_count = aircraft_count + 1                          # 0x41ef07
        slot = slot + 1                                                      # 0x41ef0a
        if not slot < 16:                                                    # 0x41ef0a-0x41ef0e
            break
    if m.u32(task_force + 0x10) != 0:                                        # 0x41ef10-0x41ef1b
        m.call(0x41c4b0, task_force, 0, 0, site=0x41ef1b)
    return None


# ---------------------------------------------------------------- the world of a case

TASK_FORCES = 0x4b6904
UNITS = 0x56545e
ENEMY_MASKS = 0x4b5330
PLAYER_TYPE = 0x4ed50d
GHOSTS_FLAG = 0x4b85e4
TECHNOLOGY_ROWS = {'spyjet': 30, 'bomber': 16, 'dreadnought': 6, 'carrier': 20}   # technology needed (exe's table)


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def sea(owner=-1, continent=0, seen=3, strengths=(50, 60), neighbours=(), fuel=0, terrain=0, unused=False):
    return {'owner': owner, 'terrain': terrain, 'continent': continent, 'seen': seen, 'strengths': strengths,
            'neighbours': list(neighbours), 'fuel': fuel, 'unused': unused}


def world_globals(player, territories, count):
    g = [[COUNT, 'i16', count]]
    for n, t in territories.items():
        a = territory_address(n)
        g += [[a + 0x1c, 'u32', 0x100 if t['unused'] else 0], [a + 0x20, 'i8', t['owner']],
              [a + 0x21, 'u8', t['terrain']], [a + 0x22, 'i8', t['continent']],
              [a + 0x640, 'i32', t['strengths'][0]], [a + 0x644, 'i32', t['strengths'][1]]]
        for p, level in t['seen'].items() if isinstance(t['seen'], dict) else [(player, t['seen'])]:
            g.append([a + 0x66 + p, 'i8', level])
        if t['fuel']:
            g.append([a + 0x6d + player, 'i8', t['fuel']])
        words = [0] * 7
        for x in t['neighbours']:
            words[x // 16] |= 1 << (x % 16)
        g += [[a + 0x5c0 + 2 * w, 'u16', bits] for w, bits in enumerate(words) if bits]
    return g


def make_case(random, player, index, enemy, members, territories, count, table_units=(), escorted=None,
              known=(), at_war=True, ghosts=0, technologies=None):
    """members: [(slot, word, unit or None)], unit = (type, class, start n, current n) as a record named
    unit<slot>, the player's, in this task force; table_units: [(index, type, class, owner, start n, current n,
    task force number, mission)] in the unit table; escorted: a table unit index or None; known: the
    technologies the player knows, from TECHNOLOGY_ROWS."""
    base = TASK_FORCES + player * 0x420 + index * 0x84
    g = [[base + 0x0, 'u32', 13], [base + 0x8, 'i16', enemy], [base + 0xa, 'i16', player],
         [base + 0x1c, 'u32', UNITS + escorted * 0x5c if escorted is not None else 0]]
    records = {}
    for slot, word, unit in members:
        g.append([base + 0x24 + 2 * slot, 'i16', word])
        if unit is not None:
            unit_type, unit_class, start, current = unit
            name = 'unit%d' % slot
            records[name] = {'size': 0x5c, 'fields': [
                [0x6, 'i8', unit_type], [0x7, 'i8', unit_class], [0x8, 'i8', player], [0x36, 'u16', index + 1],
                [0x38, 'u32', territory_address(start)], [0x3c, 'u32', territory_address(current)],
                [0x26, 'u8', random.randrange(101)]]}
            g.append([base + 0x44 + 4 * slot, 'ptr', {'record': name}])
    for k, unit_type, unit_class, owner, start, current, number, mission in table_units:
        a = UNITS + k * 0x5c
        g += [[a + 0x6, 'u8', unit_type], [a + 0x7, 'i8', unit_class], [a + 0x8, 'i8', owner],
              [a + 0x38, 'u32', territory_address(start)], [a + 0x3c, 'u32', territory_address(current)],
              [a + 0x36, 'u16', number], [a + 0x25, 'i8', mission]]
    g += world_globals(player, territories, count)
    for name, technology in TECHNOLOGY_ROWS.items():
        bits = (technologies or {}).get(name, (1 << player) if name in known else 0)
        g.append([TECHNOLOGY_KNOWN_BY + technology * 40, 'i16', bits])
    g += [[ENEMY_MASKS + 4 * player, 'u32', (1 << enemy) if at_war and enemy >= 0 else 0],
          [PLAYER_TYPE + enemy * 0x25e, 'u8', 2], [GHOSTS_FLAG + 4 * player, 'u32', ghosts]]
    return {'arguments': {'task_force': base}, 'globals': g, 'records': records,
            'first_seed': random.getrandbits(32)}


def random_case(random):
    player, enemy = random.randrange(7), random.randrange(7)
    continents = random.choice([1, 2, 3])
    numbers = sorted(random.sample(range(1, 30), random.randrange(3, 12)))
    territories = {}
    for n in numbers:
        territories[n] = sea(owner=random.choice([-1, -1, player, enemy, random.randrange(7)]),
                             continent=random.randrange(continents),
                             seen=random.choice([0, 1, 2, 3, 4]),
                             strengths=(random.choice([0, random.randrange(300)]), random.choice([0, random.randrange(300)])),
                             neighbours=random.sample(numbers, random.randrange(0, min(4, len(numbers)) + 1)),
                             fuel=random.choice([0, 0, 9, 10, 11, 12]), terrain=random.choice([0, 0, 0, 1, 2]),
                             unused=random.random() < 0.08)
    members = []
    for s in random.sample(range(16), random.randrange(0, 11)):
        r = random.random()
        if r < 0.65:
            kind = random.choice([(13, 5), (14, 5), (9, 3), (10, 3), (12, 4), (1, 1)])
            members.append((s, random.randrange(1, 400), kind + (random.choice(numbers), random.choice(numbers))))
        elif r < 0.9:
            members.append((s, random.choice([-5, -3, -5, -3, -1]), None))
        else:
            members.append((s, 0, None))
    # no refuel mark on a member's start territory: when the task force neither escorts nor attacks, the
    # destination is the lead's start, and a refuel mark there above the aircraft type (with no Shockwave type)
    # marks it 0x200 and searches again with nothing changed, without end (see the separate check)
    for slot, word, unit in members:
        if unit is not None:
            territories[unit[2]]['fuel'] = 0
    table = []
    for k in random.sample(range(560), random.randrange(0, 8)):
        table.append((k, random.choice([12, 12, 13, 1]), random.choice([4, 4, 5, 1]),
                      random.choice([enemy, enemy, player, random.randrange(7)]), random.choice(numbers),
                      random.choice(numbers), random.choice([0, random.randrange(1, 9)]), random.choice([0, 0, 0, 1])))
    escorted = random.choice([None, None] + [t[0] for t in table if t[1] == 12])
    count = random.choice([max(numbers), max(numbers), random.randrange(max(numbers) + 1)])
    return make_case(random, player, random.randrange(8), enemy, members, territories, count, table, escorted,
                     known=[name for name in TECHNOLOGY_ROWS if random.random() < 0.4],
                     at_war=random.random() < 0.85, ghosts=random.choice([0, 1]))


def cases(random, runs):
    p, e = 2, 4
    # territories 1 (start, land of continent 0 owned by the player), 2..5 oceans of continent 0, 6 an ocean of continent 1
    base = {1: sea(owner=p, terrain=1, neighbours=(2,)), 2: sea(neighbours=(1, 3)), 3: sea(neighbours=(2, 4)),
            4: sea(neighbours=(3, 5), strengths=(400, 400)), 5: sea(neighbours=(4,)), 6: sea(continent=1)}
    fleet = [(0, 10, (13, 5, 1, 1)), (1, 11, (13, 5, 1, 1)), (2, 12, (9, 3, 1, 1))]
    c = make_case(random, p, 0, e, [], base, 6)
    c['note'] = 'no member: only the enemy check'
    yield c
    c = make_case(random, p, 1, e, fleet, base, 6, table_units=[(30, 12, 4, e, 3, 3, 0, 0)])
    c['note'] = 'an enemy Sea Transport seen at sea (3): the target; reachable; strengths compared'
    yield c
    c = make_case(random, p, 1, e, fleet, base, 6, table_units=[(30, 13, 5, e, 4, 4, 0, 0)])
    c['note'] = 'an enemy warship marks 4 (0x400): the lowest-valued marked ocean is the target'
    yield c
    w = dict(base)
    w[2] = sea(neighbours=(1,))
    c = make_case(random, p, 1, e, fleet, w, 6, table_units=[(30, 12, 4, e, 3, 3, 0, 0)])
    c['note'] = 'the target cannot be reached: marked 0x200, the search runs again and finds none'
    yield c
    c = make_case(random, p, 1, e, fleet, base, 6, table_units=[(40, 12, 4, p, 2, 2, 3, 0)])
    c['note'] = 'no target, an own Sea Transport in a task force: it is escorted'
    yield c
    for last in (None, 40):
        c = make_case(random, p, 1, e, fleet, base, 6, escorted=last,
                      table_units=[(40, 12, 4, p, 2, 2, 3, 0), (30, 12, 4, e, 3, 3, 0, 0)])
        c['note'] = 'a target and an escort candidate, escorted last time: %s' % ('none' if last is None else 'the same')
        yield c
    w = dict(base)
    w[3] = sea(neighbours=(2, 4), fuel=12, strengths=(0, 0))
    transport = [(30, 12, 4, e, 3, 3, 0, 0)]
    c = make_case(random, p, 1, e, fleet + [(3, 13, (10, 3, 1, 1))], w, 6, table_units=transport)
    c['note'] = 'attack on a target with refuel mark 12 above every aircraft type, no Shockwave type: marked 0x200, again'
    yield c
    c = make_case(random, p, 1, e, fleet + [(3, 13, (10, 3, 1, 1))], w, 6, table_units=transport, known=['dreadnought'])
    c['note'] = 'attack on a target with refuel mark 12, the Shockwave Dreadnought known: no aircraft, the extra ones dropped'
    yield c
    many = [(s, 10 + s, (13, 5, 1, 1)) for s in range(5)] + [(s, 10 + s, (9, 3, 1, 1)) for s in range(5, 9)] + \
           [(9, -5, None), (10, -3, None)]
    c = make_case(random, p, 1, e, many, base, 6, known=['spyjet'])
    c['note'] = 'five warships, four aircraft and two wanted: trimmed to 3 and 3'
    yield c
    c = make_case(random, p, 1, e, fleet, base, 6, table_units=[(30, 12, 4, e, 3, 3, 0, 0)], at_war=False, ghosts=1)
    c['note'] = 'the enemy is chosen again; the target pick still uses the enemy read before'
    yield c
    for _ in range(runs):
        yield random_case(random)
