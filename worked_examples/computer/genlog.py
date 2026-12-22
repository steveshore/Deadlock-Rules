"""The first generator in a log: every value as its index in the one sequence (number of draws from the first value)."""
import mem
A,C=1103515245,12345
def nx(s):return (s*A+C)&0xffffffff
def out(s):return (s>>16)&0x7fff
def read(st):
    L=[l.rstrip('\n').split('\t') for l in open(mem.DOC+'\\tests\\turns\\'+st+'\\generator_log.tsv',encoding='utf8')][2:]
    R=[(float(r[0]),int(r[1]),int(r[2]),int(r[3]),int(r[4]),r[6] if len(r)>6 else '') for r in L if r[2].isdigit()]
    return R
def index(R,limit=3000000):
    """[(seconds, turn, seed, index or None, event)]; a value no draw away from the last starts a new count"""
    o=[];cur=None;n=0
    for t,tu,s,a,b,ev in R:
        if cur is None:cur=s;n=0
        else:
            c=cur;k=0
            while c!=s and k<limit:c=nx(c);k+=1
            if c==s:n+=k;cur=s
            else:o.append((t,tu,s,None,ev));cur=s;n+=10**7;continue
        o.append((t,tu,s,n,ev))
    return o
def seed_at(s,k):
    for _ in range(k):s=nx(s)
    return s
if __name__=='__main__':
    import sys
    I=index(read(sys.argv[1]));a,b=float(sys.argv[2]),float(sys.argv[3]);p=None
    for t,tu,s,n,ev in I:
        if a<=t<=b:
            if p is None or n!=p or ev:print('%.5f'%t,tu,s,n,(n-p) if p is not None and n is not None else '',ev)
            p=n
