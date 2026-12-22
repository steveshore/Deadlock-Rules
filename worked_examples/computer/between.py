"""work memory of the one program run: late game to the orders of 78 (work77.pkl), then the new game's turns 1 to 4 -> between.pkl, for WORK0 of attack.py"""
from run import *
import pickle
def script(p,pos):w32(0x4b56c4+4*p,pos);w32(0x4b56fc+4*p,1)
def h():
    C(0x412dc2);personality();fill(0x4b56fc,0,0x1c);script(1,0x475ad4);script(2,0x475fcc);w32(0x478eb4,20)
starts={1:3471769383,2:2660265330,3:3650452533,4:843515760}
work=pickle.load(open('work77.pkl','rb'))
for a in(0x5749a0,0x574c5c):work.pop(a)   # events and deals: emptied by the new game
for n in range(1,5):
    work,bad,err=turn('new_game_human',n,work,12,starts[n],h if n==1 else None)
pickle.dump(work,open('between.pkl','wb'))
for p in range(7):print(p,'food mark',u32(0x4b58c8+4*p),'power counters',[i16(0x4b5368+12*p+2*s) for s in range(6)])
