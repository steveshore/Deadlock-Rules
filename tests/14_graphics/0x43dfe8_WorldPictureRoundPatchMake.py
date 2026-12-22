# Formula of 0x43dfe8 WorldPictureRoundPatchMake, from
# rewrite\pseudocode\14_graphics\0x43dfe8_WorldPictureRoundPatchMake.md
# The cases use small pictures (width and height 1 to 48 pixels) whose color map is a record; the patch square
# may lie partly or wholly outside the picture, so the clipping on all four sides is reached.
ADDRESS = 0x43dfe8
KEEP = 16
COLOR_MAP, PICTURE_HEIGHT, ROW_LENGTH = 0x4dd87c, 0x4dd884, 0x4dd888


def formula(m, center_x, center_y, color, size, percent):
    radius = size >> 1                                               # 0x43dff1-0x43dff4 sar
    y = i32(center_y - radius)                                       # 0x43dff6-0x43dffb
    while y < i32(center_y + radius):                                # 0x43e09b-0x43e0a2
        x = i32(center_x - radius)                                   # 0x43e000-0x43e005
        while x < i32(center_x + radius):                            # 0x43e08d-0x43e094
            if x >= 0 and y >= 0 and x < m.i32(ROW_LENGTH) and y < m.i32(PICTURE_HEIGHT):   # 0x43e00a-0x43e020
                draw = m.call(0x4636fc, site=0x43e022)               # 0x43e022
                if remainder(draw, 100) < percent:                   # 0x43e027-0x43e032
                    pixel = u32(m.u32(COLOR_MAP) + i32(y * m.i32(ROW_LENGTH)) + x)   # 0x43e034-0x43e047
                    if m.i8(pixel) != 0x40:                          # 0x43e04a-0x43e050
                        column_distance = abs(i32(x - center_x))     # 0x43e052-0x43e05e
                        row_distance = abs(i32(y - center_y))        # 0x43e060-0x43e06e
                        if row_distance < column_distance:           # 0x43e070-0x43e072
                            distance = column_distance + (row_distance >> 1)   # 0x43e074-0x43e07a
                        else:
                            distance = row_distance + (column_distance >> 1)   # 0x43e07c-0x43e07e
                        if distance <= radius:                       # 0x43e080-0x43e082
                            m.set_u8(pixel, color)                   # 0x43e084-0x43e08a
            x = x + 1                                                # 0x43e08c
        y = y + 1                                                    # 0x43e09a
    return None


def case(random, width, height, x, y, color, size, percent, sea=0.3):
    colors = bytes(0x40 if random.random() < sea else random.choice([0x30, 0x31, 0x18, 0xc0, 0x47])
                   for _ in range(width * height)).hex()
    return {'arguments': {'center_x': x, 'center_y': y, 'color': color, 'size': size, 'percent': percent},
            'globals': [[COLOR_MAP, 'ptr', {'record': 'colors'}], [PICTURE_HEIGHT, 'i32', height],
                        [ROW_LENGTH, 'i32', width]],
            'records': {'colors': {'size': max(1, width * height), 'fields': [[0, 'bytes', colors]] if colors else []}},
            'second_seed': random.getrandbits(64)}


def cases(random, runs):
    edges = [
        (16, 16, 8, 8, 0x20, 0, 50, 'size 0: radius 0, nothing visited'),
        (16, 16, 8, 8, 0x20, 1, 50, 'size 1: radius 0 (sar), nothing visited'),
        (16, 16, 8, 8, 0x28, 2, 100, 'size 2: radius 1, a 2 x 2 square, percent 100'),
        (16, 16, 8, 8, 0x28, 16, 0, 'percent 0: every pixel draws, none painted'),
        (16, 16, 8, 8, 0x38, 16, 100, 'percent 100: the round test alone'),
        (16, 16, 8, 8, 0x38, 17, 100, 'odd size 17: radius 8'),
        (16, 16, 0, 0, 0x48, 12, 100, 'center at the top-left corner: clipped left and top'),
        (16, 16, 15, 15, 0x48, 12, 100, 'center at the bottom-right corner: clipped right and bottom'),
        (16, 16, -20, 5, 0x18, 12, 100, 'square wholly left of the picture: no draws'),
        (16, 16, 5, 40, 0x18, 12, 100, 'square wholly below the picture: no draws'),
        (16, 16, 8, 8, 0x20, -6, 100, 'negative size: radius -3, nothing visited'),
        (16, 16, 8, 8, 0x20, 16, -5, 'negative percent: nothing painted'),
        (1, 1, 0, 0, 0x20, 4, 100, 'a one-pixel picture'),
        (16, 16, 8, 8, 0x1ff, 16, 100, 'color argument above 255: the low byte is written'),
    ]
    for width, height, x, y, color, size, percent, note in edges:
        c = case(random, width, height, x, y, color, size, percent)
        c['note'] = note
        yield c
    c = case(random, 16, 16, 8, 8, 0x20, 16, 100, sea=1.0)
    c['note'] = 'all sea: nothing painted'
    yield c
    for _ in range(runs):
        width, height = random.randrange(1, 49), random.randrange(1, 49)
        yield case(random, width, height, random.randrange(-20, width + 20), random.randrange(-20, height + 20),
                   random.choice([0x20, 0x18, 0x28, 0x38, 0x48]), random.randrange(0, 40), random.randrange(-5, 110),
                   sea=random.choice([0, 0.2, 0.6]))
