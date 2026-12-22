# Formula of 0x448525 SkirineenDealLogClear, from
# rewrite\pseudocode\10_missions_events\0x448525_SkirineenDealLogClear.md
# The memory fill 0x45f34c (memset) runs as its own formula file.
ADDRESS = 0x448525
KEEP = 12
LOG = 0x574c5c                          # deal log: 7 rows of 25 entries of 8 bytes


def formula(m):
    log = LOG                                                        # 0x448529
    m.call(0x45f34c, log, 0, 0x578, site=0x448536)                   # memset 0x44852e-0x44853b
    player = 0                                                       # 0x44853e
    while True:
        entry = 0                                                    # 0x448540
        while True:
            m.set_u16(log + player * 200 + entry * 8, 0xffff)        # 0x448542-0x44854b
            entry = entry + 1                                        # 0x448551
            if not entry < 25:                                       # 0x448551-0x448555
                break
        player = player + 1                                          # 0x448557
        if not player < 7:                                           # 0x448557-0x44855b
            break
    return None                                                      # eax is left as the last step left it


def cases(random, runs):
    yield {'note': 'the log as the exe image holds it', 'second_seed': random.getrandbits(64)}
    yield {'note': 'every log byte 0xff, and the bytes just before and after it',
           'globals': [[LOG - 4 + 4 * k, 'u32', 0xffffffff] for k in range(0x578 // 4 + 2)]}
    for _ in range(runs):
        g = [[LOG + 8 * random.randrange(175) + 2 * random.randrange(4), 'u16', random.getrandbits(16)]
             for _ in range(random.randrange(0, 12))]
        g += [[LOG - 2, 'u16', random.getrandbits(16)], [LOG + 0x578, 'u16', random.getrandbits(16)]]
        yield {'globals': g, 'second_seed': random.getrandbits(64)}
