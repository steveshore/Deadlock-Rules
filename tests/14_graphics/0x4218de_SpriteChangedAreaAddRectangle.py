# Formula of 0x4218de SpriteChangedAreaAddRectangle, from
# rewrite\pseudocode\14_graphics\0x4218de_SpriteChangedAreaAddRectangle.md
ADDRESS = 0x4218de
KEEP = 40
AREA = 0x4bce78          # changed area: left, top (+4), right (+8), bottom (+0xc), i32 each


def formula(m, left, top, width, height):
    top = i32(top)                                                           # 0x4218e4
    left = i32(left)                                                         # 0x4218e7
    area = AREA                                                              # 0x4218ea
    right = i32(width + left)                                                # 0x4218ef-0x4218f2
    bottom = i32(height + top)                                               # 0x4218f4-0x4218f7
    if left < m.i32(area) or m.i32(area) == m.i32(area + 0x8):               # 0x4218f9-0x421902
        m.set_u32(area, left)                                                # 0x421904
    if right > m.i32(area + 0x8):                                            # 0x421906-0x421909
        m.set_u32(area + 0x8, right)                                         # 0x42190b
    if top < m.i32(area + 0x4) or m.i32(area + 0x4) == m.i32(area + 0xc):    # 0x42190e-0x421919
        m.set_u32(area + 0x4, top)                                           # 0x42191b
    if bottom > m.i32(area + 0xc):                                           # 0x42191e-0x421921
        m.set_u32(area + 0xc, bottom)                                        # 0x421923
    return None


def case(area, left, top, width, height):
    return {'arguments': {'left': left, 'top': top, 'width': width, 'height': height},
            'globals': [[AREA + 4 * k, 'i32', v] for k, v in enumerate(area)]}


def cases(random, runs):
    edges = [
        ((0, 0, 0, 0), 10, 20, 30, 40, 'empty area at 0: taken whole'),
        ((100, 100, 100, 100), 150, 150, 10, 10, 'empty area (left = right, top = bottom): left and top taken even when larger'),
        ((10, 20, 300, 200), 50, 60, 10, 10, 'inside: nothing changes'),
        ((10, 20, 300, 200), 10, 20, 290, 180, 'the same rectangle: nothing changes'),
        ((10, 20, 300, 200), 9, 19, 292, 182, 'one larger each way'),
        ((10, 20, 300, 200), -50, -60, 10, 10, 'negative left and top'),
        ((10, 20, 300, 200), 0x7fffffff, 0x7fffffff, 1, 1, 'right and bottom wrap to negative'),
        ((10, 20, 300, 200), 5, 5, -100, -100, 'negative width and height'),
        ((10, 20, 10, 200), 50, 60, 10, 10, 'empty across only: left taken'),
        ((10, 20, 300, 20), 50, 60, 10, 10, 'empty down only: top taken'),
        ((-5, -5, -10, -10), 0, 0, 0, 0, 'right below left already'),
    ]
    for area, left, top, width, height, note in edges:
        c = case(area, left, top, width, height)
        c['note'] = note
        yield c
    for _ in range(runs):
        if random.random() < 0.2:
            area = [i32(random.getrandbits(32)) for _ in range(4)]
        else:
            l, t = random.randrange(-50, 640), random.randrange(-50, 480)
            area = [l, t, l + random.choice([0, random.randrange(0, 300)]), t + random.choice([0, random.randrange(0, 300)])]
        yield case(area, random.randrange(-100, 700), random.randrange(-100, 500),
                   random.choice([random.randrange(0, 200), random.randrange(-50, 50)]),
                   random.choice([random.randrange(0, 200), random.randrange(-50, 50)]))
