# Formula of 0x441f8e TerritoryOwnerChange, from rewrite\pseudocode\02_turn_flow\0x441f8e_TerritoryOwnerChange.md
ADDRESS = 0x441f8e
KEEP = 30
PLAYER_RECORDS = 0x4ed50c
RIOT_THRESHOLD = 0x4b8726               # u16, race table row 21, word per race
TERRITORY_SIZE = 0x40


def formula(m, territory, owner):
    m.set_u8(territory + 0x29, 0)                                    # 0x441f97 starvation
    m.set_u16(territory + 0x30, 0)                                   # 0x441f9b population
    m.set_u8(territory + 0x26, 0)                                    # 0x441fa1 tax adjustment
    m.set_u8(territory + 0x20, owner)                                # 0x441fa5 low byte
    if owner == -1:                                                  # 0x441fa8-0x441fab
        return None
    morale = 80                                                      # 0x441fad
    race = m.i8(PLAYER_RECORDS + owner * 0x25e + 2)                  # 0x441faf-0x441fb5
    if m.u16(RIOT_THRESHOLD + race * 2) != 0:                        # 0x441fbd-0x441fc8
        morale = morale + 20
    m.set_u8(territory + 0x27, morale)                               # 0x441fcb
    return None


def case(random, owner, race=None, threshold=None):
    g = []
    if race is not None and -128 <= owner < 128:
        g.append([PLAYER_RECORDS + owner * 0x25e + 2, 'i8', race])
        if threshold is not None:
            g.append([RIOT_THRESHOLD + race * 2, 'u16', threshold])
    return {'arguments': {'territory': {'record': 'territory'}, 'owner': owner},
            'records': {'territory': {'size': TERRITORY_SIZE, 'fields': [[0x20, 'u32', [random.getrandbits(32) for _ in range(5)], 4],
                                                                         [0x34, 'u32', random.getrandbits(32)]]}},
            'globals': g}


def cases(random, runs):
    for owner in range(7):
        for race in range(7):
            c = case(random, owner, race)
            c['note'] = 'owner %d of race %d, the exe table' % (owner, race)
            yield c
    for note, owner, race, threshold in (('owner -1', -1, None, None), ('threshold 0: morale 80', 2, 3, 0),
                                         ('threshold 0x8000: morale 100', 2, 3, 0x8000),
                                         ('owner 127', 127, 1, None), ('owner -128', -128, 1, None),
                                         ('owner 0x100 (low byte 0)', 0x100, None, None), ('race -1', 4, -1, 5)):
        c = case(random, owner, race, threshold)
        c['note'] = note
        yield c
    for _ in range(runs):
        yield case(random, random.choice([random.randrange(-1, 7), random.randrange(-1, 7), random.randrange(-128, 128)]),
                   random.choice([None, random.randrange(0, 7), random.randrange(-128, 128)]),
                   random.choice([None, 0, random.getrandbits(16)]))
