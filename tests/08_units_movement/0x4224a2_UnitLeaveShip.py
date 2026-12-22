# Formula of 0x4224a2 UnitLeaveShip, from
# rewrite\pseudocode\08_units_movement\0x4224a2_UnitLeaveShip.md
# DebugLogMessageWrite 0x430287 is stubbed on both sides (answer 0): its call and argument (the text
# address) are compared.
ADDRESS = 0x4224a2
KEEP = 30
STUBS = {0x430287: 0}
UNIT_SIZE = 0x60


def formula(m, unit):
    if m.u32(unit + 0x48) != 0:                                              # 0x4224a9-0x4224ad
        ship = m.u32(unit + 0x48)                                            # 0x4224af
        slot = 0                                                             # 0x4224b2
        while True:
            if m.u32(ship + 0x48 + slot * 4) == unit:                        # 0x4224b4-0x4224b8
                m.set_u32(ship + 0x48 + slot * 4, 0)                         # 0x4224ba-0x4224bc
                m.set_u32(unit + 0x48, 0)                                    # 0x4224c0-0x4224c2
                return 1                                                     # 0x4224c5-0x4224ca
            slot += 1                                                        # 0x4224cc
            if not slot < 3:                                                 # 0x4224cd-0x4224d0
                break
        m.call(0x430287, 0x477ce5, site=0x4224d7)                            # 'Tried to Unlink unit from ship, ...'
    else:
        m.call(0x430287, 0x477d20, site=0x4224e3)                            # 'Unlinking unit from ship, ...'
    return 0                                                                 # 0x4224e8


def case(random, linked, slots):
    """linked: the unit's ship link is set. slots: 3 entries for the ship's cargo slots:
    'unit' (the unit itself), 'other' (another unit), None (empty)."""
    records = {'unit': {'size': UNIT_SIZE, 'fields': [[0x0, 'u16', random.randrange(1, 400)]]},
               'ship': {'size': UNIT_SIZE, 'fields': []},
               'other': {'size': UNIT_SIZE, 'fields': []}}
    if linked:
        records['unit']['fields'].append([0x48, 'ptr', {'record': 'ship'}])
    for slot, entry in enumerate(slots):
        if entry is not None:
            records['ship']['fields'].append([0x48 + 4 * slot, 'ptr', {'record': entry}])
    return {'arguments': {'unit': {'record': 'unit'}}, 'records': records}


def cases(random, runs):
    for k in range(3):
        slots = ['other'] * 3
        slots[k] = 'unit'
        c = case(random, True, slots)
        c['note'] = 'the unit in cargo slot %d' % k
        yield c
    c = case(random, True, ['unit', 'unit', None])
    c['note'] = 'the unit in two slots: only the first is cleared'
    yield c
    c = case(random, True, ['other', None, 'other'])
    c['note'] = 'linked, but not on the ship: DEBUG.TXT line, 0'
    yield c
    c = case(random, False, ['unit', None, None])
    c['note'] = 'not linked to a ship: DEBUG.TXT line, 0'
    yield c
    for _ in range(runs):
        yield case(random, random.random() < 0.85, [random.choice(['unit', 'other', None, None]) for _ in range(3)])
