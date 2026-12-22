# Formula of 0x41b773 WarMinisterNewGameStepUnreadBlockClear, from
# rewrite\pseudocode\12_computer_players\0x41b773_WarMinisterNewGameStepUnreadBlockClear.md
# The memory fill 0x45f34c (memset) runs as its own formula file.
ADDRESS = 0x41b773
KEEP = 8
BLOCK = 0x4b5fa0                        # 168 bytes nothing reads


def formula(m):
    m.call(0x45f34c, BLOCK, 0, 0xa8, site=0x41b782)                  # 0x41b776-0x41b787 memset
    return None                                                      # 0x41b78a-0x41b78b


def cases(random, runs):
    yield {'note': 'the exe image'}
    yield {'note': 'every byte of the block and the four bytes on each side 0xff',
           'globals': [[BLOCK - 4 + 4 * k, 'u32', 0xffffffff] for k in range(0xa8 // 4 + 2)]}
    for _ in range(min(runs, 20)):
        yield {'globals': [[BLOCK - 4 + 4 * random.randrange(0xa8 // 4 + 2), 'u32', random.getrandbits(32)]
                           for _ in range(random.randrange(0, 10))]}
