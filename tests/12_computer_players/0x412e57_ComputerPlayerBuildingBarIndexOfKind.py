# Formula of 0x412e57 ComputerPlayerBuildingBarIndexOfKind, from
# rewrite\pseudocode\12_computer_players\0x412e57_ComputerPlayerBuildingBarIndexOfKind.md
# (written in session 180 lot C as a callee of 0x416c7c and 0x417800)
ADDRESS = 0x412e57
KEEP = 30


def formula(m, building, kind):
    for index in range(5):                                                   # 0x412e61, 0x412e6d-0x412e70
        if m.i8(building + 0x1e + index) == kind:                            # 0x412e63-0x412e6a
            return index                                                     # done
    return -1                                                                # 0x412e72


def case(codes, kind):
    return {'arguments': {'building': {'record': 'building'}, 'kind': kind},
            'records': {'building': {'size': 0x30, 'fields': [[0x1e, 'i8', codes, 1]]}}}


def cases(random, runs):
    for codes, kind, note in (([0, 15, 16, 0, 0], 15, 'energy at bar 1'), ([0, 15, 16, 0, 0], 16, 'bar 2'),
                              ([0, 15, 16, 0, 0], 0, 'kind 0: the first empty bar'), ([1, 2, 3, 4, 5], 5, 'the last bar'),
                              ([1, 2, 3, 4, 5], 6, 'no bar of the kind: -1'), ([7, 7, 7, 7, 7], 7, 'the first of equal bars'),
                              ([-1, 0, 0, 0, 0], -1, 'kind -1 matches the byte 0xff'),
                              ([-1, 0, 0, 0, 0], 255, 'kind 255 does not match the signed byte -1'),
                              ([0, 0, 0, 0, 0x7f], 0x7f, 'byte 0x7f'), ([0, 0, 0, 0, -128], -128, 'byte -128')):
        c = case(codes, kind)
        c['note'] = note
        yield c
    for _ in range(runs):
        codes = [random.choice([0, 3, 4, 5, 7, 12, 13, 14, 15, 16, 17, random.randrange(-128, 128)]) for _ in range(5)]
        kind = random.choice([random.choice(codes), 15, 0, random.randrange(-130, 260), i32(random.getrandbits(32))])
        yield case(codes, kind)
