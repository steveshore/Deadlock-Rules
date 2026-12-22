# Formula of 0x445cb7 SendBuildingBarShares, from
# rewrite\pseudocode\12_computer_players\0x445cb7_SendBuildingBarShares.md
# (written in session 180 lot C as a callee of 0x417800 ComputerPlayerOpeningScriptRun)
# Callee run as its formula file: BuildingBarSharesApply 0x4284eb.
# Stubbed on both sides (calls and arguments compared): SendCommand 0x446945 (answer 0); its logged arguments carry
# the packed shares.
ADDRESS = 0x445cb7
KEEP = 20
STUBS = {0x446945: 0}


def formula(m, territory, building, shares):
    shares_of_bars_2_and_3 = u32(m.u32(shares + 0xc) << 8) | m.u32(shares + 8)   # 0x445cc2-0x445cc8
    shares_of_bars_0_and_1 = u32(m.u32(shares + 4) << 8) | m.u32(shares + 0)     # 0x445ccb-0x445cd2
    m.call(0x446945, m.i8(territory + 0x20), 0x19, m.u16(building + 0), shares_of_bars_0_and_1,
           shares_of_bars_2_and_3, site=0x445ce3)                            # 0x445cd4-0x445ce3
    m.call(0x4284eb, building, shares, site=0x445cea)                        # 0x445ce8-0x445cea
    return None


def case(owner, identifier, shares):
    return {'arguments': {'territory': {'record': 'territory'}, 'building': {'record': 'building'}, 'shares': {'record': 'shares'}},
            'records': {'territory': {'size': 0x30, 'fields': [[0x20, 'i8', owner]]},
                        'building': {'size': 0x30, 'fields': [[0, 'u16', identifier], [0x19, 'u8', [0xee] * 5, 1]]},
                        'shares': {'size': 0x10, 'fields': [[0, 'u32', shares, 4]]}}}


def cases(random, runs):
    for owner, identifier, shares, note in ((3, 17, [0, 50, 50, 0], 'owner 3, shares 0, 50, 50, 0'),
                                            (-1, 0xffff, [100, 0, 0, 0], 'owner -1 sign-extended, identifier 0xffff'),
                                            (6, 0x8000, [0x1ff, 0x100, 0xffffffff, 7], 'shares above a byte: the or is not masked')):
        c = case(owner, identifier, shares)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case(random.choice([0, 3, 6, -1, random.randrange(-128, 128)]), random.getrandbits(16),
                   [random.choice([0, 10, 25, 50, 100, random.getrandbits(8), random.getrandbits(32)]) for _ in range(4)])
