# Formula of 0x42de83 BattlePathQueueTakeCell, from
# rewrite\pseudocode\09_battles\0x42de83_BattlePathQueueTakeCell.md
ADDRESS = 0x42de83
KEEP = 40
QUEUE = 0x4d1870                # 512 entries of 2 bytes: + 0 column, + 1 row
QUEUE_HEAD = 0x4d1c70           # i32, next entry to take
QUEUE_TAIL = 0x4d1c74           # i32, next free slot


def formula(m, column_out, row_out):
    head = m.i32(QUEUE_HEAD)                                                 # 0x42de86
    if head == m.i32(QUEUE_TAIL):                                            # 0x42de8b-0x42de91
        return 0                                                             # 0x42de93-0x42de95
    head = m.i32(QUEUE_HEAD)                                                 # 0x42de97
    entry = u32(QUEUE + head * 2)                                            # 0x42de9c-0x42de9e
    m.set_u32(column_out, m.u8(entry))                                       # 0x42dea4-0x42deab
    m.set_u32(row_out, m.u8(entry + 1))                                      # 0x42dead-0x42deb4
    head = m.i32(QUEUE_HEAD)                                                 # 0x42deb6
    m.set_u32(QUEUE_HEAD, remainder(head + 1, 512))                          # 0x42debb-0x42deca
    return 1                                                                 # 0x42decf


def case(random, head, tail, entry=None, fill=None):
    g = [[QUEUE_HEAD, 'i32', head], [QUEUE_TAIL, 'i32', tail]]
    if entry is not None:
        g += [[QUEUE + head * 2, 'u8', entry[0]], [QUEUE + head * 2 + 1, 'u8', entry[1]]]
    return {'arguments': {'column_out': {'record': 'out'}, 'row_out': {'record': 'out', 'offset': 4}},
            'globals': g,
            'records': {'out': {'size': 8, 'fields': [[0, 'u32', fill if fill is not None else random.getrandbits(32)],
                                                      [4, 'u32', random.getrandbits(32)]]}}}


def cases(random, runs):
    for head, tail, note in ((0, 0, 'empty at 0'), (511, 511, 'empty at 511'), (0, 1, 'one entry at 0'),
                             (511, 0, 'head 511: wraps to 0'), (510, 3, 'head 510'), (5, 4, 'head past the tail'),
                             (-1, 0, 'head -1: reads before the queue, then 0'), (-513, 7, 'head -513'),
                             (512, 0, 'head 512: past the queue, then 1')):
        c = case(random, head, tail, entry=(0xfe, 0x81))
        c['note'] = note + ' (entry bytes 0xfe, 0x81: zero-extended)'
        yield c
    for _ in range(runs):
        head = random.randrange(512)
        tail = random.choice([head, random.randrange(512)])
        yield case(random, head, tail, entry=random.choice([None, (random.randrange(256), random.randrange(256)),
                                                           (random.randrange(27), random.randrange(18))]))
