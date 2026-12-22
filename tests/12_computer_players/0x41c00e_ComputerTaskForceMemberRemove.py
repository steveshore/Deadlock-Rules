# Formula of 0x41c00e ComputerTaskForceMemberRemove, from
# rewrite\pseudocode\12_computer_players\0x41c00e_ComputerTaskForceMemberRemove.md
# DebugLogMessageWrite 0x430287 is stubbed on both sides (the call and its text address compared).
# Recursive for a Sea Transport's cargo (m.call runs this formula again).
ADDRESS = 0x41c00e
KEEP = 24
STUBS = {0x430287: None}
TASK_FORCES = 0x4b6904
TEMPLATES = 0x476b30


def formula(m, unit):
    if m.u16(unit + 0x36) == 0:                                              # 0x41c016-0x41c01b
        return
    owner = m.i8(unit + 0x8)                                                 # 0x41c021
    task_force = i32(owner * 0x420)                                          # 0x41c025
    task_force_number = m.i16(unit + 0x36)                                   # 0x41c02b
    record_offset = i32(task_force_number * 0x84)                            # 0x41c02f
    task_force = u32(task_force + record_offset + 0x4b6880)                  # 0x41c035-0x41c037
    slot = 0                                                                 # 0x41c03d
    while True:
        if unit == m.u32(u32(task_force + 0x44 + slot * 4)):                 # 0x41c042-0x41c046
            break
        if slot < 16:                                                        # 0x41c048-0x41c04b
            slot = slot + 1                                                  # 0x41c041
        else:
            break
    if slot >= 16:                                                           # 0x41c04d-0x41c050
        m.call(0x430287, 0x47700c, site=0x41c057)                            # 0x41c052-0x41c057
        return
    m.set_u32(u32(task_force + 0x44 + slot * 4), 0)                          # 0x41c060
    template = u32((m.u32(task_force) << 6) + TEMPLATES)                     # 0x41c064-0x41c069
    wanted_class = m.u16(u32(template + slot * 4))                           # 0x41c06f
    m.set_u16(u32(task_force + 0x24 + slot * 2), (0 - wanted_class) & 0xffff)  # 0x41c073-0x41c076
    m.set_u16(unit + 0x36, 0)                                                # 0x41c07b
    if m.i8(unit + 0x6) == 12:                                               # 0x41c081-0x41c088
        cargo_slot = 0                                                       # 0x41c08a
        while True:
            if m.u32(unit + 0x48 + cargo_slot * 4) != 0:                     # 0x41c08c-0x41c091
                m.call(0x41c00e, m.u32(unit + 0x48 + cargo_slot * 4), site=0x41c097)   # 0x41c093-0x41c09c
            elif m.u32(unit + 0x48) != 0:                                    # 0x41c09e-0x41c0a2
                m.call(0x41c00e, m.u32(unit + 0x48), site=0x41c0a7)          # 0x41c0a4-0x41c0a7
            cargo_slot = cargo_slot + 1                                      # 0x41c0ac
            if not cargo_slot < 3:                                           # 0x41c0ad-0x41c0b0
                break


def unit_fields(unit_type, owner, number, cargo=()):
    f = [[0x6, 'i8', unit_type], [0x8, 'i8', owner], [0x36, 'u16', number]]
    for k, name in enumerate(cargo):
        if name:
            f.append([0x48 + 4 * k, 'u32', {'record': name}])
    return f


def make_case(random, owner, index, kind, slot, unit_type=1, number=None, cargo=None, cargo_in=None, extra=0):
    """The unit (record 'unit') in slot `slot` (None: in no slot) of task force `index` of `owner`.
    cargo: [name or None] x 3; cargo_in: {name: slot or None} for the cargo units (same task force)."""
    base = TASK_FORCES + owner * 0x420 + index * 0x84
    g = [[base, 'u32', kind]]
    records = {'unit': {'size': 0x5c, 'fields': unit_fields(unit_type, owner, index + 1 if number is None else number,
                                                            cargo or ())}}
    if slot is not None:
        g.append([base + 0x44 + 4 * slot, 'ptr', {'record': 'unit'}])
        g.append([base + 0x24 + 2 * slot, 'i16', random.randrange(1, 400)])
    for name, cslot in (cargo_in or {}).items():
        records[name] = {'size': 0x5c, 'fields': unit_fields(random.choice([1, 2, 7]), owner, index + 1)}
        if cslot is not None:
            g.append([base + 0x44 + 4 * cslot, 'ptr', {'record': name}])
    for _ in range(extra):
        s = random.randrange(16)
        if s != slot and all(s != v for v in (cargo_in or {}).values()):
            g.append([base + 0x44 + 4 * s, 'u32', random.getrandbits(32)])
    g.append([base + 0x84, 'u32', random.getrandbits(32)])
    return {'arguments': {'unit': {'record': 'unit'}}, 'globals': g, 'records': records}


def cases(random, runs):
    c = make_case(random, 2, 3, 3, 4, number=0)
    c['note'] = 'in no task force (+0x36 = 0): nothing'
    yield c
    for slot in (0, 15):
        c = make_case(random, 2, 3, 3, slot)
        c['note'] = 'Attack task force, slot %d' % slot
        yield c
    c = make_case(random, 2, 3, 13, None, extra=5)
    c['note'] = 'in none of the 16 slots: debug line'
    yield c
    c = make_case(random, 0, 0, 6, 2)
    c['note'] = 'player 0, task force 0, Spy kind'
    yield c
    c = make_case(random, 6, 7, 13, 5)
    c['note'] = 'player 6, task force 7, OwnSeas kind'
    yield c
    c = make_case(random, 3, 1, 3, 1, unit_type=12, cargo=['a', 'b', 'c'], cargo_in={'a': 2, 'b': 3, 'c': 9})
    c['note'] = 'a Sea Transport with three cargo units in the same task force'
    yield c
    c = make_case(random, 3, 1, 3, 1, unit_type=12, cargo=['a', None, 'b'], cargo_in={'a': 2, 'b': None})
    c['note'] = 'a Sea Transport, cargo slot 1 empty (cargo slot 0 again), one cargo unit in no slot'
    yield c
    c = make_case(random, 3, 1, 3, 1, unit_type=12, cargo=[None, None, None])
    c['note'] = 'an empty Sea Transport'
    yield c
    for _ in range(runs):
        owner, index = random.randrange(7), random.randrange(8)
        kind = random.choice([3, 6, 9, 13, random.randrange(15)])
        unit_type = random.choice([1, 2, 12, 12, random.randrange(30)])
        cargo, cargo_in = None, None
        if unit_type == 12:
            cargo = [random.choice([None, 'a', 'b', 'c']) for _ in range(3)]
            cargo_in = {n: random.choice([None, random.randrange(16)]) for n in set(cargo) if n}
            taken = set()
            for n in list(cargo_in):
                if cargo_in[n] in taken:
                    cargo_in[n] = None
                taken.add(cargo_in[n])
        slot = random.choice([None, random.randrange(16), random.randrange(16)])
        if cargo_in and slot in cargo_in.values():
            slot = None
        yield make_case(random, owner, index, kind, slot, unit_type=unit_type, cargo=cargo, cargo_in=cargo_in,
                        extra=random.randrange(4))
