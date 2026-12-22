# Formula of 0x41cf76 ComputerTaskForceMembersMissionSet, from
# rewrite\pseudocode\12_computer_players\0x41cf76_ComputerTaskForceMembersMissionSet.md
# MissionAllowedForUnit 0x455cde (with 0x455cc5 and 0x455c5c) runs as its formula file. SendUnitOrdersAndName
# 0x4463e1 (a send routine) is stubbed on both sides; its calls and arguments are compared.
ADDRESS = 0x41cf76
KEEP = 24
STUBS = {0x4463e1: None}
PLAYER_RACE = 0x4ed50e
ROWS = (0x4b88bc, 0x4b883e, 0x4b88d8, 0x4b88e6, 0x4b88ca, 0x4b88a0)   # race ability rows read by 0x455cde


def formula(m, task_force, mission):
    slot = 0                                                                 # 0x41cf7f
    while True:
        if m.u32(task_force + 0x44 + slot * 4) != 0:                         # 0x41cf81-0x41cf86
            unit = m.u32(task_force + 0x44 + slot * 4)                       # 0x41cf88
            if unit != 0:                                                    # 0x41cf8c-0x41cf8e
                race = m.i8(u32(PLAYER_RACE + m.i16(task_force + 0xa) * 0x25e))   # 0x41cf90-0x41cf9a
                if m.call(0x455cde, unit, mission, race, site=0x41cfa9) != 0:     # 0x41cfa2-0x41cfae
                    m.set_u8(unit + 0x25, mission & 0xff)                    # 0x41cfb0-0x41cfb3
                    m.call(0x4463e1, unit, 0, site=0x41cfb9)                 # 0x41cfb6-0x41cfb9
        slot = slot + 1                                                      # 0x41cfbe
        if not slot < 16:                                                    # 0x41cfbf-0x41cfc2
            break


def make_case(random, player, race, mission, members, rows):
    """members: {slot: (unit type, class)}; rows: ability row value per row for the race."""
    fields = [[0xa, 'i16', player]]
    records = {}
    for slot, (unit_type, unit_class) in members.items():
        name = 'unit%d' % slot
        records[name] = {'size': 0x5c, 'fields': [[0x6, 'i8', unit_type], [0x7, 'i8', unit_class],
                                                  [0x8, 'i8', player], [0xa, 'u8', random.randrange(5)]]}
        fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    g = [[PLAYER_RACE + player * 0x25e, 'i8', race]] + [[r + race * 2, 'u16', v] for r, v in zip(ROWS, rows)]
    return {'arguments': {'task_force': {'record': 'task_force'}, 'mission': mission},
            'records': dict([('task_force', {'size': 0x84, 'fields': fields})] + list(records.items())),
            'globals': g}


def cases(random, runs):
    spies = {0: (23, 7), 1: (23, 7), 15: (1, 1)}
    for mission in (1, 2, 3, 4, 5, 6, 8, 13):
        c = make_case(random, 2, 3, mission, spies, [1] * 6)
        c['note'] = 'mission %d to two spies and an infantry' % mission
        yield c
    c = make_case(random, 2, 3, 3, spies, [0] * 6)
    c['note'] = 'Poison Land with the race rows unset'
    yield c
    c = make_case(random, 4, 1, 2, {}, [1] * 6)
    c['note'] = 'no member'
    yield c
    c = make_case(random, 4, 1, 0x103, spies, [1] * 6)
    c['note'] = 'mission 0x103: passed whole to 0x455cde, the low byte stored'
    yield c
    for _ in range(runs):
        members = {s: (random.choice([23, 23, 1, 24, 15, random.randrange(30)]), random.choice([7, 1, 9, random.randrange(12)]))
                   for s in random.sample(range(16), random.randrange(0, 6))}
        yield make_case(random, random.randrange(7), random.randrange(7),
                        random.choice([0, 1, 2, 3, 4, 5, 6, 8, 13, random.randrange(20)]), members,
                        [random.choice([0, 1]) for _ in range(6)])
