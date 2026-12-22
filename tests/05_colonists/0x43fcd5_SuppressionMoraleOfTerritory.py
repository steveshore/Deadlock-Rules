# Formula of 0x43fcd5 SuppressionMoraleOfTerritory, from
# rewrite\pseudocode\05_colonists\0x43fcd5_SuppressionMoraleOfTerritory.md
# AttackOfMapUnit 0x423b25 is stubbed (it runs TemporaryBattleUnitFillFromMapUnit 0x423aa7 and AttackOfBattleUnit
# 0x423c2d, 319 bytes with the race-value callees, over the battle tables): both sides log the call and its unit,
# and the stub answers a number made from the unit's address, so each unit has its own attack.
ADDRESS = 0x43fcd5
KEEP = 40


def attack_of_unit(arguments):
    return (arguments[0] >> 5) % 37 + 1


STUBS = {0x423b25: attack_of_unit}
UNIT_STRIDE = 0x60                      # the units are laid out in one record, 0x60 bytes apart (+ 0x25 mission, + 0x54 next)


def formula(m, territory):
    suppression = 0                                                  # 0x43fcda
    unit = m.u32(territory + 0x76)                                   # 0x43fcdf
    while unit != 0:                                                 # 0x43fce2-0x43fce4, 0x43fcfa-0x43fcfc
        if m.i8(unit + 0x25) == 12:                                  # 0x43fce6-0x43fced
            suppression = i32(suppression + m.call(0x423b25, unit, site=0x43fcf0))     # 0x43fcef-0x43fcf5
        unit = m.u32(unit + 0x54)                                    # 0x43fcf7
    return suppression                                               # 0x43fcfe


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
    for mission in (12, 9, 0, -12, 13):
        c = case([mission], [0])
        c['note'] = 'one defender with mission %d' % mission
        yield c
    c = case([12] * 12, list(range(12)))
    c['note'] = 'twelve units on Suppress Population'
    yield c
    c = case([12, 9, 12, 1, 12], [4, 2, 0, 1, 3])
    c['note'] = 'five units listed out of order'
    yield c
    c = case([12, 12, 12], [2])
    c['note'] = 'three units on Suppress Population, only one in the list'
    yield c
    for _ in range(runs):
        n = random.randrange(0, 16)
        missions = [random.choice([12, 12, 9, 0, 1, 5, random.randrange(-128, 128)]) for _ in range(n)]
        order = random.sample(range(n), random.randrange(n + 1) if random.random() < 0.3 else n)
        yield case(missions, order)
