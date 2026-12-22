# Formula of 0x44dd41 TechnologyResearchCost, from
# rewrite\pseudocode\13_interface\0x44dd41_TechnologyResearchCost.md
ADDRESS = 0x44dd41
KEEP = 30
TECHNOLOGIES = 0x498be4                 # technology table, 40-byte records


def formula(m, player, technology):
    # argument 1 (the player record) is not read
    return m.i16(technology + 0x1e)                                  # 0x44dd44-0x44dd47 Research Cost, signed


def cases(random, runs):
    for number in range(36):
        yield {'arguments': {'player': random.getrandbits(32), 'technology': TECHNOLOGIES + number * 40},
               'note': 'technology %d of the table' % number}
    for cost in (0, 1, -1, 32767, -32768, 0x8000 - 1):
        yield {'arguments': {'player': 0, 'technology': {'record': 'technology'}},
               'records': {'technology': {'size': 0x28, 'fields': [[0x1e, 'i16', cost]]}},
               'note': 'research cost %d' % cost}
    for _ in range(runs):
        yield {'arguments': {'player': random.getrandbits(32), 'technology': {'record': 'technology'}},
               'records': {'technology': {'size': 0x28, 'fields': [[0x1e, 'i16', sx16(random.getrandbits(16))]]}}}
