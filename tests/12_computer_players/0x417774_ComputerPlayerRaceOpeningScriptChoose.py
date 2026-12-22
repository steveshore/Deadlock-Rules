# Formula of 0x417774 ComputerPlayerRaceOpeningScriptChoose, from
# rewrite\pseudocode\12_computer_players\0x417774_ComputerPlayerRaceOpeningScriptChoose.md
# The tables 0x476734 (script choice) and 0x476704 (script addresses) are the exe's own unless a case sets them.
ADDRESS = 0x417774
KEEP = 40
PLAYER_RACE = 0x4ed50e                  # i8, player records of 0x25e bytes
SCRIPT_RUNNING = 0x4b56fc               # i32 per player
SCRIPT_INDEX = 0x4b56e0                 # i32 per player
SCRIPT_POSITION = 0x4b56c4              # u32 per player
SCRIPT_CHOICE = 0x476734                # i32, 12 per race
SCRIPT_ADDRESS = 0x476704               # u32, 12


def formula(m, player):
    player_number = player                                           # 0x417778
    race_byte = m.i8(u32(PLAYER_RACE + player_number * 0x25e))
    if race_byte >= 0 and race_byte < 7:                             # 0x41777b-0x41779c
        m.set_u32(u32(SCRIPT_RUNNING + player_number * 4), 1)        # 0x41779e
        roll = m.call(0x440696, site=0x4177a9)                       # FirstGeneratorNext
        column = u32(roll) % 12                                      # 0x4177ae-0x4177b5
        race = m.i8(u32(PLAYER_RACE + player_number * 0x25e))        # 0x4177b7-0x4177bd
        m.set_u32(u32(SCRIPT_INDEX + player_number * 4),
                  m.u32(u32(SCRIPT_CHOICE + race * 48 + column * 4)))         # 0x4177c5-0x4177d4
        index = m.i32(u32(SCRIPT_INDEX + player_number * 4))
        m.set_u32(u32(SCRIPT_POSITION + player_number * 4), m.u32(u32(SCRIPT_ADDRESS + index * 4)))   # 0x4177db-0x4177f0
    else:
        m.set_u32(u32(SCRIPT_RUNNING + player_number * 4), 0)        # 0x4177f2-0x4177f4
    return None


def case(random, player, race, old=None, choice=None):
    g = [[PLAYER_RACE + player * 0x25e, 'i8', race]]
    if old is not None:
        g += [[SCRIPT_RUNNING + player * 4, 'i32', old], [SCRIPT_INDEX + player * 4, 'i32', old],
              [SCRIPT_POSITION + player * 4, 'u32', old]]
    if choice is not None:
        g.append([SCRIPT_CHOICE, 'bytes', b''.join(v.to_bytes(4, 'little', signed=True) for v in choice).hex()])
    return {'arguments': {'player': player}, 'globals': g, 'first_seed': random.getrandbits(32)}


def cases(random, runs):
    for race in range(7):
        for seed in (0, 0x7fffffff, 0xffffffff):
            c = case(random, race % 7, race)
            c['first_seed'] = seed
            c['note'] = 'race %d, seed 0x%x' % (race, seed)
            yield c
    for race in (-128, -1, 7, 8, 127):
        c = case(random, 3, race, old=0x55555555)
        c['note'] = 'race %d, outside 0 to 6: no script, no draw' % race
        yield c
    c = case(random, 0, 0, old=-1)
    c['note'] = 'race 0 over old values -1'
    yield c
    c = case(random, 6, 0, choice=[11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0])
    c['note'] = 'race 0 with a changed choice row (indexes 11 down to 0)'
    yield c
    for _ in range(runs):
        race = random.choice([random.randrange(7)] * 6 + [random.randrange(-128, 128)])
        old = random.choice([None, random.getrandbits(32)])
        yield case(random, random.randrange(7), race, old=old)
