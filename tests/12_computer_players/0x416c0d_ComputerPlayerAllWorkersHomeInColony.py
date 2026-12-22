# Formula of 0x416c0d ComputerPlayerAllWorkersHomeInColony, from
# rewrite\pseudocode\12_computer_players\0x416c0d_ComputerPlayerAllWorkersHomeInColony.md
# Stubbed on both sides (calls and arguments compared): SendAllWorkersHome 0x4459e0 (a send routine,
# answer 0). The ring entries are heap records (+ 0x0 territory, + 0x4 next entry).
ADDRESS = 0x416c0d
KEEP = 30
STUBS = {0x4459e0: 0}


def formula(m, player, entry):
    first_entry = entry                                                      # 0x416c15
    while True:
        territory = m.u32(entry + 0x0)                                       # 0x416c17
        m.call(0x4459e0, territory, site=0x416c1a)                          # SendAllWorkersHome
        entry = m.u32(entry + 0x4)                                           # 0x416c1f
        if entry == first_entry:                                             # 0x416c22-0x416c24
            break
    return None


def ring(random, length, player=0):
    """A ring of `length` entries: entry0 -> entry1 -> ... -> entry0; each territory a number."""
    records = {}
    for k in range(length):
        records['entry%d' % k] = {'size': 8, 'fields': [
            [0x0, 'u32', random.choice([0, 0x4f2aec + 0x6ce * random.randrange(60), random.getrandbits(32)])],
            [0x4, 'ptr', {'record': 'entry%d' % ((k + 1) % length)}]]}
    return {'arguments': {'player': player, 'list': {'record': 'entry0'}}, 'records': records}


def cases(random, runs):
    for length in (1, 2, 5):
        c = ring(random, length, 3)
        c['note'] = 'a ring of %d entries' % length
        yield c
    c = ring(random, 3, 3)
    c['arguments']['list'] = {'record': 'entry1'}
    c['note'] = 'started at the second entry: each entry once, ending back at the second'
    yield c
    c = ring(random, 1, -1)
    c['note'] = 'player -1: never read'
    yield c
    for _ in range(runs):
        c = ring(random, random.randrange(1, 12), random.randrange(7))
        c['arguments']['list'] = {'record': 'entry%d' % random.randrange(len(c['records']))}
        yield c
