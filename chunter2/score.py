"""score.py: how surprised each Chunter is by my writing that it never practised on, in bits a letter (less is better), with the same whole numbers the tapes use.
The first half of the kept-back pieces is the one I chose against. The other half I only looked at by itself when I'd stopped, though both together were scored while each model was learning."""
import sys,os,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import ref,ref2
D=ref.data();n=len(D["held"])//2
def first(r,D):
    r.reset(1);l=0;S=[0]+[t for p in D["held"] for t in p+[0]]
    for a,b in zip(S,S[1:]):
        q=r.step(a)*r.tau;q=q-q.max();l-=q[b]-math.log(np.exp(q).sum())
    return l/math.log(2)/(sum(map(len,D["held_text"]))+len(D["held"]))
A=ref.load(H+"/../first-chunter/chunter.npz");B=ref2.load(H+"/chunter2.npz");print("bits a letter              first Chunter  Chunter 2")
for name,k in(("the half I chose against",slice(0,n)),("the other half",slice(n,None)),("both",slice(None))):
    d=dict(D,held=D["held"][k],held_text=D["held_text"][k]);print(f"{name:26} {first(A,d):13.4f}  {ref2.held(B,d)[0]:9.4f}")
kept=sum(int((x!=0).sum()) for x in(B.C,B.G,B.O,B.Q));print(f"signs: the first {sum(x.size for x in(A.C,A.G,A.O)):,}; Chunter 2 {kept:,} that aren't nought, out of {sum(x.size for x in(B.C,B.G,B.O,B.Q)):,}")
rows=len(B.C)+len(B.G)+len(B.O)+len(B.Q);print(f"bytes in Chunter 2: {rows} rows of 50 for the signs, and {B.E.size//2:,} for what the pieces look like: {rows*50+B.E.size//2:,}")
