"""tapt.py DIR N MS: SPACE tapped for MS thousandths of a second at a random moment while it's writing. Does it wait, every time?"""
import sys,random
sys.path.insert(0,sys.argv[1])
from sim2 import *
d=sys.argv[1];N=int(sys.argv[2]);ms=float(sys.argv[3]);ok=0
def run(m,s):m.c.trace(m.r[24],65536,0,m.r[25]+int(s*3546900),True,None,None,None,None,None)
for i in range(N):
    rng=random.Random(i);m=Machine(f"{d}/chunter2.tap",sym=f"{d}/chunter2.sym");m.go(["The moon","Percy","I thought"][i%3],100+i,1)
    for k in range(3):m.to("nx2",8)
    run(m,rng.random()*.2);m.t.keys[7]=1;run(m,ms/1000);m.t.keys=[0]*8;run(m,.35)
    h=m.m[m.S["held"]];ok+=h==1
    if h!=1:print("missed",i,"held",h,"tok",m.w("tok"),"full",m.m[m.S["full"]])
print(d,"tapped",N,"times for",ms,"ms: it waited",ok)
