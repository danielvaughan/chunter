"""ref2.py: the second Chunter in Python, whole numbers only, in the order the Z80 does it. The tape has to say exactly what this says.
It chooses a drawer, and then a piece out of the drawer. Every sum's one byte and goes round the clock if it's too big."""
import numpy as np,json,re,ref
from ref import data,lexkeys,wordlist,unlist,key,rnd,enc,dec,tok,NOT,SALT
b8=lambda x:((np.asarray(x)+128)&255)-128
class Ref2(ref.Ref):
    """C,G N by k; O V by k; Q drawers by k; E V by M; bc bg bo bq; CT GT 256 long: what a sum comes to; gl; A; drawers: (first piece, how many)"""
    def __init__(s,M):
        s.__dict__.update(M);s.lists=unlist(s.words);s.V=len(s.O);s.n=len(s.C);s.K=len(s.Q)
        s.ACT=np.array([round(h*s.A/63) for h in range(-63,64)])
        s.exp=np.array([[int(255*np.exp(-i*s.tau/T)+.5) for i in range(256)] for T in s.TEMPS])
        s.first=np.array([(p[:1]==" " or not re.match(r"[a-z']",p)) for p in s.pieces]);s.reset(1)
        s.word=[p.lstrip(" ") if re.fullmatch(r" ?[a-z']+",p) else "" for p in s.pieces]
    def step(s,t):
        u=np.concatenate([s.ACT[s.h+63],s.E[t]]);c=s.CT[(s.C@u+s.bc)&255];g=s.GT[(s.G@u+s.bg)&255]
        s.h=s.h+np.round((c-s.h)*g/s.gl).astype(int);s.u=np.concatenate([s.ACT[s.h+63],s.E[t]]);s.zq=b8(s.Q@s.u+s.bq);s.acc=(s.C@u+s.bc,s.G@u+s.bg,s.Q@s.u+s.bq)
    def drawer(s,d):a,n=s.drawers[d];s.zp=b8(s.O[a:a+n]@s.u+s.bo[a:a+n]);return s.zp
    def odds(s,z,temp):return s.exp[temp][z.max()-z].copy()
    def throw(s,p):
        s.seed=rnd(s.seed);return int(np.argmax(np.cumsum(p)>(s.seed*int(p.sum())>>16)))
    def pick(s,temp):
        q=s.odds(s.zq,temp);s.q0=int(q.sum());s.opened=0
        while q.any():
            d=s.throw(q);p=s.odds(s.drawer(d),temp);s.p0=int(p.sum());s.pq=int(q[d]);s.d=d;s.opened+=1;a=s.drawers[d][0]
            while p.any():
                i=s.throw(p);s.pi=int(p[i]);p[i]=0
                if s.ok(a+i):s.p=p;return a+i
            q[d]=0
        s.seed=rnd(s.seed);t=s.seed*s.V>>16;s.d=-1               # nothing it's allowed in any of them: so anything it is allowed, and if there's nothing it can stop the word there
        for go in (0,1):
            for i in range(s.V):
                if s.ok((t+i)%s.V):return (t+i)%s.V
            s.free=True
    def nearly(s,t,n=3):
        """the likeliest others in the same drawer, and how many times in a hundred"""
        if s.d<0:return 0,[]
        a=s.drawers[s.d][0];pc=lambda x:(s.pq*100//s.q0)*(int(x)*100//s.p0)//100;p=s.p.copy();o=[];first=pc(s.pi)
        for _ in range(8):                  # it looks at eight at most, like the first one did
            i=int(np.argmax(p));x=p[i]
            if not x:break
            p[i]=0
            if s.ok(a+i):o.append((a+i,pc(x)))
            if len(o)==n:break
        return first,o
def load(f):
    d=np.load(f,allow_pickle=True);M={k:((d[k].astype(int) if d[k].dtype.kind=="i" else d[k]) if d[k].shape else d[k].item()) for k in d.files};M["pieces"]=list(M["pieces"]);return Ref2(M)
def say(r,start,seed,temp,most=110):
    r.reset(seed);p=[0]+tok(enc(start),r.pieces) if start else [0]
    for t in p:r.step(t);r.take(t)
    r.free=bool(r.w) and not r.has(r.w);o=[];r.said=[]
    while len(o)<most:
        t=r.pick(temp);o.append(t)
        if r.watch:r.said.append(r.nearly(t))
        if t==0:break
        r.take(t);r.step(t)
    return p,o
def held(r,D):
    """held-back score in whole numbers, bits a letter, and how often a sum went round the clock"""
    ix={p:i for i,p in enumerate(r.pieces)};H=[0]+[ix[D["pieces"][t]] for p in D["held"] for t in p+[0]];r.reset(1);l=0;over=[0,0,0];wh=np.zeros(r.V,int);M=0
    for d,(a,n) in enumerate(r.drawers):wh[a:a+n]=d
    lp=lambda z:(z*r.tau-z.max()*r.tau)-np.log(np.exp(z*r.tau-z.max()*r.tau).sum())
    for a,b in zip(H,H[1:]):
        r.step(a);d=wh[b];z=r.drawer(d);l-=lp(r.zq)[d]+lp(z)[b-r.drawers[d][0]]
        for i in range(3):over[i]+=((r.acc[i]>127)|(r.acc[i]<-128)).sum();M=max(M,abs(r.acc[i]).max())
    return l/np.log(2)/(sum(map(len,D["held_text"]))+len(D["held"])),over,M
