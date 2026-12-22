# Formula of 0x440114 HappyAndUnhappyColonistIcons, from
# rewrite\pseudocode\05_colonists\0x440114_HappyAndUnhappyColonistIcons.md
# The two counts go to a record 'out' (+ 0 happy, + 4 unhappy).
ADDRESS = 0x440114
KEEP = 40


def formula(m, territory, happy_out, unhappy_out):
    morale = m.i8(territory + 0x27)                                  # 0x440122
    rounded = quotient(morale + 9, 10)                               # 0x440126-0x44012f
    rounded = i32(rounded + rounded)                                 # 0x440131
    rounded = i32(rounded + rounded * 4)                             # 0x440133
    rest = i32(100 - rounded)                                        # 0x440136-0x44013b
    if rest < 0:                                                     # 0x44013d-0x44013f
        rest = rest + 3                                              # 0x440141
    happy_percent = i32((rest >> 2) + rounded)                       # 0x440144-0x440147
    population = m.i16(territory + 0x30)                             # 0x440149
    product = i32(population * happy_percent)                        # 0x44014d
    happy = quotient(product, 10000)                                 # 0x44014f-0x440155
    m.set_u32(happy_out, happy)                                      # 0x440157
    if m.u16(territory + 0x30) != 0:                                 # 0x440159-0x44015e
        one = 1                                                      # 0x440160
        if one > m.i32(happy_out):                                   # 0x440167-0x44016c
            m.set_u32(happy_out, one)                                # 0x440175-0x440177 (through the pointer)
        else:
            m.set_u32(happy_out, m.i32(happy_out))
    icons = quotient(m.i16(territory + 0x30), 100)                   # 0x440179-0x440183
    unhappy = i32(icons - m.i32(happy_out))                          # 0x440185-0x440187
    zero = 0                                                         # 0x44018a-0x44018c
    unhappy_count = zero if zero > unhappy else unhappy              # 0x44018f-0x44019f
    m.set_u32(unhappy_out, unhappy_count)                            # 0x4401a1-0x4401a4
    return None


def case(morale, population):
    return {'arguments': {'territory': {'record': 'territory'}, 'happy_out': {'record': 'out'},
                          'unhappy_out': {'record': 'out', 'offset': 4}},
            'records': {'territory': {'size': 0x34, 'fields': [[0x27, 'i8', morale], [0x30, 'i16', population]]},
                        'out': {'size': 8, 'fields': [[0, 'u32', 0xcccccccc], [4, 'u32', 0xdddddddd]]}}}


def cases(random, runs):
    for morale in (-128, -100, -19, -10, -9, -1, 0, 1, 9, 10, 11, 50, 89, 90, 91, 99, 100, 101, 127):
        for population in (0, 1, 99, 100, 101, 250, 1000, 9999, 32767, -1, -100, -32768):
            c = case(morale, population)
            c['note'] = 'morale %d, population %d' % (morale, population)
            yield c
    for _ in range(runs):
        yield case(random.choice([random.randrange(0, 101), random.randrange(-128, 128)]),
                   random.choice([random.randrange(0, 5000), sx16(random.getrandbits(16))]))
