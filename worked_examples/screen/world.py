"""World picture 0x43f115 and its callees."""
from base import *
import pickle
def kinds(s,R):                                        # 0x43eba3
    for t in range(s.count+1):
        r=s.terr[t]
        for x,y in (s.cells(t) if t else []):
            c=s.cell[y][x]; terrain=r[0x21]
            if terrain==0: c[5]=0
            elif terrain==1: c[5]=4 if R.next()%16==0 else 3
            elif terrain==2: c[5]=4 if R.next()%8==0 else 2
            elif terrain==3: c[5]=1
            elif terrain==4: c[5]=5
    for t in range(s.count+1):
        r=s.terr[t]
        if r[0x21]==0 or s8(r[0x74])==-1: continue
        cx,cy=s.cells(t)[r[0x74]]
        for oy in (-1,0,1):
            for ox in (-1,0,1):
                x,y=cx+ox,cy+oy
                if x<0 or y<0 or x>=s.w or y>=s.h: continue
                roll=R.next()%100
                if roll>=i32(0x47f4cc+(ox*3+oy)*4): continue
                if s.cell[y][x][5]==5: s.cell[y][x][5]=4
        s.cell[cy][cx][5]=3
def wrap16(v): return ((v+0x8000)&0xffff)-0x8000
def heights(s,R,W,H):                                  # 0x43e296
    h=[0]*(W*H)
    for y in range(H):
        for x in range(W): h[y*W+x]=i32(0x47f6e0+s.cell[y>>5][x>>5][5]*32)
    for row in range(s.h):
        for col in range(s.w):
            k=0x47f6e0+s.cell[row][col][5]*32
            cnt,smin,smax,ftop,peaks=i32(k+4),i32(k+0x10),i32(k+0x14),i32(k+0x18),u32(k+0x1c)
            for _ in range(cnt):
                cx=R.next()%31+col*32; cy=R.next()%31+row*32
                peak=i16(peaks+(R.next()%64)*2)*8
                sg=1
                if peak<0: sg=-1; peak=-peak
                slope=min(R.next()%16+smin,smax)
                reach=((peak//8)*16)//slope
                for px in range(max(0,cx-reach),min(W,cx+reach)):
                    ax=abs(px-cx)*8
                    for py in range(max(0,cy-reach),min(H,cy+reach)):
                        dn=abs(py-cy)*8
                        d=(ax+(dn>>1) if dn<ax else dn+(ax>>1))*slope>>4
                        if d<peak:
                            i=py*W+px; h[i]=wrap16(h[i]+(peak-(d if d>ftop else ftop))*sg)
    return h
def pads(s,h,W,H):                                     # 0x43ed8d
    for t in range(1,s.count+1):
        r=s.terr[t]
        if r[0x21]==0 or s8(r[0x74])==-1: continue
        cx,cy=s.cells(t)[r[0x74]]; L,T=cx*32,cy*32
        pad=max(2,h[(T+16)*W+L+16])
        for y in range(T-10,T+42):
            for x in range(L-10,L+42):
                if x<0 or y<0 or x>=W or y>=H: continue
                i=y*W+x
                if h[i]<=0: continue
                if L>x or x>L+32 or y<T or y>T+32:
                    dx=(L-x)*10 if L>x else (x-L-32)*10 if x>L+32 else 0
                    dy=(T-y)*10 if y<T else (y-T-32)*10 if y>T+32 else 0
                    h[i]=wrap16(h[i]+tdiv((100-max(dx,dy))*(pad-h[i]),100))
                else: h[i]=pad
def patches(s,c,R,W,H):                                # 0x43e0b1, 0x43dfe8
    nx=R.next
    for p in range(5):
        color=i32(0x47f7a0+p*4)
        for row in range(s.h):
            for col in range(s.w):
                k=s.cell[row][col][5]
                cnt,size,pct=[i32(a+k*20+p*4) for a in (0x47f7b4,0x47f82c,0x47f8a4)]
                for _ in range(2):
                    if nx()%2: break
                    cnt=(cnt>>1) or 1; size*=2
                for _ in range(cnt):
                    x0=nx()%64+col*32-16; y0=nx()%64+row*32-16
                    hs=size//2; sz=(nx()%hs if hs else 0)+hs
                    hp=pct//2; pc=(nx()%hp if hp else 0)+hp
                    r=sz>>1
                    for y in range(max(0,y0-r),min(H,y0+r)):
                        dy=abs(y-y0)
                        for x in range(max(0,x0-r),min(W,x0+r)):
                            if nx()%100<pc and c[y*W+x]!=0x40:
                                dx=abs(x-x0)
                                if (dx+(dy>>1) if dy<dx else dy+(dx>>1))<=r: c[y*W+x]=color
def shades(h,c,R,W,H):                                 # 0x43ea14, 0x43e88c, 0x43e85b
    nx=R.next; slope_len=0
    for y in range(H):
        hor=0
        for x in range(W-1,-1,-1):
            i=y*W+x; hh=h[i]; band=c[i]&0xf8
            if band==0x38:
                if nx()%6==0: hh+=nx()%8+0x20
            rt=h[i+2] if x<W-2 else hh
            up=h[i-2*W] if y>=2 else hh
            hs=hh
            if hh<=0:
                sh=max(0,min(5,(hh>>2)+7)); sh+=nx()%2; hs=0
            else:
                ud=nx()%9+(up-hh)-5; rd=nx()%9+(rt-hh)-5
                us,rs=abs(ud),abs(rd)
                slope_len=(us+rs//2 if rs<us else rs+us//2) or 1
                la=141-tdiv(rd*100,slope_len); lb=-141-tdiv(ud*100,slope_len)
                lt=tdiv(lb,2)+la if lb<la else tdiv(la,2)+lb
                sh=tdiv(lt,150)+3-tdiv(rt-hh,16)
            if hs<hor: sh-=(hor-hs)>>3
            else: hor=hs
            hor-=24
            sh=max(0,min(7,sh))
            nb=0x40 if hh<0 else 0x10 if hh>=640 else 0x20 if slope_len>100 else 0
            if nb:
                band=nb
                if band==0x20 and sh>2: sh-=nx()%2
            c[i]=band|sh
def rivers(h,c,R,W,H):                                 # 0x43e5b1
    for row in range(H):
        for col in range(W):
            if h[row*W+col]!=1 or R.next()%40: continue
            x,y,rh=col,row,1
            while rh>=0:
                best=0
                for ny in range(y-1,y+2):
                    for nx in range(x-1,x+2):
                        if (nx==x and ny==y) or nx<0 or ny<0 or nx>=W or ny>=H: continue
                        n=h[ny*W+nx]
                        if rh-2>=n or n<best or c[ny*W+nx]&0xf8==0x40: continue
                        best,bx,by=n,nx,ny
                if best==0: break
                for dy in (0,1):
                    for dx in (0,1):
                        if x+dx<W and y+dy<H: i=(y+dy)*W+x+dx; c[i]=c[i]&7|0x40
                if x:
                    i=y*W+x-1; c[i]=c[i]&0xf8|max(0,(c[i]&7)-1)
                x,y,rh=bx,by,best
def world(s,cache=None):
    if cache and os.path.exists(cache): return pickle.load(open(cache,'rb'))
    W,H=s.w*32,s.h*32; R=Second(s.seed2)
    kinds(s,R); h=heights(s,R,W,H); pads(s,h,W,H)
    c=bytearray(0x40 if v<=0 else 0x30 for v in h)
    patches(s,c,R,W,H); shades(h,c,R,W,H); rivers(h,c,R,W,H)
    m=max(127,max(h)); hb=bytes(max(0,tdiv(v*127,m)>>2) for v in h)  # 0x43f039
    res=(W,H,bytes(c),hb)
    if cache: pickle.dump(res,open(cache,'wb'))
    return res
