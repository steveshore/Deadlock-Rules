# Formula of 0x44e07e WorldTerritoryNameChoose, from
# rewrite\pseudocode\01_setup_world\0x44e07e_WorldTerritoryNameChoose.md
# The C runtime callees run their own formula files (tests\00_program): sprintf 0x461e8c, strncpy 0x45f4c4.
# The local text name_text at [ebp - 0x80] lies on the machine's stack (esp at entry 0x0FEFF000, so ebp = 0x0FEFEFFC);
# the formula writes it there too, and those stack bytes are left out of the comparison (IGNORE_WRITES).
ADDRESS = 0x44e07e
KEEP = 40
NAME_COUNTER = 0x499e5c          # u16 per terrain
NAME_HEADER = 0x49bbee           # 5 entries of 6 bytes: i16 count, u32 name list
TERRAIN_NAMES = 0x4a1084         # u32 per terrain: Sea, Plains, Forest, Swamp, Mountains
NAME_TEXT = 0x0FEFF000 - 4 - 0x80
IGNORE_WRITES = [(NAME_TEXT, 0x80)]


def formula(m, territory):
    terrain = m.i8(territory + 0x21)                                                 # 0x44e08a
    counter = u32(NAME_COUNTER + terrain * 2)
    m.set_u16(counter, m.u16(counter) + 1)                                           # 0x44e08e
    name_count = m.i16(u32(NAME_HEADER + terrain * 6))                               # 0x44e096-0x44e099
    if name_count != 0:                                                              # 0x44e0a1-0x44e0a3
        name_draw = m.call(0x4636fc, site=0x44e0a5)                                  # the one draw
        pick = remainder(name_draw, name_count)                                      # 0x44e0aa-0x44e0af
    else:
        pick = 0                                                                     # 0x44e0b1
    entry = u32(m.u32(u32(NAME_HEADER + 2 + terrain * 6)) + pick * 6)                # 0x44e0b3-0x44e0c2
    if m.u16(entry) != 0:                                                            # 0x44e0c4-0x44e0c8
        m.call(0x461e8c, NAME_TEXT, 0x4a0094, m.u32(u32(TERRAIN_NAMES + terrain * 4)),
               m.i16(counter), site=0x44e0e3)                                        # sprintf "%s #%d", 0x44e0ca-0x44e0e8
        k = 0                                                                        # 0x44e0eb-0x44e10f inline strcpy
        while True:
            byte = m.u8(NAME_TEXT + k)
            m.set_u8(territory + k, byte)
            if byte == 0:
                break
            k += 1
    else:
        m.call(0x45f4c4, territory, m.u32(entry + 2), 0x18, site=0x44e117)           # strncpy, 0x44e111-0x44e11c
        m.set_u16(entry, 1)                                                          # 0x44e11f
    return None


def next_draw(seed):
    """SecondGeneratorNext 0x4636fc on a 64-bit seed: (new seed, draw)."""
    seed = (seed * 0x15a400004e35 + 1) & 0xffffffffffffffff     # the 64-bit form of the two 32-bit multiplies in the code
    return seed, (seed >> 32) & 0x7fffffff


LISTS = {0: 0x49b01e, 1: 0x49b606, 2: 0x499e66, 3: 0x49aa36, 4: 0x49a44e}    # the exe's name lists by terrain (header + 2)


def case(random, terrain, counter, picked_used, name_count=None, long_name=None, other_marks=0):
    seed = random.getrandbits(64)
    globals_ = [[NAME_COUNTER + terrain * 2, 'u16', counter]]
    count = 252 if name_count is None else name_count
    if name_count is not None:
        globals_.append([NAME_HEADER + terrain * 6, 'i16', name_count])
    pick = remainder(next_draw(seed)[1], count) if count != 0 else 0
    entry = LISTS[terrain] + pick * 6
    globals_.append([entry, 'u16', picked_used])
    for _ in range(other_marks):
        globals_.append([LISTS[terrain] + random.randrange(252) * 6, 'u16', 1])
    records = {'territory': {'size': 0x40, 'fields': [[0, 'text', 'Q' * 31], [0x21, 'i8', terrain]]}}
    if long_name is not None:
        records['name'] = {'size': 64, 'fields': [[0, 'text', long_name], [len(long_name) + 1, 'text', 'tail']]}
        globals_.append([entry + 2, 'ptr', {'record': 'name'}])
    return {'arguments': {'territory': {'record': 'territory'}}, 'records': records, 'globals': globals_,
            'second_seed': seed}


def cases(random, runs):
    # next_draw only steers the cases (which entry gets the used mark); the formula draws through m.call
    for terrain in range(5):
        c = case(random, terrain, 0, 0)
        c['note'] = 'terrain %d, the picked name free: the list name is copied' % terrain
        yield c
        c = case(random, terrain, 0, 1)
        c['note'] = 'terrain %d, the picked name used: "<terrain> #1"' % terrain
        yield c
    for counter in (8, 9, 99, 0x7ffe, 0x7fff, 0xfffe, 0xffff):
        c = case(random, random.randrange(5), counter, 1)
        c['note'] = 'counter %d before the step, the picked name used' % counter
        yield c
    for name_count in (0, 1, -1, -5, 300):
        for used in (0, 1):
            c = case(random, random.randrange(5), 3, used, name_count=name_count)
            c['note'] = 'name count %d, picked entry %s' % (name_count, 'used' if used else 'free')
            yield c
    for length in (0, 1, 23, 24, 25, 40):
        c = case(random, random.randrange(5), 0, 0, long_name='N' * length)
        c['note'] = 'list name of %d characters (strncpy of 24)' % length
        yield c
    c = case(random, 2, 0, 0x100)
    c['note'] = 'used mark 0x100 (only the word being nonzero counts)'
    yield c
    for _ in range(runs):
        yield case(random, random.randrange(5), random.choice([0, random.randrange(0, 40), random.randrange(0, 0x10000)]),
                   random.choice([0, 0, 1]), other_marks=random.randrange(0, 4))
