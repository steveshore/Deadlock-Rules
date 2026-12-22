# Formula of 0x42de4b BattlePathQueueAddCell, from
# rewrite\pseudocode\09_battles\0x42de4b_BattlePathQueueAddCell.md
ADDRESS = 0x42de4b
KEEP = 40
QUEUE = 0x4d1870                # 512 entries of 2 bytes: + 0 column, + 1 row
QUEUE_TAIL = 0x4d1c74           # i32, next free slot


def formula(m, column, row):
    tail = m.i32(QUEUE_TAIL)                                                 # 0x42de4e
    entry = u32(QUEUE + tail * 2)                                            # 0x42de53-0x42de55
    m.set_u8(entry, column & 0xff)                                           # 0x42de5b-0x42de5e
    m.set_u8(entry + 1, row & 0xff)                                          # 0x42de60-0x42de63
    tail = m.i32(QUEUE_TAIL)                                                 # 0x42de66
    m.set_u32(QUEUE_TAIL, remainder(tail + 1, 512))                          # 0x42de6b-0x42de7a
    return None


def case(random, column, row, tail):
    return {'arguments': {'column': column, 'row': row}, 'globals': [[QUEUE_TAIL, 'i32', tail]]}


def cases(random, runs):
    for tail, note in ((0, 'tail 0'), (1, 'tail 1'), (510, 'tail 510'), (511, 'tail 511: wraps to 0'),
                       (-1, 'tail -1: writes before the queue, then 0'), (-512, 'tail -512: remainder 0 after -511'),
                       (-513, 'tail -513: signed remainder -0'), (512, 'tail 512: past the queue, remainder 1')):
        c = case(random, 5, 7, tail)
        c['note'] = note
        yield c
    c = case(random, 0x12345678, 0xffffff9a, 3)
    c['note'] = 'arguments with high bits: only the low bytes are stored'
    yield c
    for _ in range(runs):
        yield case(random, random.getrandbits(32) if random.random() < 0.2 else random.randrange(27),
                   random.getrandbits(32) if random.random() < 0.2 else random.randrange(18),
                   random.choice([random.randrange(512), random.randrange(512), random.randrange(-512, 0)]))
