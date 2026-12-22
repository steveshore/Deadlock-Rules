# Formula of 0x44bcbc ToolbarCountdownAndPressedButtonReset, from
# rewrite\pseudocode\13_interface\0x44bcbc_ToolbarCountdownAndPressedButtonReset.md (a draft file)
ADDRESS = 0x44bcbc
KEEP = 8
COUNTDOWN = 0x4816dc                    # u32 seconds left of the toolbar's turn countdown
PRESSED_BUTTON = 0x4816d8               # u32 pressed toolbar button id, -1 none


def formula(m):
    m.set_u32(COUNTDOWN, 0)                                          # 0x44bcbc-0x44bcbe
    m.set_u32(PRESSED_BUTTON, 0xffffffff)                            # 0x44bcc3
    return None                                                      # 0x44bccd


def cases(random, runs):
    yield {'note': 'the exe image values'}
    yield {'note': 'both set to junk', 'globals': [[COUNTDOWN, 'u32', 0x12345678], [PRESSED_BUTTON, 'u32', 7]]}
    for _ in range(min(runs, 20)):
        yield {'globals': [[COUNTDOWN, 'u32', random.getrandbits(32)], [PRESSED_BUTTON, 'u32', random.getrandbits(32)]]}
