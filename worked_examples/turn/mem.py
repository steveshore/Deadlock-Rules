"""Memory image at the original's addresses, seeded from data/data_section.json; integer helpers."""
import json, struct, os
DOC = os.environ.get('DEADLOCK_DOCS') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
LO, HI = 0x400000, 0x580000
HEAP, HEAPSIZE = 0x20000000, 0x400000
_base = None
def base_image():
    global _base
    if _base is None:
        d = json.load(open(DOC + r'\data\data_section.json', encoding='utf8'))
        _base = load_data_section(d)
    return bytearray(_base)
def load_data_section(d):
    lines = d['data_section']['lines'] if 'lines' in d['data_section'] else d['lines']
    b = bytearray(HI - LO)
    for l in lines:
        a, h = l.split(' ', 1); a = int(a, 16); h = bytes.fromhex(h); b[a-LO:a-LO+len(h)] = h
    return b
ram = bytearray(HI - LO)
heap = bytearray(HEAPSIZE)
def reset():
    ram[:] = base_image()
    heap[:] = bytes(HEAPSIZE)
def loc(a, n):
    if LO <= a and a + n <= HI: return ram, a - LO
    if HEAP <= a and a + n <= HEAP + HEAPSIZE: return heap, a - HEAP
    raise MemoryError('unmapped address 0x%x' % a)
def u8(a):  b, o = loc(a, 1); return b[o]
def i8(a):  v = u8(a); return v - 256 if v > 127 else v
def u16(a): b, o = loc(a, 2); return b[o] | b[o+1] << 8
def i16(a): v = u16(a); return v - 65536 if v > 32767 else v
def u32(a): b, o = loc(a, 4); return int.from_bytes(b[o:o+4], 'little')
def i32(a): b, o = loc(a, 4); return int.from_bytes(b[o:o+4], 'little', signed=True)
def w8(a, v):  b, o = loc(a, 1); b[o] = v & 255
def w16(a, v): b, o = loc(a, 2); b[o:o+2] = (v & 0xffff).to_bytes(2, 'little')
def w32(a, v): b, o = loc(a, 4); b[o:o+4] = (v & 0xffffffff).to_bytes(4, 'little')
def rd(a, n): b, o = loc(a, n) if n else (ram, 0); return bytes(b[o:o+n])
def wr(a, data):
    if data: b, o = loc(a, len(data)); b[o:o+len(data)] = data
def fill(a, v, n): wr(a, bytes([v & 255]) * n)
def text(a):
    b, o = loc(a, 1); e = b.index(0, o); return bytes(b[o:e]).decode('latin-1')
def s32(v): v &= 0xffffffff; return v - (1 << 32) if v >> 31 else v
def s16(v): v &= 0xffff; return v - 65536 if v >> 15 else v
def s8(v): v &= 255; return v - 256 if v >> 7 else v
def q(a, b):   # idiv quotient
    r = abs(a) // abs(b); return -r if (a < 0) != (b < 0) else r
def rem(a, b): return a - q(a, b) * b
