# Formula of 0x42c62a BattleMilitiaPlaceAroundBuilding, from
# rewrite\pseudocode\09_battles\0x42c62a_BattleMilitiaPlaceAroundBuilding.md
# No stubs reached: BattleUnitAddFromMapUnit 0x42bcbc (with everything it runs for a Militia: 0x422ff1, 0x423d6c,
# 0x4240f3, 0x424132, 0x42bb67, 0x423eab, 0x423f19, 0x42408a, 0x42402a) and the C runtime memory fill 0x45f34c run as
# the exe's own code and as their formula files. TerritoryHasRoomForUnitType 0x422521 is in STUBS for the callee
# files, but a Militia never reaches it (0x42bb67 answers -1 for type 22 first).
# The Militia template is a local at ebp - 0x78: the harness enters with esp = 0x0FEFF000 (STACK_ENTRY), so ebp is
# 0x0FEFEFFC and the template 0x0FEFEF84. The formula writes it in the model at that address; BattleUnitAddFromMapUnit
# stores that address in each Militia's + 0, so the address itself is compared, and the template's final bytes on
# the stack are compared as well.
ADDRESS = 0x42c62a
KEEP = 20
TERRITORIES = 0x4f241e
TERRITORY_SIZE = 0x6ce


def room_answer(a):
    n = (a[0] - TERRITORIES) // TERRITORY_SIZE
    return (0, 1, 1, a[0])[(n + a[1]) % 4]


STUBS = {0x422521: room_answer}
STACK_ENTRY = 0x0FE00000 + 0x100000 - 0x1000
TEMPLATE = STACK_ENTRY - 4 - 0x78
BATTLE = 0x4d10c4               # ptr, current battle record
FIELD = 0x4d10cc                # u8, battle field cells (27 x 18)
POOL_INDEX = 0x4cb594
POOL_LIMIT = 0x4cb598
ATTACKERS_ALIVE = 0x4bfdcc
DEFENDERS_ALIVE = 0x4bfdd0
PLAYER_FLAGS = 0x4ed515
PLAYER_RACE = 0x4ed50e


def place(m, militia, column, row):
    if militia != 0:
        m.set_u8(militia + 0x1b, column & 0xff)
        m.set_u8(militia + 0xc, column & 0xff)
        m.set_u8(militia + 0x19, column & 0xff)
        m.set_u8(militia + 0x1c, row & 0xff)
        m.set_u8(militia + 0xd, row & 0xff)
        m.set_u8(militia + 0x1a, row & 0xff)
        cell = u32(FIELD + row * 27 + column)
        m.set_u8(cell, m.u8(cell) | 1)


def formula(m, entry):
    template = TEMPLATE
    m.call(0x45f34c, template, 0, 0x5c, site=0x42c63e)                      # 0x42c636-0x42c643
    m.set_u8(template + 0x8, m.u8(m.u32(BATTLE) + 0x6))                      # 0x42c646-0x42c64e
    m.set_u8(template + 0x6, 22)                                             # 0x42c651
    m.set_u8(template + 0x24, 3)                                             # 0x42c655
    m.set_u8(template + 0x26, 100)                                           # 0x42c659
    m.set_u16(template + 0x28, 0)                                            # 0x42c65d
    m.set_u16(template + 0x2c, 0)                                            # 0x42c663
    militia_left = 0                                                         # 0x42c669-0x42c66b
    if entry != 0:                                                           # 0x42c66e-0x42c670
        column = m.u8(entry + 0x6)                                           # 0x42c672
        row = m.u8(entry + 0x7)                                              # 0x42c676-0x42c678
        militia_left = m.i8(m.u32(entry) + 0x18)                             # 0x42c67b-0x42c681
    if militia_left == 0:                                                    # 0x42c684-0x42c688
        return None
    if (m.u8(u32(FIELD + row * 27 + column)) & 1) == 0:                      # 0x42c68e-0x42c69d
        militia = m.call(0x42bcbc, template, site=0x42c6a3)                  # 0x42c69f-0x42c6a3
        place(m, militia, column, row)                                       # 0x42c6a8-0x42c6cf
        militia_left = militia_left - 1                                      # 0x42c6d3
        if militia_left == 0:                                                # 0x42c6d6
            return None
    run_limit = 36                                                           # 0x42c6dc
    run_length = 1                                                           # 0x42c6e3
    while run_length < run_limit:                                            # 0x42c6ea-0x42c6f0, 0x42c80d-0x42c813
        step = -1                                                            # 0x42c6f6
        if (run_length & 0xff & 1) == 0:                                     # 0x42c6f9-0x42c6ff
            step = step + 2
        if column < 0 or column >= 18:                                       # 0x42c702-0x42c709
            row = i32(row + run_length * step)                               # 0x42c77f-0x42c784
        else:
            row_steps_left = run_length                                      # 0x42c70b-0x42c70e
            while row_steps_left > 0:                                        # 0x42c711-0x42c715, 0x42c777-0x42c77d
                row = row + step                                             # 0x42c717
                if 0 <= row < 18 and (m.u8(u32(FIELD + row * 27 + column)) & 1) == 0:   # 0x42c719-0x42c731
                    militia = m.call(0x42bcbc, template, site=0x42c737)      # 0x42c733-0x42c737
                    place(m, militia, column, row)                           # 0x42c73c-0x42c767
                    militia_left = militia_left - 1                          # 0x42c76b
                    if militia_left == 0:                                    # 0x42c76e
                        return None
                row_steps_left = row_steps_left - 1                          # 0x42c774
        if row < 0 or row >= 18:                                             # 0x42c786-0x42c78d
            column = i32(column + run_length * step)                         # 0x42c803-0x42c808
        else:
            column_steps_left = run_length                                   # 0x42c78f-0x42c792
            while column_steps_left > 0:                                     # 0x42c795-0x42c799, 0x42c7fb-0x42c801
                column = column + step                                       # 0x42c79b
                if 0 <= column < 18 and (m.u8(u32(FIELD + row * 27 + column)) & 1) == 0:   # 0x42c79d-0x42c7b5
                    militia = m.call(0x42bcbc, template, site=0x42c7bb)      # 0x42c7b7-0x42c7bb
                    place(m, militia, column, row)                           # 0x42c7c0-0x42c7eb
                    militia_left = militia_left - 1                          # 0x42c7ef
                    if militia_left == 0:                                    # 0x42c7f2
                        return None
                column_steps_left = column_steps_left - 1                    # 0x42c7f8
        run_length = run_length + 1                                          # 0x42c80a
    if column >= 18:                                                         # 0x42c819-0x42c81c
        return None
    if run_limit <= 0:                                                       # 0x42c81e-0x42c822
        return None
    while True:
        row = row - 1                                                        # 0x42c824
        if 0 <= row < 18 and (m.u8(u32(FIELD + row * 27 + column)) & 1) == 0:   # 0x42c825-0x42c83d
            militia = m.call(0x42bcbc, template, site=0x42c843)              # 0x42c83f-0x42c843
            place(m, militia, column, row)                                   # 0x42c848-0x42c86f
            militia_left = militia_left - 1                                  # 0x42c873
            if militia_left == 0:                                            # 0x42c876
                return None
        run_limit = run_limit - 1                                            # 0x42c878
        if not run_limit > 0:                                                # 0x42c878-0x42c87f
            break
    return None                                                              # 0x42c881-0x42c887


def case(random, people, column, row, defending=3, attacking=2, taken=(), index=None, limit=839, entry=True,
         last=False):
    records = {'battle': {'size': 0x68, 'fields': [[0x6, 'i16', defending], [0x8, 'i16', attacking],
                                                   [0xa, 'u8', random.randrange(256)]]}}
    if last:
        records['last'] = {'size': 0x38, 'fields': []}
        records['battle']['fields'].append([0x5c, 'ptr', {'record': 'last'}])
    owner = defending & 0xff
    g = [[BATTLE, 'ptr', {'record': 'battle'}],
         [POOL_INDEX, 'u32', random.randrange(0, 400) if index is None else index], [POOL_LIMIT, 'u32', limit],
         [ATTACKERS_ALIVE, 'u32', random.randrange(60)], [DEFENDERS_ALIVE, 'u32', random.randrange(60)]]
    if owner < 8:
        g += [[PLAYER_FLAGS + owner * 0x25e, 'u8', random.randrange(256)],
              [PLAYER_RACE + owner * 0x25e, 'i8', random.randrange(7)]]
    for c, r in sorted(set(taken)):
        g.append([FIELD + r * 27 + c, 'u8', random.choice([1, 3, 0x61])])
    if entry:
        records['building'] = {'size': 0x40, 'fields': [[0x18, 'i8', people]]}
        records['entry'] = {'size': 0x14, 'fields': [[0x0, 'ptr', {'record': 'building'}], [0x6, 'u8', column],
                                                     [0x7, 'u8', row]]}
        argument = {'record': 'entry'}
    else:
        argument = 0
    return {'arguments': {'entry': argument}, 'globals': g, 'records': records}


def around(column, row, radius):
    return [(c, r) for c in range(max(0, column - radius), min(18, column + radius + 1))
            for r in range(max(0, row - radius), min(18, row + radius + 1))]


def cases(random, runs):
    c = case(random, 5, 5, 5, entry=False)
    c['note'] = 'no entry (argument 0): nothing'
    yield c
    c = case(random, 0, 5, 5)
    c['note'] = 'no people: nothing'
    yield c
    for people in (1, 2, 3, 9, 10, 25):
        c = case(random, people, 8, 8, last=True)
        c['note'] = '%d people in the middle of a free field' % people
        yield c
    c = case(random, 3, 8, 8, taken=[(8, 8)])
    c['note'] = 'building cell taken: first Militia goes up the rows'
    yield c
    c = case(random, 6, 8, 8, taken=around(8, 8, 1))
    c['note'] = 'ring of 1 around the building taken'
    yield c
    for column, row in ((0, 0), (17, 17), (0, 17), (17, 0), (12, 3)):
        c = case(random, 12, column, row)
        c['note'] = 'building at column %d row %d: spiral leaves the field' % (column, row)
        yield c
    for column, row in ((18, 5), (20, 0), (26, 17)):
        c = case(random, 4, column, row)
        c['note'] = 'building column %d, row %d: off the 18 columns, the first Militia still on its cell' % (column, row)
        yield c
    for index, note in ((839, 'pool full: no unit added, every free cell still counts'),
                        (837, 'pool fills after two'), (838, 'pool fills after one')):
        c = case(random, 5, 6, 6, index=index)
        c['note'] = note
        yield c
    c = case(random, -1, 9, 9, index=500, taken=[(random.randrange(18), random.randrange(18)) for _ in range(40)])
    c['note'] = 'people -1: never reaches 0, the whole field is filled (324 cells less those taken)'
    yield c
    c = case(random, 127, 2, 15)
    c['note'] = '127 people: more than fit'
    yield c
    c = case(random, 4, 7, 7, defending=0x105, attacking=5)
    c['note'] = 'defending 0x105: owner byte 5, also the attacking player'
    yield c
    for _ in range(runs):
        column = random.choice([random.randrange(18), random.randrange(18), random.randrange(27)])
        row = random.randrange(18)
        taken = [(random.randrange(18), random.randrange(18)) for _ in range(random.randrange(0, 30))]
        if random.random() < 0.3:
            taken += around(column, row, random.randrange(1, 3))
        people = random.choice([random.randrange(1, 12), random.randrange(1, 40), random.randrange(-3, 3)])
        defending = random.randrange(7)
        yield case(random, people, column, row, defending=defending,
                   attacking=random.choice([random.randrange(7), defending]), taken=taken,
                   index=random.choice([None, None, random.randrange(825, 840)]), last=random.random() < 0.5)
