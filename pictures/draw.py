"""draw.py: the README's drawings, every one worked out from the files in this repository. python3 draw.py (numpy and matplotlib).
play.py puts the play mark on the film's picture."""
import sys,os,re,json,numpy as np,matplotlib
matplotlib.use("Agg");import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
H=os.path.dirname(os.path.abspath(__file__));R=H+"/..";sys.path.insert(0,R+"/chunter2");import ref,ref2
BLUE,GREY,INK,RED,PALE="#257de0","#666666","#191919","#c8452d","#e4e9f0"
plt.rcParams.update({"font.size":13,"text.color":INK,"axes.edgecolor":"#cccccc","axes.labelcolor":INK,"xtick.color":GREY,"ytick.color":INK,"savefig.facecolor":"white"})
N=ref2.load(R+"/chunter2/chunter2.npz");P=N.pieces;clean=lambda i:P[i].replace("^","").replace("\0","(the end)").strip() or "(space)"
def save(f,n):f.savefig(f"{H}/{n}.png",dpi=110,bbox_inches="tight",pad_inches=.2);plt.close(f);print("drew",n)
def moon():
    N.reset(1);b=N.h.copy()
    for t in [0]+ref2.tok(ref2.enc("The moon"),P):b=N.h.copy();N.step(t)
    return b
BEFORE=moon();NOW=N.h.copy()
# ---- one guess
def guess():
    q=N.odds(N.zq,1);c=np.zeros(N.V)
    for d,(a,n) in enumerate(N.drawers):
        p=N.odds(N.drawer(d),1)
        for i in range(n):c[a+i]=(int(q[d])*100//int(q.sum()))*(int(p[i])*100//int(p.sum()))//100
    top=np.argsort(-c,kind="stable")[:5];f,a=plt.subplots(figsize=(9,3.4));y=range(len(top))[::-1]
    a.barh(list(y),[c[i] for i in top],color=BLUE,height=.62);a.set_yticks(list(y),[clean(i) for i in top],fontsize=16);a.set_xlim(0,100);a.set_xticks([]);a.spines[:].set_visible(False);a.tick_params(length=0)
    for j,i in zip(y,top):a.text(c[i]+1.5,j,f"{int(c[i])} in 100",va="center")
    a.set_title("After “The moon”: the five likeliest pieces to come next",loc="left",fontsize=15);save(f,"guess");print([(clean(i),int(c[i])) for i in top])
# ---- its head
def head():
    f,a=plt.subplots(figsize=(11,4.6));g=NOW.reshape(8,24);a.imshow(g,cmap="RdBu",vmin=-63,vmax=63,aspect="auto")
    for y in range(8):
        for x in range(24):a.text(x,y,str(g[y,x]),ha="center",va="center",fontsize=9.5,color="white" if abs(g[y,x])>38 else INK)
    a.set_xticks([]);a.set_yticks([]);a.spines[:].set_visible(False);a.set_title("All that's in its head after “The moon”: 192 whole numbers. Blue's above nought, red's below",loc="left",fontsize=14);save(f,"head");print("changed by the last piece:",int((NOW!=BEFORE).sum()))
# ---- one row of signs, and a byte
def byte():
    r=N.C[0,:120];ix=np.flatnonzero(r);f,a=plt.subplots(figsize=(11,4.8));a.set_xlim(-.5,40);a.set_ylim(9.6,-1.2);a.axis("off")
    a.text(-.3,-.7,"Half of one row: 120 places for a sign",fontsize=14)
    for i,v in enumerate(r):
        x,y=i%40,i//40
        if v:a.add_patch(Rectangle((x-.45,y-.42+.3),.9,.84,color=BLUE if v>0 else RED));a.text(x,y+.3,"+" if v>0 else "−",ha="center",va="center",color="white",fontsize=13,weight="bold")
        else:a.text(x,y+.3,"·",ha="center",va="center",color="#999999",fontsize=13)
    a.text(-.3,4.2,f"Only {len(ix)} do anything. So the tape keeps just those, a byte each: which number, and add (+) or take away (−)",fontsize=13)
    for j,i in enumerate(ix):a.text(1.6+j*4.2,5.3,("+" if r[i]>0 else "−")+str(i),ha="center",fontsize=14,color=BLUE if r[i]>0 else RED,weight="bold")
    i=int(next(i for i in ix if r[i]<0 and i>31));b=f"{i|128:08b}"
    for j,c in enumerate(b):a.add_patch(Rectangle((1+j*2,6.7),1.8,1.4,fill=False,lw=2,ec=RED if j==0 else BLUE));a.text(1.9+j*2,7.42,c,ha="center",va="center",fontsize=17)
    a.text(1.9,8.75,"1: take away",ha="center",fontsize=11,color=RED);a.text(10,8.75,f"the other seven: number {i}",ha="center",fontsize=11,color=BLUE);a.text(18.2,7.45,f"= the sign for “take number {i} away”",va="center",fontsize=14);save(f,"byte")
# ---- drawers
def drawers():
    d=int(np.argmax(N.zq));f,a=plt.subplots(figsize=(11,4.4));a.set_xlim(0,16.1);a.set_ylim(5.5,-.6);a.axis("off");s=N.drawers[d];a.text(0,-.25,f"{N.V} pieces in {N.K} drawers. The number's how many are in each",fontsize=14)
    for j,(q,n) in enumerate(N.drawers):
        x,y=j%16,j//16*1.25;on=j==d;a.add_patch(Rectangle((x+.05,y+.1),.9,1.0,fc=BLUE if on else PALE,ec="white"));a.text(x+.5,y+.6,str(n),ha="center",va="center",color="white" if on else INK,fontsize=13,weight="bold" if on else "normal")
    z=N.drawer(d);w=[clean(s[0]+i) for i in np.argsort(-z,kind="stable")[:9]];a.text(0,3.25,f"After “The moon” the likeliest drawer's the blue one, with {s[1]} pieces in it:",fontsize=14);a.text(0,3.95,"   ".join(w),fontsize=15,color=BLUE);a.text(0,4.85,f"So it works out {N.K} drawers and then {s[1]} pieces, not all {N.V}.",fontsize=14);save(f,"drawers")
# ---- the memory: how long each block on the tape is
def memory():
    t=open(R+"/chunter.tap","rb").read();b=[];i=0
    while i<len(t):n=t[i]|t[i+1]<<8;b.append(n-2);i+=2+n
    hot,cold=b[3],b[4];bank=dict(zip((0,4,6,1,3,7),b[5:]))
    rows=[(0,bank[0],"signs"),(1,bank[1],"signs, and what some of the pieces look like"),(2,hot,"tables, the letters, and the quick code"),(3,bank[3],"what the rest of the pieces look like"),(4,bank[4],"signs"),(5,6912+cold,"the screen, and the slower code"),(6,bank[6],"signs"),(7,bank[7],"the list of words it's allowed")]
    f,a=plt.subplots(figsize=(11,4.8))
    for k,n,w in rows:a.barh(k,16384,color=PALE,height=.7);a.barh(k,n,color=BLUE,height=.7);a.text(300,k,w,va="center",color="white",fontsize=12);a.text(16600,k,f"{n:,}",va="center")
    a.set_yticks(range(8),[f"bank {k}" for k in range(8)]);a.invert_yaxis();a.set_xticks([]);a.spines[:].set_visible(False);a.tick_params(length=0);a.set_xlim(0,18600);a.set_title("Where it all goes: the 128's eight banks of 16,384 bytes, and how much the tape fills",loc="left",fontsize=14);save(f,"memory");print(rows)
# ---- learning
def learning():
    f,a=plt.subplots(figsize=(10,4.4))
    for n,l,c,off in(("results/first-chunter/training-log","the first Chunter",GREY,-15),("teach/chunter2-log","Chunter 2",BLUE,9)):
        q=[(int(m[1]),float(m[2])) for m in re.finditer(r"^\w+ (\d+) .*?held ([\d.]+)",open(f"{R}/{n}.txt").read(),re.M) if int(m[1])>=500];x,y=zip(*q);a.plot(x,y,color=c,lw=2.2,marker="o" if c==BLUE else "s",ms=5);a.annotate(l,(x[-1],y[-1]),xytext=(0,off) if c==GREY else (10,0),textcoords="offset points",ha="right" if c==GREY else "left",va="center",color=c,weight="bold")
    a.set_ylim(1.65,2.0);a.set_xlim(0,14600);a.set_xlabel("lessons");a.set_ylabel("bits a letter\n(less is better)");a.grid(axis="y",color="#eeeeee");a.spines[["top","right"]].set_visible(False);a.set_title("How surprised it is by writing of mine it never practised on, as it learns",loc="left",fontsize=14);save(f,"learning")
for x in(guess,head,byte,drawers,memory,learning):
    if len(sys.argv)<2 or x.__name__ in sys.argv[1:]:x()
