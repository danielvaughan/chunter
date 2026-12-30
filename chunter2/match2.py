"""match.py WANT.json [K/N]: does the Z80 say the same as Python, piece for piece, with the same others and the same so-many-in-a-hundred?"""
import sys,json,time
from sim2 import *
W=json.load(open(sys.argv[1]));k,n=map(int,(sys.argv[2] if len(sys.argv)>2 else "0/1").split("/"));bad=0;N=0
for i,w in enumerate(W):
    if i%n!=k:continue
    m=Machine();m.go(w["start"],w["seed"],w["temp"]);t0=m.r[25];got=[];T=[];S=m.S
    for a,(pc,near) in zip(w["o"],w["near"]):
        t=m.to("picked");T.append(t);g=m.w("tok");got.append(g);q=m.m[S["nalt"]];al=[[m.w(S["alts"]+2*j),m.m[S["pcts"]+1+j]] for j in range(q)]
        if g!=a or al!=near or m.m[S["pcts"]]!=pc:print("DIFFERENT",w["start"],"piece",len(got),"Z80",g,m.m[S["pcts"]],al,"Python",a,pc,near);bad+=1;break
        N+=1
    if i==k:m.to("nx2") if w["o"][-1] else m.to("ended");m.png(f"m{k}.png")
    d=[b-a for a,b in zip(T,T[1:])];print(f"{w['start']!r:34} {len(got):3} pieces, first after {(T[0]-t0)/3546900:.2f} s, then {sum(d)/max(1,len(d))/3546900:.3f} s each | {w['text'][:70]}",flush=True)
print("same:",N,"pieces, different:",bad);sys.exit(bool(bad))
