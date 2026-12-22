"""First 10 ticks (and more) of recordings/battle_replay: units placed from the memory log only, drawn with 0x4521dc, 0x45208e, 0x421ac3, 0x44a66f.
From the log: cell, heading, countdowns, damage, alive, target. No battle rule is run."""
import sys,zlib
from settle import *
import blog,seedfind
sys.path.insert(0,doc('recordings')); sys.dont_write_bytecode=True
import frames as FR
TICKS=int(sys.argv[1]) if len(sys.argv)>1 else 10
SKIP=1; BOOM=int(sys.argv[2]) if len(sys.argv)>2 else 2   # picture row of the explosion (0x452b50 draws 0 to 2): 2 in this recording
W,H=600,400; LEFT=2+(1024-24-600)//2+12; TOP=84+(684-24-400)//2+12
s=Save(doc('tests','turns','late_game_tarth','START78.SAV')); wd=world(s,os.path.join(OUT,'world_tarth.pickle')); N=territory(s,'Weird Bird Glen'); r=s.terr[N]
# recorded pictures
rec_=[]
for t,box,scr in FR.frames(doc('recordings','battle_replay.frames')):
    if t>2.61: rec_.append((t,scr.crop((LEFT,TOP,LEFT+W,TOP+H)).convert('RGB')))
    if t>2.7+0.16*(TICKS+3): break
P=PAL['game_tropical']
class Battle(View):
    def __init__(v,seed):
        v.s=s; v.t=N; v.r=r; v.W,v.H=W,H; v.G=Ground(s,N,W,H,wd,seed,skip=SKIP); v.sprites=[]; v.own_=['ground']*(W*H); v.p=bytearray(v.G.p[:W*H]); v.log=[]
        for place in range(36):
            k=i32(0x480b54+4*place); a=v.sq(k); x,y=v.pt(r[a],r[a+1]); ty=struct.unpack_from('<H',r,a+2)[0]
            assert r[a+0x18]==0                                   # no building in this battle
            if not ty&0xf000 and ty&0xfff not in(2,3): v.decal(x,y,ty&0xfff,r[a+0x10],place)
        v.base=bytes(v.p); v.units=[]
    def draw(v):
        v.p=bytearray(v.base); v.own_=['ground']*(W*H); v.i=0
        for place in range(36):
            k=i32(0x480b54+4*place); a=v.sq(k); D=place*100; x,y=v.pt(r[a],r[a+1]); ty=struct.unpack_from('<H',r,a+2)[0]
            v.sprites_to(D+50)
            if not ty&0xf000 and ty&0xfff in(2,3): v.decal(x,y,ty&0xfff,r[a+0x10],place)
            v.sprites_to(D+75); v.sprites_to(D+99)
        v.right(16,16,W-32,s.name(N),255); v.sprites_to(0x7fff)
    def sprites_to(v,d):
        while v.i<len(v.sprites) and d>=v.sprites[v.i].depth:
            sp=v.sprites[v.i]; v.i+=1; pa=getattr(sp,'parent',None)
            if pa is not None:
                sp.x,sp.y=pa.x,pa.y
                if sp.v[2]!=pa.v[2]: sp.v[2]=pa.v[2]; sp.restart(sp.v[0])
            v.at(rec(sp.g,sp.f),sp.x>>8,sp.y>>8,('unit' if sp.kind=='unit' else 'effect',sp))
    def put(v,sp,depth):
        if sp in v.sprites: v.sprites.remove(sp)
        sp.depth=depth; v.insert(sp)
    def depth(v,u):
        c,q=u['col'],u['row']; T=[0,5,20,5,0,25,20,25,30][c%3*3+q%3]
        if c>=18: return (q//3+i32(0x480b0c))*100+160+T
        return i32(0x480a80+4*max(0,min(35,q//3*6+c//3)))*100+60+T
    def place(v,u,sp,ticks):
        f={1:0,3:1,2:2,6:3,4:4,12:5,8:6,9:7}.get(u['head'],-1)
        if f<0: f=0; ticks=0
        sp.v[2]=f; sp.restart(0); C,R_=u['col'],u['row']; x,y=v.pt(C//3,R_//3); cp,rp=C%3,R_%3
        sp.x=(x+50+tdiv((cp-rp)*50,3))<<8; sp.y=(y+tdiv((rp+cp)*25+50,3))<<8
        if ticks: sp.vx=tdiv(i32(0x4a74a4+4*f),ticks*2); sp.vy=tdiv(i32(0x4a74c4+4*f),ticks*2); v.put(sp,v.depth(u))
        else: sp.vx=sp.vy=0; v.put(sp,v.depth(u)-1)
    def make(v,g,kind): sp=Sprite(g,0,0); sp.kind=kind; v.insert(sp); return sp
    def run(v,sp):
        View.run(v,sp)
    def setup(v,us):
        v.sp=[]
        for u in us:
            g=i16(0x498540+24*u['type']+4)+s.player[u['side']][2]; sp=v.make(g,'unit'); v.sp.append(sp); v.place(u,sp,0)
        v.step()
    def tick(v,a,b_):
        for i,(o,n) in enumerate(zip(a,b_)):                      # move phase
            if not o['alive'] or o['mv']: continue
            if (o['col'],o['row'])!=(n['col'],n['row']): v.place(dict(n,col=o['col'],row=o['row']),v.sp[i],n['mv']+1)
            else: v.place(n,v.sp[i],0)
        hit={i for i in range(len(a)) if b_[i]['dmg']>a[i]['dmg']}
        for i,(o,n) in enumerate(zip(a,b_)):                      # fire phase
            if not o['alive'] or o['fi'] or not n['fi'] : continue
            j=(n['target']-0x4bfdd4)//56 if n['target'] else None; ty=n['type']; sp=v.sp[i]
            if ty<=4:
                sp.v[0]=1; sp.v[1]=ty-1
                if j is not None:
                    dc,dr=b_[j]['col']-n['col'],b_[j]['row']-n['row']; m=(2 if dc>0 else 8 if dc<0 else 0)|(1 if dr<0 else 4 if dr>0 else 0)
                    if m: sp.v[2]={1:0,3:1,2:2,6:3,4:4,12:5,8:6,9:7}[m]
            else:
                e=v.make(i16(0x498540+24*ty+6),'effect'); e.v[1]=ty-5; e.v[2]=sp.v[2]; e.parent=sp; v.put(e,sp.depth+1)
            if j in hit:
                hit.discard(j); t_=v.sp[j]
                if not b_[j]['alive']:
                    e=v.make(134,'effect'); e.v[0]=v.boom; e.x,e.y=t_.x,t_.y; v.put(e,t_.depth+2)
                    e=v.make(139,'effect'); e.v[1]=5; e.x,e.y=t_.x,t_.y; v.put(e,t_.depth+1)
                    t_.restart(2); t_.vx=t_.vy=0; v.put(t_,t_.depth//100*100+51)
                e=v.make(140,'effect'); u=b_[j]; x,y=v.pt(u['col']//3,u['row']//3); cp,rp=u['col']%3,u['row']%3
                e.x=(x+50+tdiv((cp-rp)*50,3))<<8; e.y=(y+tdiv((rp+cp)*25+50,3))<<8
                if b_[j]['alive']: e.parent=t_; v.put(e,t_.depth+2)
                else: v.put(e,30001)
        if hit: print('   hit without a shooter in the log',hit)
# unit states at each tick: the last log state before the next tick's first change
st_={}; cur=None; ntick=None; T={}; now=None
for t,a,d in blog.load():
    if t<2.5: continue
    if a==0x4bfdb8:
        n=struct.unpack('<7i',d)[2]
        if n!=ntick: ntick=n; T[n]=t; last=t
    elif a==0x4bfdd4: cur=[blog.unit(d[i*56:i*56+56]) for i in range(7)]
    if ntick is not None: st_.setdefault(round(t,2),None); st_[round(t,2)]=cur
keys=sorted(st_)
def state(n):                                                     # everything logged up to 50 ms after the tick number changed
    q=[k for k in keys if k<=T[n]+0.05]; return st_[q[-1]]
S=[state(n) for n in range(TICKS+1)]
if __name__=='__main__':
    class Px: pass
    b=Battle(12345); b.sprites=[]; b.draw()
    mask=lambda x,y:b.own_[y*W+x]!='ground' or (y<40 and x>400) or (x>340 and 190<y<360)
    c=seedfind.find(s,N,wd,rec_[0][1].load(),P,mask=mask,W=W,H=H); res=seedfind.search(c); print('seed search',len(c),res)
    seed=res[0][-1][1]
    v=Battle(seed); v.boom=BOOM; v.setup(S[0]); pred=[]
    pos=lambda:[(sp.x>>8,sp.y>>8,sp.f) for sp in v.sp]
    v.draw(); pred.append((T[0],'start',bytes(v.p),list(v.own_),pos()))
    v.step(); v.draw(); pred.append(((T[0]+T[1])/2,'0+1 frame',bytes(v.p),list(v.own_),pos()))
    for n in range(1,TICKS+1):
        v.tick(S[n-1],S[n]); v.step(); v.draw(); pred.append((T[n],'tick %d'%n,bytes(v.p),list(v.own_),pos()))
        v.step(); v.draw(); pred.append((T[n]+0.078,'tick %d + 1 frame'%n,bytes(v.p),list(v.own_),pos()))
    tot=[0,0]
    for q,(t,nm,p,own,ps) in enumerate(pred):
        c_=[k for k in rec_ if k[0]<=t+0.055] or rec_[:1]; rt,im=c_[-1]; px=im.load()
        cnt={}; df=Image.new('RGB',(W,H)); dp=df.load(); ev=0
        for y in range(H):
            for x in range(W):
                z=P[p[y*W+x]]; e=z==px[x,y]; k=own[y*W+x]; a=cnt.setdefault(k,[0,0]); a[0]+=e; a[1]+=1; dp[x,y]=tuple(g//4 for g in z) if e else (255,0,0)
        g=sum(a for a,_ in cnt.values()); u=cnt.get('unit',[0,0]); e=cnt.get('effect',[0,0])
        print('%-18s log %.3f s picture %.3f s  equal %.3f%%  wrong %4d  unit pixels %d/%d  effect pixels %d/%d'%(nm,t,rt,100*g/W/H,W*H-g,*u,*e),'units x,y,frame',ps)
        im2=Image.new('RGB',(W,H)); im2.putdata([P[z] for z in p]); tg='battle_%02d'%q
        im2.save(os.path.join(OUT,tg+'_result.png')); im.save(os.path.join(OUT,tg+'_reference.png')); df.save(os.path.join(OUT,tg+'_difference.png'))
