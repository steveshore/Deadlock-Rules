# Formula of 0x42ee56 BattleRecordOpenAndPrepareField, from
# rewrite\pseudocode\09_battles\0x42ee56_BattleRecordOpenAndPrepareField.md
# The memory fill 0x45f34c runs as the exe's own code and as its formula file (the field and the cover layer).
# BattleFieldFillFromSettlementSquares 0x42c2bd (lot A of session 180) runs as its formula file when one exists
# (FILL_REAL below), else it is stubbed on both sides (answer None) and its call and argument are compared.
import glob as _glob
import os as _os

ADDRESS = 0x42ee56
KEEP = 24
FILL_REAL = bool(_glob.glob(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '0x42c2bd_*.py')))
STUBS = {} if FILL_REAL else {0x42c2bd: None}

RECORD_COUNT = 0x4bfdb8
RECORDS = 0x4d03c4
BATTLE = 0x4d10c4
TICK = 0x4bfdc0
END_TICK = 0x4bfdc4
DEFENDERS_ALIVE = 0x4bfdd0
ATTACKERS_ALIVE = 0x4bfdcc
BATTLE_SEED = 0x4d1864
FIELD = 0x4d10cc
COVER = 0x4d12b2


def formula(m, territory, defender, attacker, settlement_field):
    territory = u32(territory)
    settlement_field = u32(settlement_field)                           # 0x42ee5b
    record_pointer = BATTLE                                            # 0x42ee61
    m.set_u32(TICK, 0)                                                 # 0x42ee66-0x42ee68
    m.set_u32(END_TICK, -1)                                            # 0x42ee6e
    m.set_u32(DEFENDERS_ALIVE, 0)                                      # 0x42ee78-0x42ee7a
    m.set_u32(ATTACKERS_ALIVE, 0)                                      # 0x42ee80
    record = u32(RECORDS + m.u32(RECORD_COUNT) * 0x68)                 # 0x42ee86-0x42ee8d
    m.set_u32(record_pointer, record)                                  # 0x42ee93
    m.set_u32(RECORD_COUNT, m.u32(RECORD_COUNT) + 1)                   # 0x42ee95
    m.set_u32(record + 0x2, territory)                                 # 0x42ee9b-0x42ee9d
    m.set_u16(record + 0x6, defender & 0xffff)                         # 0x42eea0-0x42eea6
    m.set_u16(record + 0x8, attacker & 0xffff)                         # 0x42eeaa-0x42eeb0
    m.set_u8(record + 0xb, settlement_field & 0xff)                    # 0x42eeb4-0x42eeb6
    m.set_u32(record + 0x5c, 0)                                        # 0x42eeb9-0x42eebd
    m.set_u32(record + 0x58, 0)                                        # 0x42eec0-0x42eec2
    m.set_u32(record + 0x64, 0)                                        # 0x42eec5-0x42eec9
    m.set_u32(record + 0x60, 0)                                        # 0x42eecc-0x42eece
    m.set_u8(record + 0xa, 0)                                          # 0x42eed1-0x42eed3
    m.set_u32(BATTLE_SEED, m.i16(record + 0x0))                        # 0x42eed7-0x42eedc
    if settlement_field != 0:                                          # 0x42eee1-0x42eee3
        m.call(0x42c2bd, territory + 0x140, site=0x42eeec)             # BattleFieldFillFromSettlementSquares
    else:
        m.call(0x45f34c, FIELD, 0, 0x1e6, site=0x42eefc)               # memset: field to 0
        m.call(0x45f34c, COVER, 0, 0x1e6, site=0x42ef10)               # memset: cover layer to 0
        if m.u8(territory + 0x21) == 0:                                # 0x42ef1b-0x42ef1f
            m.call(0x45f34c, FIELD, 0x60, 0x1e6, site=0x42ef2a)        # memset: every cell water
    return None


def open_case(random, count=None, terrain=None, settlement=None, defender=None, attacker=None, note=None):
    count = random.choice([0, 0, 1, 5, 30, 31]) if count is None else count
    g = [[RECORD_COUNT, 'u32', count], [BATTLE, 'u32', random.getrandbits(32)],
         [TICK, 'u32', random.randrange(800)], [END_TICK, 'i32', random.choice([-1, 200, 751])],
         [DEFENDERS_ALIVE, 'u32', random.randrange(5)], [ATTACKERS_ALIVE, 'u32', random.randrange(5)],
         [BATTLE_SEED, 'u32', random.getrandbits(32)]]
    record = RECORDS + count * 0x68
    if record + 0x68 <= 0x4d10c4:
        g.append([record + 0x0, 'u16', random.choice([0, 1, 0x7fff, 0x8000, 0xffff, random.getrandbits(16)])])
        # junk in the record's other fields, all overwritten
        g += [[record + o, 'u32', random.getrandbits(32)] for o in (0x2, 0x58, 0x5c, 0x60, 0x64)]
        g += [[record + o, 'u16', random.getrandbits(16)] for o in (0x6, 0x8)]
        g += [[record + o, 'u8', random.getrandbits(8)] for o in (0xa, 0xb, 0xc, 0xd)]
    # a few field and cover cells with old values
    for _ in range(random.randrange(0, 6)):
        g.append([FIELD + random.randrange(486), 'u8', random.randrange(1, 256)])
        g.append([COVER + random.randrange(486), 'u8', random.randrange(1, 256)])
    terrain = random.choice([0, 1, 1, 2, 3]) if terrain is None else terrain
    records = {'territory': {'size': 0x6ce, 'fields': [[0x21, 'u8', terrain], [0x20, 'u8', random.randrange(7)]]}}
    if FILL_REAL:
        # the square records the settlement fill reads (+ 2 type, + 0x10 road links) and 0x478f44 (replay flag)
        for square in range(36):
            records['territory']['fields'].append([0x140 + square * 32 + 0x2, 'i16', random.choice([0, 1, 2, 3, 4, 5, 6, 7])])
            records['territory']['fields'].append([0x140 + square * 32 + 0x10, 'u8', random.choice([0, 0, 1, 2, 4, 8, 15])])
        g.append([0x478f44, 'u32', random.choice([0, 0, 1])])
    c = {'globals': g, 'records': records,
         'arguments': {'territory': {'record': 'territory'},
                       'defender': random.choice([0, 1, 2, 6, 7, 0xffff, random.getrandbits(32)]) if defender is None else defender,
                       'attacker': random.choice([0, 1, 2, 6, 0x10003, random.getrandbits(32)]) if attacker is None else attacker,
                       'settlement_field': random.choice([0, 0, 1]) if settlement is None else settlement}}
    if note:
        c['note'] = note
    return c


def cases(random, runs):
    yield open_case(random, count=0, terrain=0, settlement=0, note='first record, ocean, open field: field all water')
    yield open_case(random, count=0, terrain=1, settlement=0, note='first record, land, open field: field and cover all 0')
    yield open_case(random, count=3, terrain=2, settlement=1, note='settlement field: the fill 0x42c2bd of territory + 0x140')
    yield open_case(random, count=31, terrain=0, settlement=1, note='last record (31), ocean with the settlement flag: the fill, no water')
    # A record count of 32 is left out: record 32 is 0x4d10c4, the current battle record pointer itself, and the
    # code reads the pointer again from 0x4d10c4 for each field it writes (0x42ee9b, 0x42eea0, 0x42eeaa, ...),
    # where the pseudocode keeps it in a local; the exe then faults at 0x42eea6 (finding of session 180, lot B).
    # The count cannot be 32 here in a game: 0x42c88a sets it back to 0 once it reaches 32.
    yield open_case(random, count=4, terrain=1, settlement=0x100, note='settlement flag 0x100: stored as byte 0, still the fill')
    yield open_case(random, count=4, terrain=0, settlement=0x80000000, note='settlement flag 0x80000000')
    yield open_case(random, count=2, terrain=3, settlement=0, defender=0x12345, attacker=0xfffffffe,
                    note='player numbers above 16 bits: the lower 16 bits are stored')
    for _ in range(runs):
        yield open_case(random)
