# Formula of 0x438944 WorldBuildMessagePumpAndQuitCheck, from
# rewrite\pseudocode\13_interface\0x438944_WorldBuildMessagePumpAndQuitCheck.md
# WaitLoopMessagePump 0x4411b8 reaches Windows (PeekMessage and others): it is stubbed on both sides (answer 0),
# so its call is logged and compared. The quit flag 0x4dd918 is the case's, which lets a caller's quit branch run.
ADDRESS = 0x438944
KEEP = 12
STUBS = {0x4411b8: 0}
QUIT_FLAG = 0x4dd918


def formula(m):
    m.call(0x4411b8, site=0x438947)                                  # 0x438947 WaitLoopMessagePump
    if m.u32(QUIT_FLAG) == 0:                                        # 0x43894c-0x438953
        return 0                                                     # 0x43895c
    return 1                                                         # 0x438955


def cases(random, runs):
    for flag, note in ((0, 'quit flag 0: 0'), (1, 'quit flag 1: 1'), (0x80000000, 'quit flag with only bit 31'),
                       (0xffffffff, 'quit flag all bits'), (0x100, 'quit flag 0x100 (a 32-bit test)')):
        yield {'note': note, 'globals': [[QUIT_FLAG, 'u32', flag]]}
    for _ in range(runs // 10):
        yield {'globals': [[QUIT_FLAG, 'u32', random.choice([0, 1, random.getrandbits(32)])]]}
