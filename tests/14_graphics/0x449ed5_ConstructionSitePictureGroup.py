# Formula of 0x449ed5 ConstructionSitePictureGroup, from
# rewrite\pseudocode\14_graphics\0x449ed5_ConstructionSitePictureGroup.md
# (written as a callee of 0x42c024 BattleBuildingOrFortificationAddFromBuilding, lot A of session 180)
# PriceOfBuildingType 0x4295cd (with 0x42958a) runs as the exe's own code and as its formula file. Its price record
# is the local at ebp - 0x34; when this routine is run on its own, ebp = STACK_ENTRY - 4 (0x0FEFEFFC). Called from
# another routine the formula still uses that address as its scratch place (the model memory only), so callers
# ignore the stack in their comparison (IGNORE_WRITES), as this file does.
ADDRESS = 0x449ed5
KEEP = 40
STACK_ENTRY = 0x0FE00000 + 0x100000 - 0x1000
IGNORE_WRITES = [(STACK_ENTRY - 0x1000, 0x1000)]
VIEW_TERRITORY = 0x577f7c       # ptr, territory of the settlement view
PLAYERS = 0x4ed50c              # player records of 0x25e bytes
BUILDING_SIZE = 0x4979ad        # i8, building table byte 9 (40-byte records)


def formula(m, building):
    price = STACK_ENTRY - 4 - 0x34                                           # local_0x34
    view = m.u32(VIEW_TERRITORY)
    m.call(0x4295cd, u32(PLAYERS + m.i8(view + 0x20) * 0x25e), m.i8(building + 0x4), m.i8(view + 0x21), price,
           site=0x449f08)                                                    # 0x449edf-0x449f08
    full_labor = m.i32(price)                                                # 0x449f11
    percent_done = quotient(i32((full_labor - m.i16(building + 0x14)) * 100), full_labor)   # 0x449f0d, 0x449f14-0x449f1a
    size = m.i8(u32(BUILDING_SIZE + m.i8(building + 0x4) * 40))              # 0x449f1d-0x449f24
    if (m.u8(building + 0x2) & 2) == 0:                                      # 0x449f2c-0x449f30
        group = 1                                                            # 0x449f32
        if size != 2:                                                        # 0x449f37-0x449f3a
            group = group - 1                                                # 0x449f3c
        group = group + 0x63                                                 # 0x449f3d-0x449f40
    else:
        if percent_done < 30:                                                # 0x449f42-0x449f45
            group = 0x5d                                                     # 0x449f47-0x449f4c
        elif percent_done < 60:                                              # 0x449f4e-0x449f51
            group = 0x5e                                                     # 0x449f53-0x449f58
        else:
            group = 0x5f                                                     # 0x449f5a
        if size == 2:                                                        # 0x449f5f-0x449f62
            group = group + 3                                                # 0x449f64
    return group                                                             # 0x449f67-0x449f6b


def case(random, type, labor_left, flags, owner=None, terrain=None):
    return {'arguments': {'building': {'record': 'building'}},
            'globals': [[VIEW_TERRITORY, 'ptr', {'record': 'view'}]],
            'records': {'building': {'size': 0x114, 'fields': [[0x2, 'u8', flags], [0x4, 'i8', type],
                                                               [0x14, 'i16', labor_left]]},
                        'view': {'size': 0x6ce, 'fields': [
                            [0x20, 'i8', random.randrange(7) if owner is None else owner],
                            [0x21, 'i8', random.randrange(4) if terrain is None else terrain]]}}}


LABOR = {1: 10, 2: 50, 3: 100, 4: 75, 5: 150, 6: 250, 7: 100, 8: 200, 9: 350, 10: 50, 11: 150, 12: 250, 13: 100,
         14: 150, 15: 200, 16: 250, 17: 100, 18: 200, 19: 300, 20: 100, 21: 200, 22: 200, 23: 150, 24: 250, 25: 300,
         26: 500, 27: 50, 28: 100, 29: 150, 30: 200, 31: 100, 32: 200, 33: 600, 34: 100}


def cases(random, runs):
    for type in (3, 4):
        full = LABOR[type]
        for left in (full, full - 29, full - 30, full - 31, full - 59, full - 60, full - 61, 1, 0, -5, full + 50):
            for flags in (0, 2, 0xfd, 0xff):
                c = case(random, type, left, flags)
                c['note'] = 'type %d (size %d), labor left %d of %d, flags 0x%02x' % (
                    type, 1 if type == 3 else 2, left, full, flags)
                yield c
    c = case(random, 0, 5, 2)
    c['note'] = 'type 0: full labor 0, division by zero (no test)'
    yield c
    c = case(random, 33, 100, 2, owner=3)
    c['note'] = 'City Center (the price routine counts City Centers)'
    yield c
    c = case(random, 9, -32768, 2)
    c['note'] = 'labor left -32768'
    yield c
    for _ in range(runs):
        type = random.randrange(1, 35)
        full = LABOR[type]
        left = random.choice([random.randrange(1, full + 1), random.randrange(-100, 1000), sx16(random.getrandbits(16))])
        yield case(random, type, left, random.randrange(256), owner=random.choice([None, -1, 7]))
