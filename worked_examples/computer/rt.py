"""Runs translated routines (trans.py) beside the hand-written ports of the worked example. C(address, arguments...) is every call."""
import sys,re,collections
import mem,core,econ,rest,war,trans
from mem import *
from overrides import OV
# a machine stack, as the test harness has it
STK,STKSIZE=0x0FE00000,0x100000
stack=bytearray(b'\xCD'*STKSIZE)
_loc=mem.loc
def loc(a,n):
    a&=0xffffffff
    if LO<=a and a+n<=HI:return ram,a-LO
    if HEAP<=a and a+n<=HEAP+HEAPSIZE:return heap,a-HEAP
    if STK<=a and a+n<=STK+STKSIZE:return stack,a-STK
    raise MemoryError('unmapped address 0x%x'%a)
mem.loc=loc
for m in (core,econ,rest,war,mem):m.loc=loc
sp=0x0FEFF000
EBX=[100]   # 0x416c7c reads its caller's ebx (percent of 0x412aa2)
def eq(a,b):return (a-b)&0xffffffff==0
def uz(v):return v&0xffffffff
def zx8(v):return v&255
def zx16(v):return v&0xffff
def lo32(v):return s32(v)
def hi32(v):return (v>>32)&0xffffffff
def div(a,b):
    a=s32(a);b=s32(b);r=abs(a)//abs(b);return -r if (a<0)!=(b<0) else r
def mod(a,b):
    a=s32(a);b=s32(b);return a-div(a,b)*b
def umod(a,b):return uz(a)%uz(b)
def isin(v,*l):return s32(v) in l
def isnt(v,*l):return s32(v) not in l
CAST={'i8':s8,'i16':s16,'i32':s32,'u8':zx8,'u16':zx16,'u32':uz,'ptr':uz,'void':uz}
NOOP={}        # address -> answer, for screens, sound and Windows
CALLED=collections.Counter()
NOOPS=collections.Counter()
EXT={}         # address -> python function given by hand
META={}
XP=[STK+0x7FF00]*2
GLOBALS=dict(XP=XP,EBX=EBX,u8=u8,i8=i8,u16=u16,i16=i16,u32=u32,i32=i32,w8=w8,w16=w16,w32=w32,s8=s8,s16=s16,s32=s32,eq=eq,uz=uz,zx8=zx8,zx16=zx16,lo32=lo32,hi32=hi32,div=div,umod=umod,mod=mod,isin=isin,isnt=isnt,min=min,max=max,abs=abs)
def noop(*ad,answer=0):
    for a in ad:NOOP[a]=answer
WRITTEN=[]
FB={}
def framebytes(a,fs):
    """bytes below ebp after the prologue, from the routine's first frame line: add esp, -n and each push"""
    if a not in FB:
        l=next((x for x in trans.body(a).split('\n') if x.strip().startswith('frame push')),'').split('#')[0]
        m=re.search(r'(?:add esp, -|sub esp, )(0x[0-9a-f]+|\d+)',l);k=len(re.findall(r'push e(?!bp)[a-z]+',l))
        h=re.search(r'add esp, (0xffff[0-9a-f]{4})',l);z=int(m[1],0) if m else (1<<32)-int(h[1],16) if h else 0
        if 'esp' in l.replace('mov ebp, esp','') and not m and not h:print('FRAME?',hex(a),l)
        FB[a]=(z+4*k) if l else fs+12
    return FB[a]
def linkage(args,frame=0):
    """what a call leaves on the machine stack: arguments, return address, the caller's ebp"""
    b=sp-4*len(args)-8
    for i,v in enumerate(args):w32(b+8+4*i,v)
    w32(b+4,0x401000);w32(b,EBP[0]);return b
EBP=[STK+0xFFF00]
# locals whose position the pseudocode does not give lie here, beside the machine stack
def compiled(a):
    if a not in META:
        r=trans.rows.get(a)
        if r is None or r['Status']!='written':raise core.Unported('no pseudocode 0x%x %s'%(a,r and r['Status']))
        t,e,fs,na,rg=trans.translate(a,OV.get(a,{}))
        if e:raise core.Unported('0x%x %s: %s'%(a,r['Name'],e[:3]))
        exec(compile(t,'f_%x'%a,'exec'),GLOBALS)
        if a in OV and 'frame' in OV[a]:fs=OV[a]['frame']
        cs=[CAST[ty] for _,ty,_ in trans.argcell(a)];rc=trans.retcell(a)
        META[a]=(GLOBALS['f_%x'%a],fs,na,rg,cs,CAST.get(rc[0],uz) if rc else None,r['Name'])
    return META[a]
def run(a,*args):
    """the translated routine itself"""
    global sp
    f,fs,na,rg,cs,rc,nm=compiled(a);CALLED[a]+=1
    n=len(args)
    if n>len(cs) and len(cs)<na:pass
    args=[c(v) for c,v in zip(cs,args)]+list(args[len(cs):])
    old=sp;args+=[0]*(na-len(args));ebp=linkage(args);oe=EBP[0];EBP[0]=ebp;ox=XP[0];oy=XP[1];XP[0]=XP[1];XP[1]-=fs+32
    sp=ebp-framebytes(a,fs)
    if sp<STK+0x1000:raise RecursionError('stack')
    try:r=f(ebp,*args)
    finally:sp=old;EBP[0]=oe;XP[0]=ox;XP[1]=oy
    if rc is None:return 0
    return rc(r or 0)
WRAP={}
SEEN=set()
import atexit,os
if os.environ.get('COVER'):atexit.register(lambda:open(os.environ['COVER'],'w').write('\n'.join(hex(a) for a in sorted(SEEN))))
def C(a,*args):
    SEEN.add(a)
    if a in core.STUBS:
        core.CALLS.append((a,[x&0xffffffff for x in args]));s=core.STUBS[a];r=s([x&0xffffffff for x in args]) if callable(s) else s
        return r or 0
    if a in EXT:return EXT[a](*args) or 0
    if a in NOOP:NOOPS[trans.rows[a]['Name'] if a in trans.rows else hex(a)]+=1;return NOOP[a]
    g=core.FUNC.get(a)
    if g is None and presentation(a):NOOPS[trans.rows[a]['Name'] if a in trans.rows and trans.rows[a]['Name'] else hex(a)]+=1;return ANSWER.get(a,0)
    if g is not None and a not in WRAP:
        cs=[CAST[ty] for _,ty,_ in trans.argcell(a)];rc=trans.retcell(a);linkage(args)
        r=g(*[c(v) for c,v in zip(cs,args)],*args[len(cs):])
        if r is True or r is False:r=int(r)
        return (CAST.get(rc[0],uz)(r or 0)) if rc else 0
    return run(a,*args)
def CI(p,*args):return C(p,*args)
def COPYTEXT(d,s):wr(d,text(s).encode('latin-1')+b'\0')
GLOBALS['COPYTEXT']=COPYTEXT
# the routines of the presentation systems that the orders need; every other routine of systems 0, 13, 14, 15 does nothing here and is counted
KEEP13={0x42f361,0x442da8,0x42ad8b,0x42aefc,0x42aa11,0x42a970,0x4435f8,0x42fd99,0x44dd4f}   # 0x4411b8 answers 1: the wait for the human ends at once
ANSWER={0x4411b8:1,0x454013:1,0x454219:0,0x430a58:0}
def presentation(a):
    r=trans.rows.get(a)
    return r is None or r['Status']!='written' or (r['System'] in('0','13','14','15') and a not in KEEP13)
GLOBALS['C']=C;GLOBALS['CI']=CI
def ext(a):
    def d(f):EXT[a]=f;return f
    return d
@ext(0x45f34c)
def _fill(a,v,n):fill(a,v,n)
@ext(0x45f2dc)
def _copy(d,s,n):wr(d,rd(s,n))
def install(a):
    """make a translated routine visible to the vectors and to the hand-written ports"""
    if a in core.FUNC:return
    f=lambda *x:run(a,*x)
    f.__name__=trans.rows[a]['Name'];core.FUNC[a]=f;WRAP[a]=f
def install_all(systems=('12',)):
    for a,r in trans.rows.items():
        if r['Status']=='written' and r['System'] in systems:install(a)
# the hand-written ports' "unported" and "noop" stand-ins are callables with .addr; let them reach translated routines
def patch(a):
    for m in (econ,rest,war,core):
        for k,v in list(vars(m).items()):
            if callable(v) and getattr(v,'addr',None)==a:setattr(m,k,lambda *x,a=a:C(a,*x))

@ext(0x446945)
def SendCommand(*a):
    assert u32(0x4dd928)==0     # outside a network game nothing is sent
@ext(0x4469f6)
def SendCommandWithText(*a):
    assert u32(0x4dd928)==0
@ext(0x454013)
def MoviePopUpWindowOpenAndPlay(*a):   # the clip plays on while the orders are worked out (about 0.1 s): window 0x4a75fc stays open and 0x42b384 lets the rest of the queue wait
    if not u32(0x47facc) and 0:return 0
    w32(0x4a75fc,0x1234);return 1
@ext(0x454219)
def MovieWindowIsOpen():return int(u32(0x4a75fc) not in(0,0xffffffff))
@ext(0x42b204)
def DiplomacyMessageQueueAdd(sender,recipients,kind,v1,v2,v3,v4):
    w=u32(0x478eac);n=w+0x1c
    if n>=0x4bfdb4:n=0x4bf91c
    if n==u32(0x478ea8):return 0
    for i,v in enumerate((sender,recipients,kind,v1,v2,v3,v4)):w32(w+4*i,v)
    if s32(kind)==-2:raise core.Unported('custom chat')
    w32(0x478eac,n)
for a in (0x423b25,0x43ff99,0x450fc8,0x436e83,0x422656,0x4532b2,0x412293):patch(a)
for a in (0x446924,0x4455d8,0x422029,0x41f1a0,0x445617):patch(a)

GLOBALS['UNSET']=-0x32323233     # 0xCDCDCDCD: the site value 0x412f75 leaves unset for families other than 1, 2, 3
