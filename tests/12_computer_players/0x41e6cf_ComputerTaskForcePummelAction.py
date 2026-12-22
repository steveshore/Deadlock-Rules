# Formula of 0x41e6cf ComputerTaskForcePummelAction, from
# rewrite\pseudocode\12_computer_players\0x41e6cf_ComputerTaskForcePummelAction.md
# Run as the exe's own code and as their formula files: FirstGeneratorNext 0x440696,
# ComputerPlayerMissileBaseTerritoriesCount 0x41e69e (with BuildingOfFamilyFind 0x428d62),
# ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f, ComputerTaskForceMembersMove 0x41c4b0.
# Stubbed on both sides (calls and arguments logged and compared, answers built from the arguments):
# - ReachableTerritoriesSearch 0x422f48 (it runs the recursive route search 0x4229fb, 631 bytes): answers
#   nothing and sets no flag, so the case's territory flag bits (+0x1c) stand for the search's result;
# - UnitCanMoveToTerritory 0x41e1c4 (can_move_answer), UnitMoveTowardDestination 0x412293 (move_answer),
#   ComputerPlayerAircraftRefuelSiteRequest 0x41bccf (answers nothing).
# The shifts 1 << player, 0x1000 << owner and 1 << territory owner are the machine's: the count is the
# low 5 bits (shl with cl).
ADDRESS = 0x41e6cf
KEEP = 14
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x5c
TERRITORY_SIZE = 0x6ce
BUILDING_SIZE = 0x40
TERRITORY_COUNT = 0x47fb68
TERRITORIES = 0x4f241e
FIRST_TERRITORY = 0x4f2aec
WARHEAD_MOVE_POINTS = 0x4986d0      # unit table byte 16 of unit type 16 Scatterpack Warhead
NEUTRIONIC_FUEL_KNOWN = 0x498e8c    # technology 17 known-by bits
COLONY_RING = 0x4b4d60
COMPUTER_FLAGS = 0x47fb5c
PLAYER_TYPE = 0x4ed50d
ENEMY_MASKS = 0x4b5330
CITY_CENTER_COUNTS = 0x57e854


def can_move_answer(arguments):
    """Stub of UnitCanMoveToTerritory 0x41e1c4(unit, destination): 1 or 0 from the two addresses."""
    unit, destination = arguments[0], arguments[1]
    return 0 if ((unit >> 4) * 3 + destination // 0x6ce) % 4 == 0 else 1


def move_answer(arguments):
    """Stub of UnitMoveTowardDestination 0x412293(unit, destination, route mode): 1 moved or 0."""
    unit, destination, route_mode = arguments[0], arguments[1], arguments[2]
    return 0 if ((unit >> 4) + destination // 0x6ce + route_mode) % 3 == 0 else 1


STUBS = {0x422f48: None, 0x41e1c4: can_move_answer, 0x412293: move_answer, 0x41bccf: None}


def formula(m, task_force):
    player = m.i16(task_force + 0xa)                                         # 0x41e6db-0x41e6df
    last_slot = 0                                                            # 0x41e6e2
    target = 0                                                               # 0x41e6e4-0x41e6e6
    best_score = 0                                                           # 0x41e6e9-0x41e6eb
    member_count = 0                                                         # 0x41e6ee-0x41e6f0
    slot = 0                                                                 # 0x41e6f3
    while True:
        if m.u32(task_force + 0x44 + slot * 4) != 0:                         # 0x41e6f5-0x41e6fa
            last_slot = slot                                                 # 0x41e6fc
            member_count = member_count + 1                                  # 0x41e6fe
        slot = slot + 1                                                      # 0x41e701
        if not slot < 16:                                                    # 0x41e702-0x41e705
            break
    random_number = m.call(0x440696, site=0x41e707)                          # 0x41e707
    wanted_count = (random_number & 3) + 4                                   # 0x41e70c-0x41e70f
    if (wanted_count <= member_count
            or (member_count >= 4
                and (m.i32(task_force + 0x18) >= 5
                     or m.call(0x41e69e, m.i16(task_force + 0xa), COLONY_RING, site=0x41e737) == 1))):  # 0x41e712-0x41e73d
        air_range = m.i8(WARHEAD_MOVE_POINTS)                                # 0x41e743
        if ((1 << (player & 31)) & m.i16(NEUTRIONIC_FUEL_KNOWN)) != 0:      # 0x41e74a-0x41e75d
            air_range = air_range + 1                                        # 0x41e75f
        reach_flag = u32(0x1000 << (m.u16(task_force + 0xa) & 31))           # 0x41e760-0x41e769
        m.call(0x422f48, m.u32(m.u32(task_force + 0x44 + last_slot * 4) + 0x38), air_range, 3,
               m.i16(task_force + 0xa), reach_flag, site=0x41e77b)           # 0x41e76b-0x41e77b
        territory = FIRST_TERRITORY                                          # 0x41e780-0x41e785
        while territory <= u32(TERRITORIES + m.i16(TERRITORY_COUNT) * 0x6ce):   # 0x41e8af-0x41e8c4
            owner = m.i8(territory + 0x20)                                   # 0x41e7b7
            if (m.u8(territory + 0x7e) != 0                                 # 0x41e78a-0x41e78e
                    and m.i8(u32(territory + 0x66 + player)) - 1 >= 0        # 0x41e794-0x41e79d
                    and (u32(0x1000 << (m.u16(task_force + 0xa) & 31)) & m.u32(territory + 0x1c)) != 0   # 0x41e7a3-0x41e7b1
                    and owner + 1 != 0                                       # 0x41e7b7-0x41e7bc
                    and owner != player                                      # 0x41e7c2-0x41e7c9
                    and ((m.u8(COMPUTER_FLAGS) & 0x40) == 0
                         or m.i8(u32(PLAYER_TYPE + owner * 0x25e)) < 3)):    # 0x41e7cf-0x41e7ed
                score = 0                                                    # 0x41e7f3
                if m.u16(territory + 0x30) != 0:                             # 0x41e7f5-0x41e7fa
                    random_number = m.call(0x440696, site=0x41e7fc)          # 0x41e7fc
                    score = i32(((random_number % 10) + 1) * member_count)   # 0x41e801-0x41e80d
                    score = i32(score - quotient(m.i16(territory + 0x30), 100))   # 0x41e811-0x41e81d
                if ((1 << (owner & 31)) & m.u32(u32(ENEMY_MASKS + player * 4))) != 0:   # 0x41e81f-0x41e833
                    score = i32(score + 50)                                  # 0x41e835
                score = i32(score + m.u32(u32(CITY_CENTER_COUNTS + owner * 4)) * 10)   # 0x41e838-0x41e848
                family = 0                                                   # 0x41e84a
                while True:
                    if family == 9:                                          # 0x41e84c-0x41e84f
                        score = i32(score + m.i16(territory + 0x5da + family * 2) * 50)   # 0x41e851-0x41e85e
                    elif family != 14:                                       # 0x41e860-0x41e863
                        score = i32(score + m.i16(territory + 0x5da + family * 2) * 15)   # 0x41e865-0x41e874
                    family = family + 1                                      # 0x41e876
                    if not family < 15:                                      # 0x41e877-0x41e87a
                        break
                score = i32(score - m.i16(territory + 0x5f6) * m.i16(territory + 0x5f6) * 5)   # 0x41e87c-0x41e88f
                if score >= best_score:                                      # 0x41e891-0x41e894
                    m.set_u32(task_force + 0x10, territory)                  # 0x41e896
                    if m.call(0x41e24f, task_force, site=0x41e89a) != 0:     # 0x41e899-0x41e8a1
                        best_score = score                                   # 0x41e8a3
                        target = territory                                   # 0x41e8a6
            territory = u32(territory + 0x6ce)                               # 0x41e8a9
    m.set_u32(task_force + 0x18, m.u32(task_force + 0x18) + 1)               # 0x41e8ca
    if target != 0:                                                          # 0x41e8cd-0x41e8d1
        m.set_u32(task_force + 0x10, target)                                 # 0x41e8d3-0x41e8d6
        m.call(0x41c4b0, task_force, 0, 0, site=0x41e8de)                    # 0x41e8d9-0x41e8de
        m.set_u32(task_force + 0x18, 0)                                      # 0x41e8e3-0x41e8e5
        m.set_u32(task_force + 0x1c, 1)                                      # 0x41e8e8-0x41e8ef
    else:
        m.set_u32(task_force + 0x1c, 0)                                      # 0x41e8f1-0x41e8f3
    return None


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def random_territory(random, player, reach=0.7):
    flags = random.getrandbits(32) & ~(0x1000 << player) & 0xffffffff
    if random.random() < reach:
        flags |= 0x1000 << player
    counts = {}
    for family in range(15):
        if random.random() < 0.25:
            counts[family] = random.choice([1, 1, 2, 3, random.randrange(0, 12), -1])
    return {'cells': random.choice([0, 1, 1, 1, 5, 255]), 'seen': random.choice([0, 1, 1, 2, 3, -1, 127, -128]),
            'flags': flags, 'owner': random.choice([-1, player, random.randrange(7), random.randrange(7), random.randrange(7)]),
            'population': random.choice([0, 0, 99, 100, 101, random.randrange(1, 5000), 0x8000, 0xff9c]),
            'counts': counts}


def case(random, player, count, territories, units, waited=0, ring=None, flags=0, known=0, enemy_mask=0,
         player_types=None, city_centers=None, pad=0, owner_word=None):
    """territories: {n: fields}; units: 16 entries None or (number, fields); ring: a list of the families
    of one building per ring territory (None: no building), the first entry at 0x4b4d60."""
    owner_word = player if owner_word is None else owner_word
    fields = [[0x0, 'u32', 12], [0xa, 'i16', owner_word], [0x18, 'i32', waited],
              [0x10, 'u32', random.choice([0, territory_address(random.randrange(1, 40))])],
              [0x1c, 'u32', random.choice([0, 1])]]
    records = {}
    if pad:
        records['pad'] = {'size': pad, 'fields': []}
    records['task_force'] = {'size': TASK_FORCE_SIZE, 'fields': fields}
    for slot in range(16):
        if units[slot] is not None:
            number, unit = units[slot]
            fields.append([0x24 + 2 * slot, 'i16', unit['word']])
            name = 'unit%d' % number
            if name not in records:
                records[name] = {'size': UNIT_SIZE, 'fields': [
                    [0x6, 'i8', unit['type']], [0x7, 'i8', unit['class']], [0x8, 'i8', player],
                    [0x38, 'u32', unit['start']], [0x40, 'u32', unit['start']], [0x48, 'u32', unit['carried']]]}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
        else:
            fields.append([0x24 + 2 * slot, 'i16', random.choice([0, 0, -random.randrange(1, 9)])])
    globals_ = [[TERRITORY_COUNT, 'i16', count], [COMPUTER_FLAGS, 'u8', flags], [NEUTRIONIC_FUEL_KNOWN, 'i16', known],
                [ENEMY_MASKS + 4 * (player if 0 <= player < 7 else 0), 'u32', enemy_mask]]
    player_types = player_types or [random.choice([0, 1, 2, 3, 3, 4]) for _ in range(7)]
    city_centers = city_centers or [random.choice([0, 0, 1, 2, random.randrange(10)]) for _ in range(7)]
    globals_ += [[PLAYER_TYPE + p * 0x25e, 'i8', player_types[p]] for p in range(7)]
    globals_ += [[CITY_CENTER_COUNTS + 4 * p, 'i32', city_centers[p]] for p in range(7)]
    # the colony's territory list ring: entry 0 at 0x4b4d60, the others are records
    ring = ring if ring is not None else [None]
    places = [COLONY_RING] + [{'record': 'entry%d' % k} for k in range(1, len(ring))]
    for k, family in enumerate(ring):
        tname = 'ring_territory%d' % k
        tfields = []
        if family is not None:
            records['building%d' % k] = {'size': BUILDING_SIZE, 'fields': [[0x5, 'i8', family]]}
            tfields.append([0x154 + 32 * random.randrange(36), 'ptr', {'record': 'building%d' % k}])
        records[tname] = {'size': TERRITORY_SIZE, 'fields': tfields}
        following = places[(k + 1) % len(ring)]
        if k == 0:
            globals_ += [[COLONY_RING, 'ptr', {'record': tname}], [COLONY_RING + 4, 'ptr', following]]
        else:
            records['entry%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': tname}], [4, 'ptr', following]]}
    for n, t in sorted(territories.items()):
        base = territory_address(n)
        globals_ += [[base + 0x1c, 'u32', t['flags']], [base + 0x20, 'i8', t['owner']], [base + 0x30, 'u16', t['population']],
                     [base + 0x66 + player, 'i8', t['seen']], [base + 0x7e, 'u8', t['cells']]]
        globals_ += [[base + 0x5da + 2 * family, 'i16', value] for family, value in sorted(t['counts'].items())]
    return {'arguments': {'task_force': {'record': 'task_force'}}, 'records': records, 'globals': globals_,
            'first_seed': random.getrandbits(32)}


def random_units(random, count, number):
    """number members (0 to 16) in random slots."""
    slots = random.sample(range(16), number)
    units = [None] * 16
    made = {}
    for slot in slots:
        n = random.randrange(10)
        if n not in made:
            made[n] = {'type': random.randrange(32), 'class': random.choice([0, 1, 1, 2, 3, 4, 5]),
                       'start': territory_address(random.randrange(1, max(2, count + 1))),
                       'carried': random.choice([0, 0, 0x20100000]), 'word': random.choice([1, 50, 300, 300, -2, 0])}
        units[slot] = (n, made[n])
    return units


def all_good(player, count, owner, population=500, counts=None):
    """territories 1 to count all candidates: in use, seen, reached, owned by `owner`."""
    return {n: {'cells': 1, 'seen': 1, 'flags': 0x1000 << player, 'owner': owner, 'population': population,
                'counts': dict(counts or {})} for n in range(1, count + 1)}


def cases(random, runs):
    player = 3
    for number in (0, 1, 3, 4, 7, 8, 16):
        c = case(random, player, 6, all_good(player, 6, 1), random_units(random, 6, number))
        c['note'] = '%d members, waited 0, no missile base' % number
        yield c
    for waited in (4, 5, 6, -1, 0x7fffffff):
        c = case(random, player, 6, all_good(player, 6, 1), random_units(random, 6, 4), waited=waited)
        c['note'] = '4 members, waited %d' % waited
        yield c
    for ring, label in (([10], 'one missile territory'), ([10, 10], 'two missile territories'),
                        ([10, None, 4], 'one of three'), ([None], 'none'), ([9], 'a City Center only')):
        c = case(random, player, 6, all_good(player, 6, 1), random_units(random, 6, 4), ring=ring)
        c['note'] = '4 members, waited 0, ring: %s' % label
        yield c
    for flags, types, label in ((0x40, [0] * 7, 'flag 0x40, human owners'), (0x40, [3] * 7, 'flag 0x40, computer owners'),
                                (0xbf, [3] * 7, 'flags 0xbf, computer owners'), (0x40, [2] * 7, 'flag 0x40, type 2 owners')):
        c = case(random, player, 6, all_good(player, 6, 1), random_units(random, 6, 8), flags=flags, player_types=types)
        c['note'] = '8 members, %s' % label
        yield c
    for known, label in ((1 << player, 'Neutrionic Fuel known'), (0xffff, 'known-by bits 0xffff (read signed)'),
                         (~(1 << player) & 0xffff, 'every other player knows it')):
        c = case(random, player, 6, all_good(player, 6, 1), random_units(random, 6, 8), known=known)
        c['note'] = '8 members, %s' % label
        yield c
    c = case(random, player, 6, all_good(player, 6, 1), random_units(random, 6, 8), enemy_mask=0xffffffff)
    c['note'] = 'at war with every player: +50 each'
    yield c
    for population in (0, 99, 100, 101, 0x7fff, 0x8000, 0xff9c, 0xffff):
        c = case(random, player, 4, all_good(player, 4, 5, population=population), random_units(random, 4, 8))
        c['note'] = 'population word 0x%x (read signed, divided by 100 toward zero)' % population
        yield c
    for defenses in (0, 1, 3, 10, 100, 32767, -32768):
        c = case(random, player, 4, all_good(player, 4, 2, counts={9: 1, 14: defenses, 0: 2}), random_units(random, 4, 8))
        c['note'] = 'defenses %d (family 14, squared x 5)' % defenses
        yield c
    c = case(random, player, 4, all_good(player, 4, 2, counts={f: 32767 for f in range(15)}), random_units(random, 4, 8))
    c['note'] = 'every building count 32767'
    yield c
    c = case(random, player, 5, all_good(player, 5, player), random_units(random, 5, 8))
    c['note'] = 'every territory the player\'s own: no candidate'
    yield c
    c = case(random, player, 5, all_good(player, 5, -1), random_units(random, 5, 8))
    c['note'] = 'every territory unowned: no candidate'
    yield c
    for count, label in ((0, 'no territory walked'), (1, 'territory 1 only'), (-1, 'the end is below territory 1'),
                         (-32768, 'the end wraps to a high address: the walk runs out of the machine, a fault on both sides')):
        c = case(random, player, count, all_good(player, max(count, 0), 1), random_units(random, 2, 8))
        c['note'] = 'territory count %d: %s' % (count, label)
        yield c
    c = case(random, 0, 6, all_good(0, 6, 4), random_units(random, 6, 8), owner_word=32)
    c['note'] = 'owner word 32: the shifts use 32 & 31 = 0, the owner compares see 32'
    yield c
    for _ in range(runs):
        player = random.randrange(7)
        count = random.choice([random.randrange(1, 10), random.randrange(1, 10), random.randrange(10, 25)])
        territories = {n: random_territory(random, player) for n in range(1, count + 1)}
        number = random.choice([0, 2, 4, 4, 5, 6, 7, 8, 10, 16])
        ring = [random.choice([None, 10, 10, 9]) for _ in range(random.randrange(1, 4))]
        yield case(random, player, count, territories, random_units(random, count, number),
                   waited=random.choice([0, 1, 4, 5, 6, random.randrange(-3, 10)]), ring=ring,
                   flags=random.choice([0, 0, 0x40, random.getrandbits(8)]),
                   known=random.choice([0, 1 << player, random.getrandbits(16)]),
                   enemy_mask=random.choice([0, 1 << random.randrange(7), random.getrandbits(32)]),
                   pad=random.randrange(0, 0x60, 0x10))
