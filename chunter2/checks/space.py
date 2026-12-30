"""space.py DIR N [ENDONLY]: two faults with SPACE that somebody trying it found, in the simulator.
F-19: SPACE tapped (110 ms, as play.py does) while it's still reading a start. Does it wait once the first piece is out, and is that piece no later?
F-18: SPACE tapped near the end of a go, up to the moment it stops. It may wait or it may end, but it mustn't write on past the end."""
import sys,random
sys.path.insert(0,sys.argv[1])
from sim2 import *
d=sys.argv[1];N=int(sys.argv[2]);S=["The moon","Percy","I thought it was wonderf","we went to the beach and","Somebody","At Christmas"]
def run(m,s):m.c.trace(m.r[24],65536,0,m.r[25]+int(s*3546900),True,None,None,None,None,None)
def M(i):m=Machine(f"{d}/chunter2.tap",sym=f"{d}/chunter2.sym");m.go(S[i%6],300+i,1);return m
H=lambda m,k:m.m[m.S[k]]
def first(m,taps=()):
    t=0;taps=list(taps)
    while H(m,"hcount")==0 and t<30:
        if taps and t>=taps[0]:taps.pop(0);m.t.keys[7]=1;run(m,.11);m.t.keys=[0]*8;t+=.11;continue
        run(m,.01);t+=.01
    return t
w=0;late=[]
if len(sys.argv)<4:
    for i in range(N):
        rng=random.Random(i);t0=first(M(i));k=1+i%3            # one, two or three taps before its first piece
        taps=sorted(rng.uniform(.02,max(.05,t0-.15)) for _ in range(k));m=M(i);t1=first(m,taps);run(m,.4)
        w+=H(m,"held")==1;late.append(t1-t0)
        if H(m,"held")!=1:print("F-19 no wait",i,S[i%6],"taps",[round(x,2) for x in taps],"first",round(t0,2),round(t1,2),"held",H(m,"held"))
    print(d,"F-19:",N,"goes with SPACE tapped while it read: it waited after the first piece",w,"times; first piece later by at most",round(max(late),2),"s, the middle",round(sorted(late)[N//2],2))
bad=0;ends=0
for i in range(N):
    m=M(i);t=0
    while H(m,"held")!=2 and t<60:run(m,.02);t+=.02
    if H(m,"held")!=2:continue
    ends+=1;te=t;u=random.Random(i).uniform(-.3,.3);m=M(i);run(m,max(0,te-u));m.t.keys[7]=1;run(m,.11);m.t.keys=[0]*8;run(m,.6)
    h=H(m,"held")
    if h==0:bad+=1;print("F-18 wrote on",i,"end at",round(te,2),"tap",round(te-u,2))
print(d,"F-18:",ends,"goes that ended, SPACE tapped within 0.3 s of the end, before or after: it wrote on past it",bad,"times")
