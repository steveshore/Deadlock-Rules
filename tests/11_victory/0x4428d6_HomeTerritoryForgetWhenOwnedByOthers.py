# Formula of 0x4428d6 HomeTerritoryForgetWhenOwnedByOthers, from
# rewrite\pseudocode\11_victory\0x4428d6_HomeTerritoryForgetWhenOwnedByOthers.md
ADDRESS = 0x4428d6
KEEP = 30
PLAYERS, PLAYER_SIZE = 0x4ed50c, 0x25e


def formula(m):
    for player in range(7):
        p = PLAYERS + player * PLAYER_SIZE
        if m.u8(p + 1) != 0 and m.u16(p + 6) != 0xffff:
            if player != m.i8(0x4f243e + m.i16(p + 6) * 0x6ce):
                m.set_u16(p + 6, 0xffff)
    return None


def cases(random, runs):
    for k in range(3 + runs // 4):
        g = [[hex(0x4f243e + n * 0x6ce), 'i8', random.randrange(-1, 7)] for n in range(1, 13)]
        for player in range(7):
            home = random.choice([-1] + list(range(1, 13)))
            if home > 0 and random.random() < .6:
                g.append([hex(0x4f243e + home * 0x6ce), 'i8', player])
            g += [[hex(PLAYERS + player * PLAYER_SIZE + 1), 'i8', random.choice([0, 1, 2, -1, 3, 7])],
                  [hex(PLAYERS + player * PLAYER_SIZE + 6), 'i16', home]]
        yield {'globals': g}
