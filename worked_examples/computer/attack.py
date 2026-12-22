"""Set late_game_tarth_attack: the load of START78 (its setups and the orders of 78 given again), then turn 78 and the orders of 79.
attack.py [lines] ; WORK0=file: work memory left by the game played before the load"""
from run import *
import os,pickle,tracecall,mem
from late import logcheck
S='late_game_tarth_attack\\'
nv=int(sys.argv[1]) if len(sys.argv)>1 else 40
DIR=T0.T
save.load(DIR+S+'AUTOSAVE_turn78.SAV');want=snapshot()
save.load(DIR+'late_game_tarth\\START78.SAV');before=snapshot();T0.LP=u32(0x4dd920)
st0=dict(before)
save.load(DIR+'late_game_tarth\\START78.SAV')
if os.environ.get('WORK0'):
    for a,b in pickle.load(open(os.environ['WORK0'],'rb')).items():
        if a not in(0x5749a0,0x574c5c):wr(a,b)
for i in range(560):w32(0x56545e+0x5c*i+0x44,0);w16(0x56545e+0x5c*i+0x36,0)   # the unit block reader 0x437d05 clears both
fresh();C(0x412dc2)   # the reset 0x44195c of every load and new game: research wishes and counters
fill(0x4b56fc,0,0x1c);w32(0x478eb4,154)
w32(0x4dd924,2782733111)   # log index 237, the last value before the eight setup draws (29.588 s)
TRACE.clear();core.DRAWS.clear();rt.NOOPS.clear()
print('load of START78');
for p in range(7):C(0x4120a4,p)
print(' after the setups',u32(0x4dd924),'(log 245: 2949071407)','scripts',[(u32(0x4b56fc+4*p),hex(u32(0x4b56c4+4*p))) for p in range(7)])
C(0x441fd2,1)
for p in range(7):w8(0x4ed514+p*0x25e,0)
OUT=[]
if os.environ.get('TR')=='1':tracecall.install(OUT,8)
rt.EXT[0x42fe65]=lambda:0   # a load during the orders goes back to 'restart', after the copy check
err=None
try:orders()
except Exception as e:traceback.print_exc(limit=-6)
print(' draws',len(TRACE),'end',u32(0x4dd924),'(log 324: 3502050174)',logcheck('late_game_tarth_attack'))
if OUT:open('trace.txt','w').write('\n'.join(OUT))
C(0x442da8)
got=snapshot()
print('orders of 78 against AUTOSAVE_turn78 (holds the human\'s orders too)')
B=compare('late_game_tarth_attack',None,before,want,got,nv);pickle.dump([(k,b,a,w) for g,k,b,a,w in B],open('bad.pkl','wb'))

def human78():
    """the human's orders of turn 78, read off AUTOSAVE_turn78: units 10280, 10278, 10279 and 10290 (through 22) to Swamp of Joys (2); marks of the human's own map work"""
    for n in (10280,10278,10279,10290):
        u=next(a for a in range(0x56545e,0x571d9e,0x5c) if u16(a)==n)
        if n==10290:C(0x4456e2,u,0x4f241e+22*0x6ce,0x4f241e+19*0x6ce)
        w8(u+0xa,0);w32(u+0x44,0x4f241e+2*0x6ce);C(0x4456e2,u,0x4f241e+2*0x6ce,0x4f241e+22*0x6ce)
        if n!=10290:w8(u+0xa,s_mission(n))
    for t,m in((22,0x2),(20,0x1000),(24,0x1000)):a=0x4f241e+t*0x6ce+0x1c;w32(a,u32(a)&~m)
_f=None
def RW(p):
    if p==3 and u32(0x4ed500)==79:
        print('RW wishes',[hex(u32(0x4b58f0+24*p+4*m)) for m in range(6)],'weights',[i8(0x4ed567+p*0x25e+m*0x56) for m in range(6)],'counters',[i16(0x4b5998+12*p+2*m) for m in range(6)],'researching',i8(0x4ed546+p*0x25e))
    return rt.run(0x41983b,p)
rt.EXT[0x41983b]=RW
def s_mission(n):return want['unit',(0,n),'Mission'][:2] and int(want['unit',(0,n),'Mission'],16)
C(0x4155a0);work={a:rd(a,n) for a,n in WORK}
if os.environ.get('TR')=='2':tracecall.install(OUT,8)
del rt.EXT[0x42fe65]
work,bad,err=turn('late_game_tarth_attack',78,work,nv,2070006060,None,True,human78)
print(' draws',len(TRACE),'end',u32(0x4dd924),'(log 4523: 1230329617)',logcheck('late_game_tarth_attack'))
pickle.dump([(k,b,a,w) for g,k,b,a,w in bad],open('bad.pkl','wb'))
if OUT:open('trace.txt','w').write('\n'.join(OUT))
for i,t in enumerate(TRACE):print('     ',i+1-8,*t)
