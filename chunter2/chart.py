"""chart.py OUT.png: every try in hand.jsonl and tries.jsonl, in order. Top: seconds a piece on a Spectrum 128. Bottom: bits a letter on the
half of the kept-back text I chose against (lower's better for both). Filled dots were kept; rings weren't. The first Chunter is the dashed line."""
import json,sys,matplotlib
matplotlib.use("Agg");import matplotlib.pyplot as plt
L=[json.loads(l) for f in ("hand.jsonl","tries.jsonl") for l in open(f)];V1=dict(s=2922530/3546900,held=1.6889)
BLUE,GREY,INK,INK2="#257de0","#666666","#191919","#666666"
plt.rcParams.update({"font.size":12,"axes.edgecolor":"#cccccc","axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2})
f,(a,b)=plt.subplots(2,1,figsize=(11,7.5),sharex=True,gridspec_kw=dict(hspace=.12,height_ratios=[3,2]))
best={"s":None,"held":None}
for ax,k,lab in ((a,"s","Seconds a piece"),(b,"held","Bits a letter\n(lower writes better)")):
    run=[]
    for i,e in enumerate(L):
        v=e.get("after",{}).get(k)
        if v is None:
            continue                                # it wouldn't build, so there's nothing to draw
        kept=e.get("kept")
        if kept:best[k]=v
        run.append((i,best[k]))
        ax.plot(i,v,"o",ms=9,mfc=BLUE if kept else "white",mec=BLUE if kept else GREY,mew=2,zorder=3)
    ax.step([r[0] for r in run]+[len(L)-.5],[r[1] for r in run]+[run[-1][1]],where="post",color=BLUE,lw=2,zorder=2)
    ax.set_ylabel(lab,color=INK);ax.grid(axis="y",color="#eeeeee");ax.spines[["top","right"]].set_visible(False)
a.set_ylim(0,.9);b.set_ylim(1.67,1.77);b.set_xlabel("Try, in the order they were made",color=INK)
a.text(1.0,V1["s"],"  the first Chunter, 0.82 s",va="center",color=INK)
b.text(1.0,V1["held"],"  the first Chunter",va="center",color=INK)
b.text(1.5,1.735,"the new engine writes a bit worse, and nothing's mended that yet",va="bottom",color=INK,fontsize=11)
lab={1:"new engine",4:"word table",6:"lazy text",19:"two loops",20:"hash once"}
for i,e in enumerate(L):
    if e["name"] in ("new engine: one byte a weight, byte sums, drawers",):i_=i
for i,e in enumerate(L):
    n={"new engine: one byte a weight, byte sums, drawers":"new engine","word-table":"word table","lazy-text":"lazy text","upd-inline":"update in two loops","word-hash-once":"hash once"}.get(e["name"])
    if n and e.get("kept"):
        y=e["after"]["s"];up=n in("new engine","lazy text","hash once")
        a.annotate(n,(i,y),xytext=(46 if n=="new engine" else 0,30 if up else -34),textcoords="offset points",ha="center",fontsize=10,color=INK,arrowprops=dict(arrowstyle="-",color=GREY,lw=.8))
m=[i for i,e in enumerate(L) if e["name"].startswith("move-")]
if m:a.annotate("ten moves, none worth 1%",((m[0]+m[-1])/2,.17),xytext=(0,50),textcoords="offset points",ha="center",fontsize=10,color=INK,arrowprops=dict(arrowstyle="-",color=GREY,lw=.8))
a.set_title("Making Chunter better: every try. Filled were kept, rings weren't",loc="left",color=INK,fontsize=14)
f.savefig(sys.argv[1],dpi=110,bbox_inches="tight");print("drew",len(L),"tries")
