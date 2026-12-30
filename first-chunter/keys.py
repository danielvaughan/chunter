"""keys.py MODEL.npz: swap, back, wait and carry on, on the Z80, against Python doing the same from the start again."""
import sys,copy,random
from sim import *
from ref import *
R=load(sys.argv[1]);K={"space":(7,1),"1":(3,1),"2":(3,2),"3":(3,4),"o":(5,2),"a":(1,1),"t":(2,16),"enter":(6,1)}
def words(m):n=m.w("txl");return bytes(m.m[m.S["TX"]+i] for i in range(n)).decode() if "TX" in m.S else bytes(m.m[0x7800+i] for i in range(n)).decode()
bad=0;done=0
def tap(m,k,until):
    r,b=K[k];m.t.keys[r]=b;m.to(until);m.t.keys=[0]*8
def check(m,r,what,full=True):
    global bad,done
    done+=1;h=[(m.m[0xBE00+i]^128)-128 for i in range(192)]
    if full and h!=r.h.tolist():print("HEAD'S DIFFERENT",what);bad+=1
def replay(toks,seed):
    r=R;s=r.seed;r.reset(seed)
    for t in toks:r.step(t);r.take(t)
    return r
A,B=map(int,(sys.argv[2] if len(sys.argv)>2 else "0,6").split(","))
for case in range(A,B):
    rng=random.Random(case);m=Machine();st=["Percy","The moon","I thought"][case%3];m.go(st,900+case,1);toks=[0]+tok(enc(st),R.pieces);seq=list(toks);n0=len(toks);log=[]
    m.to("picked");seq.append(m.w("tok"))
    for act in range(14):
        a=rng.choice(["go","go","1","2","space","back"]);log.append(a)
        if a=="go" or seq[-1]==0:
            if seq[-1]==0:break
            m.to("likely");replay(seq,1);check(m,R,log)
        elif a in "123":
            n=m.m[m.S["nalt"]]
            pass
            if int(a)>n:continue
            m.to("nx2")
            alt=m.w(m.S["alts"]+2*(int(a)-1));tap(m,a,"nx1");seq[-1]=alt
            if m.w("tok")!=alt:print("DIDN'T TAKE IT",log);bad+=1
            if alt==0:break
            m.to("likely");replay(seq,1);check(m,R,log)
        elif a=="space":
            m.to("nx2");tap(m,"space","wt1");m.to("keys");m.to("keys");tap(m,"space","carry");m.to("likely");replay(seq,1);check(m,R,log)
        else:
            m.to("nx2");tap(m,"space","wt1");m.to("keys");m.to("keys");k=m.m[m.S["hcount"]]
            if k>1:tap(m,"o","wt1");seq.pop()
            if m.w("tok")!=seq[-1]:print("BACK TO THE WRONG ONE",log);bad+=1
            m.to("keys");m.to("keys");tap(m,"space","carry");m.to("likely");replay(seq,1);check(m,R,log)
        w="".join(R.pieces[t] for t in seq[1:] if t)
        if words(m)!=w:print("WORDS DIFFERENT",log,repr(words(m)),repr(w));bad+=1;break
        m.to("picked");seq.append(m.w("tok"))
    if seq[-1] and case%9==1 or 0:m.to("nx2");tap(m,"space","wt1");m.png("k0.png")
print("looked",done,"times, wrong",bad)
