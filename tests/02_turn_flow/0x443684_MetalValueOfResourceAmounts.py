# Formula of 0x443684 MetalValueOfResourceAmounts, from
# rewrite\pseudocode\02_turn_flow\0x443684_MetalValueOfResourceAmounts.md
ADDRESS = 0x443684
KEEP = 30


def formula(m, paid):
    value = i32(m.i32(paid + 0x1c) * 10)                             # 0x44368a-0x44368f triidium x 10
    value = i32(value + m.i32(paid + 0x14) * 5)                      # 0x443692-0x443698 steel x 5
    value = i32(value + m.i32(paid + 0x18) * 5)                      # 0x44369a-0x4436a0 endurium x 5
    value = i32(value + m.i32(paid + 0x10))                          # 0x4436a2 iron x 1
    return value                                                     # 0x4436a5


def case(iron, steel, endurium, triidium):
    return {'arguments': {'amounts': {'record': 'amounts'}},
            'records': {'amounts': {'size': 0x30, 'fields': [
                [0x10, 'i32', iron], [0x14, 'i32', steel], [0x18, 'i32', endurium], [0x1c, 'i32', triidium]]}}}


def cases(random, runs):
    edges = [(0, 0, 0, 0), (1, 1, 1, 1), (-1, -1, -1, -1), (100, 0, 0, 0), (0, 100, 0, 0), (0, 0, 100, 0),
             (0, 0, 0, 100), (2 ** 31 - 1, 0, 0, 1), (0, 0, 0, 2 ** 31 - 1), (-2 ** 31, -2 ** 31, -2 ** 31, -2 ** 31),
             (0, 429496730, 0, 0), (0, 0, 0, 214748365)]
    for e in edges:
        c = case(*e)
        c['note'] = 'iron %d, steel %d, endurium %d, triidium %d' % e
        yield c
    for _ in range(runs):
        pick = lambda: random.choice([random.randrange(0, 1000), random.randrange(-1000, 1000), i32(random.getrandbits(32))])
        yield case(pick(), pick(), pick(), pick())
