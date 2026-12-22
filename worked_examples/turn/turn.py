"""Works out a turn from AUTOSAVE_turnN.SAV and compares with START(N+1).SAV. turn.py [set] N ... [-v]"""
import sys, os, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.setrecursionlimit(20000)
import mem, save, core, econ, rest, war
from mem import *
from save import snapshot, TE, TES
T = DOC + r'\tests\turns' + '\\'
rows = {(r[0], int(r[1])): r for r in list(csv.reader(open(T + 'index.tsv', encoding='utf8'), delimiter='\t'))[1:]}   # two columns have the same title, so by position
def owner(k, m):
    g, key, f = k
    if g == 'player': return key
    if g in ('unit', 'task force', 'attack odds'): return key[0]
    if g == 'enemy mask': return key
    if g == 'technology' and f.startswith('progress'): return int(f[-1])
    if g in ('building', 'square'): t = key[0]
    elif g == 'territory': t = key
    else: return None
    return int.from_bytes(bytes.fromhex(m['territory', t, 'Owner']), 'little', signed=True)
def group(k, m):
    o = owner(k, m)
    return 'shared' if o is None else 'human' if o == LP else 'no owner' if o == -1 else 'computer'
def main(st, n, verbose):
    global LP
    r = rows[st, n]; seed = [int(x) for x in r[5:10]]
    save.load(T + st + '\\' + r[4]); want = snapshot()
    save.load(T + st + '\\' + r[3]); before = snapshot(); LP = u32(0x4dd920)
    fill(0x574c5c, 0xff, 0x578); w32(0x479338, 0x42fdf4)
    w32(0x4dd924, seed[0]); w32(0x4b3e44, seed[1]); w32(0x4b3e48, seed[2])
    core.DRAWS.clear(); core.REACHED.clear(); rest.debug.clear()
    rest.resolve_turn(); rest.start_of_turn(); rest.orders_phase_begin()
    got = snapshot(); c = collections.Counter(core.DRAWS)
    print('=== %s turn %d: draws %s' % (st, n, dict(c)))
    print('second generator: got', u32(0x4b3e44), u32(0x4b3e48), 'want', seed[3], seed[4], 'MATCH' if [u32(0x4b3e44), u32(0x4b3e48)] == seed[3:] else 'DIFFERENT', '| no-ops reached', core.REACHED, rest.debug)
    cnt = collections.Counter(); chg = collections.Counter(); bad = []
    for k in sorted(set(got) | set(want), key=repr):
        g = group(k, want if k[0] not in ('building', 'square', 'territory') or ('territory', k[1][0] if isinstance(k[1], tuple) else k[1], 'Owner') in want else got)
        ok = got.get(k) == want.get(k); cnt[g, k[0], ok] += 1
        if before.get(k) != want.get(k): chg[g, ok] += 1
        if not ok: bad.append((g, k, before.get(k), got.get(k), want.get(k)))
    for g in ('human', 'no owner', 'shared', 'computer'):
        print(' %-9s' % g, 'matched', sum(v for (a, b, o), v in cnt.items() if a == g and o), 'not', sum(v for (a, b, o), v in cnt.items() if a == g and not o),
              '| fields that changed in the turn: matched', chg[g, True], 'not', chg[g, False], '|', {b: v for (a, b, o), v in cnt.items() if a == g and not o})
    # explanation check: the computer colonies' view refresh (0x41ffd9) leaves the reach of the last human unit they see
    for i in range(560):
        u = 0x56545e + i * 0x5c
        if u8(u + 6) and i8(u + 8) == LP:
            ty = i8(u + 6); rest.ReachableTerritoriesSearch(u32(u + 0x38), i8(0x498550 + ty * 24), i8(0x498551 + ty * 24), LP, 0x1000 << LP)
            f = {t for t in range(1, i16(0x47fb68) + 1) if u32(TE + t * TES + 0x1c) & (0x1000 << LP)}
            w = {t for t in range(1, i16(0x47fb68) + 1) if int.from_bytes(bytes.fromhex(want['territory', t, 'Flags']), 'little') & (0x1000 << LP)}
            print('  reach marks of human unit', u16(u), 'type', ty, 'equal the saved marks:', f == w)
    for g, k, b, a, w in bad:
        if verbose or g != 'computer': print('  ', g, k, 'before', str(b)[:60], 'got', str(a)[:90], 'want', str(w)[:90])
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '-v']; st = a.pop(0) if not a[0].isdigit() else 'new_game_human'
    for n in a: main(st, int(n), '-v' in sys.argv)
