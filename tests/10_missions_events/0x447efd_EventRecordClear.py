# Formula of 0x447efd EventRecordClear, from
# rewrite\pseudocode\10_missions_events\0x447efd_EventRecordClear.md
# The memory fill 0x45f34c (memset) runs as its own formula file.
ADDRESS = 0x447efd
KEEP = 20
RECORD_SIZE = 0x1c


def formula(m, record):
    value = m.call(0x45f34c, record, 0, 0x1c, site=0x447f07)        # memset(record, 0, 0x1c) 0x447f00-0x447f0c
    return value                                                     # 0x447f0f-0x447f10 eax keeps what memset returned


def case(random, offset, values):
    # a block larger than the record, the record at `offset` inside it: the bytes around it must stay
    return {'arguments': {'record': {'record': 'block', 'offset': offset}},
            'records': {'block': {'size': 0x40, 'fields': [[0, 'u8', values, 1]]}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = case(random, 0x10, [0] * 0x40)
    c['note'] = 'a record already all 0'
    yield c
    c = case(random, 0x10, [0xff] * 0x40)
    c['note'] = 'every byte 0xff, the bytes before and after the record must stay'
    yield c
    for offset in (1, 2, 3):
        c = case(random, 0x10 + offset, [random.randrange(256) for _ in range(0x40)])
        c['note'] = 'record not aligned to 4 bytes (offset %d)' % offset
        yield c
    for _ in range(runs):
        yield case(random, random.choice([0x10, 0x10, random.randrange(0, 0x24)]),
                   [random.randrange(256) for _ in range(0x40)])
