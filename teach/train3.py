"""train3.py NAME [k=v]: the second Chunter. It chooses a drawer and then a piece out of it, and every sum has to fit in one byte.
n numbers, m for the piece, A how coarse the numbers going in are, gl gate levels, K file of drawers"""
import train as t1,torch,json,sys,math,time,random,torch.nn as nn,torch.nn.functional as F
from train import A,D,V,H,HC,dev,tern,R,FL,cos,stream,together,teachers
class C2(nn.Module):
    def __init__(s,G,n=192,m=43,a=7,gl=8,p=0.,dens=1.,byte=True,gs=5,gk=5):
        super().__init__();s.n,s.m,s.a,s.gl,s.p,s.byte,s.gs,s.gk=n,m,a,gl,p,byte,gs,gk;k=n+m;s.K=len(G);w=lambda r:nn.Parameter(torch.randn(r,k)*.5)
        s.E=nn.Parameter(torch.randn(V,m)*a*.3);s.C=w(n);s.G=w(n);s.O=w(V);s.Q=w(s.K);s.bc=nn.Parameter(torch.zeros(n));s.bg=nn.Parameter(torch.linspace(-1.,.5,n));s.bo=nn.Parameter(torch.zeros(V));s.bq=nn.Parameter(torch.zeros(s.K))
        s.t=nn.Parameter(torch.tensor(-2.4 if a<10 else -3.));s.sc=nn.Parameter(torch.tensor(0.));s.sg=nn.Parameter(torch.tensor(0.));g=torch.zeros(V,dtype=torch.long)
        for i,q in enumerate(G):g[q]=i
        s.register_buffer("g",g);M=torch.ones(2,n,k)
        if dens<1:
            q=torch.Generator().manual_seed(3);b=k//5
            for w_ in M:
                for r in w_:
                    off=torch.randperm(b,generator=q)[int(round(dens*b)):]
                    for o in off:r[o*5:o*5+5]=0
        s.register_buffer("M",M);s.pen=0
    def tw(s,w):
        c=tern(w)
        if s.gk<s.gs:            # only so many in each lot that aren't nought, so a byte can stand for more of them
            v=w.detach().abs().view(w.shape[0],-1,s.gs);k=v.topk(s.gk,2).indices;c=c*torch.zeros_like(v).scatter(2,k,1.).view(w.shape)
        return c
    def q(s): return s.tw(s.C)*s.M[0],s.tw(s.G)*s.M[1],s.tw(s.O),R(s.E.clamp(-s.a,s.a)),s.tw(s.Q)
    def fit(s,z):
        """in one byte: while it's learning it's told off for going over, and when it's marked it really does go round the clock"""
        if not s.byte:return z
        if s.training:s.pen=s.pen+F.relu(z.abs()-112).mean();return z.clamp(-128,127)
        s.over=s.over+((z>127)|(z<-128)).float().sum();s.cnt=s.cnt+z.numel();return (z+128)%256-128
    def step(s,h,x,W):
        u=torch.cat([R(h*(s.a/63)),x],1);kc=63/(32*s.sc.exp());kg=s.gl/(64*s.sg.exp())
        c=R((s.fit(u@W[0].t()+R(s.bc*32))*kc).clamp(-63,63));g=R((s.fit(u@W[1].t()+R(s.bg*32))*kg+s.gl/2).clamp(0,s.gl))
        return h+R((c-h)*g/s.gl)
    @staticmethod
    def lots(h,e,C,G,bc,bg,kc,kg,a,gl):
        """eight pieces at once, for the learning only: the same as step"""
        o=[];pen=0
        for x in e.unbind(1):
            u=torch.cat([R(h*(a/63)),x],1);c=u@C+bc;g=u@G+bg;pen=pen+F.relu(c.abs()-112).mean()+F.relu(g.abs()-112).mean()
            h=h+R((R((c.clamp(-128,127)*kc).clamp(-63,63))-h)*R((g.clamp(-128,127)*kg+gl/2).clamp(0,gl))/gl);o.append(h)
        return torch.stack(o,1),h,pen
    def forward(s,x,h=None):
        W=s.q();B,L=x.shape;e=W[3][x];h=torch.zeros(B,s.n,device=dev) if h is None else h;o=[];s.pen=0;s.over=s.cnt=0
        if s.training and s.byte and L%8==0:
            CT,GT,bc,bg,kc,kg=W[0].t().contiguous(),W[1].t().contiguous(),R(s.bc*32),R(s.bg*32),63/(32*s.sc.exp()),s.gl/(64*s.sg.exp())
            for i in range(0,L,8):y,h,pn=s.lots(h,e[:,i:i+8],CT,GT,bc,bg,kc,kg,s.a,s.gl);o.append(y);s.pen=s.pen+pn
            y=torch.cat(o,1)
        else:
            for i in range(L):h=s.step(h,e[:,i],W);o.append(h)
            y=torch.stack(o,1)
        u=torch.cat([R(y*(s.a/63)),e],2)
        if s.training and s.p:u=F.dropout(u,s.p)
        z=s.fit(u@W[2].t()+R(s.bo*16))*s.t.exp();q=(s.fit(u@W[4].t()+R(s.bq*16))*s.t.exp()).log_softmax(-1)
        big=torch.full((*z.shape[:2],s.K),-1e9,device=dev).scatter_reduce(2,s.g.expand(z.shape),z.detach(),"amax",include_self=False)
        tot=torch.zeros_like(big).scatter_add(2,s.g.expand(z.shape),(z-big.gather(2,s.g.expand(z.shape))).exp())
        return z-(tot.log()+big)[...,s.g]+q[...,s.g],h
def held(m):
    m.eval()
    with torch.no_grad():l=F.nll_loss(m(H[None,:-1])[0][0].float(),H[1:],reduction="sum").item()
    m.train();return l/math.log(2)/HC,(m.over/m.cnt).item() if m.byte else 0
def build(A):
    return C2(json.load(open(A.get("K","dr32.json"))),int(A.get("n",192)),int(A.get("m",43)),int(A.get("A",7)),int(A.get("gl",8)),float(A.get("p",0)),float(A.get("dens",1)),A.get("byte","1")=="1",int(A.get("gs",5)),int(A.get("gk",5))).to(dev)
if __name__=="__main__":
    name=sys.argv[1];torch.manual_seed(int(A.get("seed",1)));m=build(A)
    if "from" in A:m.load_state_dict(torch.load(A["from"])["m"])
    N=int(A.get("steps",14000));lr=float(A.get("lr",3e-3));L=48;B=int(A.get("B",64));T=teachers();dr=torch.load(A.get("dream","dream768.pt")).long().to(dev);Bd=int(B*float(A.get("mix",.85)));pw=float(A.get("pen",.02))
    o=torch.optim.AdamW([{"params":[m.C,m.G,m.O,m.Q,m.E],"weight_decay":.02},{"params":[m.bc,m.bg,m.bo,m.bq,m.t,m.sc,m.sg],"weight_decay":0}],lr,betas=(.9,.98));best=9;t=time.time();pos=10**9;len0=600
    for i in range(N):
        if pos+L>=len0:
            k=[stream(D["train"],77*i+j) for j in range(B-Bd)];z=min(map(len,k));real=torch.stack([a[:z] for a in k]);s0=random.randrange(0,max(1,z-len0-1));r=torch.randperm(len(dr),device=dev)[:Bd];s1=random.randrange(0,dr.shape[1]-len0);x=torch.cat([real[:,s0:s0+len0],dr[r,s1:s1+len0]]);pos=0;h=st=None
        a=x[:,pos:pos+L];pos+=L
        for g in o.param_groups:g["lr"]=lr*cos(i,N)
        z,h=m(a,h);h=h.detach()
        with torch.no_grad():p,st=together(T,a,st)
        l=-(p*z).sum(-1).mean();(l+pw*m.pen).backward();nn.utils.clip_grad_norm_(m.parameters(),1.);o.step();o.zero_grad()
        if (i+1)%1000==0:
            b,ov=held(m);print(name,i+1,round(l.item(),3),"held",round(b,4),"over",f"{ov:.1e}","t",round(m.t.exp().item(),3),"sc",round(m.sc.exp().item(),2),round(m.sg.exp().item(),2),"nought",[round((w.abs()<.5).float().mean().item(),2) for w in(m.C,m.G,m.O,m.Q)],round(time.time()-t),"s",flush=True)
            if b<best:best=b;torch.save(dict(m=m.state_dict(),A=A,held=b),name+".pt")
    print(name,"BEST",round(best,4),flush=True)
