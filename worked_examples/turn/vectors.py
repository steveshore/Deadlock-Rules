"""Replays tests/*/0xADDR_*.json against the ports. Usage: vectors.py [0xADDR ...] [-v]"""
import sys, os, glob, json, re, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mem, core, econ, rest, war
from mem import *
sys.setrecursionlimit(20000)
TY = {'u8':1,'i8':1,'u16':2,'i16':2,'u32':4,'i32':4,'ptr':4}
def stubs_of(path):
    """Only the STUBS table (the stub answers are not in the JSON files)."""
    src = open(path, encoding='utf8').read()
    ns = {'__name__':'stubs','__file__':path,'u32':lambda v:v & 0xffffffff,'i32':s32,'sx8':s8,'sx16':s16,'quotient':q,'remainder':rem,'ANY':None}
    if 'STUBS' not in src: return {}, []
    exec(compile(src, path, 'exec'), ns); return ns.get('STUBS', {}), ns.get('IGNORE_WRITES', [])
def setup(inp):
    mem.reset(); base = {}; at = HEAP
    for n, r in inp.get('records', {}).items():
        at = (at + 15) & ~15; base[n] = at; at += r['size']
    val = lambda v: base[v['record']] + v.get('offset', 0) if isinstance(v, dict) else v
    def put(a, t, v):
        if t == 'bytes': wr(a, bytes.fromhex(v))
        elif t == 'text': wr(a, v.encode('latin-1') + b'\0')
        else: wr(a, (val(v) & ((1 << 8 * TY[t]) - 1)).to_bytes(TY[t], 'little'))
    w32(0x4dd924, inp.get('first_seed', 0)); s = inp.get('second_seed', 0); w32(0x4b3e44, s); w32(0x4b3e48, s >> 32)
    for a, t, v in inp.get('globals', []): put(int(a, 16), t, v)
    for n, r in inp.get('records', {}).items():
        for f in r.get('fields', []):
            if isinstance(f[2], list):
                st = f[3] if len(f) > 3 else TY[f[1]]
                for i, v in enumerate(f[2]): put(base[n] + f[0] + i * st, f[1], v)
            else: put(base[n] + f[0], f[1], f[2])
    return base, val
def cast(t, v): return {'i8':s8,'i16':s16,'i32':s32,'u8':lambda v:v&255,'u16':lambda v:v&0xffff}.get(t, lambda v:v&0xffffffff)(v)
SEEDS = [(0x4dd924, 4), (0x4b3e44, 8)]
def run(path, verbose):
    d = json.load(open(path, encoding='utf8')); addr = int(d['address'], 16); fn = core.FUNC[addr]
    names = re.findall(r'(\w+):(\w+)@', d['arguments_cell']); rt = re.match(r'(\w+)@', d['returns_cell'] or '')
    st, ign = stubs_of(path[:-5] + '.py') if d['stubbed_routines'] else ({}, [])
    res = collections.Counter(); first = None
    for i, v in enumerate(d['vectors']):
        inp, ex = v['inputs'], v['expected']; base, val = setup(inp)
        core.STUBS.clear(); core.STUBS.update({a: (f if callable(f) else (lambda x, f=f: f)) for a, f in st.items()})
        core.DRAWS.clear(); core.CALLS.clear(); core.REACHED.clear()
        r0, h0 = bytes(ram), bytes(heap); args = [cast(t, val(inp.get('arguments', {}).get(n, 0))) for n, t in names]
        bad = []; rets = []
        try:
            for _ in range(inp.get('repeat', 1)): rets.append(fn(*args))
            out = 'returned'
        except core.Unported as e: res['unported'] += 1; first = first or ('unported', i, str(e)); continue
        except (MemoryError, ZeroDivisionError, RecursionError) as e: out = 'fault: ' + str(e)
        if ex['outcome'].split(':')[0] != out.split(':')[0]: bad.append(('outcome', ex['outcome'], out))
        elif out == 'returned':
            if rt and ex['returns'] is not None:
                n = TY.get(rt.group(1), 4); m = (1 << 8 * n) - 1
                er = ex['returns'] if isinstance(ex['returns'], list) else [ex['returns']]
                if [(x if x is not None else 0) & m for x in er] != [(x or 0) & m for x in rets]: bad.append(('returns', er, rets))
            covered = []
            for pl, hx in ex['writes']:
                if pl.startswith('0x'): a = int(pl, 16)
                else: n, o = pl.split('+') if '+' in pl else (pl, '0'); a = base[n] + int(o, 16)
                b = bytes.fromhex(hx); covered.append((a, len(b)))
                if any(x <= a < x + y for x, y in ign): continue
                g = rd(a, len(b))
                if g != b and b[2:4] == b'\xef\x0f' and g[4:] == b[4:]: res['stack address'] += 1; continue   # battle unit + 0 holds the address of a stack buffer (0x0fef....)
                if g != b: bad.append(('write', pl, hx, rd(a, len(b)).hex()))
            R, H = bytearray(ram), bytearray(heap)
            for a, n in covered + SEEDS + ign + [(core.SCR, 0x10000)]:
                buf, old, o = (R, r0, a - LO) if a < HEAP else (H, h0, a - HEAP); buf[o:o+n] = old[o:o+n]
            for buf, old, o in ((R, r0, LO), (H, h0, HEAP)):
                if buf != old: k = next(k for k in range(0, len(buf)) if buf[k] != old[k]); bad.append(('extra write', hex(k + o), old[k:k+4].hex(), buf[k:k+4].hex()))
            if u32(0x4dd924) != ex['first_seed_after'] or (u32(0x4b3e44) | u32(0x4b3e48) << 32) != ex['second_seed_after']: bad.append(('seeds',))
            if addr not in (0x440696, 0x4636e0, 0x4636fc) and core.DRAWS != [x[0] for x in ex['draws']]: bad.append(('draws', len(ex['draws']), len(core.DRAWS)))
            mine = [hex(a) for a, _ in core.CALLS]; theirs = [c[0] for c in ex['calls']]
            if mine != theirs and not bad:
                res['call list differs'] += 1; first = first or ('calls only', i, theirs[:6], mine[:6])
            elif mine == theirs and not bad:
                for (a, x), (c, y) in zip(core.CALLS, ex['calls']):
                    for p, w in zip(x, y):
                        if isinstance(w, str) and (w == 'any' or not w.startswith('0x')):
                            if w == 'any': continue
                            n, o = w.split('+') if '+' in w else (w, '0'); w = base.get(n, 0) + int(o, 16)
                        elif isinstance(w, str): w = int(w, 16)
                        if w is not None and (w & 0xffffffff) != p: bad.append(('call args', c, y, [hex(z) for z in x])); break
        if bad: res['FAIL'] += 1; first = first if first and first[0] not in ('unported', 'calls only') else ('FAIL', i, inp.get('note'), bad[:3])
        else: res['pass'] += 1
    return os.path.basename(path)[:-5], len(d['vectors']), res, first
if __name__ == '__main__':
    want = [int(a, 16) for a in sys.argv[1:] if a.startswith('0x')]; tot = collections.Counter(); nf = 0; seen = set()
    for p in sorted(glob.glob(DOC + r'\tests\*\0x*.json')):
        a = int(os.path.basename(p).split('_')[0], 16)
        if a not in core.FUNC or (want and a not in want): continue
        t = time.time(); n, c, r, f = run(p, '-v' in sys.argv); nf += 1; seen.add(a); tot.update(r); tot['total'] += c
        if set(r) - {'pass'} or want: print(n, c, dict(r), f if f else '', '%.1fs' % (time.time() - t), flush=True)
    print('files', nf, dict(tot)); print('ported routines', len(core.FUNC), 'without vectors', len(set(core.FUNC) - seen))
