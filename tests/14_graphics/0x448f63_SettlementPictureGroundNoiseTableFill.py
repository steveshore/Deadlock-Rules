# Formula of 0x448f63 SettlementPictureGroundNoiseTableFill, from
# rewrite\pseudocode\14_graphics\0x448f63_SettlementPictureGroundNoiseTableFill.md
# (a callee of 0x449bd3, lot G). 192 draws of the first generator (FirstGeneratorNext 0x440696 runs as its
# own formula file), site 0x448f69.
ADDRESS = 0x448f63
KEEP = 10
NOISE_TABLE, NOISE_INDEX = 0x577c68, 0x577f68


def formula(m):
    index = 0                                                         # 0x448f67
    while True:                                                       # 0x448f69-0x448f7f
        value = m.call(0x440696, site=0x448f69)                       # FirstGeneratorNext
        m.set_u32(NOISE_TABLE + index * 4, value & 0x7f)              # 0x448f6e-0x448f71
        index += 1                                                    # 0x448f78
        if not index < 192:
            break
    m.set_u32(NOISE_INDEX, 0)                                         # 0x448f81-0x448f83
    return None


def cases(random, runs):
    for seed in (0, 1, 0x7fffffff, 0x80000000, 0xffffffff):
        yield {'first_seed': seed, 'note': 'first seed 0x%x' % seed,
               'globals': [[NOISE_INDEX, 'i32', 77]]}
    for _ in range(runs // 4):
        yield {'first_seed': random.getrandbits(32), 'globals': [[NOISE_INDEX, 'i32', random.randrange(-5, 200)]]}
