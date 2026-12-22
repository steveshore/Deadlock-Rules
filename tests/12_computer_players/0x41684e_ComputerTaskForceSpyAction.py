# Formula of 0x41684e ComputerTaskForceSpyAction, from
# rewrite\pseudocode\12_computer_players\0x41684e_ComputerTaskForceSpyAction.md
# Run as the exe's own code and as their formula files: MissionAllowedForUnit 0x455cde (with 0x455cc5,
# 0x455c5c), ComputerTaskForceEnd 0x41cf43, FirstGeneratorNext 0x440696, 0x41e24f, UnitRankFromExperience
# 0x4239d9, ComputerTaskForceMembersMissionSet 0x41cf76, ComputerTaskForceMembersMove 0x41c4b0.
# Stubbed on both sides (calls and arguments compared):
# - ReachableTerritoriesSearch 0x422f48 (84 bytes, but the recursive RouteSearchStep 0x4229fb, 631 bytes, under
#   it): answers nothing; so the route costs (+ 0x662) the scores read are the case's own;
# - UnitCountsByStackCategoryInTerritory 0x430f04 (177 bytes and two callees): answers nothing. It only adds to
#   the two local arrays, which this routine never clears; stubbed, they keep the harness's stack fill 0xCD, so
#   the Mechanical Sabotage value is 3 x 0xCDCDCDCD (low 32 bits, 0x69696967), above every other value; the
#   formula uses that fill (the exe notes a read of stack bytes it never wrote);
# - DebugLogMessageWrite 0x430287; SendUnitOrdersAndName 0x4463e1 (under 0x41cf76);
# - UnitCanMoveToTerritory 0x41e1c4, UnitMoveTowardDestination 0x412293, ComputerPlayerAircraftRefuelSiteRequest
#   0x41bccf (under 0x41e24f and 0x41c4b0), as in the 0x41c4b0 file.
ADDRESS = 0x41684e
KEEP = 14
TERRITORIES = 0x4f241e
COUNT = 0x47fb68
PLAYER_RACE = 0x4ed50e
ENEMY_MASKS = 0x4b5330
MOVE_POINTS = 0x498550          # unit table byte 16, 24-byte records
MOVE_TYPE = 0x498551            # unit table byte 17
STACK_FILL = 0xCDCDCDCD         # the harness's stack fill: what the stubbed 0x430f04 leaves in the arrays


def can_move_answer(arguments):
    unit, destination = arguments[0], arguments[1]
    return 0 if ((unit >> 4) * 3 + destination // 0x6ce) % 4 == 0 else 1


def move_answer(arguments):
    unit, destination, route_mode = arguments[0], arguments[1], arguments[2]
    return 0 if ((unit >> 4) + destination // 0x6ce + route_mode) % 3 == 0 else 1


STUBS = {0x422f48: None, 0x430f04: None, 0x430287: None, 0x4463e1: None,
         0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None}


def formula(m, task_force):
    spy = m.u32(task_force + 0x44)                                           # 0x41685a
    if spy == 0:                                                             # 0x41685d-0x41685f
        if m.u16(task_force + 0x24) != 0xfff9:                               # 0x416b18-0x416b25
            m.set_u16(task_force + 0x24, 0xfff9)
        return None
    owner_row = i32(m.i8(spy + 0x8) * 0x12f)                                 # 0x416865-0x416869
    race = m.i8(u32(owner_row * 2 + PLAYER_RACE))                            # 0x41686f
    if m.call(0x455cde, spy, 1, race, site=0x41687b) == 0:                   # 0x416877-0x416882
        m.call(0x41cf43, task_force, site=0x416887)                          # 0x416884-0x416887
        m.call(0x430287, 0x475a84, site=0x416891)                            # 0x41688c-0x416891
        return None                                                          # 0x416896
    poison_land_allowed = m.call(0x455cde, spy, 3, race, site=0x41689f)      # 0x41689b-0x4168a4
    subvert_allowed = m.call(0x455cde, spy, 2, race, site=0x4168ab)          # 0x4168a7-0x4168b0
    sabotage_allowed = m.call(0x455cde, spy, 6, race, site=0x4168b7)         # 0x4168b3-0x4168bc
    steal_resources_allowed = m.call(0x455cde, spy, 5, race, site=0x4168c3)  # 0x4168bf-0x4168c8
    steal_technology_allowed = m.call(0x455cde, spy, 4, race, site=0x4168cf)  # 0x4168cb-0x4168d4
    mission = 1                                                              # 0x4168d7
    best_territory = 0                                                       # 0x4168de-0x4168e0
    best_value = 0                                                           # 0x4168e3-0x4168e5
    search_flag = u32(0x1000 << (m.u8(spy + 0x8) & 31))                      # 0x4168e8-0x4168f2
    player = m.i8(spy + 0x8)                                                 # 0x4168f3-0x4168f7
    move_type = m.i8(u32(m.i8(spy + 0x6) * 24 + MOVE_TYPE))                  # 0x4168f8-0x416907
    m.call(0x422f48, m.u32(spy + 0x38), 0x64, move_type, player, search_flag, site=0x41690d)   # 0x416908-0x41690d
    territory = TERRITORIES                                                  # 0x416912
    while territory <= u32(TERRITORIES + m.i16(COUNT) * 0x6ce):              # 0x416917, 0x4169bb-0x4169d0
        value = 0                                                            # 0x41691c
        if m.i8(territory + 0x20) + 1 != 0:                                  # 0x41691e-0x416923
            if m.u8(territory + 0x20) != m.u8(spy + 0x8):                    # 0x416929-0x41692f
                if territory != m.u32(spy + 0x38):                           # 0x416931-0x416936
                    value = value | 1
                if m.i8(u32(territory + m.i8(spy + 0x8) + 0x66)) < 3:        # 0x416939-0x416947
                    value = value | 2
                if u32(1 << (m.u8(territory + 0x20) & 31)) & m.u32(u32(m.i8(spy + 0x8) * 4 + ENEMY_MASKS)) != 0:   # 0x41694a-0x416961
                    value = value | 4
                if m.u8(m.u32(spy + 0x38) + 0x22) == m.u8(territory + 0x22):  # 0x416964-0x41696f
                    value = value | 0x100
                route_cost = m.i16(u32(territory + m.i8(spy + 0x8) * 2 + 0x662))   # 0x416975-0x416979
                move_points = m.i8(u32(m.i8(spy + 0x6) * 24 + MOVE_POINTS))  # 0x416981-0x416988
                if route_cost <= move_points:                                # 0x416990-0x416994
                    value = value | 0x200
                draw = m.call(0x440696, site=0x41699a)                       # 0x41699a
                value = value | (u32(draw) % 7)                              # 0x41699f-0x4169a8
        if value > best_value:                                               # 0x4169aa-0x4169ad
            best_territory = territory                                       # 0x4169af
            best_value = value                                               # 0x4169b2
        territory = territory + 0x6ce                                        # 0x4169b5
    m.set_u32(task_force + 0x10, best_territory)                             # 0x4169d6-0x4169dc
    destination = best_territory                                             # 0x4169df
    if steal_technology_allowed != 0:                                        # 0x4169e1-0x4169e5
        if m.call(0x41e24f, task_force, site=0x4169ea) != 0:                 # 0x4169e7-0x4169f1
            coin = u32(m.call(0x440696, site=0x4169f3)) & 1                  # 0x4169f3-0x4169fa
            rank = m.call(0x4239d9, m.i16(spy + 0x28), site=0x416a02)        # 0x4169fd-0x416a02
            if coin < u32(rank):                                             # 0x416a07-0x416a0b
                mission = 4
    if m.call(0x41e24f, task_force, site=0x416a15) != 0:                     # 0x416a12-0x416a1c
        roll = u32(m.call(0x440696, site=0x416a22)) & 3                      # 0x416a22-0x416a29
        rank = m.call(0x4239d9, m.i16(spy + 0x28), site=0x416a31)            # 0x416a2c-0x416a31
        if roll <= u32(rank):                                                # 0x416a36-0x416a38
            best_value = 0                                                   # 0x416a3e-0x416a40
            value = 20                                                       # 0x416a43
            if poison_land_allowed != 0:                                     # 0x416a48-0x416a55
                value = quotient(m.i32(destination + 0x3e), 2)
            if value > best_value:                                           # 0x416a58-0x416a5b
                best_value = value                                           # 0x416a5d
                mission = 3                                                  # 0x416a60
            if subvert_allowed != 0:                                         # 0x416a67-0x416a6b
                value = quotient(i32(m.i16(destination + 0x30) * m.i8(destination + 0x27)), 100)   # 0x416a6d-0x416a7f
            if value > best_value:                                           # 0x416a81-0x416a84
                best_value = value                                           # 0x416a86
                mission = 2                                                  # 0x416a89
            if sabotage_allowed != 0:                                        # 0x416a90-0x416a94
                invaders = [STACK_FILL] * 4                                  # local_0x38, never cleared
                defenders = [STACK_FILL] * 4                                 # local_0x4c, never cleared
                m.call(0x430f04, destination, ANY, ANY, site=0x416a9f)       # 0x416a96-0x416a9f (stub: adds nothing)
                value = i32(defenders[1] + defenders[2] + defenders[3])      # 0x416aa4-0x416aaa
            if value > best_value:                                           # 0x416aad-0x416ab0
                best_value = value                                           # 0x416ab2
                mission = 6                                                  # 0x416ab5
            if steal_resources_allowed != 0:                                 # 0x416abc-0x416ac0
                largest_stock = 0                                            # 0x416ac2
                largest_resource = 0                                         # 0x416ac4-0x416ac6
                resource = 1                                                 # 0x416ac9
                while True:
                    record = best_territory                                  # 0x416ace
                    if largest_stock < m.i32(record + resource * 4 + 0x3a):  # 0x416ad1-0x416ad5
                        largest_stock = m.i32(destination + resource * 4 + 0x3a)   # 0x416ad7
                        largest_resource = resource                          # 0x416adb
                    resource = resource + 1                                  # 0x416ade
                    if not resource < 11:                                    # 0x416adf-0x416ae2
                        break
                if largest_resource != 0:                                    # 0x416ae4-0x416af0
                    value = quotient(largest_stock, 2)
            if value > best_value:                                           # 0x416af3-0x416af8
                mission = 5
    m.call(0x41cf76, task_force, mission, site=0x416b05)                     # 0x416aff-0x416b05
    m.call(0x41c4b0, task_force, 0, 0, site=0x416b11)                        # 0x416b0a-0x416b16
    return None


# ---------------------------------------------------------------- the world of a case

TASK_FORCES = 0x4b6904
ROWS = {'poison': 0x4b88bc, 'subvert': 0x4b883e, 'sabotage': 0x4b88d8, 'steal': 0x4b88e6}
RACE_SPY_ABILITY = 0x4b88a0
PLAYER_TYPE = 0x4ed50d


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def make_case(random, player, index, spy, members, territories, count, rows, race=1, masks=0, word=None):
    """spy: dict (type, class, start n, experience) or None; members: [(slot, word, type, class, start n)] for
    slots 1 to 15; territories: {n: dict}; rows: the race ability rows set (names of ROWS)."""
    base = TASK_FORCES + player * 0x420 + index * 0x84
    g = [[base + 0x0, 'u32', 6], [base + 0xa, 'i16', player], [base + 0x8, 'i16', random.randrange(7)],
         [base + 0x10, 'u32', random.choice([0, territory_address(random.randrange(5))])]]
    records = {}
    units = []
    if spy is not None:
        units.append((0, spy.get('word', random.randrange(1, 400)), spy))
    elif word is not None:
        g.append([base + 0x24, 'i16', word])
    for slot, w, unit_type, unit_class, start in members:
        units.append((slot, w, {'type': unit_type, 'class': unit_class, 'start': start, 'experience': 0}))
    for slot, w, u in units:
        name = 'unit%d' % slot
        records[name] = {'size': 0x5c, 'fields': [
            [0x6, 'i8', u['type']], [0x7, 'i8', u['class']], [0x8, 'i8', player], [0x36, 'u16', index + 1],
            [0x28, 'i16', u['experience']], [0x38, 'u32', territory_address(u['start'])],
            [0x3c, 'u32', territory_address(u['start'])], [0x40, 'u32', territory_address(u['start'])],
            [0xa, 'u8', random.randrange(5)]]}
        g.append([base + 0x24 + 2 * slot, 'i16', w])
        g.append([base + 0x44 + 4 * slot, 'ptr', {'record': name}])
    g.append([COUNT, 'i16', count])
    for n, t in territories.items():
        a = territory_address(n)
        g += [[a + 0x20, 'i8', t['owner']], [a + 0x22, 'u8', t['continent']], [a + 0x66 + player, 'i8', t['seen']],
              [a + 0x662 + 2 * player, 'i16', t['cost']], [a + 0x27, 'i8', t['morale']], [a + 0x30, 'i16', t['population']]]
        g += [[a + 0x3a + 4 * r, 'i32', s] for r, s in t['stocks'].items()]
    g += [[PLAYER_RACE + player * 0x25e, 'i8', race], [PLAYER_TYPE + player * 0x25e, 'u8', 3],
          [ENEMY_MASKS + 4 * player, 'u32', masks], [RACE_SPY_ABILITY + race * 2, 'u16', 1]]
    g += [[address + race * 2, 'u16', 1 if name in rows else 0] for name, address in ROWS.items()]
    return {'arguments': {'task_force': base}, 'globals': g, 'records': records,
            'first_seed': random.getrandbits(32)}


def random_territory(random, player, others):
    return {'owner': random.choice([-1, player] + others * 2), 'continent': random.randrange(3),
            'seen': random.randrange(5), 'cost': random.choice([0, 1, 2, 3, 4, 1000, random.randrange(-3, 50)]),
            'morale': random.randrange(-128, 128), 'population': random.choice([0, random.randrange(2000), random.randrange(-32768, 32768)]),
            'stocks': {r: random.choice([0, 0, random.randrange(500), random.randrange(-100, 100000)])
                       for r in random.sample(range(1, 11), random.randrange(0, 6))}}


def spy_unit(start, unit_type=23, unit_class=7, experience=500):
    return {'type': unit_type, 'class': unit_class, 'start': start, 'experience': experience}


def cases(random, runs):
    p = 2
    world = {0: {'owner': -1, 'continent': 0, 'seen': 4, 'cost': 1000, 'morale': 0, 'population': 0, 'stocks': {}},
             1: {'owner': p, 'continent': 0, 'seen': 4, 'cost': 0, 'morale': 50, 'population': 100, 'stocks': {}},
             2: {'owner': 4, 'continent': 0, 'seen': 2, 'cost': 2, 'morale': 60, 'population': 900,
                 'stocks': {1: 300, 3: 800, 10: 5}},
             3: {'owner': 5, 'continent': 1, 'seen': 4, 'cost': 1000, 'morale': -20, 'population': 400,
                 'stocks': {1: 40}}}
    all_rows = list(ROWS)
    c = make_case(random, p, 0, None, [], world, 3, all_rows, word=0)
    c['note'] = 'no first member: the first slot asks for a Scout (-7)'
    yield c
    c = make_case(random, p, 0, None, [], world, 3, all_rows, word=-7)
    c['note'] = 'no first member, the slot already -7: not written'
    yield c
    c = make_case(random, p, 1, spy_unit(1, unit_type=1, unit_class=1), [], world, 3, all_rows)
    c['note'] = 'the first member may not take Spy: the task force ends with a debug line'
    yield c
    for rows in (all_rows, [], ['poison'], ['subvert'], ['steal'], ['poison', 'subvert', 'steal']):
        c = make_case(random, p, 1, spy_unit(1), [(3, 7, 23, 7, 1)], world, 3, rows, masks=1 << 4)
        c['note'] = 'a spy of rank 2, race rows %s' % (', '.join(rows) or 'none')
        yield c
    c = make_case(random, p, 1, spy_unit(1, experience=50), [], world, 3, all_rows)
    c['note'] = 'a spy of rank 0'
    yield c
    c = make_case(random, p, 1, spy_unit(1, unit_type=11, unit_class=3), [], world, 3, all_rows)
    c['note'] = 'unit type 11 may Spy but no covert mission'
    yield c
    w = {n: dict(t, owner=p) for n, t in world.items()}
    c = make_case(random, p, 1, spy_unit(1), [], w, 3, all_rows)
    c['note'] = 'every territory the player\'s own: destination 0, no draw for them'
    yield c
    c = make_case(random, 6, 7, spy_unit(1), [], {0: dict(world[0], owner=0), 1: dict(world[1], owner=6),
                                                  2: dict(world[2], owner=0)}, 2, all_rows, masks=1)
    c['note'] = 'player 6, territories owned by player 0 (an enemy)'
    yield c
    c = make_case(random, p, 1, spy_unit(1), [], world, -1, all_rows)
    c['note'] = 'territory count -1: no record walked'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        others = [x for x in range(7) if x != player]
        count = random.randrange(0, 14)
        territories = {n: random_territory(random, player, random.sample(others, 2)) for n in range(count + 1)}
        start = random.randrange(count + 1)
        spy = random.choice([None, spy_unit(start, experience=random.choice([0, 99, 100, 400, 401, 1000])),
                             spy_unit(start, experience=random.randrange(600)),
                             spy_unit(start, unit_type=random.choice([1, 11, 23, 24]), unit_class=random.choice([1, 3, 7]))])
        members = [(s, random.randrange(1, 400), random.choice([23, 23, 1, 12]), random.choice([7, 1, 4]),
                    random.randrange(count + 1)) for s in random.sample(range(1, 16), random.randrange(0, 4))]
        yield make_case(random, player, random.randrange(8), spy, members, territories, count,
                        [name for name in ROWS if random.random() < 0.6], race=random.randrange(7),
                        masks=random.getrandbits(7), word=random.choice([0, -7, -3, 5]))
