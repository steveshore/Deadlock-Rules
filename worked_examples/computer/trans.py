"""Translates the pseudocode of the documentation into Python, statement by statement.
Every line must parse by a strict grammar; what does not parse is listed and must be given by hand in overrides.py."""
import re,os,collections
import mem
P=mem.DOC+'\\pseudocode\\'
rows={}
for l in open(P+'routines.tsv',encoding='utf8'):
    if l.startswith('#'):continue
    c=l.rstrip('\n').split('\t')
    if c[0]=='Address':H=c;continue
    rows[int(c[0],16)]=dict(zip(H,c))
byname={r['Name']:a for a,r in rows.items() if r['Name']}
TYPES={'u8','i8','u16','i16','u32','i32','ptr'}
class Err(Exception):pass
CIT=re.compile(r'\s*;\s*(?:0x[0-9a-f]{6}(?:-0x[0-9a-f]{6})?)(?:\s*,\s*0x[0-9a-f]{6}(?:-0x[0-9a-f]{6})?)*\s*$')
ARG=re.compile(r'\[ebp\+(0x[0-9a-f]+|\d+)\]')
def argcell(a):
    """[(name,type,place)] of the Arguments cell"""
    return [(n,t,p.replace(' ','')) for n,t,p in re.findall(r'(\w+):(\w+)@(\[[a-z0-9+ ]+\]|\w+)',rows[a]['Arguments'])]
def retcell(a):
    m=re.match(r'\s*(\w+)@(\w+)',rows[a]['Returns']); return m.groups() if m else None
TOK=re.compile(r'\s*(0x[0-9a-fA-F]+|\d+|[A-Za-z_]\w*|<<|>>|<=|>=|==|!=|[-+*/%&|^~<>()\[\],=.:?])')
def toks(s):
    out=[];i=0;s=s.rstrip()
    while i<len(s):
        m=TOK.match(s,i)
        if not m:raise Err('bad character %r'%s[i:i+20])
        out.append(m.group(1));i=m.end()
    return out
KW={'and','or','not','signed','unsigned','go','if','else','then','return','mod','when'}
FUNCS={'sx8':'s8','sx16':'s16','zx8':'zx8','zx16':'zx16','trunc8':'zx8','trunc16':'zx16','lower32':'lo32','upper32':'hi32','isin':'isin','isnt':'isnt','absolute':'abs','zx32':'zx32'}
FLAGS=collections.defaultdict(list)
class Expr:
    def __init__(s,t,env):s.t=t;s.i=0;s.env=env
    def pk(s,k=0):return s.t[s.i+k] if s.i+k<len(s.t) else None
    def nx(s):
        x=s.pk();s.i+=1
        if x is None:raise Err('end of line')
        return x
    def ex(s,x):
        if s.nx()!=x:raise Err('expected %r at %d in %s'%(x,s.i,' '.join(s.t)))
    def or_(s):
        a=s.and_()
        while s.pk()=='or':s.nx();a='(%s or %s)'%(a,s.and_())
        return a
    def and_(s):
        a=s.not_()
        while s.pk()=='and':s.nx();a='(%s and %s)'%(a,s.not_())
        return a
    def not_(s):
        if s.pk()=='not':s.nx();return '(not %s)'%s.not_()
        return s.cmp()
    def cmp(s):
        a=s.bor()
        if s.pk() in ('<','>','<=','>=','==','!='):
            o=s.nx();b=s.bor();sg=None
            if s.pk()=='(' and s.pk(1) in('signed','unsigned') :
                sg=s.pk(1);s.i+=2
                while s.nx()!=')':pass
            if o in('==','!='):return '(%seq(%s, %s))'%('' if o=='==' else 'not ',a,b)
            if sg is None:FLAGS[s.env.a].append('no sign: '+' '.join(s.t)[:150])
            f='uz' if sg=='unsigned' else 's32'
            return '(%s(%s) %s %s(%s))'%(f,a,o,f,b)
        return a
    def lev(s,ops,sub):
        a=sub()
        while s.pk() in ops:
            o=s.nx();b=sub()
            if o=='>>':FLAGS[s.env.a].append('shift right: '+' '.join(s.t)[:150])
            if o in('mod','%'):
                un='unsigned' in s.env.cm or re.search(r'\bdiv\b',s.env.cm) is not None
                FLAGS[s.env.a].append('mod: '+' '.join(s.t)[:120]+' # '+s.env.cm+(' U' if un else ' S'));o='U' if un else '%'
            if o=='/':FLAGS[s.env.a].append('div: '+' '.join(s.t)[:120]+' # '+s.env.cm)
            if o=='U':a='umod(%s, %s)'%(a,b);continue
            if o=='/':a='div(%s, %s)'%(a,b)
            elif o=='%':a='mod(%s, %s)'%(a,b)
            elif o in('<<','>>'):a='(%s %s (%s & 31))'%(a,o,b)
            else:a='(%s %s %s)'%(a,o,b)
        return a
    def bor(s):return s.lev(('|',),s.bxor)
    def bxor(s):return s.lev(('^',),s.band)
    def band(s):return s.lev(('&',),s.sh)
    def sh(s):return s.lev(('<<','>>'),s.add)
    def add(s):return s.lev(('+','-'),s.mul)
    def mul(s):return s.lev(('*','/','%','mod'),s.un)
    def un(s):
        if s.pk()=='-':s.nx();return '(-%s)'%s.un()
        if s.pk()=='~':s.nx();return '(~%s)'%s.un()
        return s.post()
    noalias=False
    def alias(s,any=False):
        if s.noalias:return
        # a name of the place, written after it
        while s.pk() and re.match(r'[A-Za-z_]\w*$' if any else r'[a-z_]\w*$',s.pk()) and s.pk() not in KW:
            FLAGS[s.env.a].append('alias: '+s.nx())
        if s.pk()=='(' and re.match(r'[A-Za-z]\w*$',s.pk(1) or '') and s.pk(1) not in KW:
            j=1
            while s.pk(j) and re.match(r'[A-Za-z]\w*$',s.pk(j)):j+=1
            if s.pk(j)==')':FLAGS[s.env.a].append('alias: ('+' '.join(s.t[s.i+1:s.i+j])+')');s.i+=j+1
    def top(s):
        a=s.or_()
        if s.pk() in('if','when') or (s.pk()==',' and s.pk(1) in('if','when')):
            if s.pk()==',':s.nx()
            s.nx();c=s.or_()
            if s.pk()==',':s.nx()
            if s.pk()=='(':raise Err('condition')
            s.ex('else');b=s.top();return '(%s if %s else %s)'%(a,c,b)
        if s.pk()=='?':
            s.nx();b=s.top();s.ex(':');c=s.top();return '(%s if %s else %s)'%(b,a,c)
        return a
    def post(s):
        a=s.post1();s.alias(bool(re.match(r'0x|\d',a)));return a
    def post1(s):
        x=s.nx();env=s.env
        if x=='(':
            if s.pk() in TYPES and s.pk(2)=='=':
                t=s.nx();n=s.nx();s.nx();e=s.or_();s.ex(')');env.vt[n]=t;env.vars.add(n)
                if n in env.mems:raise Err('assignment inside')
                return '(v_%s := %s)'%(n,env.cast(t,e))
            a=s.top();s.ex(')');return a
        if re.match(r'0x[0-9a-f]{6}$',x) and s.pk()=='(' and int(x,16) in rows and 0x401000<=int(x,16)<0x466000:return 'C(%s%s)'%(x,''.join(', '+z for z in s.args()))
        if re.match(r'0x|\d',x):return x if x.startswith('0x') else str(int(x))
        if x in TYPES and s.pk()=='[':
            s.nx();a=s.or_();s.ex(']');s.alias();return '%s(%s)'%('u32' if x=='ptr' else x,a)
        if x=='argument':
            n=int(s.nx());s.alias();return env.arg(n)
        if x in TYPES and s.pk()=='argument':
            s.nx();n=int(s.nx());s.alias();return env.cast(x,env.arg(n))
        if x in TYPES and re.match(r'local_0x',s.pk() or ''):return env.cast(x,env.read(s.nx()))
        if x in('min','max') and s.pk()=='(':return x+'('+', '.join('s32(%s)'%z for z in s.args())+')'
        if x=='address' and s.pk()=='of':
            s.nx();t=None
            if s.pk() in TYPES:t=s.nx()
            n=s.nx()
            if n=='argument':a=env.argaddr(int(s.nx()))
            else:a=env.addr(n,t)
            if t and n in env.arrays:   # a declaration at its first use: name[N] at [ebp - 0x..]
                while s.pk() in('[',) :
                    while s.nx()!=']':pass
                if s.pk()=='at':
                    s.nx();s.ex('[')
                    while s.nx()!=']':pass
                return a
            if s.pk()=='[':
                if n not in env.arrays:raise Err('address of element')
                s.nx();i=s.or_();s.ex(']');a='(%s + %d * %s)'%(a,env.arrays[n][1],i)
            return a
        if x=='call' or re.match(r'[A-Z]\w+$',x):
            if x=='call' and s.pk()=='through':
                s.noalias=True;s.nx();p=s.post1();s.noalias=False;return 'CI(%s%s)'%(p,''.join(', '+z for z in s.args()))
            if x=='call' and s.pk() in TYPES:
                p=s.post1();return 'CI(%s%s)'%(p,''.join(', '+z for z in s.args()))
            if x=='call':ad=s.nx();nm=None
            else:
                nm=x;ad=None
                if s.pk() and s.pk().startswith('0x'):ad=s.nx()
            if s.pk()!='(':raise Err('name without call '+x)
            a=int(ad,16) if ad else byname.get(nm)
            if a is None:raise Err('unknown routine '+str(nm))
            if nm and a in rows and rows[a]['Name'] and nm!=rows[a]['Name']:raise Err('name and address differ '+nm)
            return 'C(0x%x%s)'%(a,''.join(', '+z for z in s.args()))
        if x in FUNCS and s.pk()=='(':return '%s(%s)'%(FUNCS[x],', '.join(s.args()))
        if x=='ebp':return 'ebp'
        if x=='true':return '1'
        if re.match(r'[a-z_]\w*$',x):
            if s.pk()=='[':
                if x not in env.arrays:raise Err('array without place: '+x)
                s.nx();i=s.or_();s.ex(']');t,w,_=env.arrays[x]
                return '%s(%s + %d * %s)'%('u32' if t=='ptr' else t,env.addr(x),w,i)
            return env.read(x)
        raise Err('cannot read %r in %s'%(x,' '.join(s.t)))
    def args(s):
        s.ex('(');r=[]
        if s.pk()==')':s.nx();return r
        while True:
            r.append(s.top());x=s.nx()
            if x==')':return r
            if x!=',':raise Err('argument list at %r in %s'%(x,' '.join(s.t)))
W={'u8':1,'i8':1,'u16':2,'i16':2,'u32':4,'i32':4,'ptr':4}
T=r'(u8|i8|u16|i16|u32|i32|ptr)'
PLACED=[]
def topcomma(t):
    d=0
    for ch in t:
        if ch in'([':d+=1
        elif ch in')]':d-=1
        elif ch==',' and d==0:return True
    return False
class Env:
    def __init__(s,a,src,ov):
        s.a=a;s.vt={};s.arrays={};s.size={};s.mems={};s.extra=0;s.vars=set();s.undeclared=set();s.ma=frozenset()
        s.argt=argcell(a);m=re.search(r'(?:add|sub) esp, (-?(?:0x[0-9a-f]+|\d+))',src);s.base=abs(int(m.group(1),0)) if m else 0
        if s.base>0x7fffffff:s.base=0x100000000-s.base
        s.usesarg=set();s.cm=''
        for m in re.finditer(r'\b'+T+r' (\w+)\[(0x[0-9a-f]+|\d+)\](?:\[(\d+)\])?(?:(?: at|,| =)? \[ebp ?- ?(0x[0-9a-f]+|\d+)\])?',src):
            t,n,c,c2,at=m.groups();cnt=int(c,0)*int(c2 or 1)
            if n in s.arrays and (s.arrays[n][2] is not None or at is None):continue
            s.arrays[n]=(t,W[t],int(at,0) if at else None);s.size[n]=cnt*W[t]
        for m in re.finditer(r'address of (?:'+T+r' )?([a-z_]\w*)',src):   # 'shares lies at [ebp - 0x34]' in a comment
            n=m.group(2)
            if n in s.arrays and s.arrays[n][2] is None:
                q=re.search(r'\b%s\b(?:\[[\w.]+\])*(?: \([^()]*\))?(?: is| lies| =|:|,)?(?: at| in| is)?(?: the)?(?: local)? ?\(?(?:\[ebp ?- ?(0x[0-9a-f]+|\d+)\]|local_(0x[0-9a-f]+))'%n,src)
                if q:s.arrays[n]=(s.arrays[n][0],s.arrays[n][1],int(q.group(1) or q.group(2),0));PLACED.append((s.a,n,s.arrays[n][2]))
        for n,(t,cnt,at) in ov.get('arrays',{}).items():s.arrays[n]=(t,W[t],at);s.size[n]=cnt*W[t]
        for n,t in ov.get('types',{}).items():s.vt[n]=t
        for m in re.finditer(r'address of (?:'+T+r' )?([a-z_]\w*)',src):
            n=m.group(2)
            if n in('price','cost') and n not in s.arrays:s.arrays[n]=('i32',4,None);s.size[n]=56   # only a comment says: 13 32-bit numbers
            if n=='unit_on_stack':s.arrays[n]=('u8',1,0x70);s.size[n]=0x60
            if n in('unit_image','template') and n not in s.arrays:s.arrays[n]=('u8',1,None);s.size[n]=0x80
            if n not in s.arrays and n!='argument':s.mems[n]=None
    def cast(s,t,e):return {'u8':'zx8','i8':'s8','u16':'zx16','i16':'s16','u32':'uz','ptr':'uz','i32':'s32'}[t]+'(%s)'%e
    def arg(s,n):s.usesarg.add(n);return 'a%d'%n if n not in s.ma else 'u32(ebp + %d)'%(4+4*n)
    def argaddr(s,n):
        if n not in s.ma:s.ma=s.ma|{n};raise Err('RETRY')
        return '(ebp + %d)'%(4+4*n)
    def argno(s,n):
        for an,t,pl in s.argt:
            if an==n:
                m=ARG.match(pl);return ((int(m.group(1),0)-4)//4,t) if m else (None,t)
    loose=frozenset()
    def place(s,n):
        if n in s.arrays:
            t,w,at=s.arrays[n]
            if at is None:s.extra+=(s.size[n]+3)&~3;at=s.base+s.extra+16;s.arrays[n]=(t,w,at)
            return at
        if s.mems.get(n) is None:s.extra+=4;s.mems[n]=s.base+s.extra+16
        return s.mems[n]
    def addr(s,n,t=None):
        if t:s.vt[n]=t
        m=re.match(r'local_(0x[0-9a-f]+)$',n)
        if m:return '(ebp - %s)'%m.group(1)
        if n not in s.arrays and n not in s.mems:raise Err('RETRYMEM '+n)
        fixed=n in s.arrays and s.arrays[n][2] is not None and n not in s.loose
        if not fixed:s.loose=s.loose|{n}
        return '(%s - 0x%x)'%('ebp' if fixed else 'XP[0]',s.place(n))
    def read(s,n):
        m=re.match(r'local_(0x[0-9a-f]+)$',n)
        if m:return 'u32(ebp - %s)'%m.group(1)
        if n in s.arrays:return s.addr(n)
        if n in s.mems:
            t=s.vt.get(n,'i32');return '%s(%s)'%('u32' if t=='ptr' else t,s.addr(n))
        if n not in s.vt:
            z=s.argno(n)
            if z:return s.arg(z[0]) if z[0] else 'r_'+n
            s.undeclared.add(n)
        s.vars.add(n);return 'v_'+n
    def write(s,n,e,t=None):
        if t:s.vt[n]=t
        m=re.match(r'local_(0x[0-9a-f]+)$',n)
        if m:return 'w32(ebp - %s, %s)'%(m.group(1),e)
        t=s.vt.get(n)
        if n in s.mems:t=t or 'i32';return 'w%d(%s, %s)'%(W[t]*8,s.addr(n),e)
        if t is None:
            z=s.argno(n)
            if z:return (s.arg(z[0]) if z[0] else 'r_'+n)+' = '+s.cast(z[1],e)
            raise Err('assignment to undeclared '+n)
        s.vars.add(n);return 'v_%s = %s'%(n,s.cast(t,e))
def trans_ret(a):return retcell(a)
def strip(l):
    l=CIT.sub('',l);cm='';m=re.search(r'\s*#(.*)$',l)
    if m:cm=m.group(1);l=l[:m.start()]
    if re.match(r'\s*//',l):cm=l;l=''
    return l.rstrip(),cm
def body(a):
    t=open(P+rows[a]['File'].replace('/','\\'),encoding='utf8').read().split('## Pseudocode')[1]
    return re.search(r'```\w*\n(.*?)\n```',t,re.S).group(1)
def norm(s):
    s=re.sub(r'>> (\w+) \((?:16-bit, )?signed[^()]*\)',r'>> \1',s)
    s=re.sub(r'\((signed|unsigned)(?: idiv| div)?[,;][^()]*\)',r'(\1)',s)
    s=re.sub(r'(mod|%) (\d+), unsigned\)',r'\1 \2)',s)
    s=re.sub(r'(sx8\([^()]*\)) is not 4, 5 or 3',r'isnt(\1, 4, 5, 3)',s);s=re.sub(r'(sx8\([^()]*\)) is 4, 5 or 3',r'isin(\1, 4, 5, 3)',s);s=re.sub(r'(\S+) is 7, 8 or 9',r'isin(\1, 7, 8, 9)',s)
    s=re.sub(r'''(0x[0-9a-f]+) ("[^"]*"|'[^']*')''',r'\1',s)
    if re.match(r'(push|pop) [^;]*$',s):return ''
    return s
def lines(a,subst=()):
    """[[indent,text,comment,number]] with continuation lines joined"""
    out=[];src=body(a)
    for x,y in subst:
        if x not in src:raise Err('override text not found: '+x)
        src=src.replace(x,y)
    depth=0
    for k,l in enumerate(src.split('\n')):
        t,c=strip(l);s=norm(t.strip());ind=len(t)-len(t.lstrip())
        if s=='}':depth-=1
        if not s or s in('{','}'):
            if s=='{':depth+=1
            continue
        ind+=100*depth
        if re.match(r'end( (if|while|switch|loop))?$',s):out.append([ind,'end','',k]);continue
        if out and (re.match(r'(and|or)\b',s) or out[-1][1].count('(')>out[-1][1].count(')')):out[-1][1]+=' '+s;out[-1][2]+=' '+c;continue
        out.append([ind,s,c,k])
    return out,src
# statements: ('s',py) ('if',cond,body,else) ('while',cond,body,postfirst) ('goto',L) ('label',L) ('switch',val,[(vals|None,body)]) ('break',) ('continue',) ('ret',e)
class Parser:
    def __init__(s,a,ov):
        s.a=a;s.L,s.src=lines(a,ov.get('subst',()));s.env=Env(a,s.src,ov);s.errs=[];s.i=0
    def ex(s,t):
        e=Expr(toks(t),s.env);r=e.top()
        if e.pk() is not None:raise Err('left over %r in %s'%(' '.join(e.t[e.i:]),t))
        return r
    def simple(s,t,c):
        env=s.env
        if t in('break','continue'):FLAGS[s.a].append(t+': # '+c)
        if t in('break','continue'):return [(t,)]
        if re.match(r'leave (the|this) (\w+ )?loop$',t):FLAGS[s.a].append('leave: '+t+' # '+c);return [('break',)]
        m=re.match(r'(?:go to|goto) (\w+)$',t)
        if m:return [('goto',m.group(1))]
        if re.match(r'frame\b',t):
            if re.search(r'\bret\b',t):
                for z in re.findall(r'(?:^|; )(?!frame|pop|mov|ret|push|leave|add|sub|lea)(\w+)',t):FLAGS[s.a].append('frame? '+z)
                m=next((q for q in re.finditer(r'returns (\w+)\b',t+' '+c) if q.group(1) in env.vt),None)
                if m and trans_ret(s.a):return [('ret',s.ex(m.group(1)))]
                if trans_ret(s.a) and (not s.i-2>=0 or not s.L[s.i-2][1].startswith('return')):FLAGS[s.a].append('frame return: '+t[:40]+' # '+c+' # '+rows[s.a]['Returns'][:90])
                return [('ret',None)]
            if 'push ebp' in t or 'add esp' in t or t.startswith('frame push'):return []
            raise Err('frame line')
        if t=='return':return [('ret',None)]
        m=re.match(r'return (.*)$',t)
        if m:return [('ret',s.ex(m.group(1)))]
        m=re.match(r'python (.*)$',t)
        if m:return [('s',m.group(1))]
        if t=='nothing':return []
        m=re.match(r'(.*?) \+= (.*)$',t)
        if m:t='%s = %s + %s'%(m.group(1),m.group(1),m.group(2))
        m=re.match(T+r' (\w+) = (.*)$',t)
        if m:
            ty,n,e=m.groups();e=s.ex(e);return [('s',env.write(n,e,ty))]
        m=re.match(T+r' (\w+)$',t)
        if m:env.vt[m.group(2)]=m.group(1);return []
        if re.match(T+r' \w+\[[^]]*\](?:\[\d+\])?(?:,? at \[ebp ?- ?0x[0-9a-f]+\])?$',t):return []
        d=0
        for k,ch in enumerate(t):
            if ch in'([':d+=1
            elif ch in')]':d-=1
            elif ch=='=' and d==0 and t[k-1]==' ' and t[k+1:k+2]==' ':
                lhs,rhs=t[:k].strip(),t[k+1:].strip();break
        else:
            e=Expr(toks(t),env);x=e.pk()
            if x=='call' or re.match(r'[A-Z]|0x',x or ''):
                r=e.post()
                if e.pk() is not None:raise Err('left over in call '+t)
                return [('s',r)]
            raise Err('statement: '+t)
        r=s.ex(rhs)
        m=re.match(r'(\w+)$',lhs)
        if m:return [('s',env.write(lhs,r))]
        m=re.match(r'argument (\d+)(?: \w+)?$',lhs)
        if m:
            n=int(m.group(1))
            if n in env.ma:return [('s','w32(ebp + %d, %s)'%(4+4*n,r))]
            env.usesarg.add(n);ty='i32'
            for an,t_,pl in env.argt:
                if env.argno(an)[0]==n:ty=t_
            return [('s','a%d = %s'%(n,env.cast(ty if ty in W else 'i32',r)))]
        e=Expr(toks(lhs),env);x=e.nx()
        if x in TYPES and e.pk()=='[':
            e.nx();ad=e.or_();e.ex(']');e.alias()
            if e.pk() is not None:raise Err('left side '+lhs)
            return [('s','w%d(%s, %s)'%(W[x]*8,ad,r))]
        if x in env.arrays and e.pk()=='[':
            e.nx();ix=e.or_();e.ex(']');w=env.arrays[x][1]
            return [('s','w%d(%s + %d * %s, %s)'%(w*8,env.addr(x),w,ix,r))]
        raise Err('left side '+lhs)
    def block(s,ind):
        """statements with indent >= ind"""
        out=[]
        while s.i<len(s.L):
            k,t,c,n=s.L[s.i]
            if k<ind:break
            if t=='end':s.i+=1;continue
            if re.match(r'(else|case|default)\b',t):break
            out+=s.stmt(k,t,c,n)
        return out
    def sub(s,k):
        if s.i<len(s.L) and s.L[s.i][0]>k:return s.block(k+1)
        return []
    def skipend(s,k):
        if s.i<len(s.L) and s.L[s.i][1]=='end' and s.L[s.i][0]==k:s.i+=1
    def stmt(s,k,t,c,n):
        s.i+=1;s.env.cm=c
        d=0
        for j,ch in enumerate(t):
            if ch in'([':d+=1
            elif ch in')]':d-=1
            elif ch==';' and d==0 and not t.startswith('frame') and ': frame' not in t and not t.startswith(('switch','case','default')):
                s.i-=1;s.L[s.i]=[k,t[j+1:].strip(),c,n];s.L.insert(s.i,[k,t[:j].strip(),c,n]);t=t[:j].strip();s.i+=1;break
        try:
            m=re.match(r'([a-z_]\w*):(?: (.*))?$',t)
            if m and m.group(1) not in('case','default','else'):
                r=[('label',m.group(1))]
                if m.group(2):s.i-=1;s.L[s.i]=[k,m.group(2),c,n];r+=s.stmt(*s.L[s.i])
                return r
            m=re.match(r'if (.*)$',t)
            if m:
                cond=m.group(1);d=0;cut=None
                for j,ch in enumerate(cond):
                    if ch in'([':d+=1
                    elif ch in')]':d-=1
                    elif ch==',' and d==0:cut=j;break
                rest=None
                if cut is not None:rest=cond[cut+1:].strip();cond=cond[:cut]
                ce='ERR'
                try:ce=s.ex(cond)
                except Err as e:
                    if str(e).startswith('RETRY'):raise
                    s.err(n,t,e)
                if rest is not None:
                    m3=re.match(r'(.*?),? else (.*)$',rest)
                    if m3 and '?' not in rest and ' if ' not in rest:return [('if',ce,s.simple(m3.group(1),c),s.simple(m3.group(2),c))]
                    return [('if',ce,s.simple(rest,c),[])]
                th=s.sub(k);el=s.elsepart(k);s.skipend(k)
                if not th:FLAGS[s.a].append('empty if: '+t)
                return [('if',ce,th,el)]
            m=re.match(r'while (.*)$',t)
            if m:
                ce='ERR'
                try:ce=s.ex(m.group(1))
                except Err as e:
                    if str(e).startswith('RETRY'):raise
                    s.err(n,t,e)
                b=s.sub(k);s.skipend(k)
                post=re.search(r'first pass always runs|tested after the body|test at the (loop )?end|tested after (each|the) pass|tested at the bottom',c) is not None
                if not post and 'end of' in c:FLAGS[s.a].append('loop test? '+t[:60]+' # '+c)
                if not b:FLAGS[s.a].append('empty loop: '+t)
                if 'continue goes to the step at the end' in c:
                    L='step_%d'%n
                    def rep(z):
                        o=[]
                        for q in z:
                            if q[0]=='continue':q=('goto',L)
                            elif q[0]=='if':q=('if',q[1],rep(q[2]),rep(q[3]))
                            elif q[0]=='switch':q=('switch',q[1],[(v,rep(y)) for v,y in q[2]])
                            o.append(q)
                        return o
                    b=rep(b[:-1])+[('label',L),b[-1]]
                if 'python' not in t and ce!='ERR':
                    s.loopconds=getattr(s,'loopconds',[]);s.loopconds.append(m.group(1))
                return [('while',ce,b,post)]
            m=re.match(r'switch (.*)$',t)
            if m:
                v=re.split(r' through ',m.group(1))[0];ve=s.ex(v);cases=[]
                while s.i<len(s.L) and re.match(r'(case\b|default\b|end$)',s.L[s.i][1]) and s.L[s.i][0]>=k:
                    k2,t2,c2,n2=s.L[s.i]
                    if t2=='end':s.i+=1;break
                    t2=re.sub(r'^case family ([\d, or]+?)(?: \([^:]*\))?:',lambda z:'case '+', '.join(re.findall(r'\d+',z.group(1)))+':',t2)
                    m=re.match(r'(?:case ([-0-9a-fx, to]+)|default)(?: \([^:]*\))?:\s*(.*)$',t2)
                    if not m:s.err(n2,t2,'case');s.i+=1;continue
                    vals=None
                    if m.group(1):
                        vals=[]
                        for z in re.split(r',\s*',m.group(1)):
                            r=re.match(r'(\S+) to (\S+)$',z.strip())
                            if r:vals+=range(int(r.group(1),0),int(r.group(2),0)+1)
                            else:vals.append(int(z,0))
                        mm=re.search(r'above (\d+) .*takes? (?:the )?case (\d+)',t)
                        if mm and int(mm.group(2)) in vals:vals.append(None)
                    if m.group(2):
                        ki=k2+1
                        if m.group(2).startswith('if ') and not topcomma(m.group(2)):
                            j=s.i+1
                            while j<len(s.L) and s.L[j][0]>k2 and not re.match(r'(else|end)\b',s.L[j][1]):j+=1
                            if j<len(s.L) and s.L[j][0]>k2:ki=s.L[j][0]
                        s.L[s.i]=[ki,m.group(2),c2,n2]
                    else:s.i+=1
                    cases.append((vals,s.block(k2+1)))
                def hb(z):
                    return any(q[0]=='break' or q[0]=='if' and (hb(q[2]) or hb(q[3])) for q in z)
                def ends(z):
                    return bool(z) and (z[-1][0] in('break','goto','ret','continue') or z[-1][0]=='if' and ends(z[-1][2]) and ends(z[-1][3]))
                if not any(hb(y) for _,y in cases):cases=[(v,y+[('break',)]) for v,y in cases]
                else:
                    for v,y in cases[:-1]:
                        if not ends(y):FLAGS[s.a].append('case falls through: %r'%(v,))
                FLAGS[s.a].append('switch: '+t+' # '+c+' '+str([x[0] for x in cases]))
                return [('switch',ve,cases)]
            return s.simple(t,c)
        except Err as e:
            if str(e).startswith('RETRY'):raise
            s.err(n,t,e);return []
    def elsepart(s,k):
        if s.i<len(s.L) and s.L[s.i][0]==k:
            k_,t,c,n=s.L[s.i];m=re.match(r'else\b:?\s*(.*)$',t)
            if m:
                if not m.group(1):s.i+=1;return s.sub(k)
                s.L[s.i]=[k,m.group(1),c,n]
                return s.stmt(k,m.group(1),c,n)+([] if m.group(1).startswith('if ') else s.sub(k))
        return []
    def err(s,n,t,e):s.errs.append((n,t,str(e)))
def hasgoto(b):
    for x in b:
        if x[0] in('goto','label'):return True
        if x[0]=='if' and (hasgoto(x[2]) or hasgoto(x[3])):return True
        if x[0]=='while' and hasgoto(x[2]):return True
        if x[0]=='switch' and any(hasgoto(y) for _,y in x[2]):return True
    return False
def emit(b,o,d,insw):
    p='    '*d
    if not b:o.append(p+'pass')
    for x in b:
        k=x[0]
        if k=='s':o.append(p+x[1])
        elif k=='ret':o.append(p+('return '+x[1] if x[1] else 'return 0'))
        elif k=='break':o.append(p+'break')
        elif k=='continue':
            if insw:raise Err('continue in switch')
            o.append(p+'continue')
        elif k=='if':
            o.append(p+'if %s:'%x[1]);emit(x[2],o,d+1,insw)
            if x[3]:o.append(p+'else:');emit(x[3],o,d+1,insw)
        elif k=='while':
            if x[3]:
                f='f%d'%len(o);o.append(p+'%s = True'%f);o.append(p+'while %s or %s:'%(f,x[1]));o.append(p+'    %s = False'%f)
            else:o.append(p+'while %s:'%x[1])
            emit(x[2],o,d+1,False)
        elif k=='switch':
            f=len(o);o.append(p+'for _ in (0,):');o.append(p+'    sw%d = s32(%s); ft%d = False'%(f,x[1],f))
            known=tuple(sorted({v for vs,_ in x[2] if vs for v in vs if v is not None}))
            for vs,y in x[2]:
                c='sw%d not in %r'%(f,known) if vs is None else 'sw%d in %r'%(f,tuple(v for v in vs if v is not None))+(' or sw%d not in %r'%(f,known) if None in vs else '')
                o.append(p+'    if ft%d or %s:'%(f,c));o.append(p+'        ft%d = True'%f);emit(y,o,d+2,True)
def lower(b):
    """to blocks with jumps, for routines with go to"""
    code=[];n=[0]
    def new():n[0]+=1;return '.%d'%n[0]
    def go(b,brk,cont):
        for x in b:
            k=x[0]
            if k in('s','ret','label','goto'):code.append(x)
            elif k=='break':code.append(('goto',brk))
            elif k=='continue':code.append(('goto',cont))
            elif k=='if':
                if len(x[2])==1 and x[2][0][0]=='goto' and not x[3]:code.append(('jt',x[1],x[2][0][1]));continue
                e=new();code.append(('jf',x[1],e));go(x[2],brk,cont)
                if x[3]:
                    z=new();code.append(('goto',z));code.append(('label',e));go(x[3],brk,cont);code.append(('label',z))
                else:code.append(('label',e))
            elif k=='while':
                top,tst,end=new(),new(),new()
                if not x[3]:code.append(('goto',tst))
                code.append(('label',top));go(x[2],end,tst);code.append(('label',tst));code.append(('jt',x[1],top));code.append(('label',end))
            elif k=='switch':
                end=new();sv='sw'+end[1:];code.append(('s','%s = s32(%s)'%(sv,x[1])));ls=[new() for _ in x[2]];df=end
                for l,(vs,_) in zip(ls,x[2]):
                    if vs is None or None in vs:df=l
                    if vs:code.append(('jt','%s in %r'%(sv,tuple(v for v in vs if v is not None)),l))
                code.append(('goto',df))
                for l,(vs,y) in zip(ls,x[2]):code.append(('label',l));go(y,end,cont)
                code.append(('label',end))
    go(b,None,None)
    ids={};blocks=[[]]
    for x in code:
        if x[0]=='label':
            if blocks[-1]:blocks.append([])
            if x[1] in ids:raise Err('label twice '+x[1])
            ids[x[1]]=len(blocks)-1
        else:
            blocks[-1].append(x)
            if x[0] in('goto','jt','jf','ret'):blocks.append([])
    o=['    pc = 0','    while True:']
    for i,bk in enumerate(blocks):
        o.append('        if pc == %d:'%i)
        if not bk:o.append('            pc = %d'%(i+1));continue
        for x in bk:
            if x[0]=='s':o.append('            '+x[1])
            elif x[0]=='ret':o.append('            return '+(x[1] or '0'))
            else:
                tgt=ids.get(x[-1])
                if tgt is None:raise Err('no label %s'%x[-1])
                back='; continue' if tgt<=i else ''
                if x[0]=='goto':o.append('            pc = %d%s'%(tgt,back))
                else:
                    o.append('            if %s%s: pc = %d%s'%('not ' if x[0]=='jf' else '',x[1],tgt,back));o.append('            else: pc = %d'%(i+1))
        if bk[-1][0]=='s':o.append('            pc = %d'%(i+1))
    o.append('        if pc >= %d: return 0'%len(blocks))
    return o
def translate(a,ov={}):
    """-> python text, errors, frame size, number of stack arguments, register arguments"""
    ma=frozenset();extra=set()
    while True:
        FLAGS[a]=[];p=Parser(a,ov);p.env.ma=ma
        for n in extra:p.env.mems.setdefault(n,None)
        try:b=p.block(0)
        except Err as e:
            if str(e)=='RETRY':ma=p.env.ma;continue
            if str(e).startswith('RETRYMEM'):extra.add(str(e).split()[1]);continue
            raise
        break
    if p.i<len(p.L):p.errs.append((p.L[p.i][3],p.L[p.i][1],'stopped here'))
    env=p.env;o=[];na=0
    for an,t,pl in env.argt:
        m=ARG.match(pl)
        if m:na=max(na,(int(m.group(1),0)-4)//4)
    if env.usesarg:na=max(na,max(env.usesarg))
    regs=[an for an,t,pl in env.argt if not pl.startswith('[')]
    o.append('def f_%x(ebp%s%s):  # %s'%(a,''.join(', a%d=0'%(i+1) for i in range(na)),''.join(', r_%s=0'%r for r in regs),rows[a]['Name']))
    for x in ov.get('pre',()):o.append('    '+x)
    try:
        if hasgoto(b):o+=lower(b)
        else:emit(b,o,1,False)
    except Err as e:p.errs.append((0,'emit',str(e)))
    u=[v for v in env.undeclared if v not in env.vt]
    if u:p.errs.append((0,'undeclared',' '.join(sorted(u))))
    return '\n'.join(o),p.errs,env.base+env.extra+32,na,regs
