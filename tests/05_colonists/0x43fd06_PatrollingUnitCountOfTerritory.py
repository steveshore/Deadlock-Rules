# Formula of 0x43fd06 PatrollingUnitCountOfTerritory, from
# rewrite\pseudocode\05_colonists\0x43fd06_PatrollingUnitCountOfTerritory.md
ADDRESS = 0x43fd06
KEEP = 40
UNIT_STRIDE = 0x60                      # the units are laid out in one record, 0x60 bytes apart (+ 0x25 mission, + 0x54 next)


def formula(m, territory):
    count = 0                                                        # 0x43fd09
    unit = m.u32(territory + 0x76)                                   # 0x43fd0e
    if unit != 0:                                                    # 0x43fd11-0x43fd13
        while True:
            if m.i8(unit + 0x25) == 9:                               # 0x43fd15-0x43fd1e
                count = count + 1
            unit = m.u32(unit + 0x54)                                # 0x43fd1f
            if unit == 0:                                            # 0x43fd22-0x43fd24
                break
    return count                                                     # 0x43fd26


def case(missions, order):
    """A defender list of the units in `order` (indices into `missions`)."""
    fields = []
    for k, mission in enumerate(missions):
        fields.append([k * UNIT_STRIDE + 0x25, 'i8', mission])
    for position, k in enumerate(order):
        following = {'record': 'units', 'offset': order[position + 1] * UNIT_STRIDE} if position + 1 < len(order) else 0
        fields.append([k * UNIT_STRIDE + 0x54, 'ptr', following])
    first = {'record': 'units', 'offset': order[0] * UNIT_STRIDE} if order else 0
    return {'arguments': {'territory': {'record': 'territory'}},
            'records': {'territory': {'size': 0x80, 'fields': [[0x76, 'ptr', first]]},
                        'units': {'size': max(1, len(missions)) * UNIT_STRIDE, 'fields': fields}}}


def cases(random, runs):
    c = case([], [])
    c['note'] = 'no defenders'
    yield c
    for mission in (9, 12, 0, -9, 127):
        c = case([mission], [0])
        c['note'] = 'one defender with mission %d' % mission
        yield c
    c = case([9] * 12, list(range(12)))
    c['note'] = 'twelve units on Patrol'
    yield c
    c = case([9, 12, 9, 1, 9], [4, 2, 0, 1, 3])
    c['note'] = 'five units listed out of order'
    yield c
    c = case([9, 9, 9], [1])
    c['note'] = 'three units on Patrol, only one in the list'
    yield c
    for _ in range(runs):
        n = random.randrange(0, 16)
        missions = [random.choice([9, 9, 12, 0, 1, 5, random.randrange(-128, 128)]) for _ in range(n)]
        order = random.sample(range(n), random.randrange(n + 1) if random.random() < 0.3 else n)
        yield case(missions, order)
