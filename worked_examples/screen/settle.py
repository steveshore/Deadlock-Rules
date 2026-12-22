"""Settlement view 0x44a66f over the ground of ground.py; sprites 0x44ac60, 0x44ab43, 0x451f0a.., script steps 0x421ac3."""
from ground import *
SG=json.load(open(doc('data','sprite_groups.json'),encoding='utf8'))
AN=SG['animation']; NB=[int(x['at'],16) for x in AN['blocks']]; BL={int(x['at'],16):x['code'] for x in AN['blocks']}
GR={x['group']:x for x in SG['groups']}
FT=json.load(open(doc('data','fonts.json'),encoding='utf8'))['bitmap_fonts']['fonts'][1]
def fr(g,f): return frame(g,f)
class Sprite:
    def __init__(s,g,x,y): 
        s.g=g; s.depth=1; s.x=x<<8; s.y=y<<8; s.f=0; s.wait=1; s.v=[0]*4; s.vx=s.vy=0; e=GR[g]
        s.delay=e['frame_delay']; s.pc=s.start=(int(e['script'],16),0) if e['script'] not in (None,'0x0',0) else None
    def restart(s,state): s.v[0]=state; s.pc=s.start; s.wait=1
def rec(g,f):
    q=fr(g,f); return q if q and q[0]*q[1] else fr(g,0)
class View:
    def __init__(v,s,t,wd,seed,W=688,H=660,ticks=1,R=None):
        v.s=s; v.t=t; v.r=s.terr[t]; v.G=Ground(s,t,W,H,wd,seed); v.W,v.H=W,H; v.p=bytearray(v.G.p[:W*H]); v.R=R or v.G.R
        v.own=v.r[0x66+s.local]==4
        assert v.own
        v.sprites=[]; v.movers=[]; v.create()
        for _ in range(ticks-1): v.step_movers(); v.step()
    def pt(v,c,r): return (c-r)*50+v.G.X0-50,(c+r)*25+v.G.Y0
    def sq(v,k): return 0x140+32*k
    def bld(v,k):                                                  # building pointer of a square: number in the save
        n=struct.unpack_from('<i',v.r,v.sq(k)+0x14)[0]
        return v.s.bnum.get(n) if n>0 else None
    def insert(v,sp):                                              # sorted, before the first of depth >= own
        i=0
        while i<len(v.sprites) and v.sprites[i].depth<sp.depth: i+=1
        v.sprites.insert(i,sp)
    def new(v,g,x,y,depth): sp=Sprite(g,x,y); sp.depth=depth; v.insert(sp); return sp
    def workerlimit(v,b_):
        if b_[4]==0: return 0
        fam=s8(b_[5])
        if (not b_[2]&4 and fam!=13) or not b_[2]&2: return 0
        if s16(b_,0x14): return 4
        l=i8(0x4979ac+b_[4]*40)
        if fam==13:
            o=s8(v.s.terr[s16(b_,8)][0x20])
            if o!=-1: l=v.housing(o)*l//100
        return l
    def race(v,o): return s8(v.s.player[o][2])
    def housing(v,o): return v.s.race[126+v.race(o)]
    def site(v,b_):                                                # 0x449ed5
        two=i8(0x4979ad+b_[4]*40)==2
        if not b_[2]&2: return 99+two
        full=i16(0x4979ae+b_[4]*40); pc=tdiv((full-s16(b_,0x14))*100,full)
        return (93 if pc<30 else 94 if pc<60 else 95)+3*two
    def bframe(v,b_):                                              # 0x449f6e
        if s16(b_,0x14): g=v.site(b_); f=1 if b_[2]&4 and b_[2]&2 else 0
        else: g=i16(0x4979a8+b_[4]*40)+s8(b_[6]); f=1 if b_[2]&4 else 0
        q=fr(g,f)
        if not q or q[0]*q[1]==0: q=fr(g,f-1)
        return q
    def create(v):
        r=v.r; pop=s16(r,0x30); m=tdiv(s8(r[0x27])+9,10)*10; hp=(tdiv(100-m,4) if 100-m<0 else (100-m)>>2)+m
        happy=pop*hp//10000
        if pop: happy=max(1,happy)
        unhappy=max(0,pop//100-happy)
        for place in range(36):
            k=i32(0x480b54+4*place); D=i32(0x480a80+4*k)*100; b_=v.bld(k); x,y=v.pt(k%6,k//6)
            if b_ is not None and b_[4]:
                two=i8(0x4979ad+b_[4]*40)==2
                if two: D+=100
                if b_[2]&4:
                    g=v.site(b_) if s16(b_,0x14) else i16(0x4979a8+b_[4]*40)+s8(b_[6])
                    sp=v.new(g,x+50,y+50,D+76); sp.kind=('building',k)
                off=unhappy if unhappy and s8(b_[5])==13 else 0
                unhappy-=v.figures(b_,D+99,x+50,y+46,off,k)
            if r[v.sq(k)+0x10] and pop: v.mover(k)
        v.step_movers(); v.step()
    def figures(v,b_,D,x,y,off,k):
        o=s8(v.r[0x20]); ra=1 if o==-1 else v.race(o)
        if i8(0x4979ad+b_[4]*40)==2: x+=50; y+=25
        w=s8(b_[0x18]); lim=v.workerlimit(b_); un=min(off,lim-w) if lim>w else 0
        for i in range(w+un):
            c,q=i%5,i//5; sp=v.new(ra+86,x+c*6-q*6,y-c*3-q*3,D); D-=1; sp.restart(1 if i>=w else 0); sp.kind=('figure',k)
        return un
    def mover(v,k):
        if len(v.movers)>=32: return
        sp=Sprite(103,0,0); sp.kind=('mover',k); v.insert(sp); sd=(v.R.next()&7)+8
        m=dict(sq=k,d=1,c=0,r=0,speed=sd,cd=sd,sp=sp); v.choose(m); v.mdepth(m); v.movers.append(m)
    def mdepth(v,m):
        v.sprites.remove(m['sp']); m['sp'].depth=i32(0x480a80+4*m['sq'])*100+1+(m['d'] in (1,2)); v.insert(m['sp'])
    def choose(v,m):
        d=m['d']; L=s8(v.r[v.sq(m['sq'])+0x10])
        if d==2: L=(L|((L&1)<<4))>>1
        elif d==4: L=(L|((L&1)<<4)|((L&2)<<4))>>2
        elif d==8: L=L+L; L=(L|1 if L&16 else L)&15
        w=i32(0x4a7324+L*24+4*(v.R.next()%6)); 
        if w==1: d=8 if d==1 else d>>1
        elif w==2: d=1 if d==8 else d*2
        elif w==3: d={1:4,2:8}.get(d,d>>2)
        R3=m['sq']//6*3+m['r']; C3=m['sq']%6*3+m['c']; f={1:0,2:2,4:4,8:6}[d]; sp=m['sp']
        x,y=v.pt(C3//3,R3//3); cp,rp=C3%3,R3%3
        sp.x=(x+50+tdiv((cp-rp)*50,3))<<8; sp.y=(y+tdiv((rp+cp)*25+50,3))<<8; sp.v[2]=f
        sp.vx=tdiv(i32(0x4a74a4+4*f),m['cd']*i32(0x4a7320)); sp.vy=tdiv(i32(0x4a74c4+4*f),m['cd']*i32(0x4a7320)); sp.restart(f); m['d']=d
    def step_movers(v):
        for m in v.movers:
            m['cd']-=1
            if m['cd']==0:
                d=m['d']
                if d==1:
                    m['r']-=1
                    if m['r']<0: m['sq']-=6; m['r']=2
                elif d==2:
                    m['c']+=1
                    if m['c']>2: m['sq']+=1; m['c']=0
                elif d==4:
                    m['r']+=1
                    if m['r']>2: m['sq']+=6; m['r']=0
                else:
                    m['c']-=1
                    if m['c']<0: m['sq']-=1; m['c']=2
                m['cd']=m['speed']
                if m['c']==0==m['r']: v.choose(m)
                v.mdepth(m)
    def step(v):
        for sp in list(v.sprites):
            if sp.pc:
                sp.wait-=1
                if sp.wait<=0: v.run(sp)
            if sp.vx or sp.vy: sp.x+=sp.vx; sp.y+=sp.vy
    def run(v,sp):
        while 1:
            a,i=sp.pc
            while i>=len(BL[a]): a=NB[NB.index(a)+1]; i=0
            c=BL[a][i]; sp.pc=(a,i+1)
            if isinstance(c,int): sp.f=c; sp.wait=sp.delay; return
            o=c[0]; J=lambda t:(int(t,16),0)
            if o=='jump': sp.pc=J(c[1])
            elif o=='switch': sp.pc=J(c[2][sp.v[c[1]]])
            elif o=='loop':
                if sp.v[c[1]]: sp.v[c[1]]-=1; sp.pc=J(c[2])
            elif o in('down','up'):
                if sp.f!=sp.v[c[1]]:
                    sp.f=(c[3] if sp.f==c[2] else sp.f-1) if o=='down' else (c[2] if sp.f==c[3] else sp.f+1)
                    sp.wait=sp.delay; sp.pc=J(c[4]); return
            elif o=='set': sp.v[c[1]]=c[2]
            elif o=='random': sp.v[c[1]]=c[2]+v.R.next()%(c[3]-c[2]+1)
            elif o=='wait': sp.wait=c[1]; return
            elif o=='wait_var':
                if c[1]>0: sp.wait=sp.v[c[1]]; return
            elif o=='end': v.sprites.remove(sp); sp.pc=None; return
            elif o=='sound': pass
            else: raise Exception(c)
    # ---- drawing
    def blit(v,q,x,y,what):
        w,h,_,_,px=q; v.log.append((what,x,y,w,h))
        for yy in range(max(0,-y),min(h,v.H-y)):
            o=(y+yy)*v.W+x; s0=yy*w
            for xx in range(max(0,-x),min(w,v.W-x)):
                c=px[s0+xx]
                if c: v.p[o+xx]=c; v.own_[o+xx]=what[0]
    def at(v,q,x,y,what): v.blit(q,x+q[2],y+q[3],what)
    def sprites_to(v,d):
        while v.i<len(v.sprites) and d>=v.sprites[v.i].depth:
            sp=v.sprites[v.i]; v.i+=1; v.at(rec(sp.g,sp.f),sp.x>>8,sp.y>>8,sp.kind+(sp,))
    def text(v,x,y,t,color):
        for ch in t:
            g=ord(ch)-32
            w=FT['widths'][g]; 
            for yy,row in enumerate(FT['glyphs'][g]['rows']):
                for xx,c in enumerate(row[:w]):
                    if c!='.' and 0<=x+xx<v.W and 0<=y+yy<v.H: v.p[(y+yy)*v.W+x+xx]=color if c=='#' else 207; v.own_[(y+yy)*v.W+x+xx]='caption'
            x+=w
    def right(v,x,y,w,t,c): v.text(x+w-sum(FT['widths'][ord(q)-32] for q in t),y,t,c)
    def decal(v,x,y,ty,links,place):
        va=v.r[0x1a]+256*v.r[0x1b]+place; te=v.r[0x21]
        if ty==4: g,f=101,va%4+8
        elif ty==3: g,f=102,va%2+4+(0 if links else 2)
        elif ty==1: g,f=101,va%2+{0:2,1:2,4:2,2:4,3:6}[te]
        elif ty==2: g,f=102,va%2+(0 if links else 2)
        else: return
        q=fr(g,f) or fr(g,0); v.at(q,x+50,y+50,('decal',place))
    def draw(v):
        v.log=[]; v.own_=['ground']*(v.W*v.H); v.i=0; r=v.r
        for place in range(36):
            k=i32(0x480b54+4*place); a=v.sq(k); x,y=v.pt(r[a],r[a+1]); links=r[a+0x10]
            if links:
                q=fr(12,i32(0x480b14+links*4)) or fr(12,0); v.at(q,x+50,y+50,('road',k))
            ty=struct.unpack_from('<H',r,a+2)[0]
            if not ty&0xf000 and ty&0xfff not in(2,3): v.decal(x,y,ty&0xfff,links,place)
        for place in range(36):
            k=i32(0x480b54+4*place); a=v.sq(k); D=i32(0x480a80+4*k)*100; x,y=v.pt(r[a],r[a+1])
            v.sprites_to(D+50); ty=struct.unpack_from('<H',r,a+2)[0]
            if not ty&0xf000:
                if ty&0xfff in(2,3): v.decal(x,y,ty&0xfff,r[a+0x10],place)
                if r[a+4]: v.at(fr(8,i32(0x480be4+4*s8(r[a+4]))),x+50,y+40,('bonus',k))
            v.sprites_to(D+75); b_=v.bld(k); pb=v.bld(k+5) if k+5<36 else None; mate=r[a+3]&0x80
            if b_ is not None:
                if i8(0x4979ad+b_[4]*40)==1: v.at(v.bframe(b_),x+50,y+50,('building',k))
            elif mate and pb is not None: v.at(v.bframe(pb),x-50,y+50,('building',k+5))
            v.sprites_to(D+99)
            if b_ is not None and i8(0x4979ad+b_[4]*40)==1: v.shortage(x,y,b_)
            elif mate and pb is not None: v.shortage(x,y,pb)
        L=16; T=16; w=v.W-32
        v.right(L,T,w,v.s.name(v.t),255)
        v.right(L,T+14,w,'Population %d/%d'%(s16(r,0x30),v.room()),255)
        x=L; v.own_units(x,T+32)
        v.sprites_to(0x7fff); return v.p
    def shortage(v,x,y,b_):
        if not b_[2]&4 or s8(v.s.terr[s16(b_,8)][0x35])>=100 or b(0x4979b0+b_[4]*40)==0: return
        if i8(0x4979ad+b_[4]*40)==2: x-=45
        v.blit(fr(19,3),x+45,y+20,('shortage',0))
    def room(v):
        fin=un=0
        for k in range(36):
            b_=v.bld(k)
            if b_ is None: continue
            if b_[2]&2 and s16(b_,0x14)==0: fin+={1:500,2:1000,3:1500}.get(b_[4],0)
            elif s8(b_[5])==13: un+=400
        o=s8(v.r[0x20])
        if o!=-1: fin=v.housing(o)*fin//100
        return min(5000,fin+un)
    def icon(v,x,y,owner,type_,exp):
        ra=0 if i8(0x49854b+type_*24)==9 else v.race(owner); q=fr(i16(0x498548+type_*24)+ra,i8(0x49854a+type_*24))
        x+=q[2]; y+=q[3]; v.blit(q,x,y,('uniticon',type_)); rk=0 if exp<100 else 1 if exp<=400 else 2
        if rk: b2=fr(17,rk-1); v.blit(b2,q[0]+x+b2[2]-b2[0],b2[3]+y-b2[1],('uniticon',0))
        return q[0]
    def units_of(v,cat,others):
        land={1:0,6:0,7:0,2:1,8:1,3:2,9:3}
        for u in v.s.units:
            if u[6]==0: continue
            pl=struct.unpack_from('<i',u,0x3c if s8(u[8])==v.s.local else 0x38)[0]
            if pl!=v.t: continue
            if (u[8]!=v.r[0x20])!=others: continue
            if land.get(s8(u[7]),0)==cat: yield u
    def own_units(v,x,y):
        for others in (False,True):
            xx=x
            for cat in range(5):
                for u in v.units_of(cat,others): xx+=v.icon(xx,y,s8(u[8]),s8(u[6]),s16(u,0x28))+4
            y+=40
            if not others:
                hit=0; xx=x
                for k in range(36):
                    b_=v.bld(k)
                    if b_ is None or not b_[0x23]: continue
                    for e in range(4):
                        if b_[0x23+e] and s16(b_,0x28+2*e)==0:
                            st=v.icon(xx,y,s8(v.r[0x20]),b_[0x23+e],0)+4; h=fr(3,0); hx=xx-st//2
                            for yy in range(32):
                                for q in range(st):
                                    i=yy*32+q
                                    if i<1024 and h[4][i] and 0<=hx+q<v.W: v.p[(y-32+yy)*v.W+hx+q]=h[4][i]
                            xx+=st; hit=1
                if hit: y+=40
def territory(s,name): return next(t for t in range(1,s.count+1) if s.name(t)==name)
def compare(v,pal,ref,tag,skip=()):
    p=PAL[pal]; W,H=v.W,v.H; px=ref.load()
    im=Image.frombytes('P',(W,H),bytes(v.p)); im.putpalette([c for q in p for c in q]); im.convert('RGB').save(os.path.join(OUT,tag+'_result.png')); ref.save(os.path.join(OUT,tag+'_reference.png'))
    d=Image.new('RGB',(W,H)); dp=d.load(); st={}
    for y in range(H):
        for x in range(W):
            q=p[v.p[y*W+x]]; ok=q==px[x,y]; k=v.own_[y*W+x]; a=st.setdefault(k,[0,0]); a[0]+=ok; a[1]+=1
            dp[x,y]=tuple(c//4 for c in q) if ok else (255,0,0)
    d.save(os.path.join(OUT,tag+'_difference.png')); t=sum(a[0] for a in st.values())
    print(tag,'equal %d of %d = %.3f%%'%(t,W*H,100*t/W/H)); [print('   %-10s %7d of %7d  %.2f%%'%(k,a,n,100*a/n)) for k,(a,n) in sorted(st.items())]
    return d
