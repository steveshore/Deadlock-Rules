# Formula of 0x4483ab EventHandlerNoSatellite, from
# rewrite\pseudocode\10_missions_events\0x4483ab_EventHandlerNoSatellite.md
# Stubbed on both sides (each logs its call and arguments, answers 0): EventMessagePost 0x437021,
# SeenLevelsOfAllTerritoriesRefresh 0x441d36 (refreshes every territory for every player through 0x441c11).
# EventRecordClear 0x447efd runs as its own formula file.
ADDRESS = 0x4483ab
KEEP = 30
STUBS = {0x437021: 0, 0x441d36: 0}
EVENT_FLAGS = 0x571da0                  # u32, bit 0 ion storm


def formula(m, record):
    if m.u32(record + 0x8) == 0:                                     # 0x4483b2-0x4483b6
        if (m.u8(EVENT_FLAGS) & 1) != 0:                             # 0x4483b8-0x4483bf
            m.call(0x447efd, record, site=0x4483c2)                  # 0x4483c1-0x4483c7
        else:
            m.set_u32(record + 0x8, 2)                               # 0x4483c9
    m.set_u32(record + 0x8, m.u32(record + 0x8) - 1)                 # 0x4483d0
    if m.i32(record + 0x8) > 0:                                      # 0x4483d3-0x4483d8
        m.set_u32(EVENT_FLAGS, m.u32(EVENT_FLAGS) | 1)               # 0x4483da
        m.call(0x441d36, site=0x4483e1)                              # 0x4483e1
        player = 0                                                   # 0x4483e6
        while True:
            m.call(0x437021, player, 76, 0, 0, 0, 0, site=0x4483f3)  # 0x4483e8-0x4483f3
            player = player + 1                                      # 0x4483f8
            if not player < 7:                                       # 0x4483f9-0x4483fc
                break
        return None                                                  # 0x4483fe
    m.set_u32(EVENT_FLAGS, m.u32(EVENT_FLAGS) & 0xfffffffe)          # 0x448400
    m.call(0x441d36, site=0x448407)                                  # 0x448407
    m.call(0x447efd, record, site=0x44840d)                          # 0x44840c-0x44840d
    return None


def case(random, countdown, flags):
    return {'arguments': {'record': {'record': 'event'}},
            'records': {'event': {'size': 0x1c, 'fields': [[0, 'u32', 4], [4, 'u32', random.getrandbits(32)],
                                                           [8, 'u32', countdown],
                                                           [0xc, 'u32', [random.getrandbits(32) for _ in range(4)], 4]]}},
            'globals': [[EVENT_FLAGS, 'u32', flags]], 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for countdown in (0, 1, 2, 3, 0xffffffff, 0x80000000, 0x80000001):
        for flags in (0, 1, 0xfffffffe, 0xffffffff, 0x100):
            c = case(random, countdown, flags)
            c['note'] = 'countdown 0x%x, flags 0x%x' % (countdown, flags)
            yield c
    for _ in range(runs):
        yield case(random, random.choice([0, 0, 1, 2, random.getrandbits(32)]), random.getrandbits(32))
