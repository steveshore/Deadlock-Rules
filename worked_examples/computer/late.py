"""Turns 73 to 78. late.py [last turn] [lines of mismatches] ; TR=depth traces the last one"""
from run import *
import os,pickle,tracecall
OUT=[];LOGV={st:{} for st in('late_game_tarth','late_game_tarth_attack')}
STARTS={73:1130900949,74:533870379,75:1188091619,76:4161531905,77:615820080}
def scripts73():
    """opening scripts begun by the load in turn 73; the second turn of each comes in the orders of 74 (evidence: START73.SAV, see notes)"""
    for p,i in((2,5),(3,10)):
        w32(0x4b56fc+4*p,1);w32(0x4b56e0+4*p,i);w32(0x4b56c4+4*p,u32(0x476704+4*i)+48)
    C(0x412dc2)
    for p,v in enumerate(MARKS):w32(0x4b58c8+4*p,v)
def foodmarks(st,n):
    """0x4b58c8 short-of-food marks as the follow-up 0x41970e at the end of the orders of turn n left them, worked out from STARTn.SAV (saved after those orders)"""
    save.load(T0.T+st+'\\START%d.SAV'%n);fresh();m=[0]*7
    for p in range(7):
        if i8(0x4ed50d+p*0x25e)<3 or (n==73 and p in(2,3)):continue
        C(0x412200,0x4ed50c+p*0x25e,0x4b4d60);slot=0x4ed714+p*0x25e
        need=C(0x418a68,p,0x4b4d60) if u16(0x4b8726+i8(0x4ed50e+p*0x25e)*2) else 0
        now=C(0x418a96,p,slot,0x4b4d60,0,1);half=int(need/2)
        m[p]=int(now<half and C(0x418a96,p,slot,0x4b4d60,1,1)==C(0x418a96,p,slot,0x4b4d60,1,0))
        print('  food player',p,'need',need,'now',now,'mark',m[p])
    return m
def human77():
    """the human's orders of turn 77, read off ORDERS77/AUTOSAVE_turn77: tax level 1, units 10278, 10280, 10279 to Weird Bird Glen (22)"""
    C(0x445e95,0,1)
    for n in HUM:
        u=next(a for a in range(0x56545e,0x574000,0x5c) if u16(a)==n);w32(u+0x44,0x4f241e+22*0x6ce);C(0x4456e2,u,0x4f241e+22*0x6ce,0x4f241e+19*0x6ce)
    a=0x4f241e+19*0x6ce+0x1c;w32(a,u32(a)|0x1)   # flag 0x1 of territory 19: set by the human's mouse work
HUM=[10280,10278,10279]
def logcheck(st):
    """which logged values the draws pass, and the last one"""
    R=genlog.read(st);seen={}
    for t,tu,s,a,b,ev in R:seen.setdefault(s,t)
    return [(i+1,round(seen[x[0]],5)) for i,x in enumerate(TRACE) if x[0] in seen]
if __name__=='__main__':
    last=int(sys.argv[1]);nv=int(sys.argv[2]) if len(sys.argv)>2 else 40;first=int(os.environ.get('FIRST','73'));work=None
    MARKS=foodmarks('late_game_tarth',73)
    for n in range(first,last+1):
        st='late_game_tarth' if n<78 else 'late_game_tarth_attack'
        if n==last and os.environ.get('TR'):tracecall.install(OUT,int(os.environ['TR']))
        work,bad,err=turn(st,n,work,nv if n==last else 8,STARTS.get(n),scripts73 if n==73 else None,bool(os.environ.get('CHAIN')) and n>first,human77 if n==77 else None)
        pickle.dump(work,open('work%d.pkl'%n,'wb'))   # work77.pkl etc.
        print(' draws',len(TRACE),'in the log:',logcheck(st))
        if n==last:
            for i,t in enumerate(TRACE):print('    ',i+1,*t)
    if OUT:open('trace.txt','w').write('\n'.join(OUT))
    P=collections.defaultdict(collections.Counter)
    T=turn.want
    for g,k,b,a,w in bad:
        try:o=T0.owner(k,T)
        except KeyError:o='?'
        P[o][k[0]]+=1
    pickle.dump([(k,b,a,w) for g,k,b,a,w in bad],open('bad.pkl','wb'))
    for o in sorted(P,key=str):print('owner',o,dict(P[o]))
