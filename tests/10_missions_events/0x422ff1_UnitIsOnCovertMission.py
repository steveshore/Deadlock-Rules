# Formula of 0x422ff1 UnitIsOnCovertMission, from rewrite\pseudocode\10_missions_events\0x422ff1_UnitIsOnCovertMission.md
ADDRESS = 0x422ff1
KEEP = 30
UNIT_SIZE = 0x5c


def formula(m, unit):
    if sx8(m.i8(unit + 0x25)) in (1, 2, 3, 5, 6, 4):                 # 0x422ff7-0x423029
        covert = 1                                                   # 0x42302b-0x423030
    else:
        covert = 0                                                   # 0x423032
    return covert                                                    # 0x423034-0x423035


def case(mission):
    return {'arguments': {'unit': {'record': 'unit'}},
            'records': {'unit': {'size': UNIT_SIZE, 'fields': [[0x25, 'i8', mission]]}}}


def cases(random, runs):
    for mission in list(range(-2, 10)) + [127, -128]:
        c = case(mission)
        c['note'] = 'mission %d' % mission
        yield c
    for _ in range(runs):
        yield case(random.choice([random.randrange(0, 8), sx8(random.getrandbits(8))]))
