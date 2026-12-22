# Formula of 0x44ffac ComputerTaskForceAttackMoreUnitsRequest, from
# rewrite\pseudocode\12_computer_players\0x44ffac_ComputerTaskForceAttackMoreUnitsRequest.md
# The memset 0x45f34c of the local class counts only writes the stack: the formula starts them at 0.
# The cases keep every class (unit + 7 and wanted classes) in 0 to 10: the counts have 11 entries, and a
# class of 11 would add to the local at ebp - 4 (the result), further ones to the frame.
ADDRESS = 0x44ffac
KEEP = 24


def formula(m, task_force, shortfall):
    added = 0                                                                # 0x44ffb8-0x44ffba
    empty_slot = -1                                                          # 0x44ffbd
    slots_used = 0                                                           # 0x44ffc0
    class_counts = [0] * 11                                                  # 0x44ffc2-0x44ffcf memset
    slot = 0                                                                 # 0x44ffd2
    while True:
        word = m.i16(task_force + 0x24 + slot * 2)
        if word > 0:                                                         # 0x44ffd4-0x44ffda
            slots_used = slots_used + 1                                      # 0x44ffdc
            unit_class = m.i8(m.u32(task_force + 0x44 + slot * 4) + 7)       # 0x44ffdd-0x44ffe1
            class_counts[unit_class] = class_counts[unit_class] + 1          # 0x44ffe5-0x44ffe9
        elif word < 0:                                                       # 0x44ffeb-0x44fff1
            slots_used = slots_used + 1                                      # 0x44fff3
            unit_class = 0 - word                                            # 0x44fff4-0x44fff9
            class_counts[unit_class] = class_counts[unit_class] + 1          # 0x44fffb-0x44ffff
        elif empty_slot == -1:                                               # 0x450001-0x450006
            empty_slot = slot
        slot = slot + 1                                                      # 0x450008
        if not slot < 16:                                                    # 0x450009-0x45000c
            break
    if slots_used == 4 and empty_slot != -1 and m.u32(task_force + 0) != 9:  # 0x45000e-0x45001b
        m.set_u16(task_force + 0x24 + empty_slot * 2, (-6) & 0xffff)         # 0x45001d
        added = 1                                                            # 0x450024-0x45002b
    elif slots_used < 12 and empty_slot != -1:                               # 0x45002d-0x450035
        if m.u32(task_force + 0) == 9:                                       # 0x450037-0x45003a
            wanted_class = 7                                                 # 0x45003c-0x450041
        elif class_counts[2] * 2 >= class_counts[1]:                         # 0x450043-0x45004b
            wanted_class = 1                                                 # 0x45004d-0x450052
        else:
            wanted_class = 2                                                 # 0x450054
        m.set_u16(task_force + 0x24 + empty_slot * 2, (0 - wanted_class) & 0xffff)   # 0x450059-0x45005c
        added = 1                                                            # 0x450061-0x450068
    elif slots_used > 12:                                                    # 0x45006a-0x45006d
        to_drop = slots_used - 12                                            # 0x45006f
        slot = 0                                                             # 0x450072-0x450074
        while slot < 16 and to_drop > 0:                                     # 0x450087-0x45008e (tested first)
            if m.i16(task_force + 0x24 + slot * 2) < 0:                      # 0x450076-0x45007c
                m.set_u16(task_force + 0x24 + slot * 2, 0)                   # 0x45007e
                to_drop = to_drop - 1                                        # 0x450085
            slot = slot + 1                                                  # 0x450086
    return added                                                             # 0x450090


def make_case(random, kind, members, shortfall=0):
    """members: [(slot, word, unit class for a word above 0)]"""
    fields = [[0x0, 'u32', kind]]
    records = {}
    for slot, word, unit_class in members:
        fields.append([0x24 + 2 * slot, 'i16', word])
        if word > 0:
            name = 'unit%d' % slot
            records[name] = {'size': 0x5c, 'fields': [[0x7, 'i8', unit_class]]}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    return {'arguments': {'task_force': {'record': 'task_force'}, 'shortfall': shortfall},
            'records': dict([('task_force', {'size': 0x84, 'fields': fields})] + list(records.items()))}


def members_of(random, used, empty_first=False):
    slots = list(range(16))
    random.shuffle(slots)
    out = []
    for s in slots[:used]:
        if random.random() < 0.5:
            out.append((s, random.randrange(1, 400), random.randrange(11)))
        else:
            out.append((s, -random.randrange(1, 11), None))
    return out


def cases(random, runs):
    c = make_case(random, 3, [])
    c['note'] = 'an empty Attack task force: wants infantry in slot 0'
    yield c
    c = make_case(random, 3, [(0, 5, 1), (1, 6, 1), (2, 7, 1), (3, -2, None)])
    c['note'] = 'four slots used, Attack: a Command Corps (-6) in slot 4'
    yield c
    c = make_case(random, 9, [(0, 5, 7), (1, 6, 7), (2, -7, None), (3, -7, None)])
    c['note'] = 'four slots used, Ghosts: a Scout (-7)'
    yield c
    c = make_case(random, 3, [(0, 5, 1), (1, 6, 1), (2, 7, 1), (3, -1, None), (4, -2, None)])
    c['note'] = 'three infantry and one wanted infantry against one artillery: artillery'
    yield c
    c = make_case(random, 3, [(s, 5, 1) for s in range(11)] + [(11, -2, None)])
    c['note'] = 'twelve slots used: nothing'
    yield c
    c = make_case(random, 3, [(s, -1, None) for s in range(16)])
    c['note'] = 'sixteen wanted slots: the first four dropped'
    yield c
    c = make_case(random, 3, [(s, 5, 2) for s in range(13)] + [(13, -1, None)])
    c['note'] = 'fourteen used, one wanted: it is dropped'
    yield c
    c = make_case(random, 3, [(s, 5, 2) for s in range(16)])
    c['note'] = 'sixteen members, nothing wanted: nothing dropped'
    yield c
    for _ in range(runs):
        yield make_case(random, random.choice([3, 3, 9, 9, random.randrange(15)]),
                        members_of(random, random.choice([random.randrange(17), 4, 11, 12, 13])),
                        shortfall=random.randrange(-1000, 1000))
