# Formula of 0x41956d LaborMinisterNewGameStepEmpty, from
# rewrite\pseudocode\12_computer_players\0x41956d_LaborMinisterNewGameStepEmpty.md
ADDRESS = 0x41956d
KEEP = 4


def formula(m):
    return None                                                      # 0x41956d frame ret: empty, does nothing


def cases(random, runs):
    yield {'note': 'the exe image'}
    for _ in range(min(runs, 3)):
        yield {'first_seed': random.getrandbits(32), 'second_seed': random.getrandbits(64)}
