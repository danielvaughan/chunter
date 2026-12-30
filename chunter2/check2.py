"""check2.py: is Chunter 2 still right? Builds the tape again from the weights and looks that it's the one that's here, runs the Z80 against Python on all sixteen starts and with keys pressed, and looks that the word list still starts from the number that keeps rude words out.
Run it with python3 check2.py (SkoolKit with its C simulator: about a minute)."""
import subprocess,sys,tempfile,shutil,pathlib,json,re
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent;bad=[]
with tempfile.TemporaryDirectory() as t:
    t=pathlib.Path(t)
    for f in H.iterdir():
        if f.is_file() and f.suffix in(".py",".asm",".inc",".npz",".json"):shutil.copy(f,t)
    shutil.copy(H.parent/"words/tok768.json",t)
    run=lambda *a:subprocess.run([sys.executable,*a],cwd=t,capture_output=True,text=True)
    r=run("make2.py","chunter2.npz");print((r.stdout+r.stderr).strip()[-200:])
    new=(t/"chunter2.tap").read_bytes() if (t/"chunter2.tap").exists() else b""
    if new!=(H.parent/"chunter.tap").read_bytes():bad.append("the tape isn't the one that's here")
    run("want2.py","chunter2.npz","want.json","16")
    with ThreadPoolExecutor(12) as p:O=list(p.map(lambda k:run("match2.py","want.json",f"{k}/6"),range(6)));K=list(p.map(lambda i:run("keys2.py","chunter2.npz",f"{i*3},{i*3+3}"),range(6)))
    k=0
    for r in K:
        l=(r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1]
        if not l.endswith("wrong 0"):bad.append("keys: "+l)
        else:k+=int(l.split()[1])
    n=0
    for r in O:
        l=(r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1];m=re.search(r"same: (\d+).*different: (\d+)",l)
        if r.returncode or not m or m[2]!="0":bad.append(l)
        else:n+=int(m[1])
    print("the Z80 and Python said the same for",n,"pieces; with keys pressed, its head looked at",k,"times");l=run("salt.py").stdout;print(l.strip()[-200:])
    sys.path.insert(0,str(t));import ref
    if "salt "+str(ref.SALT)+" " not in l:bad.append("the number the words start from isn't the one that keeps rude ones out")
print("\n".join(["WRONG:"]+bad) if bad else "All right.");sys.exit(bool(bad))
