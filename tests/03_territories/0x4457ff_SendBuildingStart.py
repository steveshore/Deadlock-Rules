# Formula of 0x4457ff SendBuildingStart, from
# rewrite\pseudocode\03_territories\0x4457ff_SendBuildingStart.md
# Stubbed on both sides (calls and arguments compared):
# - SendCommand 0x446945 (answer 0): its logged arguments are the command bytes sent.
# - BuildingStart 0x429329 (364 bytes, six callees of its own; not of this lot's formula files): a function
#   stub built from its arguments: 0 (not started) when the type's two low bits are 0, else the address
#   territory + 0x40 + 2 x (square & 3), where the case sets the "building number" words.
ADDRESS = 0x4457ff
KEEP = 40


def building_start(arguments):
    """Stub of 0x429329 (territory, type, square)."""
    territory, building_type, square = arguments
    if building_type & 3 == 0:
        return 0
    return u32(territory + 0x40 + 2 * (square & 3))


STUBS = {0x429329: building_start, 0x446945: 0}
TERRITORY_SIZE = 0x48


def formula(m, territory, building_type, square):
    building_type = i32(building_type)                                       # 0x445805
    building = m.call(0x429329, territory, building_type, square, site=0x445810)   # BuildingStart
    if building != 0:                                                        # 0x445817-0x445819
        m.call(0x446945, sx8(m.u8(territory + 0x20)), 0x15,                  # 0x44581b-0x445833 SendCommand
               u32(building_type << 8) | u32(m.i16(territory + 0x1a)),
               m.u16(building), square, site=0x445833)
    return building                                                          # 0x445838


def case(random, owner, number, building_type, square, numbers):
    return {'arguments': {'territory': {'record': 'territory'}, 'type': building_type, 'square': square},
            'records': {'territory': {'size': TERRITORY_SIZE, 'fields': [
                [0x1a, 'i16', number], [0x20, 'i8', owner], [0x40, 'u16', numbers, 2]]}}}


def cases(random, runs):
    edges = [
        (0, 0, 4, 0, 'type 4: not started (stub answers 0), nothing sent'),
        (0, 0, 0, 0, 'type 0: not started, nothing sent'),
        (1, 5, 1, 0, 'started: owner 1, territory 5, type 1, square 0'),
        (7, 127, 3, 35, 'owner 7, square 35'),
        (-1, -1, 1, 1, 'owner -1 and territory number -1: sign-extended, the or covers the type bits'),
        (-128, -32768, 0x7f, 2, 'owner -128, territory -32768'),
        (3, 32767, 0x7fffff, 3, 'type 0x7fffff: the shift keeps 32 bits'),
        (3, 12, 0x1000001, 3, 'type 0x1000001: the shift drops the top byte'),
        (3, 12, -1, 3, 'type -1: shifted, wraps'),
        (2, 0, 2, -1, 'square -1 passed through'),
        (2, 0x40, 0x22, 0x7fffffff, 'square 0x7fffffff'),
    ]
    for owner, number, building_type, square, note in edges:
        for numbers in ([0, 0, 0, 0], [0xffff, 0x8000, 0x7fff, 1]):
            c = case(random, owner, number, building_type, square, numbers)
            c['note'] = note + ', building numbers %s' % numbers
            yield c
    for _ in range(runs):
        yield case(random, random.choice([random.randrange(0, 8), sx8(random.getrandbits(8))]),
                   random.choice([random.randrange(0, 128), sx16(random.getrandbits(16))]),
                   random.choice([random.randrange(0, 64), i32(random.getrandbits(32))]),
                   random.choice([random.randrange(0, 36), i32(random.getrandbits(32))]),
                   [random.getrandbits(16) for _ in range(4)])
