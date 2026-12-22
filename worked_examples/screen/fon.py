"""Windows' own bitmap font MS Sans Serif 8 pt out of sserife.fon (a Windows file, not a game file)."""
import struct
def load(path,height=13):
    d=open(path,'rb').read(); ne=struct.unpack_from('<I',d,0x3c)[0]; rt=ne+struct.unpack_from('<H',d,ne+0x24)[0]; sh=1<<struct.unpack_from('<H',d,rt)[0]; p=rt+2
    while 1:
        ty,n=struct.unpack_from('<HH',d,p)
        if not ty: break
        p+=8
        for _ in range(n):
            o,l=struct.unpack_from('<HH',d,p); p+=12
            if ty==0x8008:
                f=d[o*sh:(o+l)*sh]
                if struct.unpack_from('<H',f,0x58)[0]==height: return Font(f)
class Font:
    def __init__(s,f):
        s.f=f; s.h=struct.unpack_from('<H',f,0x58)[0]; s.first,s.last=f[0x5f],f[0x60]; s.bits=struct.unpack_from('<I',f,0x71)[0]
        s.pt=struct.unpack_from('<H',f,0x44)[0]; s.weight=struct.unpack_from('<H',f,0x53)[0]; s.ver=struct.unpack_from('<H',f,0)[0]
    def glyph(s,ch):
        c=ch.encode('cp1252')[0]; k=(c-s.first) if s.first<=c<=s.last else 0
        if s.ver==0x300: w,o=struct.unpack_from('<HI',s.f,0x94+6*k)
        else: w,o=struct.unpack_from('<HH',s.f,0x76+4*k)
        return w,[[s.f[o+(x>>3)*s.h+y]>>(7-(x&7))&1 for x in range(w)] for y in range(s.h)]
