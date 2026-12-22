"""Settlement picture: 0x44b01c size and origin, 0x449bd3 ground, 0x449e73 outlines."""
from world import *
def tsq(v): return tdiv(v,2)
class Ground:
    def __init__(g,s,t,W,H,wd,seed,detail=4,outline=True,skip=0):
        g.W,g.H=W,H; g.s=s; g.t=t; g.X0=W>>1; g.Y0=(H>>1)-150
        g.WW,g.WH,g.wc,g.wh=wd; g.detail=detail; g.R=First(seed)
        g.p=bytearray(W*(H+64)); g.top=[H]*1280
        g.noise=[g.R.next()&0x7f for _ in range(192)]; g.ni=0
        g.make(); g.raw=bytes(g.p)
        for _ in range(skip): g.R.next()   # 0x44e7fa > 0x44f5a3: a sound tick inside the picture's making may draw once
        if detail>=3: g.smooth()
        if detail==4: g.clean()
        if outline: g.outlines()
    def column(g,x,bottom,span,color):                  # 0x454d8d
        if x<0 or x>=g.W: return
        ct=g.top[x]
        if bottom>=ct:
            span=span-bottom+ct-1
            if span<0: return
            bottom=ct-1
        top=bottom-span
        if top<0: span+=top; top=0
        if span<0: return
        g.top[x]=top; i=top*g.W+x; W=g.W; p=g.p; n=len(p)
        pairs=span>>1
        rows=span+1
        if not span&1:
            if pairs: rows=span+3
        for _ in range(rows):
            if i<n: p[i]=color
            i+=W
    def window(g,left,top):                             # 0x4490a7
        col=[0]*49; hei=[0]*49; a=0
        for r in range(7):
            if 0<=top+r<g.WH:
                for c in range(7):
                    if 0<=left+c<g.WW:
                        i=(top+r)*g.WW+left+c; col[a]=g.wc[i]; hei[a]=g.wh[i]<<3
                    a+=1
        return col,hei
    def pheights(g,c,r,hw):                             # 0x44916e
        i=r*7+c; ce=hw[i]; P=[ce]*100
        if g.detail<2: return P
        n,w,e,s=hw[i-7]-ce,hw[i-1]-ce,hw[i+1]-ce,hw[i+7]-ce
        sx=lambda v: ((v&255)^128)-128
        A=lambda d:(tdiv(d,2),tdiv(d*4,10),tdiv(d*3,10),tdiv(d,5),tdiv(d,10))
        lim=(2,3,4,5,10); an,aw,ae=A(n),A(w),A(e)
        for k in range(5):
            if n>=lim[k]:
                for j in range(k*10,k*10+10): P[j]+=sx(an[k])
        for k in (4,3,2,1,0):
            if s>=(3 if k==0 else lim[k]):
                for j in range((9-k)*10,(9-k)*10+10): P[j]+=sx(an[k])
        for k in range(5):
            if w>=lim[k]:
                for j in range(k,100,10): P[j]+=sx(aw[k])
        for k in range(5):
            if e>=lim[k]:
                for j in range(9-k,100,10): P[j]+=sx(ae[k])
        return P
    def pcolors(g,c,r,cw):                              # 0x449506
        i=r*7+c; ce=cw[i]; P=[ce]*100
        if g.detail<3: return P
        N=g.noise
        def nz():
            v=N[g.ni] if g.ni<192 else 0
            g.ni+=1; return v
        for color,order in ((cw[i-7],ORD[0]),(cw[i+7],ORD[1]),(cw[i-1],ORD[2]),(cw[i+1],ORD[3])):
            if color!=ce:
                for at,th in order:
                    if th>nz(): P[at]=color
                if g.ni>101: g.ni=0
        return P
    def patch(g,x,y,col,hei,n=10):                      # 0x448f8b
        x-=n; y+=n//2; h=(n-1)*n
        for row in range(n):
            a=h; cx=x; fy=y
            if not row&1:
                g.column(cx,fy,hei[a],col[a]); a+=1; fy+=1; cx+=1; pairs=(n-2)>>1
            else: pairs=n>>1
            for _ in range(pairs):
                g.column(cx,fy,hei[a],col[a]); a+=1; cx+=1
                g.column(cx,fy,hei[a],col[a]); a+=1; fy+=1; cx+=1
            if not row&1: g.column(cx,fy,hei[a],col[a])
            else: y-=1
            x+=1; h-=n
    def make(g):                                        # 0x449bd3
        s=g.s; cx,cy=s.cells(g.t)[g.s.terr[g.t][0x74]]
        px,py=0-g.X0,g.H-g.Y0
        i=tdiv(tdiv(px,2)+py+1000,50)-20; j=tdiv(py+1000-tdiv(px,2),50)-20
        rx=(i-j)*50+g.X0-50+50; ry=(i+j)*25+g.Y0
        bx,by=cx<<5,cy<<5
        while ry>-50:
            wx=i*5+bx-1; wy=j*5+by-1; sx,sy=rx,ry
            while sx<=g.W+50 and wx<g.WW-3 and wy>=0:
                if wx>=-1 and wy<g.WH-3:
                    cw,hw=g.window(wx,wy)
                    for pr in (4,3,2,1,0):
                        for pc in (4,3,2,1,0):
                            g.patch((pc-pr)*10+sx,(pr+pc)*5+sy,g.pcolors(pc+1,pr+1,cw),g.pheights(pc+1,pr+1,hw))
                sx+=100; wx+=5; wy-=5
            if rx<-50: j-=1; rx+=50
            else: i-=1; rx-=50
            ry-=25
    def smooth(g):                                      # 0x4496e9
        W,H,p,N=g.W,g.H,g.p,g.noise; g.rowstart=[]
        for row in range(1,H-1):
            k=g.R.next()&0x3f; g.rowstart.append(k); i=row*W+1
            for i in range(row*W+1,row*W+W-1):
                c=p[i]
                v=(c&7)*11+(p[i-1]&7)+(p[i+1]&7)+(p[i+W]&7)+(p[i-W]&7)+(N[k]&7)
                k+=1
                if k>=101: k=0
                p[i]=c&0xf8|v>>4
    def clean(g):                                       # 0x4497d7
        W,H,p=g.W,g.H,g.p; f=0xf8
        ce=p[1]&f; mr=p[2]&f; rp=W; bm=p[W+1]&f; br=p[W+2]&f
        for ps in range(H-2):
            tg=rp+1; tp=rp-W+1; rp+=W
            tm=ce; tr=mr; ce=bm; mr=br; bm=p[rp]&f; br=p[rp+1]&f
            for col in range(1,W-2):
                tp+=1; tl=tm; ml=ce; bl=bm; tm=tr; ce=mr; bm=br
                tr=p[tp]&f; mr=p[tp+W]&f; br=p[tp+2*W]&f
                nb=(tl,tm,tr,ml,mr,bl,bm,br)
                if ce in (0x40,0x10,0x20):
                    if 8-nb.count(ce)>=5: p[tg]=p[tg]&7|tl
                elif nb.count(0x40)>=5: p[tg]=p[tg]&7|0x40
                elif nb.count(0x10)>=5: p[tg]=p[tg]&7|0x10
                elif nb.count(0x20)>=5: p[tg]=p[tg]&7|0x20
                tg+=1
    def line(g,x,y,x2,y2,color):                        # 0x454fd6
        xs=(x2>x)-(x2<x); ys=1 if y2>y else -1
        rows=abs(y2-y)+1; cols=abs(x2-x)+1; cnt=max(rows,cols); mi=min(rows,cols); a=b_=0
        for _ in range(cnt):
            if 0<=x<g.W and 0<=y<g.H: g.p[y*g.W+x]=color
            a+=mi
            if a>=rows: a-=rows; x+=xs
            b_+=mi
            if b_>=cols: b_-=cols; y+=ys
    def outlines(g):
        for k in range(36):
            q=i32(0x480b54+k*4); rec=0x140+q*32; r=g.s.terr[g.t]
            x=(q%6-q//6)*50+g.X0-50; y=(q%6+q//6)*25+g.Y0
            if struct.unpack_from('<H',r,rec+2)[0]==0xfff: continue
            g.line(x,y+25,x+50,y,11); g.line(x,y+25,x+50,y+50,11); g.line(x+50,y,x+100,y+25,11); g.line(x+50,y+50,x+100,y+25,11)
ORD=[[(b_*10+k,60-10*b_) for b_ in range(5) for k in range(10)],
     [(99-b_*10-k,60-10*b_) for b_ in range(5) for k in range(10)],
     [(r+k,60-10*k) for r in range(0,100,10) for k in range(5)],
     [(r+9-k,60-10*k) for r in range(0,100,10) for k in range(5)]]
