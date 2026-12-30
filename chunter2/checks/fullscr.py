"""fullscr.py A B: the whole screen, dots and colours, after every piece, with keys pressed on the way"""
import sys
sys.path.insert(0,sys.argv[1])
from sim2 import *
K={"O":(5,2),"1":(3,1),"2":(3,2)}
P=[("Percy",101,0,{}),("The moon",555,2,{8:"O",12:"1",20:"O",21:"O",30:"2"}),("I thought",3,1,{5:"1",6:"1",15:"O"}),("",12,2,{40:"O"})]
n=bad=0
for start,seed,temp,plan in P:
    M=[Machine(f"{d}/chunter2.tap",sym=f"{d}/chunter2.sym") for d in sys.argv[1:3]]
    for m in M:m.go(start,seed,temp)
    for i in range(60):
        try:
            for m in M:m.to("nx2",8)
        except TimeoutError:break
        n+=1;s=[bytes(m.m.banks[5][0:0x1B00]) for m in M]
        if s[0]!=s[1]:
            d=[k for k in range(0x1B00) if s[0][k]!=s[1][k]];bad+=1;print("DIFFERENT",start,i,len(d),hex(d[0]));break
        if i in plan:
            for m in M:r,b=K[plan[i]];m.t.keys[r]|=b
        for m in M:pass
print("screens",n,"different",bad)
