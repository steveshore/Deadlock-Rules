# Formula of 0x453338 VictoryCityCenterCheck, from
# rewrite\pseudocode\11_victory\0x453338_VictoryCityCenterCheck.md
# The count 0x453109 and the eliminations 0x4532b2 and 0x45318c run as their formula files (the exe runs its own code),
# so an eliminated colony is out for the rest of the check. Stubbed: the message posters and what 0x45318c calls.
# The winners' names are a text on the routine's stack, passed as ANY. The TEN network reports (0x47fabc not 0) are
# not run: they call the network library through pointers.
ADDRESS = 0x453338
KEEP = 40
STUBS = {0x437021: 0, 0x437118: 0, 0x4227fb: 0, 0x428caa: 0, 0x446dd6: 0, 0x441d70: 0, 0x4253ce: 0}
PLAYERS, PLAYER_SIZE = 0x4ed50c, 0x25e
TERRITORIES, TERRITORY_SIZE = 0x4f241e, 0x6ce
COUNTS, CITY_CENTERS, TARGET, HELD, HAS_WON, GAME_WON = 0x4a7590, 0x57e854, 0x57e870, 0x57e874, 0x57e882, 0x57e850


def formula(m):
    alive = winners = last_alive = best = 0
    winner = -1
    if m.u32(0x4dd918) != 0 or m.i32(0x47fb48) <= 1:
        return None
    m.call(0x453109, site=0x45337a)
    local = m.i32(0x4dd920)
    kind = lambda c: m.u8(PLAYERS + c * PLAYER_SIZE + 1)
    for c in range(7):
        n = m.i32(CITY_CENTERS + c * 4)
        if n >= m.i32(TARGET) and n >= best:
            if m.u16(HELD + c * 2) != 0:
                winners += 1
                m.set_u16(HAS_WON + c * 2, 1)
                winner = c
            else:
                m.set_u16(HELD + c * 2, 1)
            best = n
        else:
            m.set_u16(HELD + c * 2, 0)
        if kind(c) != 0 and m.u32(COUNTS + c * 4) != 0:
            turn = m.i32(0x4ed500)
            if c == local and m.u32(0x479338) != 0x42fdf4 and (turn < 0 or turn >= 40) and m.u32(0x47fab0) == 0xffffffff:
                m.call(0x437021, c, 96, 0, 0, 0, 0, site=0x453504)
                m.call(0x4532b2, c, site=0x45350a)
            else:
                alive += 1
                last_alive = c
        else:
            m.call(0x4532b2, c, site=0x45351a)
    if alive == 1:
        winners = 1
        m.set_u16(HAS_WON + last_alive * 2, 1)
        winner = last_alive
    if winners == 0:
        return None
    if winners == 1:
        m.set_u32(GAME_WON, 1)
        if winner == local:
            m.call(0x437021, local, 94, 0, 0, 0, 0, site=0x4535c7)
        elif kind(local) != 0:
            m.call(0x437021, local, 93, ANY, m.u32(TARGET), 0, 0, site=0x453602)
        return None
    for c in range(7):
        if kind(c) != 0 and (best > m.i32(CITY_CENTERS + c * 4) or m.u16(HAS_WON + c * 2) == 0):
            if c == local:
                m.call(0x437021, local, 93, ANY, m.u32(TARGET), 0, 0, site=0x453658)
            else:
                m.call(0x437118, local, 90, m.u32(0x4a1068 + m.i8(PLAYERS + c * PLAYER_SIZE + 2) * 4), 0, 0, 0, c, 0, site=0x453680)
            m.call(0x45318c, c, site=0x453686)
    m.set_u32(TARGET, u32(best + 1))
    if kind(local) != 0:
        m.call(0x437021, local, 95, ANY, m.u32(TARGET), 0, 0, site=0x4536c9)
    return None


def case(random, centers, held, won=(), target=2, local=0, kinds=None, plain=None, turn=10, full=True, players=7, net=-1, quit=0, note=None):
    """centers: finished City Centers of each slot; plain: other territories of each slot (default 1 when it has a center)."""
    kinds = kinds or [1 if c == local else 4 for c in range(7)]
    plain = plain or [0] * 7
    records = {'center': {'size': 0x20, 'fields': [[5, 'i8', 9], [0x14, 'u16', 0]]}}
    g, n = [], 0
    owners = [c for c in range(7) for _ in range(centers[c])]
    others = [c for c in range(7) for _ in range(plain[c])]
    lands = [(o, 1) for o in owners] + [(o, 0) for o in others]
    random.shuffle(lands)
    for owner, center in lands:
        n += 1
        t = TERRITORIES + n * TERRITORY_SIZE
        g += [[hex(t + 0x20), 'i8', owner], [hex(t + 0x7e), 'u8', 10]]
        if center:
            g.append([hex(t + 0x154 + random.randrange(36) * 32), 'ptr', {'record': 'center'}])
    g += [['0x47fb68', 'i16', n], ['0x4dd918', 'u32', quit], ['0x47fb48', 'i32', players], ['0x4dd920', 'u32', local],
          [hex(TARGET), 'u32', target], ['0x4ed500', 'i32', turn], ['0x47fab0', 'i32', net], ['0x47fabc', 'u32', 0],
          ['0x479338', 'u32', 0x42fdf4 if full else 0x42fdfe], [hex(TERRITORIES + 0x20), 'i8', -1]]
    for c in range(7):
        g += [[hex(PLAYERS + c * PLAYER_SIZE + 1), 'i8', kinds[c]], [hex(PLAYERS + c * PLAYER_SIZE + 2), 'i8', (c * 3 + 1) % 7],
              [hex(HELD + c * 2), 'u16', 1 if c in held else 0], [hex(HAS_WON + c * 2), 'u16', 1 if c in won else 0]]
    out = {'records': records, 'globals': g}
    if note:
        out['note'] = note
    return out


def cases(random, runs):
    one = [1] * 7
    yield case(random, [2, 0, 0, 0, 0, 0, 0], [], plain=one, note='target reached for the first time: marked, no win')
    yield case(random, [2, 0, 0, 0, 0, 0, 0], [0], plain=one, note='held for a turn: the local player wins (94)')
    yield case(random, [0, 2, 0, 0, 0, 0, 0], [1], plain=one, note='another colony wins (93)')
    yield case(random, [1, 0, 0, 0, 0, 0, 0], [0], plain=one, note='fell below the target: mark lost')
    yield case(random, [2, 2, 0, 0, 0, 0, 0], [0, 1], plain=one, note='tie of two at the same count')
    yield case(random, [2, 3, 0, 0, 0, 0, 0], [0, 1], plain=one, note='two qualify, the higher later slot stays')
    yield case(random, [3, 2, 0, 0, 0, 0, 0], [0, 1], plain=one, note='the lower later slot loses its mark: one winner')
    yield case(random, [0, 2, 2, 2, 0, 0, 0], [1, 2], plain=one, note='tie; a third colony at the top count reached it only now')
    yield case(random, [0, 2, 2, 2, 0, 0, 0], [1, 2], won=[3], plain=one, note='the same, but the third has won an earlier tie')
    yield case(random, [0] * 7, [], plain=[2, 0, 0, 0, 0, 0, 0], note='conquest: the local colony is the only one left')
    yield case(random, [0] * 7, [], plain=[0, 0, 0, 3, 0, 0, 0], note='conquest by another colony; the local one is eliminated')
    yield case(random, [0] * 7, [], note='nobody has territories')
    yield case(random, [0, 2, 0, 0, 0, 0, 0], [1], plain=[0, 1, 1, 0, 0, 0, 0], note='another wins while the local colony is eliminated: no 93')
    yield case(random, [0] * 7, [], plain=one, full=False, turn=40, note='limited version, turn 40')
    yield case(random, [0] * 7, [], plain=one, full=False, turn=39, note='limited version, turn 39')
    yield case(random, [0] * 7, [], plain=one, full=False, turn=-1, note='limited version, negative turn')
    yield case(random, [0] * 7, [], plain=one, full=False, turn=40, net=0, note='limited version in a network game')
    yield case(random, [2, 0, 0, 0, 0, 0, 0], [0], plain=one, full=False, turn=40, note='limited version: eliminated and still the winner')
    yield case(random, [2, 0, 0, 0, 0, 0, 0], [0], plain=one, players=1, note='one player: no check')
    yield case(random, [2, 0, 0, 0, 0, 0, 0], [0], plain=one, quit=1, note='quitting: no check')
    for _ in range(runs):
        local = random.randrange(7)
        kinds = [random.choice([0, 3, 4, 7, 2, -1]) if c != local else random.choice([1, 1, 1, 0]) for c in range(7)]
        centers = [random.choice([0, 0, 1, 2, 2, 3]) if kinds[c] or random.random() < .1 else 0 for c in range(7)]
        plain = [random.choice([0, 1, 2]) if kinds[c] else 0 for c in range(7)]
        yield case(random, centers, [c for c in range(7) if random.random() < .6], [c for c in range(7) if random.random() < .2],
                   random.choice([1, 2, 2, 3]), local, kinds, plain, random.choice([10, 10, 45]), random.random() < .9,
                   random.choice([7, 2]), random.choice([-1, -1, 0]))
