"""train.py: teach it. teacher K | dream | student NAME [k=v ...]. The student does every sum the way the Z80 will, in whole numbers, while it learns."""
import torch,json,math,sys,time,random,pathlib,numpy as np
import torch.nn as nn,torch.nn.functional as F
torch.backends.cuda.matmul.allow_tf32=True;torch.set_float32_matmul_precision("high");import os;dev=os.environ.get("DEV","cuda");_ld=torch.load;torch.load=lambda f,*a,**k:_ld(f,*a,**{**k,"map_location":dev})
def words(V):
    if V==768:
        sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/"chunter2"));from ref import data
        return data()
    return json.load(open(f"tok{V}.json"))
A=dict(a.split("=") for a in sys.argv if "=" in a and ":" not in a);V=int(A.get("V",768));D=words(V);PL=torch.tensor([len(p) if p not in("\0","^") else 0 for p in D["pieces"]],device=dev)
def stream(ps,seed=None):
    ps=list(ps)
    if seed is not None: random.Random(seed).shuffle(ps)
    return torch.tensor([0]+[t for p in ps for t in p+[0]],device=dev)
H=stream(D["held"]);HC=sum(map(len,D["held_text"]))+len(D["held"])      # letters, and one for the end of each
class Teacher(nn.Module):
    def __init__(s,h=640,e=256,p=.5):
        super().__init__();s.e=nn.Embedding(V,e);s.l=nn.LSTM(e,h,2,batch_first=True,dropout=p);s.o=nn.Linear(h,e);s.b=nn.Parameter(torch.zeros(V));s.p=p;nn.init.normal_(s.e.weight,0,.1)
    def forward(s,x,st=None):
        e=s.e(x)
        if s.training: e=e*(torch.rand(x.shape,device=dev)>.15)[...,None]/.85;e=e*F.dropout(torch.ones(x.shape[0],1,e.shape[2],device=dev),.4)
        y,st=s.l(e,st);y=y*F.dropout(torch.ones(y.shape[0],1,y.shape[2],device=dev),s.p,s.training)
        z=s.o(y);z=z*F.dropout(torch.ones(z.shape[0],1,z.shape[2],device=dev),.3,s.training);return z @ s.e.weight.t()+s.b,st
def held(m):
    m.eval()
    with torch.no_grad(): l=F.cross_entropy(m(H[None,:-1])[0][0].float(),H[1:],reduction="sum").item()
    m.train();return l/math.log(2)/HC
def cos(i,n,warm=200): return min(1,(i+1)/warm)*(.5+.5*math.cos(math.pi*i/n))
def teacher(k):
    torch.manual_seed(k);m=Teacher().to(dev);o=torch.optim.AdamW(m.parameters(),2e-3,weight_decay=.05);B,L=32,70;N=int(A.get("steps",3500));best=9;i=0;t=time.time()
    while i<N:
        s=stream(D["train"],1000*k+i);n=(len(s)-1)//B;x=s[:n*B].view(B,n);y=s[1:n*B+1].view(B,n);st=None
        for j in range(0,n-1,L):
            for g in o.param_groups:g["lr"]=2e-3*cos(i,N)
            with torch.autocast("cuda",torch.bfloat16): z,st=m(x[:,j:j+L],st)
            l=F.cross_entropy(z.float().flatten(0,1),y[:,j:j+L].flatten());o.zero_grad();l.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);o.step();st=tuple(a.detach() for a in st);i+=1
            if i%250==0:
                b=held(m);print(k,i,round(l.item(),3),"held bits a letter",round(b,4),round(time.time()-t),"s",flush=True)
                if b<best:best=b;torch.save(m.state_dict(),f"teacher{V}-{k}.pt")
            if i>=N:break
def teachers():
    T=[]
    for f in sorted(pathlib.Path(".").glob(f"teacher{V}-*.pt")): m=Teacher().to(dev);m.load_state_dict(torch.load(f));m.eval();T.append(m)
    return T
def together(T,x,st=None):
    st=st or [None]*len(T);p=0;n=[]
    for m,s in zip(T,st): z,s=m(x,s);p=p+z.float().softmax(-1);n.append(s)
    return p/len(T),n
@torch.no_grad()
def dream():
    """the teachers make it more to read: they've only read my words as well"""
    T=teachers();q=0
    p,_=together(T,H[None,:-1]);print("all the teachers together, held bits a letter",round(-(p[0].gather(1,H[1:,None]).log().sum().item())/math.log(2)/HC,4))
    torch.manual_seed(int(A.get('seed',5)));B=int(A.get('DB',1024));x=torch.zeros(B,1,dtype=torch.long,device=dev);st=None;o=[x]
    for i in range(int(A.get("len",1600))):
        p,st=together(T,x,st);x=torch.multinomial(p[:,-1]**(1/.95),1);o.append(x)
    o=torch.cat(o,1);torch.save(o.short().cpu(),A.get("out",f"dream{V}.pt"));print("dreamt",o.numel(),"pieces");txt="".join(D["pieces"][t] for t in o[0,:300].tolist());print(txt.replace("\0"," / "))
R=lambda x:x+(x.round()-x).detach();FL=lambda x:x+(x.floor()-x).detach()
def tern(w): c=w.clamp(-1.5,1.5);return c+(c.round().clamp(-1,1)-c).detach()
class Chunter(nn.Module):
    """h: n numbers, -63 to 63. Every line here is a line in ref.py and a routine in chunter.asm."""
    def __init__(s,n=192,m=48,sc=2,sg=3,p=.1):
        super().__init__();s.n,s.m,s.sc,s.sg,s.p=n,m,sc,sg,p;k=n+m;w=lambda r:nn.Parameter(torch.randn(r,k)*.5)
        s.E=nn.Parameter(torch.randn(V,m)*2);s.C=w(n);s.G=w(n);s.O=w(V);s.bc=nn.Parameter(torch.zeros(n));s.bg=nn.Parameter(torch.linspace(-120,60,n)/16);s.bo=nn.Parameter(torch.zeros(V));s.t=nn.Parameter(torch.tensor(-3.7))
    def q(s): return tern(s.E.new_tensor(0)+s.C),tern(s.G),tern(s.O),R(s.E.clamp(-7,7))*3
    def step(s,h,x,W,dp=None):
        C,G,_,_=W;a=R(h*(25/63))
        if dp is not None:a=a*dp
        u=torch.cat([a,x],1);c=(FL((u@C.t()+R(s.bc*16))/2**s.sc)).clamp(-63,63);g=(FL((u@G.t()+R(s.bg*16))/2**s.sg)+32).clamp(0,64)
        return h+FL((c-h)*g/64)
    def forward(s,x,h=None):
        W=s.q();B,L=x.shape;e=W[3][x]
        if s.training and s.p: e=e*(torch.rand(B,L,1,device=dev)>s.p/2)
        h=torch.zeros(B,s.n,device=dev) if h is None else h;o=[];dp=F.dropout(torch.ones(B,s.n,device=dev),s.p) if s.training and s.p else None
        for i in range(L):h=s.step(h,e[:,i],W,dp);o.append(h)
        y=torch.stack(o,1);u=torch.cat([F.dropout(R(y*(25/63)),s.p,s.training),e],2)
        return (u@W[2].t()+R(s.bo*16))*s.t.exp(),h
def student(name):
    n=int(A.get("n",192));m=Chunter(n,int(A.get("m",240-n)),p=float(A.get("p",.1))).to(dev);torch.manual_seed(1);N=int(A.get("steps",6000));lr=float(A.get("lr",3e-3));L=int(A.get("L",48));B=int(A.get("B",64));kd=float(A.get("kd",.7));T=teachers() if kd else [];dr=torch.load(A.get("dream",f"dream{V}.pt")).long().to(dev) if kd else None;mix=float(A.get("mix",.5)) if kd else 0
    if "from" in A:m.load_state_dict(torch.load(A["from"])["m"])
    o=torch.optim.AdamW([{"params":[m.C,m.G,m.O,m.E],"weight_decay":float(A.get("wd",.02))},{"params":[m.bc,m.bg,m.bo,m.t],"weight_decay":0}],lr,betas=(.9,.98));best=9;t=time.time();h=None;st=None;pos=10**9;Bd=int(B*mix)
    for i in range(N):
        if pos+L>=len0 if pos<10**9 else True:
            k=[stream(D["train"],77*i+j) for j in range(B-Bd)];z=min(map(len,k));real=torch.stack([a[:z] for a in k]);off=random.randrange(0,97)
            len0=600;s0=random.randrange(0,max(1,z-len0-1));real=real[:,s0:s0+len0]
            x=real
            if Bd: r=torch.randperm(len(dr),device=dev)[:Bd];s1=random.randrange(0,dr.shape[1]-len0);x=torch.cat([real,dr[r,s1:s1+len0]])
            pos=0;h=None;st=None
        a,b=x[:,pos:pos+L],x[:,pos+1:pos+L+1];pos+=L
        for g in o.param_groups:g["lr"]=lr*cos(i,N)
        z,h=m(a,h);h=h.detach();l=F.cross_entropy(z.flatten(0,1),b.flatten());tot=l
        if kd:
            with torch.no_grad():p,st=together(T,a,st)
            tot=(1-kd)*l+kd*-(p*F.log_softmax(z,-1)).sum(-1).mean()
        if A.get('snap') and i in(0,20,60,150,400,900):torch.save(dict(m=m.state_dict(),A=A,held=9,n=m.n,mm=m.m,V=V),f'snap-{i}.pt')      # to look in on it while it's learning
        o.zero_grad();tot.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);o.step()
        if (i+1)%500==0:
            b=held(m);print(name,i+1,round(l.item(),3),"held",round(b,4),"t",round(m.t.exp().item(),4),"nought",[round((w.abs()<.5).float().mean().item(),2) for w in(m.C,m.G,m.O)],round(time.time()-t),"s",flush=True)
            if b<best:best=b;torch.save(dict(m=m.state_dict(),A=A,held=b,n=m.n,mm=m.m,V=V),name+".pt")
    print(name,"BEST",round(best,4),flush=True)
if __name__=="__main__":
    w=sys.argv[1]
    if w=="teacher":[teacher(int(k)) for k in sys.argv[2].split(",")]
    elif w=="dream":dream()
    else:student(sys.argv[2])
