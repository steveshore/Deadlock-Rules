# Formula of 0x4284eb BuildingBarSharesApply, from
# rewrite\pseudocode\06_buildings\0x4284eb_BuildingBarSharesApply.md
# (written in session 180 lot C as a callee of 0x445cb7 SendBuildingBarShares)
# The shares are a heap record here; a calling formula may pass a scratch address for its stack array.
ADDRESS = 0x4284eb
KEEP = 20


def formula(m, building, shares):
    if building != 0:                                                        # 0x4284f4-0x4284f6
        m.set_u8(building + 0x19, m.u8(shares + 0))                          # 0x4284f8-0x4284fa
        m.set_u8(building + 0x1a, m.u8(shares + 4))                          # 0x4284fd-0x428500
        m.set_u8(building + 0x1b, m.u8(shares + 8))                          # 0x428503-0x428506
        m.set_u8(building + 0x1c, m.u8(shares + 0xc))                        # 0x428509-0x42850c
        total = (m.u8(shares + 0) + m.u8(shares + 4) + m.u8(shares + 8) + m.u8(shares + 0xc)) & 0xff   # 0x42850f-0x428517
        m.set_u8(building + 0x1d, (100 - total) & 0xff)                      # 0x42851a-0x42851e
    return None


def case(shares, none=False):
    return {'arguments': {'building': 0 if none else {'record': 'building'}, 'shares': {'record': 'shares'}},
            'records': {'building': {'size': 0x30, 'fields': [[0x19, 'u8', [0xee] * 5, 1]]},
                        'shares': {'size': 0x10, 'fields': [[0, 'u32', shares, 4]]}}}


def cases(random, runs):
    for shares, note in (([0, 0, 0, 0], 'all 0: bar 4 gets 100'), ([25, 25, 25, 25], 'sum 100: bar 4 gets 0'),
                         ([50, 60, 0, 0], 'sum 110: bar 4 wraps to 246'), ([0x1ff, 0x100, 3, 0xffffffff], 'only the low bytes'),
                         ([200, 200, 0, 0], 'sum 400 wraps to 144 in 8 bits')):
        c = case(shares)
        c['note'] = note
        yield c
    c = case([10, 20, 30, 40], none=True)
    c['note'] = 'building 0: nothing written'
    yield c
    for _ in range(runs):
        yield case([random.choice([0, 10, 25, 50, 100, random.getrandbits(8), random.getrandbits(32)]) for _ in range(4)],
                   none=random.random() < 0.05)
