"""runs the original code of a personality turn from the port's memory and compares the memory afterwards"""
import sys,json,pickle,zlib,glob,struct,collections
import os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,'..','..','tools'))
import emulator as E
from unicorn import *
from unicorn.x86_const import *
E.BLOCK_LIMIT=400_000_000
E.case_pokes=lambda c:c['raw'];E.record_addresses=lambda c:{}
M=E.Machine();secs=M.pe.sections
ST={int(a,16):v for a,v in json.load(open(os.path.join(HERE,'stubs.json')))['stub'].items() if int(a,16) in M.rows}
KEEP=set()
for a in list(ST):
    r=M.rows[a]
    if a in M.import_of_trap: del ST[a]
def movie(args):M.poke(0x4a75fc,struct.pack('<I',0x1234));return 1
ST[0x454013]=movie;ST[0x454219]=lambda args:int(struct.unpack('<I',M.read(0x4a75fc,4))[0] not in(0,0xffffffff))
dlo=min(s[1] for s in secs if s[1]>=0x466000);dhi=0x580000
SLOTS=collections.Counter();LASTW={}
def site(uc,address,size,user):
    esp=uc.reg_read(UC_X86_REG_ESP);f=struct.unpack('<6I',uc.mem_read(esp,24))
    t=f[2]&0xff;fam=struct.unpack('b',uc.mem_read(0x4979ab+t*40,1))[0]
    if f[0]!=0x41df16 or fam in(1,2,3):return
    slot=esp-0x1c;v=struct.unpack('<I',uc.mem_read(slot,4))[0]
    SLOTS[(hex(v)[:6],hex(LASTW.get(slot,0)),'>'.join(hex(c[2]) for c in M.call_stack[1:]))]+=1
M.uc.hook_add(UC_HOOK_CODE,site,begin=0x412f75,end=0x412f75)
def sw(uc,acc,a,size,v,u):LASTW[a&~3]=uc.reg_read(UC_X86_REG_EIP)
M.uc.hook_add(UC_HOOK_MEM_WRITE,sw,begin=E.STACK_BASE,end=E.STACK_BASE+E.STACK_SIZE-1)
SECT=[(s[1],max(s[2],s[4]),s[0]) for s in secs]
for fn in sorted(glob.glob(sys.argv[1] if len(sys.argv)>1 else 'dumps/*.pkl')):
    d=pickle.load(open(fn,'rb'));b=[zlib.decompress(x) for x in d['before']];w=[zlib.decompress(x) for x in d['after']]
    row=M.rows[d['address']];SLOTS.clear();LASTW.clear()
    top=min(M.image_hi,d['LO']+len(b[0]))
    c={'arguments':{row.arguments[0][0]:d['slot']},'raw':[(dlo,b[0][dlo-d['LO']:top-d['LO']]),(d['HEAP'],b[1])]}
    # keep the import slots
    imp=[(s,M.read(s,4)) for s in M.pe.imports if dlo<=s<top]
    c['raw']+=imp
    r=M.run(row,c,ST)
    got=M.read(dlo,top-dlo);want=bytearray(w[0][dlo-d['LO']:top-d['LO']])
    for s,v in imp:want[s-dlo:s-dlo+4]=v
    h=M.read(d['HEAP'],len(w[1]))
    diff=[dlo+i for i in range(0,top-dlo) if got[i]!=want[i]] if got!=bytes(want) else []
    hd=[i for i in range(len(h)) if h[i]!=w[1][i]] if h!=w[1] else []
    rng=[];
    for a in diff:
        if rng and a-rng[-1][1]<=8:rng[-1][1]=a
        else:rng.append([a,a])
    print(fn,row.address and hex(row.address),r['outcome'],'draws',len(r['draws']),'want',d['draws'],'calls',len(r['calls']),'| data bytes different',len(diff),'heap',len(hd),[(hex(a),hex(b)) for a,b in rng[:10]],flush=True)
    for k,v in SLOTS.items():print('     housing slot',v,*k)
