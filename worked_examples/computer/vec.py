"""vectors of every routine, translated or hand-written: vec.py [SYSTEM folder prefix ...|0xADDR ...]"""
import sys,os,glob,collections,time,traceback
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','turn'))
import rt,core,trans,vectors,mem
sys.setrecursionlimit(20000)
rt.install_all(tuple(str(i) for i in range(0,13)))
_setup=vectors.setup
def setup(inp):
    rt.stack[:]=b'\xCD'*rt.STKSIZE;rt.sp=0x0FEFF000;return _setup(inp)
vectors.setup=setup
w=sys.argv[1:];ad=[int(x,16) for x in w if x.startswith('0x')];sy=[x for x in w if not x.startswith('0x')]
tot=collections.Counter();n=0;seen=set()
for p in sorted(glob.glob(mem.DOC+r'\tests\*\0x*.json')):
    a=int(os.path.basename(p).split('_')[0],16);s=os.path.basename(os.path.dirname(p))
    if ad and a not in ad:continue
    if sy and not any(s.startswith(x) for x in sy):continue
    if a not in core.FUNC:
        print('not here',os.path.basename(p));continue
    t=time.time();rt.EBX[0]=0xB3B3B3B3 if a==0x416c7c else 100
    try:nm,c,r,f=vectors.run(p,False)
    except Exception as e:
        print(os.path.basename(p)[:-5],'EXC',type(e).__name__,str(e)[:200]);tot['exc files']+=1
        if ad:traceback.print_exc()
        continue
    n+=1;tot.update(r);tot['total']+=c;seen.add(a)
    if set(r)-{'pass'} or ad:print(nm,c,dict(r),str(f)[:600],'%.1fs'%(time.time()-t),flush=True)
print('files',n,dict(tot))
