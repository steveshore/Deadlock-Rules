# Formula of 0x42212f UnitRecordsClearAndChainFreeList, from
# rewrite\pseudocode\08_units_movement\0x42212f_UnitRecordsClearAndChainFreeList.md
# The memory fill 0x45f34c (memset) runs as its own formula file. The routine has no input but the memory it
# clears, so the cases are a few junk patterns (each vector holds 51,520 written bytes, hence few kept).
ADDRESS = 0x42212f
KEEP = 4
RECORDS = 0x56545e                      # unit records, 560 of 0x5c bytes
FREE_HEAD = 0x477944


def formula(m):
    records = RECORDS                                                # 0x422134
    m.call(0x45f34c, records, 0, 0xc940, site=0x422141)              # 0x422139-0x422146 memset
    index = 0                                                        # 0x422149
    record = records                                                 # 0x42214b
    while True:
        if index == 559:                                             # 0x42214d-0x422152
            m.set_u32(record + 0x54, 0)                              # 0x422161-0x422163
        else:
            m.set_u32(record + 0x54, u32(index * 0x5c + (records + 0x5c)))    # 0x422154-0x42215f
        if index == 0:                                               # 0x422166-0x422168
            m.set_u32(record + 0x58, 0)                              # 0x422177-0x422179
        else:
            m.set_u32(record + 0x58, u32(index * 0x5c + (records - 0x5c)))    # 0x42216a-0x422175
        index = index + 1                                            # 0x42217c
        record = record + 0x5c                                       # 0x42217d
        if not index < 560:                                          # 0x422180-0x422185
            break
    m.set_u32(FREE_HEAD, records)                                    # 0x422187
    return None


def junk(random, count):
    return [[RECORDS + random.randrange(0xc940 // 4) * 4, 'u32', random.getrandbits(32)] for _ in range(count)]


def cases(random, runs):
    yield {'note': 'the exe image (all records 0)'}
    yield {'note': 'junk in the records, the free list head and the bytes around them',
           'globals': junk(random, 40) + [[FREE_HEAD, 'u32', 0xdeadbeef], [RECORDS - 4, 'u32', 0x11111111],
                                          [RECORDS + 0xc940, 'u32', 0x22222222]]}
    for _ in range(min(runs, 6)):
        yield {'globals': junk(random, random.randrange(0, 30))}
