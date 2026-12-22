# Formula of 0x428559 BuildingBarSharesReset, from
# rewrite\pseudocode\06_buildings\0x428559_BuildingBarSharesReset.md
# (written in session 175 lot L as a callee of 0x42a312)
ADDRESS = 0x428559
KEEP = 30
BUILDING_SIZE = 0x30


def formula(m, building):
    if building == 0:                                                    # 0x428562-0x428564
        return None
    if m.u16(building + 0x14) != 0:                                      # 0x428566-0x42856b
        for bar in range(1, 5):                                          # 0x42856d-0x42857b
            m.set_u8(building + 0x19 + bar, 0)
        m.set_u8(building + 0x19, 100)                                   # 0x42857d
        return None
    bars_in_use = 0                                                      # 0x428583
    total = 0                                                            # 0x428585
    last_bar = 0                                                         # 0x428587
    for bar in range(4):                                                 # 0x428589-0x428599
        if m.u8(building + 0x1e + bar) != 0:                             # 0x42858b-0x428590
            bars_in_use = bars_in_use + 1                                # 0x428592
            last_bar = bar                                               # 0x428593
    if bars_in_use != 0:                                                 # 0x42859b-0x42859d
        share = quotient(100, bars_in_use)                               # 0x42859f-0x4285a7
        for bar in range(4):                                             # 0x4285a9-0x4285bc
            if m.u8(building + 0x1e + bar) != 0:                         # 0x4285ab-0x4285b0
                m.set_u8(building + 0x19 + bar, share)                   # 0x4285b2
                total = total + share                                    # 0x4285b6
    m.set_u8(building + 0x19 + last_bar,
             m.u8(building + 0x19 + last_bar) + ((100 - (total & 0xff)) & 0xff))   # 0x4285be-0x4285c4
    return None


def case(random, labor, codes, shares):
    return {'arguments': {'building': {'record': 'building'}},
            'records': {'building': {'size': BUILDING_SIZE, 'fields': [
                [0x14, 'u16', labor], [0x19, 'u8', shares, 1], [0x1e, 'u8', codes, 1]]}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = {'arguments': {'building': 0}, 'second_seed': random.getrandbits(64), 'note': 'no building (pointer 0)'}
    yield c
    for labor in (0, 1, 0xffff):
        for used in range(16):
            codes = [(k + 3) if used >> k & 1 else 0 for k in range(4)] + [11]
            c = case(random, labor, codes, [7, 9, 200, 255, 40])
            c['note'] = 'labor left %d, bars 0 to 3 in use: %s' % (labor, [used >> k & 1 for k in range(4)])
            yield c
    for _ in range(runs):
        yield case(random, random.choice([0, 0, 0, random.randrange(65536)]),
                   [random.choice([0, 0, random.randrange(1, 256)]) for _ in range(5)],
                   [random.randrange(256) for _ in range(5)])
