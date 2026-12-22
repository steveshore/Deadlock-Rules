# Formula of 0x428b39 BuildingRecordFree, from
# rewrite\pseudocode\06_buildings\0x428b39_BuildingRecordFree.md
# (written in session 175 lot P as a callee of 0x428c4a and the battle routines)
# Stubbed on both sides: DebugLogMessageWrite 0x430287 (the usual boundary stub), answer 0.
# The C runtime memory fill 0x45f34c runs as the exe's code and as its formula file.
ADDRESS = 0x428b39
KEEP = 30
STUBS = {0x430287: 0}
USED_HEAD = 0x4bf918
FREE_HEAD = 0x4bf914
BUILDING_SIZE = 0x114


def formula(m, building):
    free_head = FREE_HEAD                                                    # 0x428b41
    record = m.u32(USED_HEAD)                                                # 0x428b46
    while record != 0:                                                       # 0x428b4b-0x428b4d, 0x428bd2-0x428bd4
        if building == record:                                               # 0x428b53-0x428b55
            if m.u32(building + 0x110) != 0:                                 # 0x428b57-0x428b5e
                m.set_u32(m.u32(building + 0x110) + 0x10c, m.u32(building + 0x10c))   # 0x428b60-0x428b6c
            if m.u32(building + 0x10c) != 0:                                 # 0x428b72-0x428b79
                m.set_u32(m.u32(building + 0x10c) + 0x110, m.u32(building + 0x110))   # 0x428b7b-0x428b87
            if building == m.u32(USED_HEAD):                                 # 0x428b8d-0x428b93
                m.set_u32(USED_HEAD, m.u32(building + 0x10c))                # 0x428b95-0x428b9b
            m.call(0x45f34c, building, 0, 0x114, site=0x428ba8)              # memset 0x428ba0-0x428bad
            m.set_u32(building + 0x10c, m.u32(free_head))                    # 0x428bb0-0x428bb2
            m.set_u32(building + 0x110, 0)                                   # 0x428bb8-0x428bba
            m.set_u32(m.u32(free_head) + 0x110, building)                    # 0x428bc0-0x428bc2
            m.set_u32(free_head, building)                                   # 0x428bc8
            return None                                                      # 0x428bca
        record = m.u32(record + 0x10c)                                       # 0x428bcc
    m.call(0x430287, 0x4784b8, site=0x428bdf)                                # DebugLogMessageWrite 0x428bda-0x428bdf
    return None


def case(random, used, free, which, junk=True, empty_free=False):
    """used: number of records in use; free: number of free records; which: index of the building in the used
    list, or None for an outsider record not in the list."""
    records = {}
    names = ['used%d' % k for k in range(used)]
    for k, name in enumerate(names):
        fields = []
        if k + 1 < used:
            fields.append([0x10c, 'ptr', {'record': names[k + 1]}])
        if k > 0:
            fields.append([0x110, 'ptr', {'record': names[k - 1]}])
        if junk:
            fields += [[0x0, 'u32', random.getrandbits(32)], [0x4, 'u8', random.getrandbits(8)],
                       [0x80, 'u32', random.getrandbits(32)], [0x108, 'u32', random.getrandbits(32)]]
        records[name] = {'size': BUILDING_SIZE, 'fields': fields}
    fnames = ['free%d' % k for k in range(free)]
    for k, name in enumerate(fnames):
        fields = [[0x110, 'u32', 0]]
        if k + 1 < free:
            fields.append([0x10c, 'ptr', {'record': fnames[k + 1]}])
        records[name] = {'size': BUILDING_SIZE, 'fields': fields}
    if which is None:
        records['outsider'] = {'size': BUILDING_SIZE, 'fields': [[0x10c, 'u32', random.getrandbits(32)],
                                                                 [0x110, 'u32', random.getrandbits(32)],
                                                                 [0x20, 'u32', random.getrandbits(32)]]}
        target = 'outsider'
    else:
        target = names[which]
    globals_ = [[USED_HEAD, 'ptr', {'record': names[0]} if names else 0]]
    if empty_free:
        globals_.append([FREE_HEAD, 'u32', 0])
    else:
        globals_.append([FREE_HEAD, 'ptr', {'record': fnames[0]}])
    return {'arguments': {'building': {'record': target}}, 'globals': globals_, 'records': records}


def cases(random, runs):
    for used, which, note in ((1, 0, 'the only record in use'), (3, 0, 'the head of three'),
                              (3, 1, 'the middle of three'), (3, 2, 'the tail of three'),
                              (0, None, 'the list in use is empty: DEBUG.TXT line'),
                              (3, None, 'a record not in the list in use: DEBUG.TXT line')):
        for free in (1, 2):
            c = case(random, used, free, which)
            c['note'] = '%s, %d free records' % (note, free)
            yield c
    # the free list is never empty (spec G12); an empty one makes the exe fault on the write to 0 + 0x110,
    # which the model memory cannot show (it faults on reads only), so no case has it
    for _ in range(runs):
        used = random.randrange(0, 6)
        which = random.randrange(used) if used and random.random() < 0.85 else None
        yield case(random, used, random.randrange(1, 4), which, junk=random.random() < 0.7)
