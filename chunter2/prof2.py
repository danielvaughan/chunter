"""prof2.py: where the time goes in a piece, by routine, sampled"""
import sys,collections,bisect
from sim2 import *
m=Machine(*(sys.argv[1:2] or []));m.go("The moon",555,1);m.to("picked");S=m.S
B=sorted((a,n) for n,a in S.items() if not n.isupper() and (0x5E00<=a<0x7000 or 0x8000<=a<0xC000) and not n.startswith(("m_","row")) or n=="row");BA=[a for a,_ in B];C=collections.Counter()
t0=m.r[25];last=t0;k=0
while k<40000:
    m.c.run(m.r[24]);t=m.r[25];i=bisect.bisect_right(BA,m.r[24])-1;C[B[i][1]]+=t-last;last=t;k+=1
    if k%25==0:m.c.trace(m.r[24],0xFFFF,0,m.r[25]+2500+k%373,True,None,None,None,None,None);last=m.r[25]
T=sum(C.values());print(" ".join(f"{n}:{100*v/T:.1f}%" for n,v in C.most_common(22)))
m=Machine(*(sys.argv[1:2] or []));m.go("The moon",555,1);T=[m.to("picked") for _ in range(25)];print("a piece",(T[-1]-T[0])/24,"T,",(T[-1]-T[0])/24/3546900,"s")
