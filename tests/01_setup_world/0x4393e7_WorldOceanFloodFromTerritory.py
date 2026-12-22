# Formula of 0x4393e7 WorldOceanFloodFromTerritory, from
# rewrite\pseudocode\01_setup_world\0x4393e7_WorldOceanFloodFromTerritory.md (it calls itself)
ADDRESS = 0x4393e7
KEEP = 30
STILL_TO_MAKE = 0x4d2d18                # i32
MADE = 0x4d2d14                         # i32
TERRITORIES = 0x4f241e                  # 0x6ce bytes each; + 0x21 terrain, + 0x5c0 neighbour set (7 i16)


def formula(m, territory):
    if m.i32(STILL_TO_MAKE) > 0 and m.u8(u32(territory + 0x21)) != 0:            # 0x4393ed-0x4393fd
        m.set_u32(MADE, m.i32(MADE) + 1)                                         # 0x4393ff
        m.set_u32(STILL_TO_MAKE, m.i32(STILL_TO_MAKE) - 1)                       # 0x439405
        m.set_u8(u32(territory + 0x21), 0)                                       # 0x43940b-0x43940e
        word = 0                                                                 # 0x439412
        while True:
            bits = m.i16(u32(territory + 0x5c0 + word * 2))                      # 0x439414-0x439417
            bit = 0                                                              # 0x43941f
            while m.i32(STILL_TO_MAKE) > 0 and bits != 0 and bit < 16:           # 0x43944a-0x43945a
                if bits & 1:                                                     # 0x439423-0x439426
                    neighbour = u32(TERRITORIES + i32((word * 16 + bit) * 0x6ce))   # 0x439428-0x439435
                    if m.u8(u32(neighbour + 0x21)) != 0:                         # 0x43943b-0x43943f
                        m.call(0x4393e7, neighbour, site=0x439442)               # depth first
                bit = bit + 1                                                    # 0x439447
                bits = bits >> 1                                                 # 0x439448 (sar)
            word = word + 1                                                      # 0x43945c
            if not word < 7:                                                     # 0x43945d-0x439460
                break
    return None


def record(n):
    return TERRITORIES + n * 0x6ce


def case(random, start, still, made, terrains, neighbours):
    """terrains: {n: terrain byte}; neighbours: {n: set of neighbour numbers 0 to 111}."""
    g = [[STILL_TO_MAKE, 'i32', still], [MADE, 'i32', made]]
    for n, t in sorted(terrains.items()):
        g.append([record(n) + 0x21, 'u8', t])
    for n, s in sorted(neighbours.items()):
        words = [0] * 7
        for k in s:
            words[k >> 4] |= 1 << (k & 15)
        g.append([record(n) + 0x5c0, 'bytes', b''.join(w.to_bytes(2, 'little') for w in words).hex()])
    return {'arguments': {'territory': record(start)}, 'globals': g}


def random_world(random, count, link):
    terrains = {n: random.choice([1, 2, 3, 4, 4, 0]) for n in range(count + 1)}
    neighbours = {n: set() for n in range(count + 1)}
    for a in range(count + 1):
        for b in range(a + 1, count + 1):
            if random.random() < link:
                neighbours[a].add(b)
                neighbours[b].add(a)
    return terrains, neighbours


def cases(random, runs):
    terrains, neighbours = random_world(random, 20, 0.2)
    for still in (0, -1, -0x80000000, 1, 2, 5, 21, 100):
        t = dict(terrains)
        t[3] = 2
        c = case(random, 3, still, 0, t, neighbours)
        c['note'] = 'still to make %d' % still
        yield c
    c = case(random, 3, 5, 0, {3: 0}, neighbours)
    c['note'] = 'the start territory is ocean already: nothing'
    yield c
    c = case(random, 3, 5, 7, {3: 1, 4: 1}, {3: {3, 4}})
    c['note'] = 'a territory listed as its own neighbour; made starts at 7'
    yield c
    c = case(random, 1, 200, 0, {n: 1 for n in range(112)}, {n: set(range(112)) - {n} for n in (1,)})
    c['note'] = 'neighbours of every territory 0 to 111 (bit 15 of each word: the signed shift)'
    yield c
    t = {n: 1 for n in range(0, 112)}
    s = {n: {n + 1} for n in range(0, 111)}
    c = case(random, 0, 1000, 0, t, s)
    c['note'] = 'a chain of 112 territories: depth 112'
    yield c
    c = case(random, 2, 4, 0, {2: 1, 15: 1, 16: 1, 31: 1, 111: 1}, {2: {15, 16, 31, 111}})
    c['note'] = 'neighbours at the word ends 15, 16, 31, 111'
    yield c
    for _ in range(runs):
        count = random.randrange(1, 60)
        terrains, neighbours = random_world(random, count, random.choice([0.05, 0.1, 0.3]))
        start = random.randrange(count + 1)
        yield case(random, start, random.choice([random.randrange(1, count + 2), random.randrange(-2, 5)]),
                   random.choice([0, 0, random.randrange(-5, 20)]), terrains, neighbours)
