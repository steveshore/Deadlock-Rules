"""Turn 1's computer orders: the state before them is rebuilt from START1.SAV with the home settlement setup 0x4414c8 (stocks, credits 500, automatic workers, no third building), then the orders run."""
from run import *
import genlog
P=T0.T+'new_game_human\\START1.SAV'
save.load(P);want=snapshot();T0.LP=0;before=want
fresh();personality();I=genlog.index(genlog.read('new_game_human'))

wr(0x4b6904,bytes(0x1ce0))          # no task forces yet
fill(0x4b5330,0,0x1c)
for p in(1,2):
    P0=0x4ed50c+p*0x25e;t=0x4f241e+i16(P0+6)*0x6ce
    C(0x416c0d,p,0x4b4d60) if 0 else None
    for sq in range(36):
        b=u32(t+0x154+32*sq)
        if b and u8(b+4)==33:wr(b+0x19,bytes((0,0x32,0x32,0,0)))
        if b and u8(b+4)==17:C(0x428c4a,t,sq)
    for o,v in((0x3e,100),(0x46,75),(0x42,100),(0x4a,150)):w32(t+o,v)
    w32(P0+12,500);w8(P0+8,0)
    for m in range(6):wr(P0+0x5a+86*m+0x12-4,bytes(86-14))
    n=u16(0x4b4ce0) if 0 else 0
    C(0x4281d3,t)
w8(0x4ed514,0)
import re
L=json=None

def script(p,pos):w32(0x4b56c4+4*p,pos);w32(0x4b56fc+4*p,1)
script(1,0x475aa4);script(2,0x475f90)
SER=(0x571da8,0x571daa)
for a in SER:w16(a,u16(a)-1)
s=next(x[2] for x in I if x[3]==290);w32(0x4dd924,s);TRACE.clear()

_g2=rt.compiled(0x42b532)
def greet():
    rt.run(0x42b532);core.FUNC[0x440696]();TRACE[-1]=(*TRACE[-1][:2],'timer draw at 129.677 s in the log, while the greeting clip plays')
rt.EXT[0x42b532]=greet
_ch=rt.GLOBALS['C']
def CC(a,*args):
    r0=[u8(0x4ed50c+p*0x25e+0x3a) for p in(1,2)];r=_ch(a,*args)
    if r0!=[u8(0x4ed50c+p*0x25e+0x3a) for p in(1,2)]:print('research changed in',trans.rows[a]['Name'],args)
    return r
rt.GLOBALS['C']=CC
C(0x4362ca);rest.ColonySummaryBuild(core.SCR+0x3000,0)
compare('new_game_human',None,before,want,snapshot(),40)
for t in TRACE:print(*t)
print('script positions',[hex(u32(0x4b56c4+4*p)) for p in(1,2)],'end',u32(0x4dd924),[x[3] for x in I if x[2]==u32(0x4dd924)])
