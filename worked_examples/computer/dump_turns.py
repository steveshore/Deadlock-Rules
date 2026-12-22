"""saves the memory before and after every personality turn of the port: dumps/SET_N_slot.bin"""
from run import *
import run as R,os,runpy,pickle,zlib
os.makedirs('dumps',exist_ok=True)
NOW=[None]
def TURN(t,slot):
    a=u32(0x470ad0+t*24);b=(bytes(mem.ram),bytes(mem.heap));n=len(TRACE);C(a,slot)
    pickle.dump(dict(address=a,slot=slot,turn=u32(0x4ed500),game=u32(0x4ed504),before=[zlib.compress(x,1) for x in b],after=[zlib.compress(bytes(x),1) for x in (mem.ram,mem.heap)],draws=len(TRACE)-n,LO=mem.LO,HEAP=mem.HEAP),open('dumps/%d_%02d_%d.pkl'%(u32(0x4ed504),u32(0x4ed500),slot),'wb'))
rt.GLOBALS['TURN']=TURN
which=sys.argv.pop(1)
if which=='late.py':os.environ['CHAIN']='1'
sys.argv=[which]+sys.argv[1:];runpy.run_path(os.path.join(HERE,which),run_name='__main__')
