"""faceback.py [DIR]: after going back with O, and after a swap, do the robot's eyes say what the board says? (asset review round 2, playtest F-3)
The board's first line is read off the screen with the ROM's letters, and the eyes off their cell, against face.inc's EYES and faceS's rule:
wide at 50 in 100 or more, straight out from 20 to 49, looking down towards the words below 20."""
import sys,re,os
D=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
sys.path.insert(0,D)
from sim2 import *
K={"space":(7,1),"o":(5,2),"1":(3,1),"2":(3,2)}
def tap(m,k,until):
    r,b=K[k];m.t.keys[r]=b;m.to(until);m.t.keys=[0]*8;m.poke("lastk",[0])
inc=open(f"{D}/face.inc").read();E=[bytes(int(x) for x in l.split("db")[1].split(",")) for l in inc.split("EYES:")[1].strip().split("\n")[:7]]
def cell(m,row,col):b=m.m.banks[5];a=((row&24)<<8)|((row&7)<<5)|col;return bytes(b[a+256*i] for i in range(8))
def readrow(m,row):
    font={bytes(m.m[0x3D00+(c-32)*8+i] for i in range(8)):chr(c) for c in range(32,128)}
    return "".join(font.get(cell(m,row,c),"?") for c in range(32))
def look(m,what):
    global n,bad
    line=readrow(m,18);q=re.search(r"(\d+) in 100",line)
    if not q:return
    p=int(q[1]);want=5 if p>=50 else 0 if p>=20 else 3;e=cell(m,2,26);got=E.index(e) if e in E else None;n+=1
    if got!=want:bad+=1;print("DIFFERENT",what,repr(line.strip()),"eyes",got,"want",want)
n=bad=0
for st,seed in (("The moon",555),("Percy",101),("I thought",3),("Somebody",44),("At Christmas",9)):
    m=Machine(f"{D}/chunter2.tap",sym=f"{D}/chunter2.sym");m.go(st,seed,1)
    try:
        for i in range(18):m.to("nx2",8)
    except TimeoutError:continue      # that go ended first
    tap(m,"space","wt1");m.to("keys");m.to("keys");look(m,f"{st} waiting")
    for j in range(8):tap(m,"o","wt1");m.to("keys");m.to("keys");look(m,f"{st} back {j+1}")
    if m.m[m.S["nalt"]]:
        tap(m,"1","nx1");m.to("nx2",8);look(m,f"{st} swapped")
print("looked",n,"different",bad)
