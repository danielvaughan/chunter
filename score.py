"""score.py: how surprised Chunter is by my writing that it never practised on, in bits a letter (less is better), with the same whole numbers the tape uses.
The kept-back pieces are in two halves, because I chose what to keep in the second Chunter by looking at the first half only."""
import math,os,numpy as np,ref
H=os.path.dirname(os.path.abspath(__file__));D=ref.data();n=len(D["held"])//2;r=ref.load(H+"/chunter.npz")
def score(k):
    ps,ts=D["held"][k],D["held_text"][k];r.reset(1);l=0;S=[0]+[t for p in ps for t in p+[0]]
    for a,b in zip(S,S[1:]):
        q=r.step(a)*r.tau;q=q-q.max();l-=q[b]-math.log(np.exp(q).sum())
    return l/math.log(2)/(sum(map(len,ts))+len(ts))
print("bits a letter")
for name,k in(("the first half",slice(0,n)),("the other half",slice(n,None)),("both",slice(None))):print(f"{name:26} {score(k):9.4f}")
print(f"signs: {sum(x.size for x in(r.C,r.G,r.O)):,}")
