# Formula of 0x4532b2 ColonyEliminationWithMessage, from
# rewrite\pseudocode\11_victory\0x4532b2_ColonyEliminationWithMessage.md
# Stubbed: the message posters 0x437021 and 0x437118 and the removal 0x45318c (its own formula file covers it).
ADDRESS = 0x4532b2
KEEP = 30
STUBS = {0x437021: 0, 0x437118: 0, 0x45318c: 0}
PLAYERS, PLAYER_SIZE = 0x4ed50c, 0x25e


def formula(m, colony):
    local = m.u32(0x4dd920)
    if m.u32(0x4d1d14) != 0 and u32(colony) == local:
        m.set_u32(0x47fb5c, m.u32(0x47fb5c) & 0xffffffbf)
        return None
    if m.u8(PLAYERS + colony * PLAYER_SIZE + 1) == 0:
        return None
    if u32(colony) == local:
        m.call(0x437021, local, 92, 0, 0, 0, 0, site=0x4532fb)
    else:
        race = m.i8(PLAYERS + colony * PLAYER_SIZE + 2)
        m.call(0x437118, local, 90, m.u32(0x4a1068 + race * 4), 0, 0, 0, colony, 0, site=0x453328)
    m.call(0x45318c, colony, site=0x45332e)
    return None


def cases(random, runs):
    for see_all in (0, 1):
        for local in (0, 3):
            for colony in (0, 3, 6):
                for kind in (0, 1, 2, -1, 5):
                    yield {'arguments': {'colony': colony},
                           'globals': [['0x4d1d14', 'u32', see_all], ['0x4dd920', 'u32', local], ['0x47fb5c', 'u32', random.getrandbits(32)],
                                       [hex(PLAYERS + colony * PLAYER_SIZE + 1), 'i8', kind],
                                       [hex(PLAYERS + colony * PLAYER_SIZE + 2), 'i8', random.randrange(7)]]}
