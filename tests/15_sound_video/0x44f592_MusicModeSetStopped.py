# Formula of 0x44f592 MusicModeSetStopped, from
# rewrite\pseudocode\15_sound_video\0x44f592_MusicModeSetStopped.md
# MusicChannelEndAndFileClose 0x44eee3 is stubbed on both sides (it reaches the Windows sound functions);
# its call is compared.
ADDRESS = 0x44f592
KEEP = 10
STUBS = {0x44eee3: 0}
MUSIC_MODE = 0x4a04b4


def formula(m):
    m.call(0x44eee3, site=0x44f595)                                  # 0x44f595 end channel 0, close the file
    m.set_u32(MUSIC_MODE, 0)                                         # 0x44f59a-0x44f59c music mode 0: stopped
    return None


def cases(random, runs):
    for mode in (0, 1, 2, 0xffffffff):
        yield {'note': 'music mode 0x%x before' % mode, 'globals': [[MUSIC_MODE, 'u32', mode]]}
    for _ in range(runs):
        yield {'globals': [[MUSIC_MODE, 'u32', random.getrandbits(32)]]}
