# Formula of 0x4500ff ComputerTaskForceSoftenForTerritoryRequest, from
# rewrite\pseudocode\12_computer_players\0x4500ff_ComputerTaskForceSoftenForTerritoryRequest.md
# ComputerTaskForceCreate 0x41cec4 (with its slot claim 0x41bf98, ComputerTaskForceEnd 0x41cf43 and the memset
# 0x45f34c) runs as the exe's own code and as its formula file; ComputerTaskForceFill 0x41c2f8 (440 bytes,
# 8 callees) is stubbed on both sides as in the 0x41cec4 file (its call and argument compared).
ADDRESS = 0x4500ff
KEEP = 20
STUBS = {0x41c2f8: None}
TASK_FORCES = 0x4b6904
TERRITORIES = 0x4f241e


def formula(m, player, enemy, territory):
    found = 0                                                                # 0x45010b
    slot = 0                                                                 # 0x45010d
    while True:
        index = slot * 33                                                    # 0x45010f-0x450114
        player_task_forces = u32(TASK_FORCES + player * 0x420)               # 0x450116-0x45011c
        kind = m.u32(u32(player_task_forces + index * 4))
        if kind == 7 or kind == 12:                                          # 0x450123-0x450141
            index = slot * 33                                                # 0x450143-0x450148
            player_destinations = u32(0x4b6914 + player * 0x420)             # 0x45014a-0x450150
            if territory == m.u32(u32(player_destinations + index * 4)):     # 0x450157-0x45015a
                found = u32(TASK_FORCES + player * 0x420 + slot * 0x84)      # 0x45015c-0x45016a
                break                                                        # 0x450170
        slot = slot + 1                                                      # 0x450172
        if not slot < 8:                                                     # 0x450173-0x450176
            break
    if found == 0:                                                           # 0x450178-0x45017a
        m.call(0x41cec4, player, 0, enemy, territory, 7, 90, site=0x450187)  # 0x45017c-0x450187
        return 0                                                             # 0x45018c
    if m.u32(found + 0x1c) == 0:                                             # 0x45018e-0x450192
        return 0
    return found                                                             # 0x450194-0x450196


def territory_address(n):
    return TERRITORIES + n * 0x6ce


def make_case(random, player, enemy, target, slots):
    """slots: [(kind, destination n or None, + 0x1c, weight)] x 8 for the player's task forces."""
    g = []
    for k, (kind, destination, struck, weight) in enumerate(slots):
        base = TASK_FORCES + player * 0x420 + k * 0x84
        g += [[base, 'u32', kind], [base + 0x10, 'u32', territory_address(destination) if destination is not None else 0],
              [base + 0x1c, 'u32', struck], [base + 0xe, 'i16', weight]]
    return {'arguments': {'player': player, 'enemy': enemy, 'territory': territory_address(target)}, 'globals': g}


def cases(random, runs):
    busy = [(3, 5, 0, 95)] * 8
    c = make_case(random, 2, 4, 7, busy)
    c['note'] = 'no Soften or Pummel task force, every slot weighs more than 90: the create claims none'
    yield c
    s = list(busy)
    s[5] = (3, 5, 0, 20)
    c = make_case(random, 2, 4, 7, s)
    c['note'] = 'none found: a Soften task force is made in slot 5 (weight 20)'
    yield c
    s = list(busy)
    s[3] = (7, 7, 1, 50)
    c = make_case(random, 2, 4, 7, s)
    c['note'] = 'a Soften task force on the territory that has struck: returned'
    yield c
    s[3] = (12, 7, 0, 50)
    c = make_case(random, 2, 4, 7, s)
    c['note'] = 'a Pummel task force on the territory with no target yet: 0, nothing made'
    yield c
    s = list(busy)
    s[0], s[7] = (7, 8, 1, 50), (12, 7, 1, 50)
    c = make_case(random, 6, -1, 7, s)
    c['note'] = 'player 6, enemy -1: slot 0 is on another territory, slot 7 is found'
    yield c
    for _ in range(runs):
        target = random.randrange(112)
        slots = [(random.choice([0, 3, 7, 7, 12, 12, random.randrange(15)]),
                  random.choice([None, target, target, random.randrange(112)]),
                  random.choice([0, 1, random.getrandbits(32)]), random.choice([0, 20, 50, 90, 91, 100, random.randrange(-5, 120)]))
                 for _ in range(8)]
        yield make_case(random, random.randrange(7), random.randrange(-1, 7), target, slots)
