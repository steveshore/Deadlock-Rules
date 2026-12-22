# Formula of 0x42ed4e BattleWaitingListTakeNextActingUnit, from
# rewrite\pseudocode\09_battles\0x42ed4e_BattleWaitingListTakeNextActingUnit.md
# Its callees 0x423f19 FireDelayOfBattleUnit and 0x423c2d AttackOfBattleUnit run as their own formula files.
ADDRESS = 0x42ed4e
KEEP = 30
UNIT_SIZE = 0x38
BATTLE_SIZE = 0x68
CURRENT_BATTLE = 0x4d10c4
WAITING_LIST = 0x4d10c8
PLAYER_RACE = 0x4ed50e               # i8, player records + 2 race (0x25e-byte records)
RACE_TABLE = 0x4b8600                # i16, working race table: row r at + 14 x r, word per race


def formula(m):
    chosen = 0                                                               # 0x42ed57-0x42ed59
    previous = 0                                                             # 0x42ed5c-0x42ed5e
    chosen_previous = m.u32(WAITING_LIST)                                    # 0x42ed61-0x42ed66
    best_score = 0                                                           # 0x42ed69-0x42ed6b
    highest_experience = 0                                                   # 0x42ed6e
    lowest_damage = 0x4000                                                   # 0x42ed70
    longest_fire_delay = 0                                                   # 0x42ed77-0x42ed79
    highest_attack = 0xffffffff                                              # 0x42ed7c
    unit = m.u32(WAITING_LIST)                                               # 0x42ed83
    while unit != 0:                                                         # 0x42ed89-0x42ed8b, 0x42ee18-0x42ee1a
        score = 0                                                            # 0x42ed91
        if highest_experience < u32(m.i16(unit + 0xa)):                      # 0x42ed93-0x42ed99 unsigned
            score = score + 32                                               # 0x42ed9b
            highest_experience = u32(m.i16(unit + 0xa))                      # 0x42ed9e
        if u32(m.i16(unit + 0x1e)) < lowest_damage:                          # 0x42eda2-0x42eda9 unsigned
            score = score + 16                                               # 0x42edab
            lowest_damage = u32(m.i16(unit + 0x1e))                          # 0x42edae-0x42edb2
        if m.u8(unit + 0x18) == m.i16(m.u32(CURRENT_BATTLE) + 0x6):          # 0x42edb5-0x42edce
            score = score + 8                                                # 0x42edd0
        if u32(m.call(0x423f19, unit, site=0x42edd4)) > longest_fire_delay:  # 0x42edd3-0x42eddc unsigned
            score = score + 4                                                # 0x42edde
            longest_fire_delay = u32(m.call(0x423f19, unit, site=0x42ede2))  # 0x42ede1-0x42ede7
        if u32(m.call(0x423c2d, unit, site=0x42edeb)) > highest_attack:      # 0x42edea-0x42edf3 never true
            score = score + 2                                                # 0x42edf5
            highest_attack = u32(m.call(0x423c2d, unit, site=0x42edf9))      # 0x42edf8-0x42edfe
        if score > best_score:                                               # 0x42ee01-0x42ee04 unsigned
            best_score = score                                               # 0x42ee06
            chosen = unit                                                    # 0x42ee09
            chosen_previous = previous                                       # 0x42ee0c-0x42ee0f
        previous = unit                                                      # 0x42ee12
        unit = m.u32(unit + 0x34)                                            # 0x42ee15
    if chosen != 0:                                                          # 0x42ee20-0x42ee24
        if chosen == m.u32(WAITING_LIST):                                    # 0x42ee26-0x42ee2f
            m.set_u32(WAITING_LIST, m.u32(m.u32(WAITING_LIST) + 0x34))       # 0x42ee31-0x42ee3e
        else:
            m.set_u32(chosen_previous + 0x34, m.u32(chosen + 0x34))          # 0x42ee40-0x42ee49
    return chosen                                                            # 0x42ee4c


def case(random, defending, units, races=None, rows=None, tail=0):
    """units: [dict(type, experience, damage, side, order, unpaid, target)] in waiting-list order;
    target is the index of another unit or None. races: {owner: race}; rows: {(row, race): value}.
    tail: a value left in the last unit's + 0x34 when it is not 0 is a record name."""
    records = {'battle': {'size': BATTLE_SIZE, 'fields': [[0x6, 'i16', defending]]}}
    for k, u in enumerate(units):
        fields = [[0x4, 'u32', u['type']], [0x9, 'u8', u.get('order', 0)], [0xa, 'i16', u['experience']],
                  [0x16, 'u8', u.get('unpaid', 0)], [0x18, 'u8', u['side']], [0x1e, 'i16', u['damage']],
                  [0x34, 'ptr', {'record': 'u%d' % (k + 1)} if k + 1 < len(units) else tail]]
        if u.get('target') is not None:
            fields.append([0x28, 'ptr', {'record': 'u%d' % u['target']}])
        records['u%d' % k] = {'size': UNIT_SIZE, 'fields': fields}
    g = [[CURRENT_BATTLE, 'ptr', {'record': 'battle'}],
         [WAITING_LIST, 'ptr', {'record': 'u0'} if units else 0]]
    for owner, race in (races or {}).items():
        g.append([PLAYER_RACE + owner * 0x25e, 'i8', race])
    for (row, race), value in (rows or {}).items():
        g.append([u32(RACE_TABLE + row * 14 + race * 2), 'i16', value])
    return {'records': records, 'globals': g}


def unit(unit_type=1, experience=0, damage=0, side=1, **more):
    u = {'type': unit_type, 'experience': experience, 'damage': damage, 'side': side}
    u.update(more)
    return u


def random_unit(random, n, owners):
    return unit(random.randrange(25), random.choice([0, random.randrange(0, 600), sx16(random.getrandbits(16))]),
                random.choice([0, random.randrange(0, 40), 0x3fff, 0x4000, sx16(random.getrandbits(16))]),
                random.choice(owners), order=random.choice([0, 0, 1, 2]),
                unpaid=random.choice([0, 0, 0xff]),
                target=random.randrange(n) if random.random() < 0.3 else None)


def cases(random, runs):
    c = case(random, 0, [])
    c['note'] = 'empty waiting list'
    yield c
    c = case(random, 0, [unit(0, 0, 0x4000, 1)])
    c['note'] = 'one unit that scores 0 (experience 0, damage 0x4000, attacker, fire delay of type 0): not taken'
    yield c
    c = case(random, 0, [unit(0, 0, -1, 1), unit(0, -5, 0x4000, 1)])
    c['note'] = 'damage -1 is not below 0x4000 unsigned; experience -5 is above everything unsigned'
    yield c
    c = case(random, 1, [unit(1, 10, 5, 1)])
    c['note'] = 'one defending unit: taken, list becomes empty'
    yield c
    c = case(random, 0, [unit(1, 10, 5, 1), unit(1, 10, 5, 1), unit(1, 10, 5, 1)])
    c['note'] = 'three equal units: the first is taken (ties keep the earlier unit)'
    yield c
    c = case(random, 0, [unit(1, 10, 5, 1), unit(1, 20, 5, 1), unit(1, 5, 50, 1)])
    c['note'] = 'the second has more experience: taken from the middle'
    yield c
    c = case(random, 0, [unit(1, 10, 5, 1), unit(1, 5, 50, 1), unit(1, 500, 0, 0)])
    c['note'] = 'the last scores highest: taken from the end'
    yield c
    c = case(random, 3, [unit(t, 50, 3, 3) for t in range(25)][:8])
    c['note'] = 'unit types 0 to 7, the exe\'s fire delays'
    yield c
    c = case(random, 3, [unit(t, 50, 3, 3) for t in range(8, 25)])
    c['note'] = 'unit types 8 to 24, the exe\'s fire delays'
    yield c
    c = case(random, 0, [unit(1, 0, 0x4000, 1), unit(15, 0, 0x4000, 1, target=0), unit(16, 0, 0x4000, 1)],
             {1: 2}, {(25, 2): 3, (26, 2): 0})
    c['note'] = 'a Command Corps under Mind Blast: doubled fire delay'
    yield c
    for defending, side in ((-1, 255), (255, 255), (0x100, 0)):
        c = case(random, defending, [unit(0, 0, 0x4000, 2), unit(0, 0, 0x4000, side)])
        c['note'] = 'defending player %d, side %d' % (defending, side)
        yield c
    for _ in range(runs):
        n = random.randrange(0, 7)
        owners = list(range(8))
        defending = random.choice([random.randrange(8), sx16(random.getrandbits(16))])
        units = [random_unit(random, n, owners) for _ in range(n)]
        races = {o: random.randrange(7) for o in owners if random.random() < 0.7}
        rows = {(row, race): random.choice([0, random.randrange(1, 10), sx16(random.getrandbits(16))])
                for row in (23, 25, 26, 27, 28) for race in range(7) if random.random() < 0.2}
        yield case(random, defending, units, races, rows)
