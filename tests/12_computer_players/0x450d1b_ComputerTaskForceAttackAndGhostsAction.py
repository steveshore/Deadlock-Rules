# Formula of 0x450d1b ComputerTaskForceAttackAndGhostsAction, from
# rewrite\pseudocode\12_computer_players\0x450d1b_ComputerTaskForceAttackAndGhostsAction.md
# Every callee runs as the exe's own code and as its formula file: 0x4501a1, 0x41e2a8, 0x450af4, 0x41d281,
# 0x4506ff (with 0x41d0d0, 0x41e13a, 0x41e15a, 0x4350f5, 0x422f15, 0x443d36, 0x41c00e, 0x4143c0, 0x42b204),
# 0x450583, 0x41c4b0, 0x4505c0, 0x41e24f, 0x4500ff, 0x41cec4, 0x41bf98, 0x44ffac, 0x41cf43, 0x450634,
# 0x450353, 0x422ff1, 0x450b7e, 0x440696, 0x450a29, 0x45009c, 0x45054e, 0x45f34c.
# Stubbed on both sides (calls and arguments compared; answers built from the arguments, the same as in the
# callees' own files):
# - ComputerPlayerEnemyAndTaskForceKindChoose 0x4140a9 (under 0x41e2a8; 791 bytes, two results written into
#   0x41e2a8's stack): a player -1 to 6 from the player and the Ghosts flag; its draws are not in these runs;
# - StrengthOfMapUnit 0x4239ff, StrengthOfNewUnitOfType 0x423a76 (under 0x41d281);
# - ComputerTaskForceAttackTransferPartnerChoose 0x4503bf (under 0x4506ff): -1, no partner (see that file);
# - UnitCanMoveToTerritory 0x41e1c4, UnitMoveTowardDestination 0x412293, ComputerPlayerAircraftRefuelSiteRequest
#   0x41bccf (under 0x41c4b0 and 0x41e24f), as in the 0x41c4b0 file;
# - ComputerTaskForceFill 0x41c2f8 (under 0x41cec4), as in the 0x41cec4 file;
# - SendUnitOrdersAndName 0x4463e1, ComputerTaskForceAttackPlatformsTakeOver 0x45020c (under 0x450af4, 0x450634);
# - DebugLogMessageWrite 0x430287, the send routines 0x446924, 0x445617, 0x4455d8 and the allocator 0x41f1a0.
ADDRESS = 0x450d1b
KEEP = 12
COLONY_TERRITORIES = 0x4b4ce8   # colony summary + 0, territories counted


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


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x4140a9: enemy_choose, 0x4239ff: strength_of_map_unit, 0x423a76: strength_of_new_unit, 0x4503bf: -1,
         0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None, 0x41c2f8: None, 0x4463e1: None,
         0x45020c: None, 0x430287: None, 0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}


def formula(m, task_force):
    player = m.i16(task_force + 0xa)                                         # 0x450d27-0x450d2b
    route_flag = 0                                                           # 0x450d2e
    if m.u32(task_force + 0x0) != 9:                                         # 0x450d30-0x450d35
        route_flag = route_flag + 1
    m.set_u32(task_force + 0x18, 0)                                          # 0x450d36-0x450d38
    m.call(0x4501a1, task_force, site=0x450d3c)                              # 0x450d3b-0x450d3c
    m.call(0x41e2a8, task_force, site=0x450d42)                              # 0x450d41-0x450d42
    slot_count = m.call(0x450af4, task_force, site=0x450d48)                 # 0x450d47-0x450d4d
    wanted_strength = [None]                                                 # local_0x8 (W)
    enemy_strength = [None]                                                  # local_0xc (E)
    own_strength = m.call(0x41d281, task_force, wanted_strength, site=0x450d55)   # 0x450d50-0x450d5a
    target = m.call(0x4506ff, task_force, enemy_strength, site=0x450d61)     # 0x450d5c-0x450d66
    if m.call(0x450583, task_force, site=0x450d6a) != 0:                     # 0x450d69-0x450d71
        m.set_u32(task_force + 0x10, target)                                 # 0x450d73-0x450d76
        m.call(0x41c4b0, task_force, 0, 0, site=0x450d7e)                    # 0x450d79-0x450d83
        return None
    if target == 0:                                                          # 0x450d88-0x450d8c
        m.call(0x450a29, task_force, site=0x450f3d)                          # 0x450f3c-0x450f3d
        return None
    m.set_u32(task_force + 0x10, 0)                                          # 0x450d92-0x450d94
    if own_strength > enemy_strength[0]:                                     # 0x450d97-0x450d9a
        m.set_u32(task_force + 0x10, target)                                 # 0x450d9c-0x450d9f
        m.call(0x4505c0, task_force, route_flag, site=0x450da4)              # 0x450da2-0x450da9
    elif i32(wanted_strength[0] + own_strength) < enemy_strength[0]:         # 0x450dae-0x450db6
        m.set_u32(task_force + 0x10, target)                                 # 0x450dbc-0x450dbf
        if m.u32(task_force + 0x10) != 0 and m.i16(m.u32(task_force + 0x10) + 0x5f6) > 0:   # 0x450dc2-0x450dd3
            m.call(0x4500ff, m.i16(task_force + 0xa), m.i16(task_force + 0x8), m.u32(task_force + 0x10),
                   site=0x450de2)                                            # 0x450dd5-0x450de2
        added = m.call(0x44ffac, task_force, i32(enemy_strength[0] - i32(wanted_strength[0] + own_strength)),
                       site=0x450df3)                                        # 0x450de7-0x450df3
        if added != 0:                                                       # 0x450df8-0x450dfa
            own_strength = m.call(0x41d281, task_force, wanted_strength, site=0x450e01)   # 0x450dfc-0x450e06
            while True:
                slot_count = slot_count + 1                                  # 0x450e08
                added = m.call(0x44ffac, task_force, i32(enemy_strength[0] - i32(wanted_strength[0] + own_strength)),
                               site=0x450e17)                                # 0x450e0b-0x450e17
                if added == 0:                                               # 0x450e1c-0x450e1e
                    break
                own_strength = m.call(0x41d281, task_force, wanted_strength, site=0x450e25)   # 0x450e20-0x450e2a
                if not i32(wanted_strength[0] + own_strength) < enemy_strength[0]:   # 0x450e2c-0x450e34
                    break
            m.call(0x41c4b0, task_force, route_flag, 0, site=0x450e3a)       # 0x450e36-0x450e3f
        elif wanted_strength[0] == 0:                                        # 0x450e41-0x450e45
            softener = m.call(0x4500ff, player, m.i16(task_force + 0x8), target, site=0x450e52)   # 0x450e47-0x450e57
            if softener != 0:                                                # 0x450e5a-0x450e5c
                m.call(0x41cf43, softener, site=0x450e61)                    # 0x450e5e-0x450e61
                m.call(0x4505c0, task_force, route_flag, site=0x450e68)      # 0x450e66-0x450e6d
            else:
                m.call(0x41c4b0, task_force, route_flag, 0, site=0x450e73)   # 0x450e6f-0x450e78
        else:
            m.call(0x41c4b0, task_force, route_flag, 0, site=0x450e7e)       # 0x450e7a-0x450e83
    else:
        m.set_u32(task_force + 0x10, target)                                 # 0x450e85-0x450e88
        if m.u32(task_force + 0x10) != 0 and m.i16(m.u32(task_force + 0x10) + 0x5f6) > 0:   # 0x450e8b-0x450e9c
            m.call(0x4500ff, m.i16(task_force + 0xa), m.i16(task_force + 0x8), m.u32(task_force + 0x10),
                   site=0x450eab)                                            # 0x450e9e-0x450eab
    if m.u32(task_force + 0x18) == 1:                                        # 0x450eb0-0x450eb4
        m.call(0x450634, task_force, site=0x450eb7)                          # 0x450eb6-0x450ebc
    elif ((slot_count >= 8 or (slot_count >= 6 and m.u32(COLONY_TERRITORIES) == 1)
           or (slot_count >= 4 and m.u32(task_force + 0x20) != 0))
          and m.call(0x450b7e, task_force, site=0x450ee3) != 0):             # 0x450ec1-0x450eea
        pass
    elif (own_strength >= (enemy_strength[0] >> 1)
          or (own_strength >= quotient(enemy_strength[0], 3) and slot_count >= 8)):   # 0x450eec-0x450f08
        draw = m.call(0x440696, site=0x450f0a)                               # 0x450f0a
        if u32(draw) % 100 < 20:                                             # 0x450f0f-0x450f1b
            m.call(0x4505c0, task_force, route_flag, site=0x450f1f)          # 0x450f1d-0x450f24
        else:
            m.call(0x41c4b0, task_force, route_flag, 0, site=0x450f2a)       # 0x450f26-0x450f2f
    else:
        m.call(0x41c4b0, task_force, route_flag, 0, site=0x450f35)           # 0x450f31-0x450f3a
    return None


# ---------------------------------------------------------------- the world of a case (as in the 0x4506ff file)

TERRITORIES = 0x4f241e
COUNT = 0x47fb68
CITY_CENTER_COUNTS = 0x57e854
VICTORY_TARGET = 0x57e870
COMPUTER_FLAGS = 0x47fb5c
TASK_FORCES = 0x4b6904
REGION_BITS = 0x4bb95a
ENEMY_MASKS = 0x4b5330
PLAYER_TYPE = 0x4ed50d
GHOSTS_FLAG = 0x4b85e4
STRIKE_LOCK = 0x57e4a8
QUEUE_WRITE, QUEUE_READ, QUEUE_FIRST = 0x478eac, 0x478ea8, 0x4bf91c


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def random_territory(random, player, enemy, continents, groups):
    owner = random.choice([enemy, enemy, enemy, -1, -1, player, random.randrange(7)])
    return {'owner': owner, 'terrain': random.choice([0, 1, 1, 1, 2]), 'continent': random.randrange(continents),
            'seen': random.choice([0, 1, 2, 3, 3, 4]), 'cells': random.choice([0, 3, 3, 3, 3]),
            'unused': random.random() < 0.1, 'next_continents': random.getrandbits(continents),
            'group': random.choice([-1, random.randrange(groups)]), 'strengths': (
                random.choice([0, random.randrange(400)]), random.choice([0, random.randrange(400)])),
            'other': random.choice([0, 0, random.randrange(-50, 300)]), 'defenses': random.choice([0, 0, 1, 2, -1]),
            'neighbours': []}


def world_globals(player, territories, count, group_bits):
    g = [[COUNT, 'i16', count]]
    for n, t in territories.items():
        a = territory_address(n)
        g += [[a + 0x1a, 'i16', n], [a + 0x1c, 'u32', 0x100 if t['unused'] else 0], [a + 0x20, 'i8', t['owner']],
              [a + 0x21, 'u8', t['terrain']], [a + 0x22, 'i8', t['continent']], [a + 0x66 + player, 'i8', t['seen']],
              [a + 0x7e, 'u8', t['cells']], [a + 0x5d0, 'u32', t['next_continents']], [a + 0x5d8, 'i8', t['group']],
              [a + 0x640, 'i32', t['strengths'][0]], [a + 0x644, 'i32', t['strengths'][1]],
              [a + 0x648, 'i32', t['other']], [a + 0x5f6, 'i16', t['defenses']]]
        words = [0] * 7
        for x in t['neighbours']:
            words[x // 16] |= 1 << (x % 16)
        g += [[a + 0x5c0 + 2 * w, 'u16', bits] for w, bits in enumerate(words) if bits]
    for group, numbers in group_bits.items():
        words = [0] * 7
        for x in numbers:
            words[x // 16] |= 1 << (x % 16)
        g += [[REGION_BITS + group * 0x6a + 2 * w, 'u16', bits] for w, bits in enumerate(words) if bits]
    return g


def random_world(random, player, enemy, size=None):
    continents, groups = random.choice([1, 2, 3]), 4
    numbers = sorted(random.sample(range(1, 40), size or random.randrange(2, 14)))
    territories = {n: random_territory(random, player, enemy, continents, groups) for n in numbers}
    for n in numbers:
        territories[n]['neighbours'] = random.sample(numbers, random.randrange(0, min(4, len(numbers)) + 1))
    group_bits = {gr: random.sample(numbers, random.randrange(0, len(numbers) + 1)) for gr in range(groups)}
    return territories, group_bits, random.choice([max(numbers), max(numbers), random.randrange(max(numbers) + 1)])


UNIT_KINDS = [(1, 1), (2, 2), (5, 1), (9, 3), (12, 4), (13, 5), (23, 7), (24, 8)]   # (type, class)


def random_members(random, territories, count=None):
    numbers = list(territories)
    out = []
    for s in random.sample(range(16), count if count is not None else random.randrange(0, 12)):
        if random.random() < 0.7:
            unit_type, unit_class = random.choice(UNIT_KINDS)
            out.append((s, random.randrange(1, 400), {'type': unit_type, 'class': unit_class,
                                                      'start': random.choice(numbers), 'current': random.choice(numbers),
                                                      'mission': random.choice([0, 0, 0, 0, 0, 1, 2, 14]),
                                                      'cargo': random.random() < 0.3 if unit_type == 12 else False}))
        else:
            out.append((s, -random.randrange(1, 11), None))
    return out


def make_case(random, player, index, kind, enemy, destination, members, territories, group_bits, count,
              city_centers=0, target=10, flags=0, at_war=True, ghosts=0, countdown=0, colony_territories=2,
              lock=-1, weights=None, counter=0):
    base = TASK_FORCES + player * 0x420 + index * 0x84
    g = [[base + 0x0, 'u32', kind], [base + 0x8, 'i16', enemy], [base + 0xa, 'i16', player],
         [base + 0x10, 'u32', territory_address(destination) if destination is not None else 0],
         [base + 0x18, 'u32', counter], [base + 0x20, 'u32', countdown]]
    records = {}
    for slot, word, unit in members:
        g.append([base + 0x24 + 2 * slot, 'i16', word])
        if unit is not None:
            name = 'unit%d' % slot
            f = [[0x6, 'i8', unit['type']], [0x7, 'i8', unit['class']], [0x8, 'i8', player],
                 [0x36, 'u16', index + 1], [0x38, 'u32', territory_address(unit['start'])],
                 [0x3c, 'u32', territory_address(unit['current'])], [0x25, 'i8', unit.get('mission', 0)],
                 [0x40, 'u32', territory_address(unit['start'])]]
            if unit.get('cargo'):
                f.append([0x48, 'u32', 0x20300000])
            records[name] = {'size': 0x5c, 'fields': f}
            g.append([base + 0x44 + 4 * slot, 'ptr', {'record': name}])
    for k, w in enumerate(weights or [95] * 8):
        if k != index:
            g.append([TASK_FORCES + player * 0x420 + k * 0x84 + 0xe, 'i16', w])
    g += world_globals(player, territories, count, group_bits)
    g += [[CITY_CENTER_COUNTS + 4 * enemy, 'i32', city_centers], [VICTORY_TARGET, 'i32', target],
          [COMPUTER_FLAGS, 'u8', flags], [ENEMY_MASKS + 4 * player, 'u32', (1 << enemy) if at_war and enemy >= 0 else 0],
          [PLAYER_TYPE + enemy * 0x25e, 'u8', 2], [PLAYER_TYPE + player * 0x25e, 'u8', 3],
          [GHOSTS_FLAG + 4 * player, 'u32', ghosts], [COLONY_TERRITORIES, 'u32', colony_territories],
          [STRIKE_LOCK, 'i8', lock],
          [QUEUE_WRITE, 'u32', QUEUE_FIRST], [QUEUE_READ, 'u32', QUEUE_FIRST + 0x1c * 20]]
    return {'arguments': {'task_force': base}, 'globals': g, 'records': records,
            'first_seed': random.getrandbits(32)}


def plain(owner, terrain=1, continent=0, seen=3, strengths=(50, 60), other=0, group=0, next_continents=0,
          neighbours=(), defenses=0):
    return {'owner': owner, 'terrain': terrain, 'continent': continent, 'seen': seen, 'cells': 3, 'unused': False,
            'next_continents': next_continents, 'group': group, 'strengths': strengths, 'other': other,
            'defenses': defenses, 'neighbours': list(neighbours)}


def unit_at(start, unit_type=1, unit_class=1, mission=0):
    return {'type': unit_type, 'class': unit_class, 'start': start, 'current': start, 'mission': mission}


def cases(random, runs):
    p, e = 2, 4
    groups = {0: [1, 2, 3]}

    def world(strength=(50, 60), defenses=0):
        return {1: plain(p, group=0, neighbours=(2,)), 2: plain(-1, group=0, neighbours=(1, 3), other=20),
                3: plain(e, group=0, neighbours=(2,), strengths=strength, defenses=defenses)}

    def team(n, unit_type=1, unit_class=1, mission=0):
        return [(s, 5 + s, unit_at(1, unit_type, unit_class, mission)) for s in range(n)]

    c = make_case(random, p, 0, 3, e, None, [], world(), groups, 3)
    c['note'] = 'no member: no target, the fallback destination'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(2, mission=14), world(), groups, 3)
    c['note'] = 'a member on Transfer (14): it only moves, route flag 0'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(3), world((0, 0)), groups, 3)
    c['note'] = 'stronger than the target (strength 100 x 1.5): strike'
    yield c
    c = make_case(random, p, 1, 9, e, None, team(3), world((0, 0)), groups, 3)
    c['note'] = 'Ghosts, stronger: strike with route flag 0'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(1), world((3000, 3000), defenses=2), groups, 3)
    c['note'] = 'far weaker, seen defenses: Soften request, more units asked for while short, then a move'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(12), world((30000, 30000)), groups, 3)
    c['note'] = 'far weaker with 12 slots used: no unit added; no wanted strength: the Soften check'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(12), world((30000, 30000)), groups, 3)
    softener = TASK_FORCES + p * 0x420 + 5 * 0x84
    c['globals'] += [[softener, 'u32', 7], [softener + 0x10, 'u32', territory_address(3)], [softener + 0x1c, 'u32', 1]]
    c['note'] = 'far weaker, 12 slots used, no wanted strength, a Soften task force on the target has struck: it ends, strike'
    yield c
    weights = [95] * 8
    weights[3] = 10
    c = make_case(random, p, 1, 3, e, None, team(12) + [(12, -1, None)], world((30000, 30000)), groups, 3,
                  weights=weights)
    c['note'] = 'far weaker with 13 slots used, one wanted: it is dropped, wanted strength stays: a move'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(2) + [(5, -1, None), (6, -2, None)], world((200, 200)), groups, 3)
    c['note'] = 'between S and S + W: the tail only'
    yield c
    for countdown, colony in ((0, 1), (3, 2), (0, 2)):
        c = make_case(random, p, 1, 3, e, None, team(6) + [(8, -1, None), (9, -1, None)], world((200, 200)), groups, 3,
                      countdown=countdown, colony_territories=colony)
        c['note'] = 'six members: split test with countdown %d, colony territories %d' % (countdown, colony)
        yield c
    c = make_case(random, p, 1, 3, e, None, team(9), world((300, 300)), groups, 3, countdown=0)
    c['note'] = 'nine members, countdown 0: the split draws a countdown'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(9), world((300, 300)), groups, 3, countdown=1)
    c['note'] = 'nine members, countdown 1: the split happens'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(3), world((0, 0)), groups, 3, lock=3)
    c['note'] = 'stronger, the strike lock is held: the strike only moves'
    yield c
    c = make_case(random, p, 1, 3, e, None, team(3), world((0, 0)), groups, 3, at_war=False, ghosts=1)
    c['note'] = 'no longer at war: the enemy is chosen again'
    yield c
    for _ in range(runs):
        player, enemy = random.randrange(7), random.randrange(7)
        territories, group_bits, count = random_world(random, player, enemy)
        members = random_members(random, territories)
        yield make_case(random, player, random.randrange(8), random.choice([3, 3, 9]), enemy,
                        random.choice([None, None, random.choice(list(territories))]), members, territories,
                        group_bits, count, city_centers=random.choice([0, 0, 9]), target=10,
                        flags=random.choice([0, 0, 0x40]), at_war=random.random() < 0.85, ghosts=random.choice([0, 1]),
                        countdown=random.choice([0, 0, 1, 2, 5]), colony_territories=random.choice([1, 2, 5]),
                        lock=random.choice([-1, -1, random.randrange(7)]),
                        weights=[random.choice([0, 50, 95, random.randrange(-5, 120)]) for _ in range(8)],
                        counter=random.choice([0, 1]))
