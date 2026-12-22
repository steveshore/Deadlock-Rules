# Formula of 0x4506ff ComputerTaskForceAttackTargetChoose, from
# rewrite\pseudocode\12_computer_players\0x4506ff_ComputerTaskForceAttackTargetChoose.md
# Run as the exe's own code and as their formula files: 0x41d0d0, 0x41e13a, 0x41d281, 0x41e15a, 0x4350f5,
# 0x422f15, 0x443d36 (recursive), 0x41c00e, 0x4143c0 (with 0x42b204 and 0x41cf43).
# Stubbed on both sides (calls and arguments compared):
# - StrengthOfMapUnit 0x4239ff and StrengthOfNewUnitOfType 0x423a76 (under 0x41d281), answers from their
#   arguments as in the 0x41d281 file;
# - ComputerTaskForceAttackTransferPartnerChoose 0x4503bf (399 bytes, a reachable-territory search under it):
#   it answers -1 (no partner). A partner answer would need the territory written into this routine's stack
#   (argument 5), which a stub cannot do; so the Transfer part (0x4509cd-0x4509e8, 0x41cf76) is not reached;
# - DebugLogMessageWrite 0x430287 (under 0x41c00e); the send routines 0x446924, 0x445617, 0x4455d8 and the
#   allocator 0x41f1a0 (under 0x42b204), as in the 0x4143c0 file.
# Argument 2 may be a Python list [value] when a calling formula passes its own local (the exe's stack slot).
ADDRESS = 0x4506ff
KEEP = 12
TERRITORIES = 0x4f241e
COUNT = 0x47fb68
FOUND = 0x5728bc
CITY_CENTER_COUNTS = 0x57e854
VICTORY_TARGET = 0x57e870
COMPUTER_FLAGS = 0x47fb5c
PLAYER_RACE = 0x4ed50e


def strength_of_map_unit(arguments):
    return ((arguments[0] >> 2) * 2654435761 >> 13) % 400 + 1


def strength_of_new_unit(arguments):
    return ((arguments[0] & 0xff) * 37 + (arguments[1] & 0xff) * 11) % 300 + 10


def allocate(arguments):
    return 0x20200000 if arguments[1] <= 64 else 0


STUBS = {0x4239ff: strength_of_map_unit, 0x423a76: strength_of_new_unit, 0x4503bf: -1, 0x430287: None,
         0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}


def store(m, out, value):
    if isinstance(out, list):
        out[0] = i32(value)
    else:
        m.set_u32(out, value)


def formula(m, task_force, enemy_strength_out):
    target = 0                                                               # 0x450708
    strength = 0                                                             # 0x45070a
    enemy = m.i16(task_force + 0x8)                                          # 0x45070c-0x450713
    while True:                                                              # retry
        lead = m.call(0x41d0d0, task_force, site=0x450719)                   # 0x450716-0x45071e
        if lead == 0:                                                        # 0x450720-0x450722
            break                                                            # go to done
        destination = m.u32(task_force + 0x10)
        if (destination != 0 and m.i8(destination + 0x20) == enemy
                and m.i8(u32(destination + 0x66 + m.i16(task_force + 0xa))) >= 3):   # 0x450728-0x450755
            strength = m.call(0x41e13a, m.u32(task_force + 0x10), site=0x45075d)     # 0x450757-0x450762
            strength = i32(strength + (strength >> 1))                       # 0x450764-0x450768
            wanted_strength = [None]
            own_strength = m.call(0x41d281, task_force, wanted_strength, site=0x450771)   # 0x45076a-0x450771
            if (own_strength > strength or wanted_strength[0] == 0
                    or m.i8(u32(m.u32(task_force + 0x10) + 0x66 + m.i16(task_force + 0xa))) < 3):   # 0x450776-0x450795
                store(m, enemy_strength_out, strength)                       # 0x450797-0x45079a
                return m.u32(task_force + 0x10)                              # 0x45079c-0x4507a2
        reachable_found = 0                                                  # 0x4507a7-0x4507a9
        continent_found = 0                                                  # 0x4507ac-0x4507ae
        reachable_value = 0x7fffffff                                         # 0x4507b1
        continent_value = 0x7fffffff                                         # 0x4507b8
        reachable_target = 0                                                 # 0x4507bf-0x4507c1
        continent_target = 0                                                 # 0x4507c4-0x4507c6
        player = m.i16(task_force + 0xa)                                     # 0x4507c9-0x4507d0
        land_group = m.i8(u32(m.u32(lead + 0x38) + 0x5d8))                   # 0x4507d3-0x4507dd
        lead_continent = m.i8(m.u32(lead + 0x38) + 0x22)                     # 0x4507e0-0x4507e7
        enemy_owned_found = 0                                                # 0x4507ea-0x4507ec
        territory = 0x4f2aec                                                 # 0x4507ef
        while territory <= u32(TERRITORIES + m.i16(COUNT) * 0x6ce):          # 0x450906-0x45091b (tested first)
            owner = m.i8(territory + 0x20)
            if ((owner == enemy or (owner + 1 == 0 and m.i32(territory + 0x648) > 0))
                    and m.u8(u32(territory + 0x66 + player)) != 0 and m.u8(territory + 0x7e) != 0
                    and (m.u8(territory + 0x1d) & 1) == 0):                  # 0x4507f9-0x450836
                if m.i8(u32(territory + 0x66 + player)) >= 2:                # 0x45083c-0x450847
                    territory_strength = m.call(0x41e13a, territory, site=0x45084a)   # 0x450849-0x45084f
                    floor = 100                                              # 0x450852
                    value = floor if floor > territory_strength else territory_strength   # 0x450859-0x45086b
                else:
                    value = 250                                              # 0x45086d
                if m.u8(m.u32(lead + 0x38) + 0x22) == m.u8(territory + 0x22):   # 0x450872-0x45087b
                    if value < continent_value or continent_found == 0:      # 0x45087d-0x450886
                        continent_found = 1                                  # 0x450888
                        continent_value = value                              # 0x45088f
                        continent_target = territory                         # 0x450892
                if (m.call(0x41e15a, territory, land_group, site=0x45089c) != 0
                        or m.u32(task_force + 0x0) == 9
                        or (m.u8(m.u32(lead + 0x38) + 0x21) == 0
                            and (u32(1 << (lead_continent & 31)) & m.u32(territory + 0x5d0)) != 0)):   # 0x450895-0x4508c3
                    skip = False
                    if m.i8(territory + 0x20) == enemy:                      # 0x4508c5-0x4508cc
                        if enemy_owned_found == 0:                           # 0x4508ce-0x4508d2
                            enemy_owned_found = 1                            # 0x4508d4
                            reachable_found = 0                              # 0x4508db-0x4508e0
                    elif enemy_owned_found != 0:                             # 0x4508e2-0x4508e6
                        skip = True
                    if not skip and (value < reachable_value or reachable_found == 0):   # 0x4508e8-0x4508f1
                        reachable_found = 1                                  # 0x4508f3
                        reachable_value = value                              # 0x4508fa
                        reachable_target = territory                         # 0x4508fd
            territory = territory + 0x6ce                                    # 0x450900
        target = 0                                                           # 0x450921
        strength = 0                                                         # 0x450923
        if reachable_found != 0:                                             # 0x450925-0x450929
            strength = reachable_value                                       # 0x45092b
            target = reachable_target                                        # 0x45092e
            break                                                            # 0x450931 go to done
        if continent_found == 0:                                             # 0x450936-0x45093a
            m.call(0x41c00e, lead, site=0x450a09)                            # 0x450a08-0x450a09
            continue                                                         # 0x450a0e go to retry
        m.call(0x4350f5, u32(0x1000 << (m.u8(lead + 0x8) & 31)), site=0x45094b)   # 0x450940-0x45094b
        m.call(0x422f15, 0, m.i8(lead + 0x8), site=0x450957)                 # 0x450950-0x450957
        m.set_u32(FOUND, 0)                                                  # 0x45095c-0x45095e
        m.call(0x443d36, m.u32(lead + 0x38), continent_target, 0, m.i8(lead + 0x8), 1, site=0x450972)   # 0x450963-0x450972
        if m.u32(FOUND) != 0:                                                # 0x450977-0x45097e
            strength = continent_value                                       # 0x450980
            target = continent_target                                        # 0x450983
            break                                                            # 0x450986 go to done
        if (m.i32(u32(CITY_CENTER_COUNTS + enemy * 4)) >= i32(m.i32(VICTORY_TARGET) - 2)
                or (m.u8(COMPUTER_FLAGS) & 0x40) != 0):                      # 0x45098b-0x4509a9
            partner = m.call(0x4503bf, player, enemy, m.i8(m.u32(lead + 0x38) + 0x22), 0x4b4d60, ANY,
                             site=0x4509c7)                                  # 0x4509ab-0x4509c7
            if partner + 1 != 0:                                             # 0x4509ca-0x4509cb (not reached: the stub answers -1)
                raise AssertionError('the 0x4503bf stub answers -1')
            break                                                            # 0x4509ed go to done
        m.call(0x4143c0, m.i16(task_force + 0xa), m.i16(task_force + 0x8), site=0x4509ff)   # 0x4509ef-0x4509ff
        return 0                                                             # 0x450a04-0x450a06
    strength = i32(strength + (strength >> 1))                               # 0x450a13-0x450a17 done
    store(m, enemy_strength_out, strength)                                   # 0x450a19-0x450a1c
    return target                                                            # 0x450a1e


# ---------------------------------------------------------------- the world of a case

TASK_FORCES = 0x4b6904
REGION_BITS = 0x4bb95a
ENEMY_MASKS = 0x4b5330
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


def task_force_globals(random, player, index, kind, enemy, destination, members, territories):
    """members: [(slot, word, unit fields dict or None)]; units are records named unit<slot>, owned by the
    player, in this task force (+0x36 = index + 1)."""
    base = TASK_FORCES + player * 0x420 + index * 0x84
    g = [[base + 0x0, 'u32', kind], [base + 0x8, 'i16', enemy], [base + 0xa, 'i16', player],
         [base + 0x10, 'u32', territory_address(destination) if destination is not None else 0]]
    records = {}
    for slot, word, unit in members:
        g.append([base + 0x24 + 2 * slot, 'i16', word])
        if unit is not None:
            name = 'unit%d' % slot
            f = [[0x6, 'i8', unit['type']], [0x7, 'i8', unit['class']], [0x8, 'i8', player],
                 [0x36, 'u16', index + 1], [0x38, 'u32', territory_address(unit['start'])],
                 [0x3c, 'u32', territory_address(unit['current'])], [0x25, 'i8', unit.get('mission', 0)]]
            records[name] = {'size': 0x5c, 'fields': f}
            g.append([base + 0x44 + 4 * slot, 'ptr', {'record': name}])
    return base, g, records


UNIT_KINDS = [(1, 1), (2, 2), (5, 1), (9, 3), (12, 4), (13, 5), (23, 7), (24, 8)]   # (type, class)


def random_members(random, territories, count=None):
    numbers = list(territories)
    out = []
    for s in random.sample(range(16), count if count is not None else random.randrange(0, 7)):
        if random.random() < 0.7:
            unit_type, unit_class = random.choice(UNIT_KINDS)
            out.append((s, random.randrange(1, 400), {'type': unit_type, 'class': unit_class,
                                                      'start': random.choice(numbers), 'current': random.choice(numbers),
                                                      'mission': random.choice([0, 0, 0, 1, 14])}))
        else:
            out.append((s, -random.randrange(1, 11), None))
    return out


def make_case(random, player, index, kind, enemy, destination, members, territories, group_bits, count,
              city_centers=0, target=10, flags=0):
    base, g, records = task_force_globals(random, player, index, kind, enemy, destination, members, territories)
    g += world_globals(player, territories, count, group_bits)
    g += [[CITY_CENTER_COUNTS + 4 * enemy, 'i32', city_centers], [VICTORY_TARGET, 'i32', target],
          [COMPUTER_FLAGS, 'u8', flags], [ENEMY_MASKS + 4 * player, 'u32', 0x7f],
          [QUEUE_WRITE, 'u32', QUEUE_FIRST], [QUEUE_READ, 'u32', QUEUE_FIRST + 0x1c * 20]]
    records['out'] = {'size': 4}
    return {'arguments': {'task_force': base, 'enemy_strength_out': {'record': 'out'}}, 'globals': g,
            'records': records, 'first_seed': random.getrandbits(32)}


def plain(owner, terrain=1, continent=0, seen=3, strengths=(50, 60), other=0, group=0, next_continents=0, neighbours=()):
    return {'owner': owner, 'terrain': terrain, 'continent': continent, 'seen': seen, 'cells': 3, 'unused': False,
            'next_continents': next_continents, 'group': group, 'strengths': strengths, 'other': other,
            'defenses': 0, 'neighbours': list(neighbours)}


def lead_unit(start, unit_type=1, unit_class=1):
    return {'type': unit_type, 'class': unit_class, 'start': start, 'current': start}


def cases(random, runs):
    p, e = 2, 4
    base_world = {1: plain(p, group=0, neighbours=(2,)), 2: plain(-1, group=0, neighbours=(1, 3), other=20),
                  3: plain(e, group=1, neighbours=(2,), strengths=(300, 10)), 4: plain(e, continent=1, group=2)}
    groups = {0: [1, 2], 1: [3]}
    c = make_case(random, p, 0, 3, e, None, [], base_world, groups, 4)
    c['note'] = 'no member: 0, strength 0'
    yield c
    c = make_case(random, p, 1, 3, e, None, [(0, 5, lead_unit(1))], base_world, groups, 4)
    c['note'] = 'the unowned neighbour (2) is reachable first, then enemy-owned ones replace it: 3 is not in reach'
    yield c
    g2 = {0: [1, 2, 3], 1: [3]}
    c = make_case(random, p, 1, 3, e, None, [(0, 5, lead_unit(1))], base_world, g2, 4)
    c['note'] = 'the enemy territory 3 in reach: unowned ones give way'
    yield c
    c = make_case(random, p, 1, 9, e, None, [(0, 5, lead_unit(1))], base_world, groups, 4)
    c['note'] = 'Ghosts: every candidate is reachable'
    yield c
    c = make_case(random, p, 1, 3, e, 3, [(0, 5, lead_unit(1))], base_world, groups, 4)
    c['note'] = 'the kept destination (enemy, seen 3): returned with 1.5 x its strength or searched again'
    yield c
    w = dict(base_world)
    w[3] = plain(e, group=1, seen=2, strengths=(10, 10))
    c = make_case(random, p, 1, 3, e, 3, [(0, 5, lead_unit(1)), (1, -1, None)], w, {0: [1]}, 4)
    c['note'] = 'the destination seen at level 2 only: not kept; a continent candidate, a ground route reaches it'
    yield c
    w = {1: plain(p, group=0), 3: plain(e, group=1, continent=1)}
    c = make_case(random, p, 5, 3, e, None, [(0, 5, lead_unit(1)), (3, 6, lead_unit(1))], w, {0: [1]}, 3)
    c['note'] = 'no candidate on the lead\'s continent: each lead leaves, then none is left'
    yield c
    w = {1: plain(p, group=0), 3: plain(e, group=1), 5: plain(4, group=2)}
    c = make_case(random, p, 2, 3, e, None, [(0, 5, lead_unit(1))], w, {0: [1]}, 5)
    c['note'] = 'a candidate on the continent with no route: the enemy is dropped'
    yield c
    c = make_case(random, p, 2, 3, e, None, [(0, 5, lead_unit(1))], w, {0: [1]}, 5, city_centers=8, target=10)
    c['note'] = 'no route, the enemy within 2 City Centers: the partner choice (no partner)'
    yield c
    c = make_case(random, p, 2, 3, e, None, [(0, 5, lead_unit(1))], w, {0: [1]}, 5, flags=0x40)
    c['note'] = 'no route, computers ally against humans: the partner choice'
    yield c
    w = {1: plain(p, terrain=0, group=0, continent=0), 3: plain(e, group=1, continent=1, next_continents=1)}
    c = make_case(random, p, 2, 3, e, None, [(0, 5, lead_unit(1, 12, 4))], w, {}, 3)
    c['note'] = 'the lead on an ocean of continent 0: a territory bordering continent 0 is reachable'
    yield c
    for _ in range(runs):
        player, enemy = random.randrange(7), random.randrange(7)
        territories, group_bits, count = random_world(random, player, enemy)
        members = random_members(random, territories)
        yield make_case(random, player, random.randrange(8), random.choice([3, 3, 9, 6]), enemy,
                        random.choice([None, None, random.choice(list(territories))]), members, territories,
                        group_bits, count, city_centers=random.choice([0, 0, 9]), target=10,
                        flags=random.choice([0, 0, 0x40]))
