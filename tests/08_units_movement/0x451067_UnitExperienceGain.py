# Formula of 0x451067 UnitExperienceGain, from
# rewrite\pseudocode\08_units_movement\0x451067_UnitExperienceGain.md
# EventMessagePost 0x437021 is stubbed: both sides log the call and its arguments, and it answers 0.
ADDRESS = 0x451067
KEEP = 30
STUBS = {0x437021: 0}
UNIT_SIZE = 0x38


def formula(m, unit):
    if m.i16(unit + 0x28) < 500:                                             # 0x45106e-0x451074
        gain = m.call(0x440678, 70, 0x4a72a4, site=0x45107d)                 # RandomBelowLimit(70, 'Give Experience')
        gain = (gain + 30) & 0xffff                                          # 0x451082
        m.set_u16(unit + 0x28, m.u16(unit + 0x28) + gain)                    # 0x451086
        rank = m.call(0x4239d9, m.i16(unit + 0x28), site=0x45108f)           # UnitRankFromExperience
        if rank != m.i16(unit + 0x2a):                                       # 0x451094-0x45109a
            m.set_u16(unit + 0x2a, rank)                                     # 0x45109c
            if rank == 1:                                                    # 0x4510a0-0x4510a5
                m.call(0x437021, m.i8(unit + 0x8), 2, unit + 0xb, 0, 0, 0, site=0x4510bd)
            elif rank == 2:                                                  # 0x4510a7-0x4510a8
                m.call(0x437021, m.i8(unit + 0x8), 3, unit + 0xb, 0, 0, 0, site=0x4510d5)
    return None          # the Returns cell: none (eax is left as the last callee left it)


def case(random, experience, rank, owner):
    return {'arguments': {'unit': {'record': 'unit'}},
            'records': {'unit': {'size': UNIT_SIZE, 'fields': [
                [0x8, 'i8', owner], [0xb, 'text', 'Unit %d' % owner], [0x28, 'i16', experience], [0x2a, 'i16', rank]]}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    for experience in (-32768, -1, 0, 29, 30, 69, 70, 99, 100, 330, 331, 370, 371, 400, 401, 499, 500, 501, 32767):
        for rank in (0, 1, 2):
            c = case(random, experience, rank, 3)
            c['note'] = 'experience %d, rank %d' % (experience, rank)
            yield c
    for _ in range(runs):
        yield case(random, random.choice([random.randrange(0, 520), sx16(random.getrandbits(16))]),
                   random.choice([0, 1, 2, 2, random.randrange(-3, 6)]), random.randrange(-1, 8))
