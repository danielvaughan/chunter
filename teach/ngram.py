"""ngram.py: the thing to beat. A table of which letters follow which, cut down to the same number of bytes as the weights, scored on pieces neither has seen (interpolated Witten-Bell, held-out pieces, bits a letter)."""
import json,math,collections,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","chunter2"));from ref import data
D=data();tr=["\0"+t+"\0" for t in D["train_text"]];te=["\0"+t+"\0" for t in D["held_text"]];A=len(set("".join(tr+te)))
def go(N,bytes_=None):
    C=collections.defaultdict(collections.Counter)
    for t in tr:
        for i in range(1,len(t)):
            for k in range(N+1):
                if i-k>=0:C[t[i-k:i]][t[i]]+=1
    if bytes_:   # 2 bytes an entry (letter, count), 2 a context: keep the contexts seen most, shortest first
        size=0;keep={}
        for c in sorted(C,key=lambda c:(-sum(C[c].values()),len(c))):
            z=2+2*len(C[c]);
            if c and c[1:] not in keep: continue
            if size+z>bytes_:continue
            size+=z;keep[c]=C[c]
        C=keep
    else:size=sum(2+2*len(v) for v in C.values())
    def p(c,x):
        q=1/A if c=="" else p(c[1:],x)
        if c not in C:return q
        v=C[c];n=sum(v.values());t=len(v);return (v[x]+t*q)/(n+t)
    l=n=0
    for t in te:
        for i in range(1,len(t)):l-=math.log2(p(t[max(0,i-N):i],t[i]));n+=1
    return l/n,size
for N in(3,4,5,6,7):print(N,"letters back: %.4f bits a letter, %d bytes"%go(N),"| cut to 80,000: %.4f, %d"%go(N,80000),"| cut to 96,064: %.4f, %d"%go(N,96064),flush=True)
