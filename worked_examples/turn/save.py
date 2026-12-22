"""Saved-game reader (0x438579 and its block readers, data/save_layout.json) and writer back to the
same normal form. Records go to the original's addresses."""
import struct
from mem import *
import json
L = json.load(open(DOC + r'\data\save_layout.json', encoding='utf8'))
PL, PLS = 0x4ed50c, 0x25e
BL, BLS = 0x521e3e, 0x114
UN, UNS = 0x56545e, 0x5c
TE, TES = 0x4f241e, 0x6ce
HDR = [(int(f['offset'], 16), f['size'], int(f['memory'], 16)) for f in L['records']['game_header']['fields']]
class R:
    def __init__(s, b): s.b, s.o = b, 0
    def take(s, n):
        r = s.b[s.o:s.o+n]; assert len(r) == n; s.o += n; return r
def load(path, sort_log=False):
    """Fill memory from a save as the running game held it (raw; fields the original's loader clears are kept)."""
    reset()
    r = R(open(path, 'rb').read())
    ident = r.take(122)
    assert ident[:54] == rd(0x47d414, 54), 'copyright'
    assert struct.unpack('<I', ident[0x36:0x3a])[0] == u32(0x47fb44), 'version'
    h = r.take(106)
    for o, n, a in HDR: wr(a, h[o:o+n])
    wr(0x47fb60, r.take(20))
    n = u32(0x47fb48)
    wr(PL, r.take(n * 0x1092))
    wr(0x4b8600, r.take(756))
    for t in range(36):
        a = 0x498be4 + 40 * t
        wr(a, r.take(2)); wr(a + 2, r.take(2)); wr(a + 6, r.take(14))
    cnt = u32(0x5720d8); nxt = 0x4d1ed4
    for i in range(cnt):
        num, ln, v1, v2 = struct.unpack('<HHII', r.take(12)); tx = r.take(ln)
        a = 0x571db8 + 16 * i
        w32(a, num); w32(a + 4, nxt); w32(a + 8, v1); w32(a + 12, v2)
        wr(nxt, tx + b'\0'); nxt += ln + 1
    w32(0x47a85c, nxt)
    for y in range(u8(0x47fb6b)):
        for x in range(u8(0x47fb6a)): wr(0x4ee59e + 400 * y + 10 * x, r.take(10))
    nb = struct.unpack('<I', r.take(4))[0]
    for i in range(nb): wr(BL + BLS * i, r.take(BLS))
    nu = struct.unpack('<I', r.take(4))[0]
    for i in range(nu): wr(UN + UNS * i, r.take(UNS))
    tc = i16(0x47fb68)
    for t in range(1, tc + 1): wr(TE + TES * t, r.take(0x5d8))
    wr(0x4b6904, r.take(7392)); wr(0x4b5330, r.take(28)); wr(0x4b526c, r.take(196))
    end = r.o
    # pointers
    dup = []
    def bfind(v):
        if v == 0: return 0
        m = [BL + BLS * i for i in range(nb) if u16(BL + BLS * i) == v]
        if len(m) != 1: dup.append(('building', v, len(m)))
        return m[0] if m else 0
    def ufind(v):
        if v == 0: return 0
        m = [UN + UNS * i for i in range(nu) if u16(UN + UNS * i) == v]
        if len(m) != 1: dup.append(('unit', v, len(m)))
        return m[0] if m else 0
    for i in range(nb):
        for o in (0x10c, 0x110): w32(BL + BLS * i + o, bfind(u32(BL + BLS * i + o)))
    for i in range(nu):
        a = UN + UNS * i
        for o in (0x38, 0x3c, 0x40): v = u32(a + o); w32(a + o, TE + TES * v if v else 0)
        for o in (0x54, 0x58, 0x48, 0x4c, 0x50): w32(a + o, ufind(u32(a + o)))
    for t in range(1, tc + 1):
        a = TE + TES * t
        w32(a + 0x76, ufind(u32(a + 0x76))); w32(a + 0x7a, ufind(u32(a + 0x7a)))
        for c in range(i8(a + 0x7e)):
            v = u32(a + 0x80 + 4 * c); w32(a + 0x80 + 4 * c, 0x4ee59e + 400 * (v >> 16) + 10 * (v & 0xffff))
        for s in range(36): w32(a + 0x154 + 32 * s, bfind(u32(a + 0x154 + 32 * s)))
    for p in range(7):
        for f in range(8):
            a = 0x4b6904 + 0x420 * p + 0x84 * f
            v = u32(a + 0x10); w32(a + 0x10, TE + TES * v if v else 0)
            for m in range(16):
                v = i16(a + 0x24 + 2 * m); w32(a + 0x44 + 4 * m, ufind(v) if v > 0 else 0)
    # free lists (0x428a36, 0x422191)
    used = 0; i = 0
    while i < 1000 and u8(BL + BLS * i + 4):
        if u32(BL + BLS * i + 0x110) == 0: used = BL + BLS * i
        i += 1
    w32(0x4bf918, used); w32(0x4bf914, BL + BLS * i); f = BL + BLS * i
    while i < 1000:
        w32(BL + BLS * i + 0x10c, BL + BLS * (i + 1)); w32(BL + BLS * i + 0x110, BL + BLS * (i - 1)); i += 1
    w32(f + 0x110, 0); w32(BL + 0x43618, 0)
    i = nu; w32(0x477944, UN + UNS * i); f = UN + UNS * i
    while i < 560:
        w32(UN + UNS * i + 0x54, UN + UNS * (i + 1)); w32(UN + UNS * i + 0x58, UN + UNS * (i - 1)); i += 1
    w32(f + 0x58, 0); w32(UN + 0xc938, 0)
    # values the loader or play sets
    lp = u32(0x4dd920); w32(0x47fa78, PL + PLS * lp); w32(0x47fab8, lp); w32(0x57e870, u32(0x47fb4c))
    w32(0x47fab0, 0xffffffff)
    return dict(end=end, size=len(r.b), dup=dup, nb=nb, nu=nu)
def tnum(p): return (p - TE) // TES if p else 0
def num(p): return u16(p) if p else 0
def snapshot():
    """Normal form: {(group, key, field): value}, in the save's terms (pointers as numbers)."""
    d = {}
    for f, (o, n, a) in zip(L['records']['game_header']['fields'], HDR): d['header', 0, f['name']] = rd(a, n).hex()
    d['world', 0, 'seeds'] = rd(0x47fb60, 20).hex()
    pf = [(int(f['offset'], 16), f['size'], f['name']) for f in L['records']['player']['fields']]
    for p in range(7):
        for o, n, nm in pf:
            if nm == 'Minister slots':
                for s in range(6):
                    d['player', p, 'minister slot %d' % s] = rd(PL + PLS * p + o + 86 * s, 86).hex()
            else: d['player', p, nm] = rd(PL + PLS * p + o, n).hex()
    d['race table', 0, 'all'] = rd(0x4b8600, 756).hex()
    for t in range(36):
        a = 0x498be4 + 40 * t
        d['technology', t, 'known'] = u16(a); d['technology', t, 'visible'] = u16(a + 2)
        for p in range(7): d['technology', t, 'progress %d' % p] = i16(a + 6 + 2 * p)
    for i in range(u32(0x5720d8)):
        a = 0x571db8 + 16 * i
        d['message', i, 'number'] = u16(a); d['message', i, 'text'] = text(u32(a + 4))
        d['message', i, 'value 1'] = u32(a + 8); d['message', i, 'value 2'] = u32(a + 12)
    for y in range(u8(0x47fb6b)):
        for x in range(u8(0x47fb6a)):
            a = 0x4ee59e + 400 * y + 10 * x
            d['cell', (x, y), 'fixed'] = rd(a, 6).hex(); d['cell', (x, y), 'road links'] = u8(a + 6)
            d['cell', (x, y), 'unused'] = u8(a + 7); d['cell', (x, y), 'road distance'] = u16(a + 8)
    bf = [(int(f['offset'], 16), f['size'], f['name']) for f in L['records']['buildings']['fields']]
    for i in range(1000):
        a = BL + BLS * i
        if u8(a + 4):
            k = (i16(a + 8), u16(a))
            for o, n, nm in bf:
                d['building', k, nm] = num(u32(a + o)) if nm in ('Next', 'Previous') else rd(a + o, n).hex()
    uf = [(int(f['offset'], 16), f['size'], f['name']) for f in L['records']['units']['fields']]
    for i in range(560):
        a = UN + UNS * i
        if u8(a + 6):
            k = (i8(a + 8), u16(a))
            for o, n, nm in uf:
                if nm in ('Next', 'Previous'): v = num(u32(a + o))
                elif nm in ('Start territory', 'Territory', 'Came-from territory', 'Destination'): v = tnum(u32(a + o))
                elif nm == 'Cargo': v = tuple(num(u32(a + o + 4 * j)) for j in range(3))
                else: v = rd(a + o, n).hex()
                d['unit', k, nm] = v
    tf = [(int(f['offset'], 16), f['size'], f['name']) for f in L['records']['territories']['fields']]
    for t in range(1, i16(0x47fb68) + 1):
        a = TE + TES * t
        for o, n, nm in tf:
            if nm == 'Not saved': continue
            if nm in ('Defenders', 'Invaders'): d['territory', t, nm] = num(u32(a + o))
            elif nm == 'Cells':
                d['territory', t, nm] = tuple((u32(a + o + 4 * j)) for j in range(max(0, i8(a + 0x7e))))
            elif nm == 'Stock':
                for r_ in range(11): d['territory', t, 'stock %d' % r_] = i32(a + o + 4 * r_)
            elif nm == 'Seen level':
                for p in range(7): d['territory', t, 'seen level %d' % p] = u8(a + o + p)
            elif nm == 'Refuel mark':
                for p in range(7): d['territory', t, 'refuel mark %d' % p] = u8(a + o + p)
            elif nm == 'Squares':
                for s in range(36):
                    b = a + o + 32 * s
                    d['square', (t, s), 'x,y,kind,bonus'] = rd(b, 6).hex()
                    d['square', (t, s), 'values'] = rd(b + 6, 10).hex()
                    d['square', (t, s), 'road links'] = u8(b + 0x10); d['square', (t, s), '+11'] = u8(b + 0x11)
                    d['square', (t, s), 'path cost'] = u16(b + 0x12); d['square', (t, s), 'building'] = num(u32(b + 0x14))
                    d['square', (t, s), 'battle copy type'] = u8(b + 0x18)
                    for j, nn in ((0x19, 'race'), (0x1a, 'remembered type'), (0x1b, 'remembered labor'), (0x1c, 'remembered roads'), (0x1d, 'remembered workers')):
                        d['square', (t, s), nn] = u8(b + j)
                    d['square', (t, s), 'remembered kind'] = u16(b + 0x1e)
            else: d['territory', t, nm] = rd(a + o, n).hex()
    for p in range(7):
        for f in range(8):
            a = 0x4b6904 + 0x420 * p + 0x84 * f
            d['task force', (p, f), 'head'] = rd(a, 0x10).hex(); d['task force', (p, f), 'destination'] = tnum(u32(a + 0x10))
            d['task force', (p, f), 'rest'] = rd(a + 0x14, 0x30).hex()
        d['enemy mask', p, ''] = u32(0x4b5330 + 4 * p)
        for e in range(7): d['attack odds', (p, e), ''] = i32(0x4b526c + 28 * p + 4 * e)
    return d
