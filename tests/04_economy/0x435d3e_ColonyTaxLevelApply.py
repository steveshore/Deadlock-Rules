# Formula of 0x435d3e ColonyTaxLevelApply, from
# rewrite\pseudocode\04_economy\0x435d3e_ColonyTaxLevelApply.md
# ToolbarReadoutsRefresh 0x44c27b (an interface refresh with six callees of its own) is stubbed on both sides:
# its call and its argument are logged and compared, and it answers 0.
ADDRESS = 0x435d3e
KEEP = 30
STUBS = {0x44c27b: 0}
TAX_LEVEL = 0x4ed517            # u8 player records + 0xb, 0x25e bytes a player
LOCAL_PLAYER_RECORD = 0x47fa78  # ptr


def formula(m, player, level):
    level = level & 0xff                                                    # 0x435d41
    m.set_u8(u32(TAX_LEVEL + player * 0x25e), level)                        # 0x435d44-0x435d4b
    m.call(0x44c27b, m.u32(LOCAL_PLAYER_RECORD), site=0x435d58)             # ToolbarReadoutsRefresh(local player record)
    return None                                                             # the Returns cell: none


def case(random, player, level, local=None):
    if local is None:
        local = 0x4ed50c + random.randrange(8) * 0x25e
    return {'arguments': {'player': player, 'level': level},
            'globals': [[LOCAL_PLAYER_RECORD, 'u32', local]]}


def cases(random, runs):
    for level in (0, 1, 2, 3, 4, 5, 6, 0xff, 0x100, 0x105, 0xffffffff, 0x7fffff03):
        c = case(random, 2, level)
        c['note'] = 'level 0x%x (only the low byte is kept, no range check)' % level
        yield c
    for player in (0, 1, 6, 7, 8, -1, 15):
        c = case(random, player, 3)
        c['note'] = 'player %d' % player
        yield c
    for local in (0, 0x4ed50c, 0xffffffff):
        c = case(random, 1, 4, local)
        c['note'] = 'local player record 0x%x passed on to the refresh' % local
        yield c
    for _ in range(runs):
        yield case(random, random.randrange(-1, 9),
                   random.choice([random.randrange(6), random.randrange(256), random.getrandbits(32)]),
                   random.choice([None, random.getrandbits(32)]))
