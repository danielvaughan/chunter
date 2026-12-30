"""speed.py: how long a piece takes, in the simulator, with the telly holding up memory the way a real 128 does. Run make2.py chunter2.npz first, and make.py chunter.npz in first-chunter for the first one.
The speed go is the one in rulers.json: "The moon", dice 555, ordinary, from the first piece to the 25th. Then the sixteen starts that want2.py has, for how slow the slow ones are."""
import sys,os
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from sim2 import *
import ref2
S=3546900
G=[("Percy",0,101),("Percy",1,7),("Percy",2,40000),("I thought",0,3),("I thought",1,65535),("It's only",1,9),("Somebody",2,1234),("The moon",1,555),("At Christmas",0,31),("At Christmas",2,32),("",1,12),("",2,13),("i can't, so i'm Off to see xqz",1,77),("AI",1,5),("What if 1987 was a cat? No",2,99),("zzyb",1,8)]
def go(a):
    s,t,d=a;p,o=ref2.say(ref2.load(H+"/chunter2.npz"),s,d,t,60);m=Machine(H+"/chunter2.tap",sym=H+"/chunter2.sym");m.go(s,d,t);T=[m.to("picked") for _ in o];return [(b-a)/S for a,b in zip(T,T[1:])]
def one(m):
    m.go("The moon",555,1);T=[m.to("picked") for _ in range(25)];return (T[-1]-T[0])/24
if __name__=="__main__":
    F=H+"/../first-chunter/"
    if os.path.exists(F+"chunter.sym"):
        sys.path.insert(0,F);import sim;w=os.getcwd();os.chdir(F);a=one(sim.Machine());os.chdir(w);print(f"the first Chunter: {a:,.0f} T-states a piece, {a/S:.3f} seconds")
    else:print("(the first one isn't built, so it isn't timed: python3 make.py chunter.npz in first-chunter)")
    b=one(Machine(H+"/chunter2.tap",sym=H+"/chunter2.sym"));print(f"Chunter 2:         {b:,.0f} T-states a piece, {b/S:.3f} seconds")
    with ProcessPoolExecutor() as x:L=sorted(q for r in x.map(go,G) for q in r)
    print(f"over sixteen starts: {len(L)} pieces, the middle one {L[len(L)//2]:.3f} s, {sum(q>.25 for q in L)} over 0.25 s, {sum(q>.4 for q in L)} over 0.4 s, the slowest {L[-1]:.2f} s")
