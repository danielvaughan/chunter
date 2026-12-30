"""tapslow.py DIR: SPACE tapped for 60 ms in the middle of the slow pieces (over 0.3 s), where playtest round 2 lost 3 taps. Does it wait?"""
import sys
sys.path.insert(0,sys.argv[1])
from sim2 import *
d=sys.argv[1];ok=n=0
def run(m,s):m.c.trace(m.r[24],65536,0,m.r[25]+int(s*3546900),True,None,None,None,None,None)
for i in range(40):
    st=["The moon","Percy","I thought","Somebody"][i%4];m=Machine(f"{d}/chunter2.tap",sym=f"{d}/chunter2.sym");m.go(st,700+i,1);T=[]
    try:
        for k in range(45):T.append(m.to("picked",8))
    except TimeoutError:pass
    slow=[k for k in range(1,len(T)) if T[k]-T[k-1]>.3*3546900]
    if not slow:continue
    k=slow[0];g=(T[k]-T[k-1])/3546900;m=Machine(f"{d}/chunter2.tap",sym=f"{d}/chunter2.sym");m.go(st,700+i,1)
    for j in range(k):m.to("picked",8)
    run(m,g/2-.03);m.t.keys[7]=1;run(m,.06);m.t.keys=[0]*8;run(m,.5);n+=1;ok+=m.m[m.S["held"]]==1
print(d,"tapped in",n,"slow pieces: it waited",ok)
