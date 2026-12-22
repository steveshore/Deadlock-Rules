# Formula of 0x447f13 EventHandlerNoEvent, from
# rewrite\pseudocode\10_missions_events\0x447f13_EventHandlerNoEvent.md
# EventRecordClear 0x447efd runs as its own formula file.
ADDRESS = 0x447f13
KEEP = 10


def formula(m, record):
    m.call(0x447efd, record, site=0x447f19)                          # 0x447f16-0x447f19
    return None


def cases(random, runs):
    yield {'note': 'a record of type 0 with junk fields', 'arguments': {'record': {'record': 'event'}},
           'records': {'event': {'size': 0x1c, 'fields': [[4, 'u32', [random.getrandbits(32) for _ in range(6)], 4]]}}}
    for _ in range(runs):
        yield {'arguments': {'record': {'record': 'event'}},
               'records': {'event': {'size': 0x1c, 'fields': [[0, 'u32', [random.getrandbits(32) for _ in range(7)], 4]]}},
               'second_seed': random.getrandbits(64)}
