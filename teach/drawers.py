"""drawers.py K MAXSIZE OUT.json: sort the pieces into drawers, by what the teachers think goes in the same sort of place"""
import torch,json,sys,re,numpy as np
from train import teachers,D,V,dev
K,MX=int(sys.argv[1]),int(sys.argv[2]);P=D["pieces"];T=teachers()
f=torch.cat([torch.nn.functional.normalize(t.e.weight,dim=1) for t in T],1)/len(T)**.5
fr=torch.bincount(torch.tensor([t for p in D["train"] for t in p+[0]],device=dev),minlength=V).float();first=torch.tensor([p[:1]==" " or not re.match(r"[a-z']",p) for p in P],device=dev)
f=torch.cat([f,first[:,None]*float(sys.argv[4] if len(sys.argv)>4 else .5)],1).detach();w=fr.clamp(1)**.5
best=None
for seed in range(8):
    torch.manual_seed(seed);c=[int(torch.multinomial(w,1))]
    for _ in range(K-1):d=torch.cdist(f,f[c]).min(1).values**2*w;c.append(int(torch.multinomial(d,1)))
    c=f[c].clone()
    for it in range(40):
        d=torch.cdist(f,c)**2;a=torch.full((V,),-1,device=dev);n=[0]*K
        gap=d.topk(2,1,largest=False).values;order=(gap[:,1]-gap[:,0]).argsort(descending=True).tolist();dl=d.argsort(1).tolist()
        for i in order:
            for g in dl[i]:
                if n[g]<MX:a[i]=g;n[g]+=1;break
        for g in range(K):
            if n[g]:q=a==g;c[g]=(f[q]*w[q,None]).sum(0)/w[q].sum()
    s=(((f-c[a])**2).sum(1)*w).sum().item()
    if best is None or s<best[0]:best=(s,a.clone())
a=best[1].tolist();G=[[i for i in range(V) if a[i]==g] for g in range(K)];G=[sorted(g,key=lambda i:-fr[i].item()) for g in G if g];G.sort(key=lambda g:-sum(fr[i].item() for i in g))
json.dump(G,open(sys.argv[3],"w"));n=sum(fr).item();print("drawers",len(G),"sizes",[len(g) for g in G],"rows opened on average",round(sum(len(g)*fr[g].sum().item() for g in G)/n,1))
for g in G:print(round(fr[g].sum().item()/n,3)," ".join(repr(P[i])[1:-1].replace(" ","_") for i in g[:14]))
