# Formula of 0x448f48 ScreenColumnTopTableFill, from
# rewrite\pseudocode\14_graphics\0x448f48_ScreenColumnTopTableFill.md
# (a callee of 0x449bd3, lot G). Writes all 1,280 entries of the column top table 0x575468 (5,120 bytes
# a run), so few vectors are kept.
ADDRESS = 0x448f48
KEEP = 8
COLUMN_TOP = 0x575468


def formula(m, top_value):
    screen_column = 0                                                 # 0x448f4e
    while True:                                                       # 0x448f50-0x448f5d
        m.set_u32(COLUMN_TOP + screen_column * 4, top_value)
        screen_column += 1
        if not screen_column < 0x500:
            break
    return None


def cases(random, runs):
    for value in (0, 1, 480, 0x7fffffff, 0x80000000, 0xffffffff):
        yield {'arguments': {'top_value': value}, 'note': 'top value 0x%x' % value,
               'globals': [[COLUMN_TOP + 4 * k, 'u32', random.getrandbits(32)] for k in (0, 1, 1279)]}
    for _ in range(runs // 8):
        yield {'arguments': {'top_value': random.choice([random.randrange(0, 1024), random.getrandbits(32)])}}
