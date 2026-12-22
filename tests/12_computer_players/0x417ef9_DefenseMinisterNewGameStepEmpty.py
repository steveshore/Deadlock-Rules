# Formula of 0x417ef9 DefenseMinisterNewGameStepEmpty, from
# rewrite\pseudocode\12_computer_players\0x417ef9_DefenseMinisterNewGameStepEmpty.md
ADDRESS = 0x417ef9
KEEP = 4


def formula(m):
    return None                                                      # 0x417ef9 frame ret: empty, does nothing


def cases(random, runs):
    yield {'note': 'the exe image'}
    for _ in range(min(runs, 3)):
        yield {'first_seed': random.getrandbits(32), 'second_seed': random.getrandbits(64)}
