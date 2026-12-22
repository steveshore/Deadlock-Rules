# Formula of 0x42864f UpgradeLaborOfBuilding, from
# rewrite\pseudocode\06_buildings\0x42864f_UpgradeLaborOfBuilding.md
# (written in session 175 lot L as a callee of 0x42a312); 0x4285cf BuildingCanUpgrade runs as its formula file.
ADDRESS = 0x42864f
KEEP = 30
BUILDING_SIZE = 0x30


def formula(m, building):
    if m.call(0x4285cf, building, site=0x428657) != 0:                   # 0x428656-0x42865e
        next_labor = m.i16(0x4979d6 + m.i8(building + 0x4) * 40)         # 0x428660-0x428667
        this_labor = m.i16(0x4979ae + m.i8(building + 0x4) * 40)         # 0x42866f-0x428676
        return i32((next_labor - this_labor) * 3)                        # 0x42867e-0x428683
    return -1                                                            # 0x428685


def cases(random, runs):
    def case(kind, family, owner, known):
        return {'arguments': {'building': {'record': 'building'}},
                'records': {'building': {'size': BUILDING_SIZE, 'fields': [[4, 'i8', kind], [5, 'i8', family], [8, 'i16', 9]]}},
                'globals': [[0x4f243e + 9 * 0x6ce, 'i8', owner]] +
                           [[0x498be4 + t * 40, 'i16', known] for t in (1, 2, 6, 7, 9, 10, 11, 13, 14, 17, 18, 22, 23, 24, 26, 27, 28)],
                'second_seed': random.getrandbits(64)}
    for kind in range(-1, 36):
        for owner, known in ((-1, -1), (2, 0), (2, -1)):
            c = case(kind, 0, owner, known)
            c['note'] = 'type %d, owner %d, known bits 0x%x' % (kind, owner, known & 0xffff)
            yield c
    for _ in range(runs):
        yield case(random.randrange(-1, 36), random.choice([0, 1, 2, 14]), random.randrange(-1, 7), sx16(random.getrandbits(16)))
