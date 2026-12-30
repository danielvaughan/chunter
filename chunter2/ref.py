"""ref.py: Chunter in Python, whole numbers only: every sum the Z80 does, in the same order, wrapping round where it would. The tape has to say exactly what this says."""
import numpy as np,json,re
K=5
SALT=292      # chosen by salt.py, so that no rude word squashes down to the same number as a good one
NOT="tits god god's kiss beer dead".split()    # I've used them all, about birds and carols and a pub. By itself it might not mean birds
def data():
    """words/tok768.json: the pieces, and my words cut into them. The words themselves are read back out of the pieces, so they're only kept once"""
    import os
    H=os.path.dirname(os.path.abspath(__file__));f=next(p for p in ("tok768.json",H+"/tok768.json",H+"/../words/tok768.json") if os.path.exists(p));D=json.load(open(f))
    for k in ("train","held"):D[k+"_text"]=[dec("".join(D["pieces"][i] for i in p))[1:] for p in D[k]]
    return D
def lexkeys(D):
    """the words it's allowed: every word I've used, and the bits of one you go through on the way when it's cut longest first"""
    P=D["pieces"];L=lambda p:re.fullmatch(r"[a-z']+",p.lstrip(" ")) is not None and p!=" ";S=set()
    for t in D["train"]:
        w="";go=[]
        for i in t+[0]:
            p=P[i]
            if p[:1]==" " or not re.match(r"[a-z']",p):
                if w and w not in NOT:S.update(go+[w+"$"])
                go=[]
                w=p.lstrip(" ") if L(p) else ""
            else:w+=p
            if w:go.append(w)
    return S
def key(s):
    """a word down to 23 bits: which of 256 lists it's on, and 15 bits to know it by"""
    a=SALT;b=0
    for c in s.encode():a=(a*33+c)&65535;b=((b<<1|b>>7)&255)^c
    return b^a>>8,a&32767
def wordlist(S):
    """256 lists. Each one's how many, and then two bytes each; the top bit says it's a whole word"""
    L=[{} for _ in range(256)]
    for w in S:
        if w[-1:]!="$":
            b,k=key(w);L[b][k]=L[b].get(k,0)|(w+"$" in S)
    return b"".join(bytes([len(l)])+b"".join((k|f<<15).to_bytes(2,"little") for k,f in sorted(l.items())) for l in L)
def unlist(d):
    L=[];i=0
    for _ in range(256):
        n=d[i];L.append({(v:=d[i+1+2*j]|d[i+2+2*j]<<8)&32767:v>>15 for j in range(n)});i+=1+2*n
    return L
def rnd(x):
    x^=x<<7&65535;x^=x>>9;x^=x<<8&65535;return x&65535
ACT=np.array([round(h*25/63) for h in range(-63,64)])
s16=lambda x:((np.asarray(x)+32768)&65535)-32768
class Ref:
    watch=False
    """M: C,G (n by k), O (V by k), each -1 0 1; bc bg bo whole numbers; E V by m, -7 to 7; tau; pieces"""
    TEMPS=(.4,.6,.85)
    def __init__(s,M):
        s.__dict__.update(M);s.lists=unlist(s.words);s.V=len(s.O);s.n=len(s.C);s.TOP=65535//s.V;s.S=int(s.dshift)
        s.exp=[[int(s.TOP*np.exp(-(i<<s.S)*s.tau/T)+.5) if i<255 else 0 for i in range(256)] for T in s.TEMPS];s.exp=np.array(s.exp)
        s.first=np.array([(p[:1]==" " or not re.match(r"[a-z']",p)) for p in s.pieces]);s.reset(1)
        s.word=[p.lstrip(" ") if re.fullmatch(r" ?[a-z']+",p) else "" for p in s.pieces]
    def reset(s,seed):s.h=np.zeros(s.n,int);s.seed=seed;s.w="";s.free=False
    def step(s,t):
        a=ACT[s.h+63];u=np.concatenate([a,s.E[t]*3]);C=s16(s.C@u+s.bc);G=s16(s.G@u+s.bg)
        c=np.clip(C>>s.sc,-63,63);g=np.clip((G>>s.sg)+32,0,64);s.h=s.h+((c-s.h)*g>>6);s.x=s.E[t]*3
        s.z=s16(s.O @ np.concatenate([ACT[s.h+63],s.x])+s.bo);return s.z
    def ok(s,t):
        """may it say this next?"""
        if s.first[t]:
            if s.w and not s.free and not s.has(s.w+"$"):return False
            return not s.word[t] or s.has(s.word[t])
        return s.has(s.w+s.pieces[t])
    def has(s,k):
        whole=k[-1]=="$";b,v=key(k.rstrip("$"));f=s.lists[b].get(v);return f is not None and (not whole or f==1)
    def take(s,t):
        """keep count of the word it's in the middle of"""
        if s.first[t]:s.w=s.word[t];s.free=False
        else:s.w+=s.pieces[t]
    def pick(s,temp):
        d=s.z.max()-s.z;p=s.exp[temp][np.minimum(d>>s.S,255)].copy();s.p0=p.copy()
        s.p=p;stuck=False
        while 1:
            tot=int(p.sum())
            if tot==0:s.free=stuck;stuck=True;p=s.p=np.ones_like(p);continue   # nothing it's allowed, so anything that is allowed's as good as anything else. Still nothing? Then it can stop the word there
            s.seed=rnd(s.seed);th=s.seed*tot>>16;t=int(np.argmax(np.cumsum(p)>th))
            if s.ok(t):
                if stuck:p[:]=0
                return t
            p[t]=0
    def nearly(s,t,n=3):
        """what it nearly said: the likeliest others that it's allowed, and how many in a hundred (the lot's counted before anything's turned down)"""
        p=s.p;stuck=not p.any();p[t]=0;o=[];T=int(s.p0.sum());pc=lambda i:int(s.p0[i])*100//T
        for _ in range(8):
            i=int(np.argmax(p))
            if not p[i]:break
            p[i]=0
            if s.ok(i):o.append((i,pc(i)))
            if len(o)==n:break
        return pc(t),o
def load(f):
    d=np.load(f,allow_pickle=True);M={k:((d[k].astype(int) if d[k].dtype.kind=="i" else d[k]) if d[k].shape else d[k].item()) for k in d.files};M["pieces"]=list(M["pieces"]);return Ref(M)
def enc(t):
    t=" "+t.strip();t=re.sub(r"(?<![A-Za-z'])i(?![A-Za-z])","I",t);t=t[:1]+t[1:2].upper()+t[2:];return re.sub(r"( ?)([A-Z])",lambda m:"^"+m[1]+m[2].lower(),t)
def dec(t):return re.sub(r"\^( ?)(.)",lambda m:m[1]+m[2].upper(),t).replace("^","")
def tok(t,P):
    ix={p:i for i,p in enumerate(P)};ML=max(map(len,P));o=[];i=0
    while i<len(t):
        for l in range(min(ML,len(t)-i),0,-1):
            if t[i:i+l] in ix:o.append(ix[t[i:i+l]]);i+=l;break
        else:i+=1
    return o
def say(r,start,seed,temp,most=110):
    """a whole go: (the pieces of the start, the pieces it said)"""
    r.reset(seed);p=[0]+tok(enc(start),r.pieces) if start else [0]
    for t in p:r.step(t);r.take(t)
    r.free=bool(r.w) and not r.has(r.w);o=[]
    while len(o)<most:
        t=r.pick(temp);o.append(t);r.said=getattr(r,'said',[]);r.said.append(r.nearly(t)) if r.watch else None
        if t==0:break
        r.take(t);r.step(t)
    return p,o
