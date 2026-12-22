"""Shared: folder paths, the DATA section's initial bytes, saved games, sprites, palettes, the two generators."""
import json,struct,csv,os
from PIL import Image
DOC=os.environ.get('DEADLOCK_DOCS') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
OUT=os.environ.get('DEADLOCK_OUT') or os.path.join(os.getcwd(),'out'); os.makedirs(OUT,exist_ok=True)
def doc(*p): return os.path.join(DOC,*p)
_d=json.load(open(doc('data','data_section.json'),encoding='utf8'))['data_section']
DATA=bytearray(b''.join(bytes.fromhex(l.split()[1]) for l in _d['lines']))
def b(a): return DATA[a-0x470000]
def i8(a): return struct.unpack_from('<b',DATA,a-0x470000)[0]
def i16(a): return struct.unpack_from('<h',DATA,a-0x470000)[0]
def i32(a): return struct.unpack_from('<i',DATA,a-0x470000)[0]
def u32(a): return struct.unpack_from('<I',DATA,a-0x470000)[0]
PAL={k:[tuple(c) for c in v] for k,v in json.load(open(doc('media','palettes.json'))).items()}
GROUP={};LIST={}
for r in csv.DictReader(open(doc('media','pictures.csv'),encoding='utf8')):
    if r['kind']=='group': GROUP[(int(r['number']),int(r['frame']))]=r
    else: LIST.setdefault(r['number'],{})[int(r['frame']) if r['frame'].isdigit() else r['frame']]=r
_c={}
def frame(g,f,_table=None):
    """(width,height,hot x,hot y,pixels) or None"""
    r=GROUP.get((g,f)) if not isinstance(g,str) else LIST[g].get(f)
    if r is None: return None
    if r['file'] not in _c:
        im=Image.open(doc('media',*r['file'].split('/'))); assert im.mode=='P',im.mode
        _c[r['file']]=(im.width,im.height,int(r['hot_spot_x']),int(r['hot_spot_y']),im.tobytes())
    return _c[r['file']]
class Second:
    def __init__(s,seed): s.s=seed
    def next(s):
        s.s=(s.s*0x15A400004E35+1)&0xFFFFFFFFFFFFFFFF
        return (s.s>>32)&0x7fffffff
class First:
    def __init__(s,seed): s.s=seed
    def next(s):
        s.s=(s.s*1103515245+12345)&0xFFFFFFFF
        return (s.s>>16)&0x7fff
class Save:
    def __init__(s,path):
        d=open(path,'rb').read(); s.d=d
        p=122; s.header=d[p:p+106]; p+=106; s.world=d[p:p+20]; p+=20
        h=lambda o:struct.unpack_from('<i',s.header,o)[0]
        s.turn=h(0); s.players=h(0x0c); s.local=h(0x34); msgs=h(0x3c)
        s.seed2=struct.unpack_from('<I',s.world,4)[0]; s.count=struct.unpack_from('<h',s.world,8)[0]
        s.w=s.world[10]; s.h=s.world[11]; s.color=s.world[12]
        n=s.players*0x1092; s.player=[bytearray(d[p+i*606:p+i*606+606]) for i in range(7)]; p+=n
        s.race=struct.unpack_from('<378h',d,p); p+=756
        s.tech=d[p:p+648]; p+=648
        s.msgs=[]
        for _ in range(msgs):
            num,l,v1,v2=struct.unpack_from('<HHii',d,p); s.msgs.append((num,d[p+12:p+12+l],v1,v2)); p+=12+l
        s.cell=[[bytearray(d[p+(y*s.w+x)*10:p+(y*s.w+x)*10+10]) for x in range(s.w)] for y in range(s.h)]; p+=s.w*s.h*10
        n,=struct.unpack_from('<i',d,p); p+=4
        s.buildings=[bytearray(d[p+i*276:p+i*276+276]) for i in range(n)]; p+=n*276
        n,=struct.unpack_from('<i',d,p); p+=4
        s.units=[bytearray(d[p+i*92:p+i*92+92]) for i in range(n)]; p+=n*92
        s.terr=[bytearray(0x5d8)]+[bytearray(d[p+i*0x5d8:p+(i+1)*0x5d8]) for i in range(s.count)]; p+=s.count*0x5d8
        s.after=p
        s.bnum={struct.unpack_from('<h',b_,0)[0]:b_ for b_ in reversed(s.buildings)}
    def name(s,t): return s.terr[t][:26].split(b'\0')[0].decode('cp1252')
    def cells(s,t):
        r=s.terr[t]; return [struct.unpack_from('<HH',r,0x80+4*i) for i in range(r[0x7e])]
def s8(v): return v-256 if v>127 else v
def s16(r,o): return struct.unpack_from('<h',r,o)[0]
def tdiv(a,c): q=abs(a)//abs(c); return q if (a<0)==(c<0) else -q
