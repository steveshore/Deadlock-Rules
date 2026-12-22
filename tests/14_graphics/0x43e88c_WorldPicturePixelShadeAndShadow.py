# Formula of 0x43e88c WorldPicturePixelShadeAndShadow, from
# rewrite\pseudocode\14_graphics\0x43e88c_WorldPicturePixelShadeAndShadow.md
# The cases give heights in the range the shading step passes (16-bit heights, plus 32 to 39 on raised pixels),
# with edge values and a random shadow horizon 0x4dd894.
ADDRESS = 0x43e88c
KEEP = 30
SLOPE_LENGTH, HORIZON = 0x4dd890, 0x4dd894


def formula(m, height, right_height, up_height):
    if height <= 0:                                                  # 0x43e896-0x43e898 water
        shade = (height >> 2) + 7                                    # 0x43e89a-0x43e89f sar
        if shade > 5:                                                # 0x43e8a2-0x43e8a7
            shade = 5
        if shade < 0:                                                # 0x43e8ac-0x43e8b0
            shade = 0
        draw = m.call(0x4636fc, site=0x43e8b2)                       # 0x43e8b2
        shade = shade + remainder(draw, 2)                           # 0x43e8b7-0x43e8c3
        height = 0                                                   # 0x43e8c5-0x43e8c7
    else:
        up_draw = m.call(0x4636fc, site=0x43e8cc)                    # 0x43e8cc
        up_difference = i32(remainder(up_draw, 9) + i32(up_height - height) - 5)          # 0x43e8d1-0x43e8e2
        right_draw = m.call(0x4636fc, site=0x43e8e5)                 # 0x43e8e5
        right_difference = i32(remainder(right_draw, 9) + i32(right_height - height) - 5)  # 0x43e8ea-0x43e8fb
        up_size = i32(abs(up_difference))                            # 0x43e8fe-0x43e907
        right_size = i32(abs(right_difference))                      # 0x43e909-0x43e912
        if right_size < up_size:                                     # 0x43e914-0x43e916
            m.set_u32(SLOPE_LENGTH, i32(up_size + quotient(right_size, 2)))     # 0x43e918-0x43e927
        else:
            m.set_u32(SLOPE_LENGTH, i32(right_size + quotient(up_size, 2)))     # 0x43e929-0x43e932
        if m.i32(SLOPE_LENGTH) == 0:                                 # 0x43e937-0x43e940
            m.set_u32(SLOPE_LENGTH, 1)
        right_normal = quotient(i32(right_difference * 100), m.i32(SLOPE_LENGTH))   # 0x43e94a-0x43e954
        up_normal = quotient(i32(up_difference * 100), m.i32(SLOPE_LENGTH))         # 0x43e956-0x43e960
        light_a = i32(0x8d - right_normal)                           # 0x43e962-0x43e967
        light_b = i32(0xffffff73 - up_normal)                        # 0x43e969-0x43e96e
        if light_b < light_a:                                        # 0x43e970-0x43e972
            light = i32(quotient(light_b, 2) + light_a)              # 0x43e974-0x43e97f
        else:
            light = i32(quotient(light_a, 2) + light_b)              # 0x43e981-0x43e98a
        shade = quotient(light, 0x96) + 3                            # 0x43e98c-0x43e998
        shade = i32(shade - quotient(i32(right_height - height), 16))   # 0x43e99b-0x43e9aa
    horizon = m.i32(HORIZON)
    if height < horizon:                                             # 0x43e9ac-0x43e9b2
        shade = i32(shade - (i32(horizon - height) >> 3))            # 0x43e9b4-0x43e9c0
    else:
        m.set_u32(HORIZON, height)                                   # 0x43e9c2
    m.set_u32(HORIZON, i32(m.i32(HORIZON) - 0x18))                   # 0x43e9c8
    if shade < 0:                                                    # 0x43e9cf-0x43e9d3
        shade = 0
    if shade > 7:                                                    # 0x43e9d5-0x43e9da
        shade = 7
    return shade                                                     # 0x43e9df


def case(random, height, right, up, horizon, slope=None):
    return {'arguments': {'height': height, 'right_height': right, 'up_height': up},
            'globals': [[HORIZON, 'i32', horizon], [SLOPE_LENGTH, 'i32', 77 if slope is None else slope]],
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    edges = [
        (0, 0, 0, 0, 'height 0: water'),
        (-1, 0, 0, 0, 'height -1: water, shade 6 held to 5'),
        (-8, 0, 0, 0, 'height -8: shade 5'),
        (-28, 0, 0, 0, 'height -28: shade 0'),
        (-29, 0, 0, 0, 'height -29: shade -1 held to 0'),
        (-32768, 0, 0, 0, 'lowest height'),
        (1, 1, 1, 0, 'height 1, flat'),
        (100, 100, 100, 0, 'flat land: the slope length from the draws alone'),
        (100, 105, 105, 0, 'right and up 5 above'),
        (100, 300, 100, 0, 'steep to the right'),
        (100, 100, 300, 0, 'steep up'),
        (500, 0, 0, 0, 'a peak: both neighbors far below'),
        (32767, -32768, -32768, 0, 'extreme differences'),
        (32806, 32767, 32767, 0, 'a raised pixel above 32767'),
        (100, 100, 100, 101, 'height below the horizon by 1: no shade lost (sar 3)'),
        (100, 100, 100, 108, 'height below the horizon by 8'),
        (100, 100, 100, 100, 'height equal to the horizon: the horizon becomes the height'),
        (-5, 0, 0, 30, 'water under the horizon'),
        (-5, 0, 0, -30, 'water above the horizon: horizon 0 - 24'),
        (100, 100, 100, -0x7ffffff0, 'horizon near the lowest i32: wraps when lowered by 24'),
    ]
    for height, right, up, horizon, note in edges:
        c = case(random, height, right, up, horizon)
        c['note'] = note
        yield c
    for _ in range(runs):
        height = random.choice([random.randrange(-60, 700), random.randrange(-200, 200), random.randrange(-32768, 32807)])
        spread = random.choice([3, 10, 60, 400])
        yield case(random, height, height + random.randrange(-spread, spread + 1), height + random.randrange(-spread, spread + 1),
                   random.choice([0, random.randrange(-100, 800), height + random.randrange(-50, 50)]),
                   random.randrange(-5, 200))
