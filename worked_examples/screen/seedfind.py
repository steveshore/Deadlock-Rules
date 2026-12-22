"""DIAGNOSTIC ONLY: recovers the low 23 bits of the first generator's seed at the opening of the view from the reference picture.
Not used for the honest result; it proves that the remaining ground difference is the unrecorded seed."""
from ground import *
class Ids(Ground):
    def __init__(g,*a):
        g.ops={}; g.cur=0; super().__init__(*a,outline=False)
    def column(g,x,b_,sp,color): Ground.column(g,x,b_,sp,color)
    def pcolors(g,c,r,cw):
        i=r*7+c; ce=cw[i]; pid=g.cur; g.cur+=1; ops=[[] for _ in range(100)]
        for color,order in ((cw[i-7],ORD[0]),(cw[i+7],ORD[1]),(cw[i-1],ORD[2]),(cw[i+1],ORD[3])):
            if color!=ce:
                for at,th in order: ops[at].append((g.ni,th,color&0xf8)); g.ni+=1
                if g.ni>101: g.ni=0
        g.ops[pid]=(ce&0xf8,ops); return [pid*100+a for a in range(100)]
def find(s,t,wd,refpx,pal,mask=None,W=688,H=660):
    # an id picture: same geometry, ids instead of colours
    class B(list): pass
    g=Ids.__new__(Ids); g.ops={}; g.cur=0
    g.W,g.H=W,H; g.s=s; g.t=t; g.X0=W>>1; g.Y0=(H>>1)-150; g.WW,g.WH,g.wc,g.wh=wd; g.detail=4
    g.p=[-1]*(W*(H+64)); g.top=[H]*1280; g.ni=0; g.noise=[0]*400; g.make()
    ram={}
    for i in range(0x10,0x50): ram.setdefault(pal[i],i)
    lo={};hi={}
    for y in range(2,H-2):
        for x in range(2,W-3):
            v=g.p[y*W+x]; q=ram.get(refpx[x,y])
            if v<0 or q is None or (mask and mask(x,y)): continue
            q&=0xf8; ce,ops=g.ops[v//100]; o=ops[v%100]
            if not o: continue
            if any(z in (0x40,0x10,0x20) for z in [ce]+[c for _,_,c in o]): continue
            k,th,c=o[-1]
            if q!=c: lo.setdefault(k,[]).append(th)          # failed: noise>=th
            elif c!=ce and all(c!=c2 for _,_,c2 in o[:-1]): hi.setdefault(k,[]).append(th)
    cons=[]
    import collections
    for k in range(192):
        # robust bounds: count per threshold
        L=collections.Counter(lo.get(k,[])); U=collections.Counter(hi.get(k,[]))
        l=max([t_ for t_,n in L.items() if n>=2 and n>2*U.get(t_,0)],default=0)
        u=min([t_ for t_,n in U.items() if n>=2 and n>2*L.get(t_,0)],default=128)
        if l or u<128: cons.append((k,l,u,sum(L.values()),sum(U.values())))
    return cons
def search(cons,minok=0.98):
    # draw k+1 from seed S: state=A[k]*S+C[k]; noise=(state>>16)&0x7f, needs low 23 bits
    A=[];a=1;c=0
    for k in range(192):
        a=a*1103515245&0x7fffff; c=(c*1103515245+12345)&0x7fffff; A.append((a,c))
    cs=sorted([x for x in cons if x[1]<x[2]],key=lambda x:(x[2]-x[1]))
    test=[(A[k][0],A[k][1],l<<16,u<<16) for k,l,u,_,_ in cs]
    M=0x7fffff; res=[]
    head=test[:12]
    for S in range(1<<23):
        bad=0
        for a,c,l,u in head:
            v=(a*S+c)&M
            if not l<=v<u:
                bad+=1
                if bad>1: break
        else:
            ok=sum(l<=(a*S+c)&M<u for a,c,l,u in test)
            if ok>=minok*len(test)-1: res.append((ok,S))
    return sorted(res)[-5:],len(test)
if __name__=='__main__':
    import sys,time
    s=Save(doc('tests','turns','new_game_human','START1.SAV')); wd=world(s,os.path.join(OUT,'world_human.pickle'))
    ref=Image.open(doc('screens','exact','settlement_view_turn1.png')).convert('RGB').crop((14,96,702,756)); px=ref.load()
    c=find(s,12,wd,px,PAL['game_earth_like']); print(len(c),c[:30]); t=time.time(); print(search(c,0.9),time.time()-t)
