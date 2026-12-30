"""say.py ["The moon" [DICE [0|1|2]]]: a go at Chunter with no Spectrum at all. It's the Python twin, so it's what the tape would say. DICE is any number from 1 to 65535, and 0, 1, 2 is careful, ordinary or daft."""
import sys,os,random
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from ref2 import *
a=sys.argv[1:];start=a[0] if a else "The moon";dice=int(a[1]) if len(a)>1 else random.randrange(1,65536);r=load(H+"/chunter2.npz");p,o=say(r,start,dice,int(a[2]) if len(a)>2 else 1)
print(dec("".join(r.pieces[t] for t in p[1:]+o if t)).strip(),f"\n(dice {dice})")
