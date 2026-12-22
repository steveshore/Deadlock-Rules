"""Dialog 9800 Select Your Race: template from data/dialogs.json, background and panels 0x43afac/0x43ac05/0x42ff18,
race film decoded from the .SMK with 0x4537db's bevel, texts from the DATA section. Text face and button faces are Windows' own."""
import sys; from base import *
sys.path.insert(0,doc('tools')); sys.dont_write_bytecode=True
from smacker import Smacker
from PIL import ImageDraw,ImageFont
D=[d for d in json.load(open(doc('data','dialogs.json'),encoding='utf8'))['dialogs'].values() if d['id']==9800][0]
BX,BY=7,13                                    # dialog base units: from the capture's client size 422 x 406 (no file states them)
def mul(a,n,d): return (a*n*2+d)//(2*d)       # MulDiv
def X(v): return mul(v,BX,4)
def Y(v): return mul(v,BY,8)
TILE=Image.open(doc('media','pictures','program_resources','bitmap_2.png')).convert('RGB')
PATT=Image.open(doc('media','pictures','program_resources','bitmap_55.png')).convert('RGB')
import fon
FON=fon.load(r'C:\Windows\Fonts\sserife.fon')
G=(75,75,75); WH=(255,255,255)
def st(a): e=DATA.index(0,a-0x470000); return bytes(DATA[a-0x470000:e]).decode('cp1252')
def tiled(im,box,tile,org=(0,0)):             # tile on the grid of the window whose origin is org
    l,t,r,b_=box; s=Image.new('RGB',(r-l,b_-t)); w,h=tile.size
    for y in range(-((t-org[1])%h),b_-t,h):
        for x in range(-((l-org[0])%w),r-l,w): s.paste(tile,(x,y))
    im.paste(s,(l,t))
def bevel(d,box,sunk):
    l,t,r,b_=box; a,c=(G,WH) if sunk else (WH,G)
    d.line([(l,b_-1),(l,t)],a); d.line([(l,t),(r-1,t)],a); d.line([(r-1,t),(r-1,b_-1)],c); d.line([(r-1,b_-1),(l+1,b_-1)],c); d.point((l,b_-1),a)
def glyphw(ch): return FON.glyph(ch)[0]+1     # bold made by Windows: one pixel wider
def text(im,x,y,t,clip=None):
    for ch in t:
        w,rows=FON.glyph(ch)
        for yy,row in enumerate(rows):
            for xx,v in enumerate(row):
                if v:
                    for k in(0,1): im.putpixel((x+xx+k,y+yy),(0,0,0))
        x+=w+1
    return x
def width(t): return sum(glyphw(c) for c in t)
def wrap(t,w):
    out=[];cur=''
    import re
    for tok in re.findall(r' +|[^ ]+',t):
        if tok[0]!=' ' and width(cur+tok)>w and cur.strip(): out.append(cur.rstrip()); cur=tok
        elif tok[0]==' ' : cur+=tok
        else: cur+=tok
    out.append(cur); return out
def film(race):
    name=st(u32(0x4af1b4+4*race)); return [doc('media','videos',*name.split('\\')),name]
def filmframe(px,pal,base='menu'):
    live=list(PAL[base]); a,n=i32(0x4a7608),i32(0x4a760c)
    for k in range(a,a+n): live[k]=tuple((v*4)&255 for v in pal[3*k:3*k+3])
    p=bytearray(px); W,H=200,248
    def rect(x,y,w,h,c1,c2):                  # 0x43a1b8 order: left, right, top, bottom
        for yy in range(y,y+h): p[yy*W+x]=c1
        for yy in range(y,y+h): p[yy*W+x+w-1]=c2
        for xx in range(x,x+w): p[y*W+xx]=c1
        for xx in range(x,x+w): p[(y+h-1)*W+xx]=c2
    rect(0,0,W,H,255,0); rect(1,1,W-2,H-2,11,11); rect(2,2,W-4,H-4,0,255)
    im=Image.new('RGB',(W,H)); im.putdata([live[v] for v in p]); return im
def still(race):                              # 0x4546ad mode 1: own window at 10, 10, pixel 0 left out, sunken bevel
    w,h,_,_,px=frame('0x484c6c',race); p=bytearray(px); P=PAL['menu_with_advisor']
    for y in range(h): p[y*w]=0
    for y in range(h): p[y*w+w-1]=255
    for x in range(w): p[x]=0
    for x in range(w): p[(h-1)*w+x]=255
    im=Image.new('RGB',(w,h)); im.putdata([P[v] for v in p]); return im
def build(race,prompt,ok,radio,pic,picat=None):
    W,H=X(D['w']),Y(D['h']); im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im); reg=[]
    tiled(im,(0,0,W,H),TILE); bevel(d,(0,0,W,H),1)
    for c in D['controls']:
        x,y=X(c['x']),Y(c['y']); w,h=X(c['w']),Y(c['h'])
        if c['kind']=='XenoCustom':
            tiled(im,(x,y,x+w,y+h),TILE,(x,y)); bevel(d,(x,y,x+w,y+h),1); bevel(d,(x+1,y+1,x+w-1,y+h-1),0); reg.append(('panel',(x,y,x+w,y+h)))
    for c in D['controls']:
        x,y=X(c['x']),Y(c['y']); w,h=X(c['w']),Y(c['h']); k=c['kind']; t=c['text'].replace('&','')
        if k=='XenoVideo' and picat: im.paste(pic,picat); reg.append(('race picture',picat+(picat[0]+200,picat[1]+248)))
        elif k=='XenoVideo': x=(x+1)&0xfffc if x&3 else x; im.paste(pic,(x,y)); reg.append(('race picture',(x,y,x+200,y+248)))   # 0x453b1b
        elif k=='radio':
            tiled(im,(x,y,x+w,y+h),TILE,(x,y)); text(im,x+19,y+3,t); reg.append(('radio background and text',(x+16,y,x+w,y+h))); reg.append(('radio circles (Windows)',(x,y,x+16,y+h)))
            cy=y+(h-13)//2; d.ellipse((x,cy,x+12,cy+12),WH,(128,128,128))
            if c['id']==10+radio: d.ellipse((x+4,cy+4,x+8,cy+8),(0,0,0))
        elif k=='text':
            tiled(im,(x,y,x+w,y+h),TILE,(x,y)); s=st(u32(0x4a1394+4*race)) if c['id']==46 else prompt
            for n,l in enumerate(wrap(s,w)): text(im,x,y+13*n,l)
            reg.append(('text',(x,y,x+w,y+h)))
        elif 'button' in k:
            d.rectangle((x,y,x+w-1,y+h-1),(240,240,240),(0,0,0) if c['id']==1 else None); bevel(d,(x+1,y+1,x+w-1,y+h-1),0)
            text(im,x+(w-width(t))//2,y+4,t); reg.append(('push buttons (Windows)',(x,y,x+w,y+h)))
    return im,reg
CASES=[('chcht',0,0),('cyth',1,0),('maug',3,0),('relu',4,0),('tarth',5,0),('other_player_choosing',None,1)]
def ref(tag): return Image.open(doc('screens','exact','9800_select_race_%s.png'%tag)).convert('RGB').crop((3,26,425,432))
if __name__=='__main__':
    print('film palette entries',i32(0x4a7608),i32(0x4a760c),'names',[film(k)[1] for k in range(7)])
    for tag,race,other in CASES:
        r=ref(tag); px=r.load()
        best=None
        for ra in ([race] if race is not None else range(7)):
            for n,(p,pal) in enumerate(Smacker(film(ra)[0]).frames(six_bit=True)):
                f=filmframe(p,pal); q=f.load()
                s=sum(q[x,y]==px[12+x,16+y] for y in range(4,248,9) for x in range(4,196,5))
                if best is None or s>best[0]: best=(s,n,ra,f)
        s,n,ra,f=best; pr=st(u32(0x4a13b0)) if not other else st(u32(0x4a13b4)).replace('%d','2')
        im,reg=build(3,pr,0,0,still(3),(10,10)) if other else build(ra,pr,1,ra,f)
        q=im.load(); W,H=im.size; own=[['dialog background']*W for _ in range(H)]
        for nm,(l,t,r_,b_) in reg:
            for y in range(t,b_):
                for x in range(l,r_): own[y][x]=nm
        tot={}; df=Image.new('RGB',(W,H)); dp=df.load()
        for y in range(H):
            for x in range(W):
                e=q[x,y]==px[x,y]; a=tot.setdefault(own[y][x],[0,0]); a[0]+=e; a[1]+=1
                dp[x,y]=tuple(v//4 for v in q[x,y]) if e else (255,0,0)
        im.save(os.path.join(OUT,'9800_%s_result.png'%tag)); r.save(os.path.join(OUT,'9800_%s_reference.png'%tag)); df.save(os.path.join(OUT,'9800_%s_difference.png'%tag))
        g=sum(a for a,_ in tot.values()); print(tag,'race',ra,'film frame',n,'equal %.2f%%'%(100*g/W/H),{k:'%.2f%%'%(100*a/b_) for k,(a,b_) in tot.items()})
