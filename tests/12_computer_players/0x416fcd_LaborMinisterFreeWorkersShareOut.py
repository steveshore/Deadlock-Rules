# Formula of 0x416fcd LaborMinisterFreeWorkersShareOut, from
# rewrite\pseudocode\12_computer_players\0x416fcd_LaborMinisterFreeWorkersShareOut.md
# Callees run as the exe's code and as their formula files: ComputerPlayerFreeWorkersCount 0x416c2c,
# ComputerPlayerMinisterWorkersWantedCount 0x416edc (with the memset 0x45f34c and WorkerLimitOfBuilding 0x4280c8).
# No stubs. The six counters and weights are Python lists (stack locals); the wanted array (the stack local at
# ebp - 0x24, filled by 0x416edc) is kept at a scratch place low in the machine's stack, and IGNORE_WRITES leaves
# the stack out of the comparison (the exe's stack bytes are never compared).
# The cases keep every asking slot's weight at 0 or above, but for edge cases where a positive weight or the free
# count ends the rounds first: with only negative weights asking, the rounds run until a counter wraps past
# -2^31 (about 2^31 / |weight| rounds, beyond the block limit), as the pseudocode's remark says.
ADDRESS = 0x416fcd
KEEP = 30
WANTED = 0x0FE00100                     # scratch place for the stack array wanted[6]
IGNORE_WRITES = [(0x0FE00000, 0x100000)]
HANDED = 0x4b51fc                       # i16 per minister slot: workers handed out and not yet placed
WEIGHTS = 0x4ed567                      # i8, player records + 0x5a + 0x1 (0x25e per player, 0x56 per slot)
GIVEN = 0x4ed5a8                        # u16, minister slot + 0x42 workers given
LEFTOVER_FLAGS = 0x4b51f0               # u16 per slot (read by 0x416edc)


def trunc16(x):
    return x & 0xffff


def formula(m, player, list):
    counter = [0] * 6                                                        # 0x416fd8-0x416fe5 memset of the stack array
    free = m.call(0x416c2c, player, list, site=0x416ff1)                     # 0x416fe8-0x416ff1
    m.call(0x416edc, player, list, WANTED, site=0x416ffc)                    # 0x416ff4-0x416ffc
    wanted = [m.i32(WANTED + 4 * k) for k in range(6)]
    weight = [0] * 6
    for slot in range(6):                                                    # 0x417001, 0x417043-0x417046
        weight[slot] = m.i8(u32(WEIGHTS + i32(player * 0x25e) + slot * 0x56))   # 0x417003-0x417018
        if m.i16(HANDED + slot * 2) > wanted[slot]:                          # 0x41701c-0x417028
            m.set_u16(HANDED + slot * 2, trunc16(wanted[slot]))              # 0x41702a-0x41702f
        free = i32(free - m.i16(HANDED + slot * 2))                          # 0x417037-0x41703f
    while free > 0:                                                          # 0x417048-0x41704c, 0x4170d8-0x4170dc
        best_counter = 0                                                     # 0x417052
        best_slot = -1                                                       # 0x417054
        weights_or = 0                                                       # 0x417057-0x417059
        any_asking = 0                                                       # 0x41705c
        for slot in range(6):                                                # 0x41705f, 0x417099-0x41709c
            if wanted[slot] == 0:                                            # 0x417061-0x417066
                weight[slot] = 0                                             # 0x417068-0x41706e
            else:
                any_asking = 1                                               # 0x417070
            weights_or = weights_or | u32(weight[slot])                      # 0x417077-0x41707b
            counter[slot] = i32(counter[slot] + sx16(trunc16(weight[slot])))  # 0x41707e-0x417081
            if counter[slot] >= 100 and counter[slot] > best_counter:        # 0x417085-0x417090
                best_counter = counter[slot]                                 # 0x417092
                best_slot = slot                                             # 0x417096
        if any_asking == 0:                                                  # 0x41709e-0x4170a2
            break
        if weights_or == 0:                                                  # 0x4170a4-0x4170a8
            break
        if best_slot != -1:                                                  # 0x4170aa-0x4170ad
            counter[best_slot] = i32(counter[best_slot] - 100)               # 0x4170af
            free = i32(free - 1)                                             # 0x4170b4
            given = u32(GIVEN + i32(player * 0x25e) + best_slot * 0x56)
            m.set_u16(given, trunc16(m.u16(given) + 1))                      # 0x4170b7-0x4170c8
            m.set_u16(HANDED + best_slot * 2, trunc16(m.u16(HANDED + best_slot * 2) + 1))   # 0x4170cc
            wanted[best_slot] = i32(wanted[best_slot] - 1)                   # 0x4170d4
    return None


# ---------------------------------------------------------------- cases

def world(random, player, territories, weights, handed, flags=None, given=None, start=0):
    """territories: per territory a list of (square, type, family, minister, labor, workers); housing (family 13)
    gives the free workers, the others the ministers' requests (0x416edc)."""
    records = {}
    n = len(territories)
    for k in range(n):
        records['node%d' % k] = {'size': 8, 'fields': [[0, 'ptr', {'record': 'territory%d' % k}],
                                                      [4, 'ptr', {'record': 'node%d' % ((k + 1) % n)}]]}
    for k, buildings in enumerate(territories):
        fields = []
        for j, (square, kind, family, minister, labor, workers) in enumerate(buildings):
            name = 'building%d_%d' % (k, j)
            records[name] = {'size': 0x30, 'fields': [[2, 'u8', 6], [4, 'i8', kind], [5, 'i8', family],
                                                      [0xe, 'i8', minister], [0x14, 'u16', labor], [0x18, 'i8', workers]]}
            fields.append([0x154 + 32 * square, 'ptr', {'record': name}])
        records['territory%d' % k] = {'size': 0x600, 'fields': fields}
    g = []
    flags = flags or [0] * 6
    given = given or [random.choice([0, 3, 0xffff, random.getrandbits(16)]) for _ in range(6)]
    for s in range(6):
        g += [[WEIGHTS + 0x25e * player + 0x56 * s, 'i8', weights[s]], [HANDED + 2 * s, 'i16', handed[s]],
              [LEFTOVER_FLAGS + 2 * s, 'u16', flags[s]], [GIVEN + 0x25e * player + 0x56 * s, 'u16', given[s]]]
    return {'arguments': {'player': player, 'list': {'record': 'node%d' % start}}, 'records': records, 'globals': g}


def housing(square, workers):
    return (square, 1, 13, 0, 0, workers)


def plant(square, minister, workers=0, labor=0, kind=10):
    return (square, kind, 3, minister, labor, workers)


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    zero = [0] * 6
    w = [5, 10, 2, 3, 30, 20]
    yield noted(world(random, 0, [[]], w, zero), 'no buildings: nothing free, nothing asked')
    yield noted(world(random, 1, [[housing(0, 10)]], w, zero), '10 free workers, no requests: no slot asking')
    yield noted(world(random, 2, [[housing(0, 20), plant(1, 0), plant(2, 4), plant(3, 5, labor=200)]], w, zero),
                '20 free workers, requests from slots 0, 4 and 5 (a site): rounds by weight')
    yield noted(world(random, 3, [[housing(0, 3), plant(1, 0), plant(2, 4)]], w, zero),
                '3 free workers, more asked: free runs out')
    yield noted(world(random, 3, [[housing(0, 30), plant(1, 1), plant(2, 2)]], [0, 0, 0, 0, 0, 0], zero),
                'every asking slot has weight 0: done at once')
    yield noted(world(random, 4, [[housing(0, 30), plant(1, 1), plant(2, 2)]], [100, 100, 100, 0, 0, 0], zero),
                'weights 100: both asking slots reach 100 in the first round, the earlier one wins the tie')
    yield noted(world(random, 4, [[housing(0, 30), plant(1, 1), plant(2, 2)]], [127, 127, 127, 127, 127, 127], [5, 50, -3, 2, 0, 0]),
                'handed-out counts above the request are cut; a negative one adds to free')
    yield noted(world(random, 5, [[housing(0, 2), plant(1, 1), plant(2, 2, labor=200)]], [0, -5, 40, 0, 0, 0], zero),
                'a negative weight asking next to a positive one; free runs out first')
    yield noted(world(random, 5, [[housing(0, 10), plant(2, 2)]], [-128, -1, 40, 0, 0, 0], zero),
                'negative weights on slots not asking drop to 0')
    yield noted(world(random, 6, [[housing(0, 9), plant(1, 1, workers=20)]], [0, 30, 0, 0, 0, 0], zero),
                'a negative request (workers above the limit) still asks: the slot keeps winning until free is 0')
    yield noted(world(random, 6, [[housing(0, 40), plant(1, 1), plant(2, 2)]], [0, 30, 30, 0, 0, 0], zero, flags=[0, 1, 0, 0, 0, 0]),
                'slot 1 flagged (leftover): its request is 0')
    yield noted(world(random, 6, [[housing(0, 40), plant(1, 3)]], [0, 0, 0, 30, 0, 0], zero, given=[0, 0, 0, 0xffff, 0, 0]),
                'workers given 0xffff wraps to 0')
    yield noted(world(random, 2, [[housing(0, 6), plant(5, 0)], [housing(7, 6), plant(8, 4)], [plant(1, 5)]], w, zero, start=2),
                'three territories, started at the third node')
    for _ in range(runs):
        player = random.randrange(7)
        n = random.randrange(1, 4)
        territories = []
        for _ in range(n):
            squares = random.sample(range(36), random.randrange(0, 6))
            out = []
            for s in squares:
                if random.random() < 0.35:
                    out.append(housing(s, random.choice([0, 5, 20, 60, random.randrange(0, 128)])))
                else:
                    out.append((s, random.choice([4, 7, 10, 13, 20, 33]), random.choice([1, 2, 3, 4]),
                                random.choice([0, 1, 2, 3, 4, 5, -1, 6]), random.choice([0, 0, 0, 50, 200, 5]),
                                random.choice([0, 0, 1, 2, 10])))
            territories.append(out)
        weights = [random.choice([0, 1, 5, 10, 30, 100, 127, random.randrange(0, 128)]) for _ in range(6)]
        handed = [random.choice([0, 0, 1, 3, -1, random.randrange(-20, 20)]) for _ in range(6)]
        flags = [random.choice([0, 0, 0, 0, 1]) for _ in range(6)]
        yield world(random, player, territories, weights, handed, flags=flags, start=random.randrange(n))
