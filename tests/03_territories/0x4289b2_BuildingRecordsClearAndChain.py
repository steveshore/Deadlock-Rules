# Formula of 0x4289b2 BuildingRecordsClearAndChain, from
# rewrite\pseudocode\03_territories\0x4289b2_BuildingRecordsClearAndChain.md
# The memory fill 0x45f34c (memset) runs as its own formula file. The routine has no input but the memory it
# clears, so the cases are a few junk patterns (each vector holds 276,000 written bytes, hence few kept).
ADDRESS = 0x4289b2
KEEP = 2
RECORDS = 0x521e3e                      # building records, 1,000 of 0x114 bytes
FREE_HEAD = 0x4bf914
USED_HEAD = 0x4bf918


def formula(m):
    records = RECORDS                                                # 0x4289b7
    m.call(0x45f34c, records, 0, 0x43620, site=0x4289c4)             # 0x4289bc-0x4289c9 memset
    index = 0                                                        # 0x4289cc
    record = records                                                 # 0x4289ce
    while True:
        if index != 999:                                             # 0x4289d0-0x4289d5
            m.set_u32(record + 0x10c, u32(records + 0x114 + index * 0x114))   # 0x4289d7-0x4289eb
        else:
            m.set_u32(record + 0x10c, 0)                             # 0x4289ed-0x4289ef
        if index != 0:                                               # 0x4289f5-0x4289f7
            m.set_u32(record + 0x110, u32(records - 0x114 + index * 0x114))   # 0x4289f9-0x428a0d
        else:
            m.set_u32(record + 0x110, 0)                             # 0x428a0f-0x428a11
        index = index + 1                                            # 0x428a17
        record = record + 0x114                                      # 0x428a18
        if not index < 1000:                                         # 0x428a1e-0x428a23
            break
    m.set_u32(FREE_HEAD, records)                                    # 0x428a25
    m.set_u32(USED_HEAD, 0)                                          # 0x428a2b-0x428a2d
    return None


def junk(random, count):
    return [[RECORDS + random.randrange(0x43620 // 4) * 4, 'u32', random.getrandbits(32)] for _ in range(count)]


def cases(random, runs):
    yield {'note': 'junk in the records, both list heads and the bytes around them',
           'globals': junk(random, 40) + [[FREE_HEAD, 'u32', 0xdeadbeef], [USED_HEAD, 'u32', 0x20000000],
                                          [RECORDS - 4, 'u32', 0x11111111], [RECORDS + 0x43620, 'u32', 0x22222222]]}
    for _ in range(min(runs, 3)):
        yield {'globals': junk(random, random.randrange(0, 30))}
