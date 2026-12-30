"""loop.py: how I tried each change. It builds one, scores it with rulers it can't change (rulers.json), keeps it only if it wins
by the margin I wrote down before I started, and writes it in tries.jsonl whether it's kept or not. I think of the changes. It only keeps score.
  loop.py engine NAME "why" K=V ...   a change to the Z80 side: make2.py's switches, on the kept model
  loop.py model NAME "why" STUDENT.pt a new model, built with the kept engine
  loop.py hand NAME "why" k=v ...     a try made by hand before the loop, written in as it was measured
  loop.py start MODEL.npz K=V ...      what to start from (WT=0 BS=0 DS=0 UQ=0 WC=0 is where I did). score.py does the half I never scored against"""
import sys,os,json,time,shutil,subprocess,tempfile,re
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));RU=json.load(open(f"{H}/rulers.json"));LOG=f"{H}/tries.jsonl";BASE=f"{H}/kept.json"
Z=sys.executable;TP=os.environ.get("TORCH_PYTHON",sys.executable)      # TORCH_PYTHON: one with PyTorch, for a new model
FILES="chunter.asm hot2.asm face2.asm face.inc make2.py ref.py ref2.py sim2.py want2.py match2.py".split()
def run(cmd,cwd,env=None,t=300):
    r=subprocess.run(cmd,cwd=cwd,env={**os.environ,**(env or {})},capture_output=True,text=True,timeout=t);return r.returncode,r.stdout+r.stderr
def held(npz,cwd,half):
    """bits a letter on one half of the held-back pieces"""
    code=f"""
import json,numpy as np
from ref2 import *
r=load({npz!r});D=data();n=len(D['held'])//2;k=slice(0,n) if {half}==0 else slice(n,None)
D=dict(D,held=D['held'][k],held_text=D['held_text'][k]);print(held(r,D)[0])"""
    c,o=run([Z,"-c",code],cwd);return float(o.strip().split()[-1])
def score(npz,env):
    """build it in a clean copy, then: the same as Python? how fast? how big? how well does it write?"""
    d=tempfile.mkdtemp(prefix="try-",dir=H)
    for f in FILES:shutil.copy(f"{H}/{f}",d)
    shutil.copy(f"{H}/../words/tok768.json",d);shutil.copy(npz,f"{d}/m.npz");c,o=run([Z,"make2.py","m.npz"],d,env)
    if c:return dict(built=False,why=o[-400:]),d
    tape=os.path.getsize(f"{d}/chunter2.tap");run([Z,"want2.py","m.npz","want.json","16"],d)
    sp=RU["speed_go"]
    speed=f"""
from sim2 import *
m=Machine();m.go({sp[0]!r},{sp[1]},{sp[2]});T=[m.to('picked') for _ in range({sp[3]})];print((T[-1]-T[0])/{sp[3]-1})"""
    with ThreadPoolExecutor(4) as x:
        J=[x.submit(run,[Z,"match2.py","want.json",f"{k}/3"],d) for k in range(3)]+[x.submit(run,[Z,"-c",speed],d),x.submit(held,"m.npz",d,0)]
        R=[j.result() for j in J]
    same=sum(int(re.search(r"same: (\d+)",o).group(1)) for c,o in R[:3]);diff=sum(int(re.search(r"different: (\d+)",o).group(1)) for c,o in R[:3])
    T=float(R[3][1].strip().split()[-1]);return dict(built=True,same=same,different=diff,T=round(T),s=round(T/3546900,4),held=round(R[4],4),tape=tape),d
def log(e):
    e["at"]=time.strftime("%H:%M");open(LOG,"a").write(json.dumps(e)+"\n");print(json.dumps(e))
if __name__=="__main__":
    w=sys.argv[1];K=json.load(open(BASE)) if os.path.exists(BASE) else None
    if w=="hand":
        e=dict(kind="hand",name=sys.argv[2],why=sys.argv[3],**{k:(float(v) if re.fullmatch(r"[\d.]+",v) else v) for k,v in (a.split("=",1) for a in sys.argv[4:])});log(e);sys.exit()
    if w=="start":                                    # what the loop starts from
        npz=sys.argv[2];env=dict(a.split("=") for a in sys.argv[3:]);r,d=score(npz,env);shutil.rmtree(d);assert r["built"] and r["different"]==0,r
        K=dict(npz=os.path.abspath(npz),env=env,**r);json.dump(K,open(BASE,"w"),indent=1);log(dict(kind="start",name="where the loop starts",kept=True,after=r));sys.exit()
    name,why=sys.argv[2],sys.argv[3]
    if w=="engine":
        env={**K["env"],**dict(a.split("=") for a in sys.argv[4:])};npz=K["npz"]
    else:
        pt=sys.argv[4];npz=f"{H}/m-{name}.npz";c,o=run([TP,H+"/../teach/export2.py",os.path.abspath(pt),npz],H+"/../teach",t=600);env=K["env"]
        if c:log(dict(kind=w,name=name,why=why,kept=False,after=dict(built=False,why=o[-300:])));sys.exit()
    r,d=score(npz,env);shutil.rmtree(d,ignore_errors=True);before={k:K[k] for k in("T","s","held","tape","same")}
    ok=r.get("built") and r["different"]==0 and r["same"]>0
    if w=="engine":ok=ok and r["T"]<=K["T"]*(1-RU["engine_margin"])
    else:ok=ok and r["held"]<=K["held"]-RU["model_margin_bits"] and r["T"]<=K["T"]*(1+RU["model_slower_allowed"])
    log(dict(kind=w,name=name,why=why,change=sys.argv[4:],before=before,after=r,kept=bool(ok)))
    if ok:K.update(npz=os.path.abspath(npz),env=env,**{k:r[k] for k in("T","s","held","tape","same")});json.dump(K,open(BASE,"w"),indent=1)
