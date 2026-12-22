"""Routine registry, random-number generators, C runtime quicksort."""
from mem import *
FUNC = {}      # address -> raw function
NAMES = {}
STUBS = {}     # address -> function(args) used instead (test harness)
DRAWS = []     # 'first' | 'second' | 'second short'
CALLS = []     # stubbed calls
REACHED = {}   # screen/debug no-ops and unported routines that a run reached
class Unported(Exception): pass
def F(addr):
    def deco(fn):
        FUNC[addr] = fn; NAMES[addr] = fn.__name__
        def call(*a):
            if addr in STUBS:
                CALLS.append((addr, [x & 0xffffffff for x in a]))
                s = STUBS[addr]; return s(list(a)) if callable(s) else s
            return fn(*a)
        call.__name__ = fn.__name__; call.addr = addr
        return call
    return deco
def unported(addr, name):
    def f(*a): raise Unported('%s 0x%x %r' % (name, addr, a))
    f.__name__ = name
    c = F(addr)(f); del FUNC[addr]
    return c
def noop(addr, name):
    """Screen, sound or debug work only: nothing a saved game holds."""
    def f(*a): REACHED[name] = REACHED.get(name, 0) + 1; return 0
    f.__name__ = name
    c = F(addr)(f); del FUNC[addr]
    return c
SCR = HEAP + 0x300000   # scratch that stands for stack buffers

@F(0x440696)
def FirstGeneratorNext():
    s = (u32(0x4dd924) * 1103515245 + 12345) & 0xffffffff
    w32(0x4dd924, s); DRAWS.append('first'); return (s >> 16) & 0x7fff
@F(0x4406b8)
def FirstGeneratorSetSeed(seed): w32(0x4dd924, seed)
@F(0x4636cc)
def SecondGeneratorSetSeed(seed): w32(0x4b3e44, seed); w32(0x4b3e48, 0)
@F(0x4636e0)
def SecondGeneratorNextShort():
    l = (u32(0x4b3e44) * 22695477 + 1) & 0xffffffff
    w32(0x4b3e44, l); DRAWS.append('second short'); return (l >> 16) & 0x7fff
@F(0x4636fc)
def SecondGeneratorNext():
    up, lo = u32(0x4b3e48), u32(0x4b3e44)
    mid = up
    if up != 0: mid = (up * 0x4e35) & 0xffffffff
    mid = (mid + ((0x15a4 * lo) & 0xffffffff)) & 0xffffffff
    p = lo * 0x4e35
    nu = ((p >> 32) + mid) & 0xffffffff
    nl = (p & 0xffffffff) + 1
    if nl >> 32: nu = (nu + 1) & 0xffffffff; nl = 0
    w32(0x4b3e44, nl); w32(0x4b3e48, nu); DRAWS.append('second')
    return nu & 0x7fffffff
@F(0x440678)
def RandomBelowLimit(limit, unused=0):
    if limit == 0: return 0
    return rem(SecondGeneratorNext(), limit)
@F(0x44066c)
def RandomShort(unused=0): return SecondGeneratorNextShort()

COMPARE = {}
@F(0x4648a8)
def QuickSortElementsSwap(a, b):
    n = u32(0x57fbbc)
    x, y = rd(a, n), rd(b, n)
    wr(b, x); wr(a, y)
@F(0x464ab4)
def QuickSort(base, count, width, compare):
    w32(0x57fbbc, width)
    if width: w32(0x57fbb8, compare); QuickSortStep(base, count)
@F(0x4648d0)
def QuickSortStep(first, count):
    W = u32(0x57fbbc); swap = QuickSortElementsSwap
    cmp = COMPARE[u32(0x57fbb8)]
    while True:
        if count <= 2:
            if count == 2 and cmp(first, first + W) > 0: swap(first, first + W)
            return
        right = (count - 1) * W + first; middle = (count >> 1) * W + first
        if cmp(middle, right) > 0: swap(middle, right)
        if cmp(middle, first) > 0: swap(middle, first)
        elif cmp(first, right) > 0: swap(first, right)
        if count == 3: swap(first, middle); return
        pe = first + W; left = pe; done = False
        while True:
            while True:
                o = cmp(left, first)
                if o > 0: break
                if o == 0: swap(left, pe); pe += W
                if right <= left: done = True; break
                left += W
            if done: break
            while right > left:
                o = cmp(first, right)
                if o < 0: right -= W
                else:
                    swap(left, right)
                    if o != 0: left += W; right -= W
                    break
            if not right > left: break
        if cmp(left, first) <= 0: left += W
        ls = left - W; ps = first
        while ps < pe and ls >= pe: swap(ps, ls); ps += W; ls -= W
        lc = (left - pe) // W
        count = (count * W + first - left) // W
        if lc > count: QuickSortStep(left, count); count = lc
        else: QuickSortStep(first, lc); first = left
