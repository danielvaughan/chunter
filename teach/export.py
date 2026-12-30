"""export.py STUDENT.pt OUT.npz: out of floating point and into whole numbers, and prove nothing changed: the held-back score both ways."""
import sys,os,json,math,torch,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","chunter2"))
from ref import *
d=torch.load(sys.argv[1],map_location="cpu");m=d["m"];V=d["V"];D=data() if V==768 else json.load(open(f"tok{V}.json"));tn=lambda w:w.clamp(-1.5,1.5).round().clamp(-1,1).int().numpy()
rb=lambda b:(b*16).round().int().numpy();tau=float(m["t"].exp());S=lexkeys(D)
M=dict(C=tn(m["C"]),G=tn(m["G"]),O=tn(m["O"]),bc=rb(m["bc"]),bg=rb(m["bg"]),bo=rb(m["bo"]),E=m["E"].clamp(-7,7).round().int().numpy(),tau=tau,sc=2,sg=3,dshift=0 if tau>.045 else 1,pieces=np.array(D["pieces"],dtype=object),words=wordlist(S))
np.savez(sys.argv[2],**M);r=load(sys.argv[2]);print("whole words",sum(x[-1]=="$" for x in S),"and with the bits on the way",sum(x[-1]!="$" for x in S),"in",len(M["words"]),"bytes")
r.reset(1);l=0;n=0;big=0;H=[0]+[t for p in D["held"] for t in p+[0]]
for a,b in zip(H,H[1:]):
    z=r.step(a);big=max(big,abs(z).max());q=z*tau;q=q-q.max();l-=q[b]-math.log(np.exp(q).sum())
print("whole numbers: held",round(l/math.log(2)/(sum(map(len,D["held_text"]))+len(D["held"])),4),"| while learning",round(d["held"],4),"| biggest sum",big,"tau",round(tau,4))
