# Formula of 0x44587e SendBuildingDemolish, from
# rewrite\pseudocode\03_territories\0x44587e_SendBuildingDemolish.md
# Stubbed on both sides (calls and arguments compared):
# - SendCommand 0x446945 (answer 0): its logged arguments are the command bytes sent.
# - BuildingDemolishWithRefund 0x428caa (184 bytes, three callees of its own; not of this lot's formula
#   files): answer 0; its logged arguments check the owner's player record address.
ADDRESS = 0x44587e
KEEP = 40
STUBS = {0x446945: 0, 0x428caa: 0}
TERRITORY_SIZE = 0x24


def formula(m, territory, square, unused):
    # 0x445884-0x44588a: unused = argument 3, square = argument 2, territory = argument 1
    m.call(0x446945, sx8(m.u8(territory + 0x20)), 0x16, m.i16(territory + 0x1a),   # 0x44588d-0x44589b
           square, unused, site=0x44589b)                                    # SendCommand
    m.call(0x428caa, u32(0x4ed50c + sx8(m.u8(territory + 0x20)) * 0x25e),   # 0x4458a0-0x4458b4
           territory, square, unused, site=0x4458b4)                         # BuildingDemolishWithRefund
    return None          # the Returns cell: none (eax is left as 0x428caa left it)


def case(random, owner, number, square, unused):
    return {'arguments': {'territory': {'record': 'territory'}, 'square': square, 'unused': unused},
            'records': {'territory': {'size': TERRITORY_SIZE, 'fields': [
                [0x1a, 'i16', number], [0x20, 'i8', owner]]}}}


def cases(random, runs):
    edges = [
        (0, 0, 0, 0, 'owner 0, territory 0, square 0'),
        (7, 127, 35, 0, 'owner 7, territory 127, square 35'),
        (-1, -1, 1, 0, 'owner -1 and territory -1: sign-extended; player record below 0x4ed50c'),
        (-128, -32768, 2, 0, 'owner -128, territory -32768'),
        (127, 32767, 3, 0, 'owner 127: the product past the eight records'),
        (2, 4, -1, 0xffffffff, 'square -1, unused 0xffffffff passed on'),
        (3, 9, 0x7fffffff, 0x12345678, 'square 0x7fffffff, unused nonzero'),
    ]
    for owner, number, square, unused, note in edges:
        c = case(random, owner, number, square, unused)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case(random, random.choice([random.randrange(0, 8), sx8(random.getrandbits(8))]),
                   random.choice([random.randrange(0, 128), sx16(random.getrandbits(16))]),
                   random.choice([random.randrange(0, 36), i32(random.getrandbits(32))]),
                   random.choice([0, 0, random.getrandbits(32)]))
