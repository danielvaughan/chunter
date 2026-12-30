"""export2.py STUDENT.pt OUT.npz: out of floating point and into whole numbers, and the held-back score again to show nothing changed"""
import sys,torch      # DEV=cpu if there's no graphics card
a=sys.argv[1:];sys.argv=sys.argv[:1]
import train3,numpy as np,json,math
from ref2 import *
d=torch.load(a[0],map_location=train3.dev,weights_only=False);m=train3.build(d["A"]);m.load_state_dict(d["m"]);D=data();W=m.q();I=lambda x:x.detach().round().int().cpu().numpy();G=json.load(open(d["A"].get("K","dr32.json")))
z=next(g for g in G if 0 in g);G.remove(z);z.remove(0);G.insert(0,[0]+z);o=sum(G,[]);k0=[int(m.g[g[0]]) for g in G];f=0;dr=[]
for g in G:dr.append((f,len(g)));f+=len(g)
kc=63/(32*float(m.sc.exp()));kg=m.gl/(64*float(m.sg.exp()));s=[(i+128)%256-128 for i in range(256)]
M=dict(C=I(W[0]),G=I(W[1]),O=I(W[2])[o],Q=I(W[4])[k0],E=I(W[3])[o],bc=I(m.bc*32),bg=I(m.bg*32),bo=I(m.bo*16)[o],bq=I(m.bq*16)[k0],CT=np.array([int(np.clip(np.round(x*kc),-63,63)) for x in s]),GT=np.array([int(np.clip(np.round(x*kg+m.gl/2),0,m.gl)) for x in s]),
 gl=m.gl,A=m.a,gs=m.gs,gk=m.gk,tau=float(m.t.exp()),drawers=np.array(dr),pieces=np.array([D["pieces"][i] for i in o],dtype=object),words=wordlist(lexkeys(D)))
for k in "CGOQE":M[k]=M[k].astype(np.int8)
np.savez_compressed(a[1],**M);r=load(a[1]);h,ov,mx=held(r,D);print("held",round(h,4),"| while learning",round(d["held"],4),"| round the clock",ov,"biggest",mx)
