# Formula of 0x43c515 ResourceBonusSquareRemove, from
# rewrite\pseudocode\10_missions_events\0x43c515_ResourceBonusSquareRemove.md
ADDRESS = 0x43c515
KEEP = 40
TERRITORY_SIZE = 0x142 + 36 * 32        # enough of the territory record to hold its 36 square records


def formula(m, territory, resource):
    start = m.call(0x440678, 36, 0x47f3ae, site=0x43c523)            # RandomBelowLimit(36, "RemoveB") 0x43c51c-0x43c528
    square = start                                                   # 0x43c52a
    while True:
        if m.i8(territory + 0x144 + square * 32) == resource:        # 0x43c52c-0x43c53c
            m.set_u8(territory + 0x144 + square * 32, 0)             # 0x43c53e-0x43c541
            return 1                                                 # 0x43c549-0x43c54e
        square = square + 1                                          # 0x43c550
        if square >= 36:                                             # 0x43c551-0x43c556
            square = 0
        if not start != square:                                      # 0x43c558-0x43c55a
            break
    return 0                                                         # 0x43c55c


def case(random, resource, bonuses):
    fields = [[0x144, 'u8', [b & 0xff for b in bonuses], 32]]          # one value per 32-byte square record
    fields.append([0x142, 'u16', [random.getrandbits(16) for _ in range(36)], 32])     # square kinds (not read)
    return {'arguments': {'territory': {'record': 'territory'}, 'resource': resource},
            'records': {'territory': {'size': TERRITORY_SIZE, 'fields': fields}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for resource in (1, 2, 3, 4, 6):
        c = case(random, resource, [0] * 36)
        c['note'] = 'resource %d: no square has a bonus' % resource
        yield c
        c = case(random, resource, [resource] * 36)
        c['note'] = 'resource %d: every square has it' % resource
        yield c
        c = case(random, resource, [0] * 35 + [resource])
        c['note'] = 'resource %d: only square 35 has it' % resource
        yield c
        c = case(random, resource, [resource] + [0] * 35)
        c['note'] = 'resource %d: only square 0 has it' % resource
        yield c
    for resource, byte in ((0, 0), (-1, 0xff), (255, 0xff), (-128, 0x80), (128, 0x80), (5, 5), (0x105, 5)):
        c = case(random, resource, [random.choice([0, 1, 2, byte]) for _ in range(36)])
        c['note'] = 'resource argument %d, some squares hold the byte 0x%02x' % (resource, byte)
        yield c
    for _ in range(runs):
        resource = random.choice([1, 2, 3, 4, 6, 1, 2, 3, 4, 6, 0, -1, random.randrange(-128, 128)])
        density = random.choice([0.0, 0.03, 0.1, 0.5])
        yield case(random, resource, [resource if random.random() < density else random.choice([0, 0, 1, 2, 3, 4, 6, random.getrandbits(8)])
                                      for _ in range(36)])
