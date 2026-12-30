"""fx.py A B: after going back with O again and again, is the screen the same as a build that lays the text out from the top every time?"""
import sys
sys.path.insert(0,sys.argv[1])
from sim2 import *
K={"space":(7,1),"o":(5,2)}
def tap(m,k,until):
    r,b=K[k];m.t.keys[r]=b;m.to(until);m.t.keys=[0]*8;m.poke("lastk",[0])
n=bad=0
for start,seed,temp,after in [("The moon",555,1,30),("Percy",101,1,24),("I thought",3,2,40),("At Christmas",7,0,35),("",12,1,28)]:
    M=[Machine(f"{d}/chunter2.tap",sym=f"{d}/chunter2.sym") for d in sys.argv[1:3]]
    for m in M:
        m.go(start,seed,temp)
        for i in range(after):
            try:m.to("nx2",8)
            except TimeoutError:break
        tap(m,"space","wt1");m.to("keys");m.to("keys")
    for j in range(16):
        for m in M:tap(m,"o","wt1");m.to("keys");m.to("keys")
        s=[bytes(m.m.banks[5][0:0x1B00]) for m in M];n+=1
        if s[0]!=s[1]:
            d=[k for k in range(0x1800) if s[0][k]!=s[1][k]];bad+=1;print("DIFFERENT",repr(start),"back",j+1,len(d),"bytes");M[1].png(f"fx-{seed}.png");M[0].png(f"fx0-{seed}.png");break
print("screens",n,"different",bad)
