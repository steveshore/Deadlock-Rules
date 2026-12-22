"""Works out turn N from its autosave, then the orders of turn N+1 with the computer players, and compares with START(N+1).SAV.
run.py SET N [-v] ; memory work values not saved are carried in a pickle from turn to turn when the turns run one after the other."""
import sys,collections,traceback
import os
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'..','turn'));sys.path.insert(0,HERE)
sys.setrecursionlimit(20000)
import turn as T0,mem,save,core,econ,rest,war,rt,trans,genlog
from mem import *
from save import snapshot,TE,TES
rt.install_all()
C=rt.C
TRACE=[]            # (draw number, routine stack)
STACK=[]
_run=rt.run
def run(a,*args):
    STACK.append(trans.rows[a]['Name'])
    try:return _run(a,*args)
    finally:STACK.pop()
rt.run=run
_g=core.FUNC[0x440696]
def first():
    r=_g();TRACE.append((u32(0x4dd924),r,'>'.join(STACK[-3:])));return r
core.FUNC[0x440696]=first
def TURN(t,slot):C(u32(0x470ad0+t*24),slot)
rt.GLOBALS['TURN']=TURN

# memory not in a save that the orders read; carried from turn to turn
WORK=[(0x470c30,0x1c),(0x4b4ce8,0x4b526c-0x4b4ce8),(0x4b534c,0x4b6904-0x4b534c),(0x4b85e4,0x1c),(0x4b8900,0x4bb958-0x4b8900),(0x478eb4,4),(0x478ea4,4),(0x5749a0,0x1c*50),(0x574c5c,0x578)]   # every work value of system 12 (the saved blocks between them left out)
LOGS={}
def fresh():
    w32(0x4a75fc,0)
    fill(0x574c5c,0xff,0x578);w32(0x479338,0x42fdf4);w32(0x47fab0,0xffffffff);C(0x42b357)
    w32(0x47fa78,0x4ed50c+u32(0x4dd920)*0x25e);w32(0x47fab8,u32(0x4dd920))
def personality():
    """what the setup of the personality leaves outside the save: list, cap, levels"""
    s=u32(0x4dd924);k={a:rd(a,n) for a,n in ((0x4b56c4,0x58),)}
    rec=rd(0x4ed50c,7*0x25e)
    for p in range(7):
        if i8(0x4ed50d+p*0x25e)>=3:C(u32(0x470ad0-4+24*i8(0x4ed50d+p*0x25e)),p)
    wr(0x4ed50c,rec)
    for a,v in k.items():wr(a,v)
    w32(0x4dd924,s)
def compare(st,r,before,want,got,verbose,out=print):
    cnt=collections.Counter();chg=collections.Counter();bad=[]
    for k in sorted(set(got)|set(want),key=repr):
        g=T0.group(k,want if k[0] not in('building','square','territory') or('territory',k[1][0] if isinstance(k[1],tuple) else k[1],'Owner') in want else got)
        ok=got.get(k)==want.get(k);cnt[g,k[0],ok]+=1
        if before.get(k)!=want.get(k):chg[g,ok]+=1
        if not ok:bad.append((g,k,before.get(k),got.get(k),want.get(k)))
    for g in('human','no owner','shared','computer'):
        out(' %-9s'%g,'matched',sum(v for(a,b,o),v in cnt.items() if a==g and o),'not',sum(v for(a,b,o),v in cnt.items() if a==g and not o),'| changed: matched',chg[g,True],'not',chg[g,False],'|',{b:v for(a,b,o),v in cnt.items() if a==g and not o})
    for g,k,b,a,w in bad[:verbose]:out('  ',g,k,'before',str(b)[:70],'got',str(a)[:90],'want',str(w)[:90])
    return bad
def turn(st,n,work=None,verbose=60,start=None,hook=None,chain=False,prep=None):
    import mem;keep=(bytes(mem.ram),bytes(mem.heap)) if chain else None
    r=T0.rows[st,n];seed=[int(x) for x in r[5:10]]
    save.load(T0.T+st+'\\'+r[4]);want=snapshot()
    save.load(T0.T+st+'\\'+r[3]);before=snapshot();T0.LP=u32(0x4dd920)
    if chain:
        mem.ram[:]=keep[0];mem.heap[:]=keep[1];C(0x442da8);w8(0x4ed514+0x25e*u32(0x4dd920),1);prep and prep();b2=snapshot();d=[(k,before.get(k),b2.get(k)) for k in sorted(set(before)|set(b2),key=repr) if before.get(k)!=b2.get(k)]
        print(' carried on from the turn before without loading; fields that differ from the autosave:',len(d),d[:12])
    fresh()
    if work:
        for a,b in work.items():wr(a,b)
    else:personality();w32(0x478eb4,999 if u32(0x4ed500)>20 else 20)
    w32(0x4dd924,seed[0]);w32(0x4b3e44,seed[1]);w32(0x4b3e48,seed[2]);globals()['turn'].want=want
    TRACE.clear();core.DRAWS.clear();rt.CALLED.clear();rt.NOOPS.clear();core.REACHED.clear()
    rest.resolve_turn();rest.start_of_turn()
    print('=== %s turn %d then orders of %d'%(st,n,n+1));a=u32(0x4dd924);nres=core.DRAWS.count('first')
    for p in range(7):w8(0x4ed514+p*0x25e,0)
    if start:w32(0x4dd924,start)
    s0=u32(0x4dd924);core.DRAWS.clear();TRACE.clear()
    if hook:hook()
    err=None
    try:orders()
    except Exception as e:err=e;traceback.print_exc(limit=-6)
    print(' first generator: after resolve',a,'(%d draws)'%nres,'orders start',s0,'end',u32(0x4dd924),core.DRAWS.count('first'),'draws')
    print(' second: got',u32(0x4b3e44),u32(0x4b3e48),'MATCH' if [u32(0x4b3e44),u32(0x4b3e48)]==seed[3:] else 'DIFFERENT want %s'%seed[3:])
    print(' no-ops',dict(rt.NOOPS),core.REACHED)
    got=snapshot();bad=compare(st,r,before,want,got,verbose)
    C(0x4155a0)
    return {a:rd(a,n) for a,n in WORK},bad,err
def orders():
    C(0x4362ca)
    rest.ColonySummaryBuild(core.SCR+0x3000,i32(0x4dd920))
