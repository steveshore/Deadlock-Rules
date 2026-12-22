# Formula of 0x412944 ComputerPlayerUpkeepOfUnfinishedOrSwitchedOffBuildings, from
# rewrite\pseudocode\12_computer_players\0x412944_ComputerPlayerUpkeepOfUnfinishedOrSwitchedOffBuildings.md
# (written in session 180 lot C as a callee of 0x412aa2 ComputerPlayerBudgetAllocate)
# The cases set a few of the 1,000 building records (the others keep the exe's initial value, type 0: not in use)
# and the owners of their world territories.
ADDRESS = 0x412944
KEEP = 20
BUILDINGS, BUILDING_SIZE, BUILDINGS_END = 0x521e3e, 0x114, 0x56545e
TERRITORIES = 0x4f241e
UPKEEP = 0x4979b0                       # i8, building table + 0xc (40 bytes per type)


def formula(m, player):
    upkeep_total = 0                                                         # 0x41294b
    building = BUILDINGS                                                     # 0x41294d
    while building < BUILDINGS_END:                                          # 0x412952, 0x41299b-0x4129a0
        if m.u8(building + 0x4) != 0:                                        # 0x412954-0x412958
            if m.u16(building + 0x14) != 0 or (m.u8(building + 0x2) & 2) == 0 or (m.u8(building + 0x2) & 4) == 0:   # 0x41295a-0x41296b
                owner = m.i8(u32(TERRITORIES + i32(m.i16(building + 0x8) * 0x6ce) + 0x20))   # 0x41296d-0x41297d
                if owner == player:                                          # 0x412981-0x412983
                    upkeep_total = i32(upkeep_total + m.i8(u32(UPKEEP + i32(m.i8(building + 0x4) * 40))))   # 0x412985-0x412994
        building = building + BUILDING_SIZE                                  # 0x412996
    return upkeep_total                                                      # 0x4129a2


def buildings_globals(entries):
    """entries: (index, type, flags, labor, territory number)."""
    g = []
    for index, kind, flags, labor, number in entries:
        base = BUILDINGS + BUILDING_SIZE * index
        g += [[base + 2, 'u8', flags], [base + 4, 'u8', kind & 0xff], [base + 8, 'i16', number], [base + 0x14, 'u16', labor]]
    return g


def case(player, entries, owners):
    g = buildings_globals(entries)
    g += [[TERRITORIES + 0x6ce * n + 0x20, 'i8', o] for n, o in owners.items()]
    return {'arguments': {'player': player}, 'globals': g}


def cases(random, runs):
    owners = {1: 2, 2: 3, 3: 2}
    edges = [
        ([], 'no building in use: 0'),
        ([(0, 6, 6, 0, 1)], 'finished, all materials, switched on: not counted'),
        ([(0, 6, 2, 0, 1)], 'switched off: upkeep 10 of type 6'),
        ([(0, 6, 4, 0, 1)], 'materials missing: counted'),
        ([(0, 6, 6, 5, 1)], 'labor left: counted'),
        ([(0, 6, 2, 0, 2)], 'another owner: not counted'),
        ([(999, 19, 0, 1, 3), (500, 16, 0, 0, 1)], 'the last record 999 and record 500: 40 + 25'),
        ([(7, 4, 0, 0, 1)], 'type 4 has upkeep 0'),
        ([(7, 200, 0, 0, 1)], 'type 200: the table byte beyond the types, sign-extended'),
        ([(7, 6, 0, 0, -1)], 'territory number -1: the record before territory 0'),
    ]
    for entries, note in edges:
        c = case(2, entries, owners)
        c['note'] = note
        yield c
    for _ in range(runs):
        player = random.randrange(7)
        owners = {n: random.choice([player, player, -1, random.randrange(7)]) for n in range(1, 8)}
        entries = [(random.randrange(1000), random.choice([1, 4, 5, 6, 8, 9, 13, 16, 19, 23, 32, random.randrange(1, 35)]),
                    random.choice([6, 2, 4, 0, random.randrange(256)]), random.choice([0, 0, 1, 0xffff]),
                    random.choice(list(owners))) for _ in range(random.randrange(0, 12))]
        yield case(player, entries, owners)
