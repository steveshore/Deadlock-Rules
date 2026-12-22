# Formula of 0x42ef3b UnitListNextByUnitNumber, from
# rewrite\pseudocode\09_battles\0x42ef3b_UnitListNextByUnitNumber.md
# Callee of the battle set-up routines (lot B, session 180); no callees of its own.
ADDRESS = 0x42ef3b
KEEP = 30


def formula(m, first, after_number):
    after = i32(after_number)                                          # 0x42ef40
    best_unit = 0                                                      # 0x42ef43
    best_number = -1                                                   # 0x42ef45
    unit = u32(first)                                                  # 0x42ef48
    while unit != 0:                                                   # 0x42ef4b-0x42ef4d, 0x42ef6a-0x42ef6c
        if after < m.u16(unit + 0x0):                                  # 0x42ef4f-0x42ef54 (signed)
            if best_number == -1 or best_number > m.u16(unit + 0x0):   # 0x42ef56-0x42ef60
                best_number = m.u16(unit + 0x0)                        # 0x42ef62
                best_unit = unit                                       # 0x42ef65
        unit = m.u32(unit + 0x54)                                      # 0x42ef67
    if best_unit != 0:                                                 # 0x42ef6e-0x42ef70
        return best_unit                                               # 0x42ef72-0x42ef74
    return 0                                                           # 0x42ef76


def list_case(random, numbers, after):
    records = {}
    for k, n in enumerate(numbers):
        fields = [[0x0, 'u16', n & 0xffff]]
        if k + 1 < len(numbers):
            fields.append([0x54, 'ptr', {'record': 'u%d' % (k + 1)}])
        records['u%d' % k] = {'size': 0x60, 'fields': fields}
    return {'records': records,
            'arguments': {'list': {'record': 'u0'} if numbers else 0, 'after_number': after & 0xffffffff}}


def cases(random, runs):
    edge = [([], -1, 'empty list'),
            ([5], -1, 'one unit, after -1'),
            ([5], 5, 'one unit, after its own number: none'),
            ([5], 4, 'one unit, after one below'),
            ([0], -1, 'unit number 0 after -1'),
            ([0xffff], -1, 'unit number 65535 (unsigned)'),
            ([0xffff, 3], 0xfffe, 'after 65534: 65535'),
            ([7, 3, 9, 3], -1, 'two equal lowest numbers: the first in list order'),
            ([7, 3, 9, 3], 3, 'after 3: 7'),
            ([7, 3, 9, 3], 9, 'after the highest: none'),
            ([7, 3, 9, 3], -2, 'after -2 (any negative): the lowest'),
            ([7, 3, 9, 3], 0x10000, 'after 65536: none'),
            ([7, 3, 9, 3], -0x80000000, 'after the lowest 32-bit number')]
    for numbers, after, note in edge:
        c = list_case(random, numbers, after)
        c['note'] = note
        yield c
    for _ in range(runs):
        count = random.randrange(0, 9)
        numbers = [random.choice([random.randrange(1, 40), random.randrange(0x10000)]) for _ in range(count)]
        after = random.choice([-1, -1, random.choice(numbers) if numbers else 0, random.randrange(-5, 50),
                               random.randrange(0x10000)])
        yield list_case(random, numbers, after)
