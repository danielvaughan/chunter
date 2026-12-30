"""train4.py steps=N NAME:k=v,k=v NAME2:... : several students in one class, all listening to the same teachers"""
import train as t1,sys,json,time,random,torch,torch.nn as nn
from train import A,D,dev,cos,stream,together,teachers
from train3 import build,held
S=[]
for a in sys.argv[1:]:
    if ":" in a:
        n,_,o=a.partition(":");B=dict(x.split("=") for x in o.split(",") if x);torch.manual_seed(int(B.get("seed",1)));m=build(B)
        if "from" in B:m.load_state_dict(torch.load(B["from"])["m"])
        ps=[{"params":[m.C,m.G,m.O,m.Q,m.E],"weight_decay":float(B.get("wd",.02))},{"params":[m.bc,m.bg,m.bo,m.bq,m.t,m.sc,m.sg],"weight_decay":0}];S.append(dict(n=n,A=B,m=m,o=torch.optim.AdamW(ps,1e-3,betas=(.9,.98),fused=True),best=9,h=None))
        if A.get("comp","1")=="1":m.lots=torch.compile(m.lots)
N=int(A.get("steps",14000));lr=float(A.get("lr",3e-3));L=int(A.get("L",48));B=int(A.get("B",64));T=teachers();dr=torch.load(A.get("dream","dream768.pt")).long().to(dev);Bd=int(B*float(A.get("mix",.85)));pw=float(A.get("pen",.02));t=time.time();pos=10**9;len0=600;random.seed(int(A.get("rs",1)))
for i in range(N):
    if pos+L>=len0:
        k=[stream(D["train"],77*i+j) for j in range(B-Bd)];z=min(map(len,k));real=torch.stack([a[:z] for a in k]);s0=random.randrange(0,max(1,z-len0-1));r=torch.randperm(len(dr),device=dev)[:Bd];s1=random.randrange(0,dr.shape[1]-len0);x=torch.cat([real[:,s0:s0+len0],dr[r,s1:s1+len0]]);pos=0;st=None
        for q in S:q["h"]=None
    a=x[:,pos:pos+L];pos+=L
    with torch.no_grad(),torch.autocast("cuda",torch.bfloat16):p,st=together(T,a,st)
    for q in S:
        m=q["m"]
        for g in q["o"].param_groups:g["lr"]=float(q["A"].get("lr",lr))*cos(i,N)
        z,h=m(a,q["h"]);q["h"]=h.detach();l=-(p*z).sum(-1).mean();(l+pw*m.pen).backward();nn.utils.clip_grad_norm_(m.parameters(),1.);q["o"].step();q["o"].zero_grad()
        if (i+1)%1000==0 or i==100:
            b,ov=held(m);print(q["n"],i+1,round(l.item(),3),"held",round(b,4),"over",f"{ov:.1e}","t",round(m.t.exp().item(),3),"sc",round(m.sc.exp().item(),2),round(m.sg.exp().item(),2),"nought",[round((w==0).float().mean().item(),2) for w in (m.q()[0],m.q()[1],m.q()[2],m.q()[4])],round(time.time()-t),"s",flush=True)
            if b<q["best"]:q["best"]=b;torch.save(dict(m=m.state_dict(),A=q["A"],held=b),q["n"]+".pt")
for q in S:print(q["n"],"BEST",round(q["best"],4),flush=True)
