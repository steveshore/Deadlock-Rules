# Formula of 0x42fb6c BattleRecordsAndPoolsClear, from
# rewrite\pseudocode\09_battles\0x42fb6c_BattleRecordsAndPoolsClear.md
# The memory fill 0x45f34c (memset) runs as its own formula file. The routine has no input but the memory it
# clears, so the cases are a few junk patterns (each vector holds about 70,000 written bytes, hence few kept).
ADDRESS = 0x42fb6c
KEEP = 4
RECORD_COUNT = 0x4bfdb8
UNIT_POOL, UNIT_POOL_SIZE = 0x4bfdd4, 0xb7c0
BUILDING_POOL, BUILDING_POOL_SIZE = 0x4cb59c, 0x4e20
RECORDS, RECORDS_SIZE = 0x4d03c4, 0xd00
NEXT_UNIT, UNIT_LIMIT = 0x4cb594, 0x4cb598
NEXT_BUILDING, BUILDING_LIMIT = 0x4d03bc, 0x4d03c0


def formula(m):
    m.set_u32(RECORD_COUNT, 0)                                       # 0x42fb6f-0x42fb71
    m.call(0x45f34c, UNIT_POOL, 0, UNIT_POOL_SIZE, site=0x42fb82)    # 0x42fb76-0x42fb87
    m.call(0x45f34c, BUILDING_POOL, 0, BUILDING_POOL_SIZE, site=0x42fb96)    # 0x42fb8a-0x42fb9b
    m.call(0x45f34c, RECORDS, 0, RECORDS_SIZE, site=0x42fbaa)        # 0x42fb9e-0x42fbaf
    m.set_u32(NEXT_UNIT, 0)                                          # 0x42fbb2-0x42fbb4
    m.set_u32(UNIT_LIMIT, 0x347)                                     # 0x42fbb9
    m.set_u32(NEXT_BUILDING, 0)                                      # 0x42fbc3-0x42fbc5
    m.set_u32(BUILDING_LIMIT, 0x3e7)                                 # 0x42fbca
    return None


def junk(random, count):
    out = []
    for _ in range(count):
        base, size = random.choice([(UNIT_POOL, UNIT_POOL_SIZE), (BUILDING_POOL, BUILDING_POOL_SIZE), (RECORDS, RECORDS_SIZE)])
        out.append([base + random.randrange(size // 4) * 4, 'u32', random.getrandbits(32)])
    return out


def cases(random, runs):
    yield {'note': 'the exe image values'}
    yield {'note': 'junk in the pools, the records, the counters and the bytes around them',
           'globals': junk(random, 40) + [[a, 'u32', random.getrandbits(32)] for a in
                                          (RECORD_COUNT, NEXT_UNIT, UNIT_LIMIT, NEXT_BUILDING, BUILDING_LIMIT,
                                           UNIT_POOL - 4, UNIT_POOL + UNIT_POOL_SIZE, BUILDING_POOL + BUILDING_POOL_SIZE,
                                           RECORDS + RECORDS_SIZE)]}
    for _ in range(min(runs, 6)):
        yield {'globals': junk(random, random.randrange(0, 30))}
