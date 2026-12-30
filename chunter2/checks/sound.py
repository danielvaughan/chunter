"""sound.py DIR N: does it start quiet, does S turn the hum on and off, and does S leave it writing? (It starts off.) What it writes to the sound chip's channel A volume (register 8, in the simulator's log of writes) is 16 when it hums a note and 0 when it's quiet."""
import sys
sys.path.insert(0,sys.argv[1])
from sim2 import *
d=sys.argv[1];N=int(sys.argv[2]);S=["The moon","Percy","I thought","Somebody","At Christmas","It's only"]
def run(m,s):m.c.trace(m.r[24],65536,0,m.r[25]+int(s*3546900),True,None,None,None,None,None)
def watch(m,s):
    n=len(m.t.out);run(m,s)
    return {v for _,r,v in m.t.out[n:] if r==8} or {"nothing written"}
def tap(m):m.t.keys[1]=2;run(m,.11);m.t.keys=[0]*8
ok=0
for i in range(N):
    m=Machine(f"{d}/chunter2.tap",sym=f"{d}/chunter2.sym");m.go(S[i%6],500+i,1)
    for k in range(2):m.to("nx2",8)
    quiet=watch(m,1.5);h0=m.w("hi")
    tap(m);on=watch(m,1.5);s1=m.m[m.S["snd"]];held1=m.m[m.S["held"]]
    tap(m);run(m,.2);off=watch(m,1.5);s2=m.m[m.S["snd"]];held2=m.m[m.S["held"]];h2=m.w("hi")
    good=quiet<={0,"nothing written"} and 16 in on and s1==1 and s2==0 and 16 not in off and held1==0 and held2==0 and m.m[m.S["full"]]==0 or (m.w("tok")==0)
    ok+=good
    print(i,S[i%6],"quiet at first",quiet,"| after S",sorted(on),"snd",s1,"| after S again",sorted(off),"snd",s2,"| still writing",held1==0 and held2==0,"OK" if good else "WRONG")
print(d,"sound:",N,"goes, right in",ok)
