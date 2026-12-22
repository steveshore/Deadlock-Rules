"""call tree of one turn's orders: tracecall.py depth N [names to expand]"""
import run,rt,trans,sys
def install(out,maxd=4,only=None,names=None):
    _C=rt.C;d=[0]
    def C(a,*args):
        nm=trans.rows[a]['Name'] if a in trans.rows else hex(a)
        d[0]+=1;show=d[0]<=maxd and (names is None or nm in names)
        i=len(out)
        if show:out.append('')
        try:r=_C(a,*args)
        finally:d[0]-=1
        if show:out[i]='  '*d[0]+'%s(%s) = %s'%(nm,', '.join(str(rt.s32(x)) if abs(rt.s32(x))<70000 else hex(x&0xffffffff) for x in args),rt.s32(r) if abs(rt.s32(r))<70000 else hex(r&0xffffffff))
        return r
    rt.GLOBALS['C']=C;return d
