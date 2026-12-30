"""want.py MODEL.npz OUT.json: what Python says it should say, for match.py"""
import sys,json
from ref2 import *
r=load(sys.argv[1]);r.watch=True;O=[]
G=[("Percy",0,101),("Percy",1,7),("Percy",2,40000),("I thought",0,3),("I thought",1,65535),("It's only",1,9),("Somebody",2,1234),("The moon",1,555),("At Christmas",0,31),("At Christmas",2,32),("",1,12),("",2,13),
   ("i can't, so i'm Off to see xqz",1,77),("AI",1,5),("What if 1987 was a cat? No",2,99),("zzyb",1,8)]
if len(sys.argv)>3 and sys.argv[3]=="more":
    import random;q=random.Random(5);G=[(q.choice(["","Percy","The moon","A","She","crat","zz","My mum","1987","I wo"]),q.randrange(3),q.randrange(1,65536)) for _ in range(64)];sys.argv.pop()
for s,t,seed in G[:int(sys.argv[3]) if len(sys.argv)>3 else 99]:
    p,o=say(r,s,seed,t,60);p=list(map(int,p));o=list(map(int,o));O.append(dict(start=s,temp=t,seed=seed,p=p,o=o,near=[[a,[list(map(int,x)) for x in b]] for a,b in r.said],text=dec("".join(r.pieces[x] for x in p[1:]+o if x)),h=[int(x) for x in r.h]))
json.dump(O,open(sys.argv[2],"w"))
