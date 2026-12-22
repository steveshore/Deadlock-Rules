# Formula of 0x450634 ComputerTaskForceAttackCommittedBattleOrdersSet, from
# rewrite\pseudocode\12_computer_players\0x450634_ComputerTaskForceAttackCommittedBattleOrdersSet.md
# SendUnitOrdersAndName 0x4463e1 (a send routine) is stubbed on both sides: its calls and arguments are
# logged and compared, it answers nothing. ComputerTaskForceAttackBattleOrderAllowedCheck 0x450353,
# FirstGeneratorNext 0x440696 and UnitIsOnCovertMission 0x422ff1 run as the exe's own code and as their
# formula files.
ADDRESS = 0x450634
KEEP = 24
STUBS = {0x4463e1: None}
TASK_FORCE_SIZE = 0x84
UNIT_SIZE = 0x5c
PLAYER_RACE = 0x4ed50e
BERSERK_SWITCH = 0x4b877a
JUGGERNAUT_SWITCH = 0x4b8788


def formula(m, task_force):
    slot = 0                                                                 # 0x45063c
    while True:
        if m.i16(task_force + 0x24 + slot * 2) > 0:                          # 0x45063e-0x450644
            unit = m.u32(task_force + 0x44 + slot * 4)                       # 0x45064a
            if m.i8(unit + 0x25) < 13 or m.i8(unit + 0x25) > 19:             # 0x45064e-0x450662
                if m.call(0x450353, unit, 2, site=0x45066e) != 0:            # 0x450668-0x450675
                    m.set_u8(unit + 0x24, 2)                                 # 0x450677-0x45067b
                    m.set_u8(unit + 0x26, 100)                               # 0x45067f-0x450687
                elif m.call(0x450353, unit, 1, site=0x45068f) != 0 and slot > 3:   # 0x450689-0x45069b
                    m.set_u8(unit + 0x24, 1)                                 # 0x45069d-0x4506a1
                    m.set_u8(unit + 0x26, 100)                               # 0x4506a5-0x4506ad
                else:
                    m.set_u8(unit + 0x24, 3)                                 # 0x4506af-0x4506b3
                    roll = m.call(0x440696, site=0x4506b7)                   # 0x4506b7
                    retreat = (roll % 50 + 50) & 0xff                        # 0x4506bc-0x4506c5
                    m.set_u8(unit + 0x26, retreat)                           # 0x4506c8-0x4506cc
                if m.call(0x422ff1, unit, site=0x4506d3) != 0:               # 0x4506cf-0x4506da
                    m.set_u8(unit + 0x25, 0)                                 # 0x4506dc-0x4506e0
                m.call(0x4463e1, unit, 0, site=0x4506ea)                     # 0x4506e4-0x4506ea
        slot = slot + 1                                                      # 0x4506ef
        if not slot < 16:                                                    # 0x4506f0-0x4506f3
            break
    return None


def unit_fields(random, unit_class=None, owner=None, mission=None):
    return [[0x7, 'i8', random.choice([1, 1, 1, 0, 2, 3, 5]) if unit_class is None else unit_class],
            [0x8, 'i8', random.randrange(7) if owner is None else owner],
            [0x24, 'u8', random.randrange(4)],
            [0x25, 'i8', random.choice([0, 0, 1, 4, 6, 7, 12, 13, 16, 19, 20, random.randrange(-128, 128)])
             if mission is None else mission],
            [0x26, 'u8', random.randrange(256)]]


def case(random, words, units, races=None, switches=None, unit_records=None):
    """words: 16 member words; units: 16 unit numbers or None; unit_records: fields per unit number."""
    fields = []
    records = {}
    for slot in range(16):
        fields.append([0x24 + 2 * slot, 'i16', words[slot]])
        if units[slot] is not None:
            name = 'unit%d' % units[slot]
            if name not in records:
                records[name] = {'size': UNIT_SIZE, 'fields': (unit_records or {}).get(units[slot]) or unit_fields(random)}
            fields.append([0x44 + 4 * slot, 'ptr', {'record': name}])
    races = races or [random.randrange(7) for _ in range(7)]
    globals_ = [[PLAYER_RACE + p * 0x25e, 'i8', races[p]] for p in range(7)]
    switches = switches or [(random.choice([0, 1]), random.choice([0, 1])) for _ in range(7)]
    for r in range(7):
        globals_ += [[BERSERK_SWITCH + 2 * r, 'u16', switches[r][0]], [JUGGERNAUT_SWITCH + 2 * r, 'u16', switches[r][1]]]
    records = dict([('task_force', {'size': TASK_FORCE_SIZE, 'fields': fields})] + list(records.items()))
    return {'arguments': {'task_force': {'record': 'task_force'}}, 'records': records, 'globals': globals_,
            'first_seed': random.getrandbits(32)}


def cases(random, runs):
    all_units = list(range(16))
    c = case(random, [0] * 16, [None] * 16)
    c['note'] = 'no member word above 0: nothing'
    yield c
    c = case(random, [-5] * 16, all_units)
    c['note'] = 'unit pointers but member words below 0: nothing'
    yield c
    for mission in (12, 13, 19, 20, -1, 1, 6, 7):
        records = {u: unit_fields(random, mission=mission) for u in all_units}
        c = case(random, [100 + s for s in range(16)], all_units, unit_records=records)
        c['note'] = 'every unit on mission %d' % mission
        yield c
    for switches, label in (((0, 0), 'no race switch'), ((1, 0), 'Berserk only'), ((0, 1), 'Juggernaut only'),
                            ((1, 1), 'both switches')):
        records = {u: unit_fields(random, unit_class=1, mission=0) for u in all_units}
        c = case(random, [1] * 16, all_units, switches=[switches] * 7, unit_records=records)
        c['note'] = 'infantry in all 16 slots, %s (Berserk only from slot 4)' % label
        yield c
    c = case(random, [32767] + [0] * 15, [3] + [None] * 15)
    c['note'] = 'member word 32767, slot 0 only'
    yield c
    c = case(random, [1, 1, 1] + [0] * 13, [2, 2, 2] + [None] * 13)
    c['note'] = 'the same unit in three slots: orders set three times'
    yield c
    for _ in range(runs):
        units = [random.randrange(16) if random.random() < 0.6 else None for _ in range(16)]
        words = [random.randrange(1, 400) if (u is not None and random.random() < 0.9) else
                 random.choice([0, -random.randrange(1, 11)]) for u in units]
        yield case(random, words, units)
