# Formula of 0x43eba3 WorldCellGroundKindsSet, from
# rewrite\pseudocode\01_setup_world\0x43eba3_WorldCellGroundKindsSet.md
ADDRESS = 0x43eba3
KEEP = 30
TERRITORY_COUNT = 0x47fb68                      # i16
WORLD_WIDTH, WORLD_HEIGHT = 0x47fb6a, 0x47fb6b  # i8 each
TERRITORIES, TERRITORY_SIZE = 0x4f241e, 0x6ce
CELLS = 0x4ee59e                                # world cells, 10 bytes each, rows of 0x190 bytes
MOUNTAIN_ROLL_CENTRE = 0x47f4cc                 # centre entry of the table 0x47f4bc (the exe's own values)


def formula(m):
    # Pass 1
    territory_number = 0                                                             # 0x43ebac-0x43ebae
    while territory_number <= m.i16(TERRITORY_COUNT):                                # 0x43ebb1, 0x43ec8a-0x43ec94
        territory = u32(TERRITORIES + i32(territory_number * TERRITORY_SIZE))        # 0x43ebb6-0x43ebbd
        cell_index = 0                                                               # 0x43ebc3
        while cell_index < m.i8(territory + 0x7e):                                   # 0x43ebc5, 0x43ec7b-0x43ec81
            cell = m.u32(u32(territory + 0x80 + cell_index * 4))                     # 0x43ebca-0x43ebd4
            kind_is_zero = 1 if m.i8(u32(cell + 5)) == 0 else 0                      # 0x43ebd7-0x43ebe0
            if kind_is_zero != 4:                                                    # 0x43ebe2-0x43ebe5 (never taken)
                terrain = m.i8(territory + 0x21)                                     # 0x43ebeb
                if u32(terrain) <= 4:                                                # 0x43ebef-0x43ebf2 (unsigned)
                    if terrain == 0:
                        m.set_u8(u32(cell + 5), 0)                                   # 0x43ec13-0x43ec1a ocean
                    elif terrain == 1:
                        draw = m.call(0x4636fc, site=0x43ec25)                       # plains
                        roll = draw & 0x8000000f                                     # 0x43ec2a
                        if roll & 0x80000000:                                        # 0x43ec2f-0x43ec35 (never taken)
                            roll = u32((u32(roll - 1) | 0xfffffff0) + 1)
                        m.set_u8(u32(cell + 5), 4 if roll == 0 else 3)               # 0x43ec36-0x43ec4a
                    elif terrain == 2:
                        draw = m.call(0x4636fc, site=0x43ec4c)                       # forest
                        roll = draw & 0x80000007                                     # 0x43ec51
                        if roll & 0x80000000:                                        # 0x43ec56-0x43ec5c (never taken)
                            roll = u32((u32(roll - 1) | 0xfffffff8) + 1)
                        m.set_u8(u32(cell + 5), 4 if roll == 0 else 2)               # 0x43ec5d-0x43ec71
                    elif terrain == 3:
                        m.set_u8(u32(cell + 5), 1)                                   # 0x43ec73-0x43ec76 swamp
                    else:
                        m.set_u8(u32(cell + 5), 5)                                   # 0x43ec1c-0x43ec23 mountains
            cell_index = cell_index + 1                                              # 0x43ec7a
        territory_number = territory_number + 1                                      # 0x43ec87
    # Pass 2
    territory_number = 0                                                             # 0x43ec9a-0x43ec9c
    while territory_number <= m.i16(TERRITORY_COUNT):                                # 0x43ec9f, 0x43ed76-0x43ed80
        territory = u32(TERRITORIES + i32(territory_number * TERRITORY_SIZE))        # 0x43eca4-0x43ecab
        if m.u8(territory + 0x21) != 0 and m.i8(territory + 0x74) + 1 != 0:          # 0x43ecb1-0x43ecc0
            cell = m.u32(u32(territory + 0x80 + m.i8(territory + 0x74) * 4))         # 0x43ecc6-0x43ecd4
            centre_x = m.i8(cell + 0)                                                # 0x43ecd7-0x43ecda
            centre_y = m.i8(u32(cell + 1))                                           # 0x43ecdd-0x43ece4
            offset_y = -1                                                            # 0x43ece7
            while True:
                y = centre_y + offset_y                                              # 0x43ecee-0x43ecf1
                offset_x = -1                                                        # 0x43ecf4
                while True:
                    x = centre_x + offset_x                                          # 0x43ecf7-0x43ecfa
                    if (x >= 0 and y >= 0 and x < m.i8(WORLD_WIDTH)
                            and y < m.i8(WORLD_HEIGHT)):                             # 0x43ecfc-0x43ed18
                        draw = m.call(0x4636fc, site=0x43ed1a)
                        percent_roll = remainder(draw, 100)                          # 0x43ed1f-0x43ed25
                        if percent_roll < m.i32(u32(MOUNTAIN_ROLL_CENTRE + (offset_x * 3 + offset_y) * 4)):   # 0x43ed27-0x43ed34
                            place = u32(CELLS + 5 + y * 0x190 + x * 10)
                            if m.i8(place) == 5:                                     # 0x43ed36-0x43ed4a
                                m.set_u8(place, 4)                                   # 0x43ed4c-0x43ed59
                    offset_x = offset_x + 1                                          # 0x43ed5d
                    if not offset_x < 2:                                             # 0x43ed5e-0x43ed61
                        break
                offset_y = offset_y + 1                                              # 0x43ed63
                if not offset_y < 2:                                                 # 0x43ed66-0x43ed6a
                    break
            m.set_u8(u32(cell + 5), 3)                                               # 0x43ed6c-0x43ed6f
        territory_number = territory_number + 1                                      # 0x43ed73
    return None


def world(random, width, height, count, terrains=None, markers=None, mountains=0.5, list_counts=None):
    """A width x height world split among territories 0 to count; each territory's cell list points at its cells."""
    globals_ = [[WORLD_WIDTH, 'i8', width], [WORLD_HEIGHT, 'i8', height], [TERRITORY_COUNT, 'i16', count]]
    owners = {n: [] for n in range(max(count, 0) + 1)}
    for y in range(height):
        row = bytearray()
        for x in range(width):
            kind = 5 if random.random() < mountains else random.randrange(0, 6)
            row += bytes([x & 0xff, y & 0xff, 0, 0, random.randrange(256), kind, 0, 0, 0, 0])
            n = random.randrange(max(count, 0) + 1)
            if len(owners[n]) < 48:
                owners[n].append(CELLS + y * 0x190 + x * 10)
        globals_.append([CELLS + y * 0x190, 'bytes', row.hex()])
    for n, cells in owners.items():
        base = TERRITORIES + n * TERRITORY_SIZE
        terrain = terrains[n] if terrains else random.randrange(5)
        if markers:
            marker = markers[n]
        else:
            marker = random.randrange(len(cells)) if cells and random.random() < 0.85 else -1
        listed = list_counts[n] if list_counts else len(cells)
        globals_ += [[base + 0x21, 'i8', terrain], [base + 0x74, 'i8', marker], [base + 0x7e, 'i8', listed]]
        if cells:
            globals_.append([base + 0x80, 'bytes', b''.join(c.to_bytes(4, 'little') for c in cells).hex()])
    return {'globals': globals_, 'second_seed': random.getrandbits(64)}


def cases(random, runs):
    c = world(random, 5, 5, -1)
    c['globals'][2][2] = -1
    c['note'] = 'territory count -1: no territory is looked at'
    yield c
    for terrain in range(5):
        c = world(random, 6, 6, 0, terrains=[terrain], markers=[14])
        c['note'] = 'one territory (count 0) of terrain %d holding the whole 6 x 6 world, marker inside' % terrain
        yield c
    for terrain in (5, -1, -128, 127):
        c = world(random, 6, 6, 0, terrains=[terrain], markers=[7])
        c['note'] = 'terrain %d outside 0 to 4: pass 1 skips, pass 2 still rolls around the marker' % terrain
        yield c
    for terrain in (1, 2, 4):
        c = world(random, 5, 5, 0, terrains=[terrain], markers=[-1])
        c['note'] = 'terrain %d, no marker (-1)' % terrain
        yield c
    for width, height in ((1, 1), (2, 2), (3, 1), (1, 3)):
        c = world(random, width, height, 0, terrains=[4], markers=[0], mountains=1.0)
        c['note'] = 'a %d x %d world: the 3 x 3 around the marker leaves the map' % (width, height)
        yield c
    for marker_place in (0, 35, 5, 30):
        c = world(random, 6, 6, 0, terrains=[3], mountains=1.0)
        # one territory owns all 36 cells in order, so entry k is cell (k mod 6, k / 6)
        c['globals'] = [g for g in c['globals'] if g[0] != TERRITORIES + 0x74 and g[0] != TERRITORIES + 0x80]
        c['globals'] += [[TERRITORIES + 0x74, 'i8', marker_place],
                         [TERRITORIES + 0x80, 'bytes', b''.join((CELLS + (k // 6) * 0x190 + (k % 6) * 10).to_bytes(4, 'little') for k in range(36)).hex()]]
        c['globals'] = [g for g in c['globals'] if g[0] != TERRITORIES + 0x7e] + [[TERRITORIES + 0x7e, 'i8', 36]]
        c['note'] = 'all mountains, marker at entry %d (a corner of the map)' % marker_place
        yield c
    c = world(random, 6, 6, 0, terrains=[2], markers=[3], list_counts=[0])
    c['note'] = 'cell count 0 with a marker: pass 1 does nothing, pass 2 rolls'
    yield c
    c = world(random, 6, 6, 0, terrains=[2], markers=[3], list_counts=[-5])
    c['note'] = 'cell count -5: pass 1 does nothing'
    yield c
    c = world(random, 10, 10, 2, terrains=[0, 0, 0])
    c['note'] = 'three ocean territories: no draws'
    yield c
    for _ in range(runs):
        width, height = random.randrange(3, 13), random.randrange(3, 13)
        count = random.choice([0, 1, 2, 3, 5, 8])
        yield world(random, width, height, count, mountains=random.choice([0.0, 0.3, 0.7, 1.0]))
