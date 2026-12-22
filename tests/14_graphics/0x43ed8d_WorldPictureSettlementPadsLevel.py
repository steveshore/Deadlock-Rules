# Formula of 0x43ed8d WorldPictureSettlementPadsLevel, from
# rewrite\pseudocode\14_graphics\0x43ed8d_WorldPictureSettlementPadsLevel.md
# The routine reads the picture's size in pixels (0x4dd888, 0x4dd884), not the world's size in cells, so the cases
# use small pictures (8 to 64 pixels a side; the height map is a record and is covered whole) with up to five
# territories whose settlement cells lie at cell columns and rows 0 to 2: a pad block and its 10-pixel margin are
# then partly or wholly outside the picture, and pads of neighboring cells overlap. Only the territory fields the
# routine reads are set (+0x21 terrain, +0x74 settlement cell index, +0x80 the cell list entry; cell +0, +1).
ADDRESS = 0x43ed8d
KEEP = 12
TERRITORY_COUNT = 0x47fb68
TERRITORIES, TERRITORY_SIZE = 0x4f241e, 0x6ce
HEIGHT_MAP, PICTURE_HEIGHT, ROW_LENGTH = 0x4dd880, 0x4dd884, 0x4dd888


def formula(m):
    territory_number = 0                                             # 0x43ed96-0x43ed9b
    while m.i16(TERRITORY_COUNT) >= territory_number:                # 0x43ef52-0x43ef5c
        territory = u32(TERRITORIES + territory_number * TERRITORY_SIZE)   # 0x43eda0-0x43eda7
        if m.u8(territory + 0x21) != 0 and m.i8(territory + 0x74) != -1:   # 0x43edad-0x43edbc
            cell = m.u32(territory + 0x80 + m.i8(territory + 0x74) * 4)    # 0x43edc2-0x43edc6
            left = m.i8(cell + 0) << 5                               # 0x43edcd-0x43edd0
            top = m.i8(cell + 1) << 5                                # 0x43edd3-0x43eddd
            corner_pixel = u32(m.u32(HEIGHT_MAP) + (i32(top * m.i32(ROW_LENGTH)) + left) * 2)   # 0x43ede0-0x43edea
            pad_height = m.i16(u32(corner_pixel + i32(m.i32(ROW_LENGTH) << 4) * 2 + 0x20))     # 0x43edf0-0x43edfe
            if pad_height < 2:                                       # 0x43ee01-0x43ee07
                pad_height = 2
            y = top - 10                                             # 0x43ee0e-0x43ee14
            while y < top + 0x2a:                                    # 0x43ef41-0x43ef49
                x = left - 10                                        # 0x43ee19-0x43ee1c
                while x < left + 0x2a:                               # 0x43ef35-0x43ef3a
                    if x >= 0 and y >= 0 and x < m.i32(ROW_LENGTH) and y < m.i32(PICTURE_HEIGHT):   # 0x43ee21-0x43ee43
                        pixel = u32(m.u32(HEIGHT_MAP) + (i32(y * m.i32(ROW_LENGTH)) + x) * 2)       # 0x43ee49-0x43ee56
                        if left > x or x > left + 0x20 or y < top or y > top + 0x20:               # 0x43ee5c-0x43ee74
                            if m.i16(pixel) > 0:                     # 0x43ee7a-0x43ee7e
                                difference = pad_height - m.i16(pixel)          # 0x43ee84-0x43ee8c
                                column_distance_tenths = 0           # 0x43ee8f-0x43ee91
                                row_distance_tenths = 0              # 0x43ee94-0x43ee96
                                if left > x:                         # 0x43ee99-0x43eea6
                                    column_distance_tenths = (left - x) * 10
                                if x > left + 0x20:                  # 0x43eea9-0x43eebe
                                    column_distance_tenths = (x - (left + 0x20)) * 10
                                if y < top:                          # 0x43eec1-0x43eed0
                                    row_distance_tenths = (top - y) * 10
                                if y > top + 0x20:                   # 0x43eed3-0x43eeee
                                    row_distance_tenths = (y - (top + 0x20)) * 10
                                if column_distance_tenths > row_distance_tenths:   # 0x43eef1-0x43ef03
                                    distance_percent = column_distance_tenths
                                else:
                                    distance_percent = row_distance_tenths
                                change = quotient(i32((100 - distance_percent) * difference), 100)   # 0x43ef06-0x43ef1b
                                m.set_u16(pixel, m.u16(pixel) + change)          # 0x43ef1e-0x43ef25
                        else:
                            if m.i16(pixel) > 0:                     # 0x43ef27-0x43ef2b
                                m.set_u16(pixel, pad_height)         # 0x43ef2d-0x43ef31
                    x = x + 1                                        # 0x43ef34
                y = y + 1                                            # 0x43ef40
        territory_number = territory_number + 1                      # 0x43ef4f
    return None


def case(random, width, height, count, territories, heights=None, spread=400, sea=0.2):
    """territories: [(number, terrain, index, column, row)]; index -1 = no settlement cell."""
    if heights is None:
        heights = [0 if random.random() < sea else random.randrange(-spread // 4, spread) for _ in range(width * height)]
    data = b''.join((h & 0xffff).to_bytes(2, 'little') for h in heights).hex()
    records = {'heights': {'size': 2 * width * height, 'fields': [[0, 'bytes', data]]}}
    globals_ = [[TERRITORY_COUNT, 'i16', count], [HEIGHT_MAP, 'ptr', {'record': 'heights'}],
                [PICTURE_HEIGHT, 'i32', height], [ROW_LENGTH, 'i32', width]]
    for number, terrain, index, column, row in territories:
        base = TERRITORIES + number * TERRITORY_SIZE
        globals_ += [[base + 0x21, 'u8', terrain], [base + 0x74, 'i8', index]]
        if index >= 0:
            name = 'cell%d' % number
            records[name] = {'size': 2, 'fields': [[0, 'i8', column], [1, 'i8', row]]}
            globals_.append([base + 0x80 + index * 4, 'ptr', {'record': name}])
    return {'globals': globals_, 'records': records}


def cases(random, runs):
    edges = [
        (48, 48, -1, [(0, 1, 0, 0, 0)], 'territory count -1: no territory visited'),
        (48, 48, 0, [(0, 1, 0, 0, 0)], 'territory count 0: record 0 is visited'),
        (48, 48, 1, [(0, 0, 0, 0, 0), (1, 2, 0, 0, 0)], 'record 0 ocean (terrain 0) skipped; record 1 = the count included'),
        (48, 48, 1, [(1, 2, -1, 0, 0)], 'settlement cell index -1: skipped'),
        (64, 64, 1, [(1, 3, 2, 1, 1)], 'settlement cell index 2: the third list entry'),
        (64, 64, 2, [(1, 1, 0, 0, 0), (2, 1, 0, 1, 0)], 'two pads side by side: the later one overwrites'),
        (40, 40, 1, [(1, 1, 0, 1, 1)], 'the pad block mostly below and right of the picture'),
        (8, 8, 1, [(1, 1, 0, 0, 0)], 'an 8 x 8 picture: the pad height is read past the picture'),
    ]
    for width, height, count, territories, note in edges:
        c = case(random, width, height, count, territories)
        c['note'] = note
        yield c
    c = case(random, 48, 48, 0, [(0, 1, 0, 0, 0)], heights=[1] * (48 * 48))
    c['note'] = 'flat land at height 1: the pad height is held to 2'
    yield c
    c = case(random, 48, 48, 0, [(0, 1, 0, 0, 0)], heights=[0] * (48 * 48))
    c['note'] = 'all sea: nothing changes'
    yield c
    c = case(random, 48, 48, 0, [(0, 1, 0, 0, 0)], heights=[random.choice([32767, 30000, -32768, 1]) for _ in range(48 * 48)])
    c['note'] = 'extreme heights: the 16-bit add wraps'
    yield c
    for _ in range(runs):
        width, height = random.randrange(8, 65), random.randrange(8, 65)
        count = random.randrange(-1, 5)
        territories = []
        for number in range(max(0, count) + 1):
            if random.random() < 0.8:
                territories.append((number, random.choice([0, 1, 1, 2, 3, 5, 0xff]), random.choice([-1, 0, 0, 0, 1, 3]),
                                    random.randrange(0, 3), random.randrange(0, 3)))
        yield case(random, width, height, count, territories, spread=random.choice([20, 400, 2000]),
                   sea=random.choice([0, 0.2, 0.6]))
