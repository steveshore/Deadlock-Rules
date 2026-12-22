# Formula of 0x42b204 DiplomacyMessageQueueAdd, from
# rewrite\pseudocode\12_computer_players\0x42b204_DiplomacyMessageQueueAdd.md
# Stubbed on both sides (calls and arguments compared): the send routines SendDiplomaticNotice 0x446924,
# SendCustomChatText 0x445617 and SendDiplomacyClipMessage 0x4455d8 (answer 0), and the allocator
# MemoryAllocationTableAllocate 0x41f1a0 as a function stub: it hands out the fake-heap block 0x20200000
# (the start of the allocator half of the heap, zero before each run) for a size up to 64 bytes, and 0
# (a failed allocation) for a larger size, the same on both sides.
# The C runtime string length 0x45f3e4 runs as the exe's own code; the formula counts the text directly.
ADDRESS = 0x42b204
KEEP = 40
ALLOCATED_BLOCK = 0x20200000


def allocate(arguments):
    """Stub of 0x41f1a0 (name, size): the same fake-heap block on both sides, 0 for a size above 64."""
    return ALLOCATED_BLOCK if arguments[1] <= 64 else 0


STUBS = {0x446924: 0, 0x445617: 0, 0x4455d8: 0, 0x41f1a0: allocate}

WRITE_POSITION = 0x478eac
READ_POSITION = 0x478ea8
RING_FIRST, RING_END = 0x4bf91c, 0x4bfdb4    # 42 entries of 28 bytes
LOCAL_PLAYER = 0x4dd920
HOST_PLAYER = 0x47fab8
PLAYER_TYPE = 0x4ed50d                       # i8, player records of 0x25e bytes


def text_length(m, address):
    """The C runtime string length 0x45f3e4 (cdecl, one argument)."""
    n = 0
    while m.u8(u32(address + n)) != 0:
        n += 1
    return n


def formula(m, sender, recipients, kind, value_1, value_2, value_3, value_4):
    send_to_others = 0                                                       # 0x42b211
    next_write = u32(m.u32(WRITE_POSITION) + 0x1c)                           # 0x42b213-0x42b219
    if next_write >= RING_END:                                               # 0x42b21c-0x42b224 (unsigned)
        next_write = RING_FIRST
    if next_write == m.u32(READ_POSITION):                                   # 0x42b229-0x42b22f
        return None
    entry = m.u32(WRITE_POSITION)
    m.set_u32(entry, sender)                                                 # 0x42b235-0x42b23b
    m.set_u32(u32(m.u32(WRITE_POSITION) + 0x4), recipients)                  # 0x42b23d-0x42b246
    m.set_u32(u32(m.u32(WRITE_POSITION) + 0x8), kind)                        # 0x42b249-0x42b24f
    m.set_u32(u32(m.u32(WRITE_POSITION) + 0xc), value_1)                     # 0x42b252-0x42b25b
    m.set_u32(u32(m.u32(WRITE_POSITION) + 0x10), value_2)                    # 0x42b25e-0x42b267
    m.set_u32(u32(m.u32(WRITE_POSITION) + 0x14), value_3)                    # 0x42b26a-0x42b273
    m.set_u32(u32(m.u32(WRITE_POSITION) + 0x18), value_4)                    # 0x42b276-0x42b27f
    if sender == m.i32(LOCAL_PLAYER) or (                                    # 0x42b282-0x42b2ab
            m.u32(LOCAL_PLAYER) == m.u32(HOST_PLAYER)
            and m.i8(u32(PLAYER_TYPE + 0x25e * sender)) >= 3):
        send_to_others = 1
    if send_to_others != 0 and kind == -1:                                   # 0x42b2b0-0x42b2b7
        m.call(0x446924, sender, recipients, value_1, value_2, value_3, site=0x42b2c6)   # SendDiplomaticNotice
    else:
        if kind == -2:                                                       # 0x42b2cd-0x42b2d0
            length = text_length(m, value_1)                                 # 0x42b2d2-0x42b2da
            text_copy = m.call(0x41f1a0, 0x478ef3, length + 1, site=0x42b2e2)   # 'Custom Chat'
            if text_copy != 0:                                               # 0x42b2ea-0x42b2ee
                byte_count = length + 1                                      # 0x42b2f8-0x42b303
                for k in range(byte_count):                                  # 0x42b305-0x42b317
                    m.set_u8(u32(text_copy + k), m.u8(u32(value_1 + k)))
                if send_to_others != 0:                                      # 0x42b31b-0x42b326
                    m.call(0x445617, sender, recipients, text_copy, site=0x42b326)   # SendCustomChatText
            m.set_u32(u32(m.u32(WRITE_POSITION) + 0xc), text_copy)           # 0x42b32b-0x42b336
        else:
            if send_to_others != 0:                                          # 0x42b338-0x42b344
                m.call(0x4455d8, sender, recipients, kind, value_1, site=0x42b344)   # SendDiplomacyClipMessage
    m.set_u32(WRITE_POSITION, next_write)                                    # 0x42b349
    return None


def case(random, sender, kind, write_entry, read_entry, local=0, host=0, types=None, text=None,
         write_address=None):
    arguments = {'sender': sender, 'recipients': random.getrandbits(32), 'kind': kind,
                 'value_1': random.getrandbits(32), 'value_2': random.getrandbits(32),
                 'value_3': random.getrandbits(32), 'value_4': random.getrandbits(32)}
    if write_address is None:
        write_address = RING_FIRST + 0x1c * write_entry
    c = {'arguments': arguments,
         'globals': [[WRITE_POSITION, 'u32', write_address],
                     [READ_POSITION, 'u32', RING_FIRST + 0x1c * read_entry],
                     [LOCAL_PLAYER, 'u32', local], [HOST_PLAYER, 'u32', host]]}
    for player, player_type in enumerate(types or []):
        c['globals'].append([PLAYER_TYPE + 0x25e * player, 'i8', player_type])
    if text is not None:
        arguments['value_1'] = {'record': 'text'}
        c['records'] = {'text': {'size': len(text) + 1, 'fields': [[0, 'text', text]]}}
    return c


def cases(random, runs):
    computer_types = [1, 3, 2, 4, 5, 3, 6]
    for kind in (-1, -2, 0, 35, 38, 7, -3, 0x7fffffff):
        for local, host, sender, why in ((0, 0, 0, 'the sender is the local player'),
                                         (2, 2, 1, 'host, sender a computer (type 3)'),
                                         (2, 2, 0, 'host, sender human (type 1)'),
                                         (2, 4, 1, 'not the host, sender a computer'),
                                         (5, 5, 5, 'host and local and sender, computer')):
            text = 'Hello there' if kind == -2 else None
            c = case(random, sender, kind, 3, 20, local, host, computer_types, text)
            c['note'] = 'kind %d, %s' % (kind, why)
            yield c
    c = case(random, 0, -1, 41, 10)
    c['note'] = 'write position at the last entry: the next is entry 0'
    yield c
    c = case(random, 0, -1, 41, 0)
    c['note'] = 'write at the last entry, read at entry 0: ring full, dropped'
    yield c
    c = case(random, 0, 35, 4, 5)
    c['note'] = 'next write equals the read position: ring full, dropped, not sent'
    yield c
    c = case(random, 0, 35, 5, 5)
    c['note'] = 'write equals read (empty ring): kept'
    yield c
    c = case(random, 0, -1, 0, 0, write_address=RING_END - 4)
    c['note'] = 'write position inside the last entry (not on an entry): the next is past the end, back to entry 0'
    yield c
    for text, why in (('', 'empty text: one byte copied'), ('abc', 'three letters (no whole word)'),
                      ('abcd', 'four letters: one word and the ending byte'),
                      ('x' * 63, 'size 64: the stub still gives a block'),
                      ('y' * 64, 'size 65: the stub fails, the entry keeps 0')):
        for local in (0, 3):
            c = case(random, 0, -2, 7, 30, local, 0, [1, 1, 1, 1], text)
            c['note'] = 'custom chat, %s, %s' % (why, 'sent' if local == 0 else 'not sent')
            yield c
    for _ in range(runs):
        kind = random.choice([-1, -1, -2, 35, 36, 37, 38, random.randrange(0, 40), sx16(random.getrandbits(16))])
        types = [random.choice([0, 1, 2, 3, 4, 5, 6, -1]) for _ in range(7)]
        text = None
        if kind == -2:
            text = ''.join(chr(random.randrange(32, 127)) for _ in range(random.randrange(0, 80)))
        local = random.randrange(7)
        host = random.choice([local, random.randrange(7)])
        yield case(random, random.randrange(7), kind, random.randrange(42), random.randrange(42),
                   local, host, types, text)
