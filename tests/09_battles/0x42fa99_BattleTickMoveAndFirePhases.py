# Formula of 0x42fa99 BattleTickMoveAndFirePhases, from
# rewrite\pseudocode\09_battles\0x42fa99_BattleTickMoveAndFirePhases.md
# One battle tick, run whole: BattleWaitingListTakeNextActingUnit 0x42ed4e, BattleUnitMoveStep 0x42e5ab,
# BattleUnitFireStep 0x42eaec, BattleIsSkipped 0x42b7cd and BattleEndCheckWithTickLimit 0x42f9eb run as the exe's
# own code and as their formula files, with all their callees (target choice 0x42da92, warheads 0x42d7ae,
# Juggernauts 0x42d619, building targets 0x42d423, damage 0x42cf85 and 0x42d137, the path flood 0x42ded8, the
# retreat 0x42e3da with UnitMoveToTerritory 0x422886, the unit values 0x423c2d to 0x424132, ...).
# Stubbed on both sides (calls and arguments logged and compared), the boundary routines only:
#   sound, sprite and view routines (answer None): 0x4521dc, 0x421841, 0x452995, 0x45254c, 0x4218ad, 0x452b50,
#     0x452a38, 0x45287b, 0x45232f, 0x452ab9, 0x452709, 0x452778, 0x4527e7, 0x4527fe, 0x4525df;
#   the stubs of UnitMoveToTerritory's formula file: RouteSearchToTarget 0x422f9c None, TerritoryHasRoomForUnitType
#     0x422521 (0, 1, 1, territory address)[unit type % 4], UnitBoardSeaTransport 0x42243d 0;
#   UnitListValidateAll 0x422029 and DebugLogMessageWrite 0x430287: 0.
# The callees' formula files keep the exe's stack locals that are passed by address at scratch places (the bottom
# of the machine's stack, and 0x203fe800 to 0x203fe818 in the heap); IGNORE_WRITES leaves them out (the exe's
# stack bytes are never compared, and it never writes that heap place).
# The case builder `battle_case` is also used by 0x42c88a BattleTicksRunAndAfterEffectsApply's formula file.
ADDRESS = 0x42fa99
KEEP = 16
STUBS = {0x4521dc: None, 0x421841: None, 0x452995: None, 0x45254c: None, 0x4218ad: None, 0x452b50: None,
         0x452a38: None, 0x45287b: None, 0x45232f: None, 0x452ab9: None, 0x452709: None, 0x452778: None,
         0x4527e7: None, 0x4527fe: None, 0x4525df: None,
         0x422f9c: None,
         0x422521: lambda a: (0, 1, 1, a[0])[a[1] % 4],
         0x42243d: 0,
         0x422029: 0,
         0x430287: 0}
IGNORE_WRITES = [(0x0FE00000, 0x100000), (0x203fe800, 0x20)]

WAITING_LIST = 0x4d10c8
BATTLE = 0x4d10c4
TICK = 0x4bfdc0


def formula(m):
    waiting_list = WAITING_LIST                                            # 0x42fa9e
    # move phase: build the waiting list
    m.set_u32(waiting_list, 0)                                             # 0x42faa3-0x42faa5
    unit = m.u32(m.u32(BATTLE) + 0x58)                                     # 0x42faa7-0x42faac
    last = None
    while unit != 0:                                                       # 0x42faaf-0x42fab1, 0x42fae2-0x42fae4
        if m.u8(unit + 0x17) != 0 and m.u8(unit + 0x20) != 0xff:           # 0x42fab3-0x42fabd
            if m.u8(unit + 0x20) > 0:                                      # 0x42fabf-0x42fac3
                m.set_u8(unit + 0x20, (m.u8(unit + 0x20) - 1) & 0xff)      # 0x42fac5-0x42fac8
            else:
                if m.u32(waiting_list) == 0:                               # 0x42faca-0x42facd
                    m.set_u32(waiting_list, unit)                          # 0x42facf
                    last = unit                                            # 0x42fad1-0x42fad3
                else:
                    m.set_u32(last + 0x34, unit)                           # 0x42fad5
                    last = unit                                            # 0x42fad8
                m.set_u32(last + 0x34, 0)                                  # 0x42fada-0x42fadc
        unit = m.u32(unit + 0x30)                                          # 0x42fadf
    # move phase: every waiting unit moves, in acting order
    while m.u32(waiting_list) != 0:                                        # 0x42fae6, 0x42faf3-0x42faf6
        mover = m.call(0x42ed4e, site=0x42fae8)                            # BattleWaitingListTakeNextActingUnit
        m.call(0x42e5ab, mover, site=0x42faee)                             # BattleUnitMoveStep
    # fire phase: build the waiting list
    m.set_u32(waiting_list, 0)                                             # 0x42faf8-0x42fafa
    unit = m.u32(m.u32(BATTLE) + 0x58)                                     # 0x42fafc-0x42fb01
    while unit != 0:                                                       # 0x42fb04-0x42fb06, 0x42fb37-0x42fb39
        if m.u8(unit + 0x17) != 0 and m.u8(unit + 0x21) != 0xff:           # 0x42fb08-0x42fb12
            if m.u8(unit + 0x21) > 0:                                      # 0x42fb14-0x42fb18
                m.set_u8(unit + 0x21, (m.u8(unit + 0x21) - 1) & 0xff)      # 0x42fb1a-0x42fb1d
            else:
                if m.u32(waiting_list) == 0:                               # 0x42fb1f-0x42fb22
                    m.set_u32(waiting_list, unit)                          # 0x42fb24
                    last = unit                                            # 0x42fb26-0x42fb28
                else:
                    m.set_u32(last + 0x34, unit)                           # 0x42fb2a
                    last = unit                                            # 0x42fb2d
                m.set_u32(last + 0x34, 0)                                  # 0x42fb2f-0x42fb31
        unit = m.u32(unit + 0x30)                                          # 0x42fb34
    # fire phase: waiting units fire in acting order until the list is empty or a side is gone
    while m.u32(waiting_list) != 0 and m.call(0x42b7cd, site=0x42fb4d) == 0:   # 0x42fb3b, 0x42fb48-0x42fb54
        shooter = m.call(0x42ed4e, site=0x42fb3d)                          # BattleWaitingListTakeNextActingUnit
        m.call(0x42eaec, shooter, site=0x42fb43)                           # BattleUnitFireStep
    m.set_u32(TICK, m.u32(TICK) + 1)                                       # 0x42fb56
    is_over = m.call(0x42f9eb, site=0x42fb5c)                              # BattleEndCheckWithTickLimit
    return 1 if is_over == 0 else 0                                        # 0x42fb61-0x42fb66


# ---------------------------------------------------------------- the case: a whole battle in memory

FIELD = 0x4d10cc                # u8 cells, 27 x 18; bit 0x1 occupied
COVER = 0x4d12b2
REPLAY = 0x478f44
ATTACKER_MOVING = 0x478f48
END_TICK = 0x4bfdc4
SHARE_LEVEL = 0x4bfdc8
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
RECORD_COUNT = 0x4bfdb8
BATTLE_SEED = 0x4d1864
SQUARED = 0x4d1868
MOVEMENT_TYPE = 0x4d186c
PLAYER_COUNT = 0x47fb48
PLAYER_RACE = 0x4ed50e          # i8, player records + 2 (0x25e-byte records)
RACE_ROWS = {23: 0x4b8742, 25: 0x4b875e, 26: 0x4b876c, 28: 0x4b8788, 29: 0x4b8796, 31: 0x4b87b2,
             33: 0x4b87ce, 35: 0x4b87ea, 37: 0x4b8806, 39: 0x4b8822}
TERRITORIES = 0x4f241e
TERRITORY_SIZE = 0x6ce
UNIT_FREE_HEAD = 0x477944       # free map unit records (UnitListRemoveRecordToFreeList)
BUILDING_USED_HEAD = 0x4bf918   # building records in use / free (BuildingRecordFree)
BUILDING_FREE_HEAD = 0x4bf914
BATTLE_UNIT_SIZE = 0x38
BATTLE_BUILDING_SIZE = 0x14
MAP_UNIT_SIZE = 0x60
BUILDING_RECORD_SIZE = 0x114
SPECIAL_NAME = [0xb, 'u8', 4]   # map unit name '\x04': equal to the string at 0x4792e7 (bytes 04 00)
GROUND, SEA, AIR, WARHEAD, DEFENSE = (1, 2, 3, 4, 5, 6, 7, 8, 15, 22, 23, 24), (12, 13, 14), (9, 10, 11), (16, 17, 18), (19, 20, 21)
HEADINGS = (1, 2, 4, 8, 3, 6, 12, 9)


def unit_spec(random, side, column, row, **given):
    """One battle unit; anything given overrides the random choice."""
    kind = given.pop('kind', None) or random.choice(['ground'] * 8 + ['air', 'warhead', 'defense', 'sea'])
    u = {'type': random.choice({'ground': GROUND, 'sea': SEA, 'air': AIR, 'warhead': WARHEAD, 'defense': DEFENSE}[kind]),
         'side': side, 'side_start': side, 'order': random.choice([0, 0, 0, 1, 2, 3, 4, 19]),
         'alive': random.choice([1, 1, 1, 1, 1, 0]), 'column': column, 'row': row,
         'damage': random.choice([0, 0, 0, random.randrange(1, 12)]), 'retreat_damage': random.choice([5, 10, 20, 100]),
         'retreat': random.choice([-1, random.randrange(1, 60)]), 'experience': random.choice([0, 100, 450, 600, random.randrange(1000)]),
         'move': random.choice([0, 0, 0, 1, 2, 255]), 'fire': random.choice([0, 0, 0, 1, 3, 255]),
         'failed': random.choice([0, 0, 99, 100]), 'unpaid': random.choice([0, 0, 0, 0xff]),
         'heading': random.choice(HEADINGS), 'special': False, 'came_from_owner': None,
         'map_experience': random.choice([0, 10, 470, 499, 500, 1000])}
    u['damage_start'] = random.choice([u['damage'], 0])
    if u['type'] in DEFENSE:
        u['retreat'] = -1
    u.update(given)
    return u


def battle_case(random, units, buildings=(), defending=2, attacking=1, player_count=4, mask=None, settlement=None,
                tick=None, end_tick=None, replay=0, owner=None, colonists=None, races=True, record_count=None,
                cells=()):
    """units: unit_spec dicts in battle list order. buildings: (type, left, top, damage, hit points) battle
    buildings. Sets only what the tick, its callees and the after-effects read."""
    territory_number = random.randrange(1, 60)
    records = {'battle': {'size': 0x68, 'fields': [
        [0x2, 'ptr', {'record': 'territory'}], [0x6, 'i16', defending], [0x8, 'i16', attacking],
        [0xa, 'u8', ((1 << (attacking & 31)) | (1 << (defending & 31))) & 0xff if mask is None else mask],
        [0xb, 'u8', random.choice([0, 1, 1]) if settlement is None else settlement],
        [0xc, 'u8', random.randrange(2)], [0xd, 'u8', random.randrange(2)]]},
        'territory': {'size': TERRITORY_SIZE, 'fields': [
            [0x1a, 'i16', territory_number],
            [0x20, 'u8', (defending if random.random() < 0.7 else attacking) if owner is None else owner],
            [0x21, 'u8', random.choice([1, 1, 2, 3])],
            [0x30, 'u16', random.choice([0, 50, 100, 150, 1000, random.randrange(3000)]) if colonists is None else colonists]]},
        'free_unit': {'size': MAP_UNIT_SIZE, 'fields': [[0x58, 'u32', random.getrandbits(32)]]},
        'free_building': {'size': BUILDING_RECORD_SIZE, 'fields': []}}
    g = [[BATTLE, 'ptr', {'record': 'battle'}], [REPLAY, 'u32', replay],
         [TICK, 'u32', random.choice([735, 740, 745, 748, 749]) if tick is None else tick],
         [END_TICK, 'i32', -1 if end_tick is None else end_tick],
         [SHARE_LEVEL, 'u32', random.randrange(3)], [BATTLE_SEED, 'u32', random.getrandbits(32)],
         [SQUARED, 'u32', random.getrandbits(32)], [MOVEMENT_TYPE, 'u32', random.randrange(4)],
         [ATTACKER_MOVING, 'u32', random.randrange(2)], [PLAYER_COUNT, 'u32', player_count],
         [RECORD_COUNT, 'u32', random.choice([0, 1, 5, 31, 32, 33]) if record_count is None else record_count],
         [UNIT_FREE_HEAD, 'ptr', {'record': 'free_unit'}],
         [BUILDING_FREE_HEAD, 'ptr', {'record': 'free_building'}]]
    # the territory's unit lists: defenders (+ 0x76) and invaders (+ 0x7a), linked by map unit + 0x54 / + 0x58
    lists = {0x76: [], 0x7a: []}
    used_cells = {}
    attackers = defenders = 0
    names = ['u%d' % k for k in range(len(units))]
    bnames = ['b%d' % k for k in range(len(buildings))]
    for k, u in enumerate(units):
        name = names[k]
        fields = [[0x4, 'u32', u['type']], [0x8, 'u8', u['side_start']], [0x9, 'u8', u['order']],
                  [0xa, 'u16', u['experience'] & 0xffff], [0x10, 'u16', u['damage_start'] & 0xffff],
                  [0x12, 'u16', u['retreat_damage'] & 0xffff], [0x14, 'u16', u['retreat'] & 0xffff],
                  [0x16, 'u8', u['unpaid']], [0x17, 'u8', u['alive']], [0x18, 'u8', u['side']],
                  [0x19, 'u8', u['column'] & 0xff], [0x1a, 'u8', u['row'] & 0xff],
                  [0x1b, 'u8', u['column'] & 0xff], [0x1c, 'u8', u['row'] & 0xff], [0x1d, 'u8', u['heading']],
                  [0x1e, 'u16', u['damage'] & 0xffff], [0x20, 'u8', u['move']], [0x21, 'u8', u['fire']],
                  [0x22, 'u8', u['failed']], [0x24, 'ptr', {'record': 'sp%d' % k}]]
        records['sp%d' % k] = {'size': 0x30, 'fields': [[0x2c, 'u16', random.choice([0, 0, 1])]]}   # sprite: + 0x2c read by 0x42d7ae
        if k + 1 < len(units):
            fields.append([0x30, 'ptr', {'record': names[k + 1]}])
        if u.get('target') is not None and units:
            fields.append([0x28, 'ptr', {'record': names[u['target'] % len(units)]}])
        if u['type'] in DEFENSE:
            fname = 'f%d' % k
            fields.append([0x0, 'ptr', {'record': fname}])
            records[fname] = {'size': BUILDING_RECORD_SIZE, 'fields': [
                [0x4, 'i8', random.choice([8, 9, 10, random.randrange(1, 35)])], [0x7, 'i8', random.randrange(36)],
                [0x14, 'u16', random.choice([0, 100, 0xfff0, random.randrange(0x10000)])]]}
        elif u['type'] != 22:
            mname = 'm%d' % k
            fields.append([0x0, 'ptr', {'record': mname}])
            mfields = [[0x0, 'u16', random.randrange(1, 400)], [0x6, 'i8', u['type']], [0x8, 'u8', u['side_start']],
                       [0x28, 'u16', u['map_experience']], [0x2c, 'u16', u['damage_start'] & 0xffff],
                       [0x38, 'u32', random.getrandbits(32)], [0x3c, 'ptr', {'record': 'territory'}]]
            if u['special']:
                mfields.append(SPECIAL_NAME)
            came_from = random.randrange(1, 60)
            t = u32(TERRITORIES + came_from * TERRITORY_SIZE)
            mfields.append([0x40, 'u32', t])
            came_owner = u['side'] if u['came_from_owner'] is None else u['came_from_owner']
            g += [[t + 0x20, 'u8', came_owner & 0xff], [t + 0x21, 'u8', random.choice([1, 2])],
                  [t + 0x662 + (u['side_start'] & 0xff) * 2, 'i16', random.choice([1, 2, 100])]]
            if u['retreat'] != -1:
                r = u32(TERRITORIES + u['retreat'] * TERRITORY_SIZE)
                g += [[r + 0x20, 'u8', random.choice([u['side_start'], u['side_start'], 0])], [r + 0x21, 'u8', random.choice([1, 2])],
                      [r + 0x662 + (u['side_start'] & 0xff) * 2, 'i16', random.choice([1, 2, 1000])]]
            records[mname] = {'size': MAP_UNIT_SIZE, 'fields': mfields}
            lists[0x76 if u['side_start'] == defending else 0x7a].append(mname)
        records[name] = {'size': BATTLE_UNIT_SIZE, 'fields': fields}
        if 0 <= u['column'] < 27 and 0 <= u['row'] < 18:
            used_cells[(u['column'], u['row'])] = used_cells.get((u['column'], u['row']), 0) | 1
        if u['alive'] and u['type'] not in DEFENSE:
            if u['side'] == attacking:
                attackers += 1
            else:
                defenders += 1
    for head, members in lists.items():
        for k, mname in enumerate(members):
            if k == 0:
                records['territory']['fields'].append([head, 'ptr', {'record': mname}])
            else:
                records[mname]['fields'].append([0x58, 'ptr', {'record': members[k - 1]}])
            if k + 1 < len(members):
                records[mname]['fields'].append([0x54, 'ptr', {'record': members[k + 1]}])
    if names:
        records['battle']['fields'].append([0x58, 'ptr', {'record': names[0]}])
    for k, (bt, left, top, hit, hp) in enumerate(buildings):
        brec = 'br%d' % k
        fields = [[0x0, 'ptr', {'record': brec}], [0x4, 'i16', bt], [0x6, 'u8', left], [0x7, 'u8', top],
                  [0x8, 'u16', hit & 0xffff], [0xe, 'u16', hp & 0xffff]]
        if k + 1 < len(buildings):
            fields.append([0x10, 'ptr', {'record': bnames[k + 1]}])
        records[bnames[k]] = {'size': BATTLE_BUILDING_SIZE, 'fields': fields}
        records[brec] = {'size': BUILDING_RECORD_SIZE, 'fields': [
            [0x4, 'i8', bt], [0x7, 'i8', random.randrange(36)], [0x14, 'u16', random.choice([0, 100, 0xfff0, random.randrange(0x10000)])]]}
        g.append([BUILDING_USED_HEAD, 'ptr', {'record': brec}])
        for dc in range(3):
            for dr in range(3):
                if left + dc < 27 and top + dr < 18:
                    used_cells[(left + dc, top + dr)] = used_cells.get((left + dc, top + dr), 0) | 2
    if bnames:
        records['battle']['fields'].append([0x60, 'ptr', {'record': bnames[0]}])
    for (x, y), value in cells:
        if 0 <= x < 27 and 0 <= y < 18:
            used_cells[(x, y)] = used_cells.get((x, y), 0) | value
    g += [[FIELD + 27 * y + x, 'u8', value] for (x, y), value in sorted(used_cells.items())]
    g += [[ATTACKERS_ALIVE, 'u32', attackers], [DEFENDERS_ALIVE, 'u32', defenders]]
    if races:
        chosen = set()
        for side in sorted({defending & 0xff, attacking & 0xff} | {u['side'] for u in units}):
            race = random.randrange(7)
            chosen.add(race)
            g.append([PLAYER_RACE + side * 0x25e, 'i8', race])
        for race in sorted(chosen):
            for number, base in RACE_ROWS.items():
                if number in (25, 26, 28):
                    value = 0 if random.random() < 0.6 else random.choice([1, 2, 3, 5])
                elif number == 39:
                    value = random.choice([0, 0, 5, -5, 10])
                else:
                    value = random.choice([0, 0, 1, -1, 2])
                g.append([base + race * 2, 'i16', value])
    return {'globals': g, 'records': records}


def random_battle(random, count=None, close=False, **given):
    """A small random battle: count units of the two sides (sometimes a third colony) and 0 to 2 buildings.
    close: the units start in the middle of the field, within range of each other."""
    defending, attacking = random.sample(range(7), 2)
    player_count = random.choice([max(defending, attacking) + 1, 7, 8])
    if random.random() < 0.1:
        defending = player_count                  # the defending player is not a colony
    count = random.randrange(2, 7) if count is None else count
    taken, units = set(), []
    for k in range(count):
        side = attacking if k % 2 else defending
        if random.random() < 0.08:
            side = random.randrange(7)
        while True:
            if close:
                column, row = random.randrange(8, 17) + (2 if side == attacking else 0), random.randrange(6, 12)
            elif side == attacking:
                column, row = random.randrange(12, 27), random.randrange(18)
            else:
                column, row = random.randrange(0, 15), random.randrange(18)
            if (column, row) not in taken:
                break
        taken.add((column, row))
        u = unit_spec(random, side, column, row)
        if random.random() < 0.1:
            u['side'] = random.choice([defending, attacking])            # Mind Controlled before
        if u['type'] in (1, 5) and random.random() < 0.3:
            u['special'] = True
            u['came_from_owner'] = random.choice([None, None, 6])
        if random.random() < 0.2:
            u['target'] = random.randrange(count)
        units.append(u)
    buildings = [(random.choice([4, 8, 13, random.randrange(1, 35)]), random.randrange(0, 12), random.randrange(0, 15),
                  random.choice([0, 0, 5, random.randrange(40)]), random.choice([10, 20, random.randrange(1, 60)]))
                 for _ in range(random.choice([0, 0, 1, 2]))]
    cells = [((random.randrange(27), random.randrange(18)), random.choice([0x04, 0x10, 0x20, 0x30, 0x40, 0x50, 0x02]))
             for _ in range(random.randrange(6))]
    arguments = dict(defending=defending, attacking=attacking, player_count=player_count, cells=cells,
                     replay=random.choice([0, 0, 0, 1]))
    arguments.update(given)
    return battle_case(random, units, buildings, **arguments)


def cases(random, runs):
    c = battle_case(random, [])
    c['note'] = 'no battle units: only the tick and the end check'
    yield c
    for tick, note in ((748, 'tick 748: the tick makes it 749, the battle goes on'),
                       (749, 'tick 749: the tick makes it 750, attackers leave the field'),
                       (750, 'tick 750: the tick makes it 751, over')):
        c = random_battle(random, tick=tick)
        c['note'] = note
        yield c
    two = [unit_spec(random, 2, 5, 5, kind='ground', alive=1, move=0, fire=0, order=0),
           unit_spec(random, 1, 6, 5, kind='ground', alive=1, move=0, fire=0, order=0)]
    c = battle_case(random, two, tick=100)
    c['note'] = 'two adjacent ground units, both ready to move and fire'
    yield c
    c = battle_case(random, [dict(u, move=255, fire=255) for u in two], tick=100)
    c['note'] = 'countdowns 255: neither acts'
    yield c
    c = battle_case(random, [dict(u, move=1, fire=1) for u in two], tick=100)
    c['note'] = 'countdowns 1: counted down, neither acts'
    yield c
    c = battle_case(random, [dict(u, alive=0) for u in two], tick=100)
    c['note'] = 'both dead'
    yield c
    c = random_battle(random, count=6, replay=1, tick=300)
    c['note'] = 'six units, replay flag set'
    yield c
    c = random_battle(random, end_tick=200, tick=210)
    c['note'] = 'end tick passed'
    yield c
    for _ in range(runs):
        if random.random() < 0.5:
            yield random_battle(random, close=True, tick=random.choice([0, 100, 600, 748, 749]))
            continue
        yield random_battle(random, tick=random.choice([0, 100, 600, 748, 749, 750, random.randrange(760)]),
                            end_tick=random.choice([None, None, None, random.randrange(760)]))
