import struct,os
from base import *
T0=645870.006855
def load():
    out=[]; units=None; blk=None
    for l in open(doc('recordings','battle_replay.memory.tsv')):
        p=l.rstrip('\n').split('\t')
        if not p[0][:1].isdigit(): continue
        t=float(p[0])-T0; a=int(p[1],16); d=bytes.fromhex(p[2]); out.append((t,a,d))
    return out
def unit(r):
    f=struct.unpack_from('<IIBBhBBBxhhhBB',r,0); d=dict(type=f[1],order=f[3],alive=r[0x17],side=r[0x18],col=s8(r[0x19]),row=s8(r[0x1a]),pc=s8(r[0x1b]),pr=s8(r[0x1c]),head=r[0x1d],dmg=struct.unpack_from('<h',r,0x1e)[0],mv=r[0x20],fi=r[0x21],fail=r[0x22],sprite=struct.unpack_from('<I',r,0x24)[0],target=struct.unpack_from('<I',r,0x28)[0],start=(r[0xc],r[0xd],r[0xe]),next=struct.unpack_from('<I',r,0x30)[0])
    return d
if __name__=='__main__':
    tick=None; last={}
    for t,a,d in load():
        if t>6.5: break
        if a==0x4bfdb8: n=struct.unpack('<7i',d); print('%.3f block'%t,n)
        elif a==0x4bfdd4:
            for i in range(len(d)//56):
                u=unit(d[i*56:i*56+56]); 
                if u['type']==0: continue
                if last.get(i)!=u:
                    o=last.get(i); print('%.3f  unit %d'%(t,i),u if o is None else {k:(o[k],u[k]) for k in u if u[k]!=o[k]}); last[i]=u
