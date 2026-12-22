from run import *
import pickle
def script(p,pos):w32(0x4b56c4+4*p,pos);w32(0x4b56fc+4*p,1)
work=None
def h():script(1,0x475ad4);script(2,0x475fcc)
last=int(sys.argv[1]) if len(sys.argv)>1 else 4
I=genlog.index(genlog.read('new_game_human'))
starts={1:3471769383,2:2660265330,3:3650452533,4:843515760}   # the value before the burst of the orders in generator_log.tsv
import os,tracecall
OUT=[]
for n in range(1,last+1):
    if n==last and os.environ.get('TR'):tracecall.install(OUT,int(os.environ['TR']))
    work,bad,err=turn('new_game_human',n,work,int(sys.argv[2]) if len(sys.argv)>2 and n==last else 12,starts.get(n),h if n==1 else None)
    for t in TRACE:print('    draw',*t)
    if err:break

if OUT:open('trace.txt','w').write('\n'.join(OUT))
