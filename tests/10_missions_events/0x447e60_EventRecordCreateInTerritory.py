# Formula of 0x447e60 EventRecordCreateInTerritory, from
# rewrite\pseudocode\10_missions_events\0x447e60_EventRecordCreateInTerritory.md
ADDRESS = 0x447e60
KEEP = 30
EVENTS = 0x5749a0                       # 50 event records of 0x1c bytes: + 0 type, + 4 territory, + 8 length


def formula(m, event_type, territory, length):
    events = EVENTS                                                  # 0x447e6b
    slot = 0                                                         # 0x447e70
    while True:
        offset = slot * 7                                            # 0x447e72-0x447e77
        if m.u32(events + offset * 4) == 0:                          # 0x447e79-0x447e7d
            m.set_u32(events + offset * 4, event_type)               # 0x447e86
            m.set_u32(events + offset * 4 + 8, length)               # 0x447e90-0x447e93
            m.set_u32(events + offset * 4 + 4, territory)            # 0x447e9e
            return 1                                                 # 0x447ea2-0x447ea7
        slot = slot + 1                                              # 0x447ea9
        if not slot < 50:                                            # 0x447eaa-0x447ead
            break
    return 0                                                         # 0x447eaf


def case(random, event_type, length, taken):
    """taken: the slots whose type is not 0"""
    g = [[EVENTS + s * 0x1c, 'u32', random.choice([1, 3, 8, random.getrandbits(32) | 1])] for s in taken]
    return {'arguments': {'event_type': event_type, 'territory': random.getrandbits(32), 'length': length}, 'globals': g}


def cases(random, runs):
    edges = [
        ('all slots free', 3, 2, []),
        ('slot 0 taken', 3, 2, [0]),
        ('slots 0 to 48 taken: the last slot', 1, 2, list(range(49))),
        ('all 50 slots taken: 0', 3, 2, list(range(50))),
        ('slots 0 to 24 taken', 3, 2, list(range(25))),
        ('a gap at slot 7', 3, 2, [s for s in range(20) if s != 7]),
        ('event type 0', 0, 2, []),
        ('type -1 and length -1', -1, -1, [1]),
    ]
    for note, t, length, taken in edges:
        c = case(random, t, length, taken)
        c['note'] = note
        yield c
    for _ in range(runs):
        taken = random.sample(range(50), random.choice([0, random.randrange(0, 10), random.randrange(0, 51)]))
        yield case(random, random.choice([1, 3, random.randrange(0, 9), i32(random.getrandbits(32))]),
                   random.choice([2, random.randrange(0, 10), i32(random.getrandbits(32))]), taken)
