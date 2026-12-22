# Formula of 0x4216e5 SpriteScriptSwitchOnVariable, from
# rewrite\pseudocode\14_graphics\0x4216e5_SpriteScriptSwitchOnVariable.md
ADDRESS = 0x4216e5
KEEP = 30


def formula(m, script_pointer_address, value):
    script_pointer = m.u32(script_pointer_address)                           # 0x4216e8-0x4216eb
    value = i32(value)                                                       # 0x4216ed-0x4216f0
    m.set_u32(script_pointer_address, m.u32(u32(script_pointer + value * 4)))   # 0x4216f2-0x4216f5, no bounds check
    return None


TABLE_ENTRIES = 8


def case(random, value, table_offset):
    return {'arguments': {'script_pointer_address': {'record': 'holder'}, 'value': value},
            'records': {'holder': {'size': 4, 'fields': [[0, 'ptr', {'record': 'table', 'offset': table_offset}]]},
                        'table': {'size': 4 * TABLE_ENTRIES + 8,
                                  'fields': [[0, 'u32', [random.getrandbits(32) for _ in range(TABLE_ENTRIES + 2)]]]}}}


def cases(random, runs):
    for value, offset, note in ((0, 0, 'entry 0'), (1, 0, 'entry 1'), (7, 0, 'last entry'),
                                (8, 0, 'one past the table: no bounds check'),
                                (-1, 8, 'value -1 from a pointer inside the table'),
                                (-4, 0, 'value -4: reads the holder record itself (no bounds check)'),
                                (3, 2, 'a pointer not on a 4-byte boundary')):
        c = case(random, value, offset)
        c['note'] = note
        yield c
    for _ in range(runs):
        offset = random.choice([0, 0, 4, 8])
        yield case(random, random.randrange(-(offset // 4), TABLE_ENTRIES + 2 - offset // 4), offset)
