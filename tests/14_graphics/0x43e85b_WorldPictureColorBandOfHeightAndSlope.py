# Formula of 0x43e85b WorldPictureColorBandOfHeightAndSlope, from
# rewrite\pseudocode\14_graphics\0x43e85b_WorldPictureColorBandOfHeightAndSlope.md
ADDRESS = 0x43e85b
KEEP = 24


def formula(m, height, slope_length):
    band = 0                                                         # 0x43e861
    if height < 0:                                                   # 0x43e863-0x43e865
        band = 0x40                                                  # 0x43e867-0x43e86c
    elif height >= 0x280:                                            # 0x43e86e-0x43e874
        band = 0x10                                                  # 0x43e876-0x43e87b
    elif slope_length > 0x64:                                        # 0x43e87d-0x43e881
        band = 0x20                                                  # 0x43e883
    return band                                                      # 0x43e888


def cases(random, runs):
    edges = [(-1, 0, 'height -1: sea'), (-1, 500, 'sea before the slope test'), (0, 0, 'height 0: keep'),
             (639, 100, 'height 639, slope 100: keep'), (639, 101, 'slope 101: 0x20'), (640, 0, 'height 640: 0x10'),
             (640, 500, 'height test before the slope test'), (0x7fffffff, 0, 'highest i32'),
             (-0x80000000, 0, 'lowest i32'), (10, -0x80000000, 'lowest slope length'), (10, 0x7fffffff, 'highest slope length')]
    for height, slope, note in edges:
        yield {'note': note, 'arguments': {'height': height, 'slope_length': slope}}
    for _ in range(runs):
        yield {'arguments': {'height': random.choice([random.randrange(-50, 700), i32(random.getrandbits(32))]),
                             'slope_length': random.choice([random.randrange(0, 200), i32(random.getrandbits(32))])}}
