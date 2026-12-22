# Formula of 0x447eb7 EventRecordCreateOfType, from
# rewrite\pseudocode\10_missions_events\0x447eb7_EventRecordCreateOfType.md
ADDRESS = 0x447eb7
KEEP = 30
EVENTS = 0x5749a0                       # event records, 50 x 0x1c bytes: + 0 type (0 free), + 4 territory, + 8 count


def formula(m, event_type):
    events = EVENTS                                                  # 0x447ebe
    slot = 0                                                         # 0x447ec3
    while True:
        offset = slot * 7                                            # 0x447ec5-0x447eca
        if m.u32(events + offset * 4) == 0:                          # 0x447ecc-0x447ed0
            m.set_u32(events + offset * 4, event_type)               # 0x447ed9 record + 0 type
            m.set_u32(events + offset * 4 + 8, 0)                    # 0x447ee3-0x447ee5 record + 8 count
            return 1                                                 # 0x447ee9-0x447eee
        slot = slot + 1                                              # 0x447ef0
        if not slot < 50:                                            # 0x447ef1-0x447ef4
            break
    return 0                                                         # 0x447ef6


def case(random, event_type, types, junk=True):
    """types: the + 0 type of each of the 50 records; junk: random + 4 and + 8 words."""
    g = []
    for k, t in enumerate(types):
        g.append([EVENTS + k * 0x1c, 'u32', t])
        if junk:
            g.append([EVENTS + k * 0x1c + 4, 'u32', random.getrandbits(32)])
            g.append([EVENTS + k * 0x1c + 8, 'u32', random.getrandbits(32)])
    return {'arguments': {'event_type': event_type}, 'globals': g, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for event_type in (1, 8):
        c = case(random, event_type, [0] * 50)
        c['note'] = 'type %d, every slot free' % event_type
        yield c
    for first_free in (1, 24, 25, 49):
        c = case(random, 4, [random.randrange(1, 9) for _ in range(first_free)] + [0] * (50 - first_free))
        c['note'] = 'first free slot %d' % first_free
        yield c
    c = case(random, 3, [random.randrange(1, 9) for _ in range(50)])
    c['note'] = 'all 50 slots taken'
    yield c
    c = case(random, 3, [0xffffffff] * 49 + [0])
    c['note'] = 'types 0xffffffff, only slot 49 free'
    yield c
    for event_type in (0, -1, 9, 0x7fffffff):
        c = case(random, event_type, [5, 0] + [1] * 48)
        c['note'] = 'type %d, which the event step never passes' % event_type
        yield c
    for _ in range(runs):
        taken = random.choice([0.0, 0.5, 0.9, 0.98, 1.0])
        types = [random.randrange(1, 9) if random.random() < taken else 0 for _ in range(50)]
        yield case(random, random.randrange(1, 9), types, junk=random.random() < 0.5)
