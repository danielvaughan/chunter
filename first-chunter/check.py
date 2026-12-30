"""check.py: is Chunter still right? Builds the tape again from the weights and looks that it's the one that's here, runs the Z80 against Python on 80 goes, presses the keys, and tries every rude word on its list.
Run it with a Python that's got numpy, Pillow and SkoolKit with its C simulator (about ten seconds; a lot longer without the C one): python3 check.py"""
import subprocess,sys,tempfile,shutil,pathlib,json
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent;bad=[]
with tempfile.TemporaryDirectory() as t:
    t=pathlib.Path(t)
    for f in H.iterdir():
        if f.is_file() and f.suffix in(".py",".asm",".npz",".json"):shutil.copy(f,t)
    shutil.copy(H.parent/"words/tok768.json",t)
    run=lambda *a:subprocess.run([sys.executable,*a],cwd=t,capture_output=True,text=True)
    r=run("make.py","chunter.npz");print(r.stdout.strip()[-200:] or r.stderr)
    if not (t/"chunter.tap").exists() or (t/"chunter.tap").read_bytes()!=(H/"chunter-1.tap").read_bytes():bad.append("the tape isn't the one that's here")
    import importlib;sys.path.insert(0,str(t));import ref
    D=ref.data();R=ref.load(t/"chunter.npz")
    if ref.wordlist(ref.lexkeys(D))!=R.words:bad.append("the word list isn't the one the words make")
    J=[("want.py","chunter.npz","w2.json"),("want.py","chunter.npz","m2.json","more")]
    for j in J:run(*j)
    for a,b in(("w2.json","want.json"),("m2.json","more.json")):
        if json.load(open(t/a))!=json.load(open(H/b)):bad.append(b+" isn't what Python says now")
    J=[("match.py",f,f"{i}/6") for f in("want.json","more.json") for i in range(6)]+[("keys.py","chunter.npz",f"{i*3},{i*3+3}") for i in range(6)]
    with ThreadPoolExecutor(8) as p:O=list(p.map(lambda j:(j,run(*j)),J))
    n=k=0
    for j,r in O:
        l=(r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1]
        if j[0]=="match.py":
            if r.returncode or not l.endswith("different: 0"):bad.append(f"{j}: {l}")
            else:n+=int(l.split()[1])
        elif not l.endswith("wrong 0"):bad.append(f"{j}: {l}")
        else:k+=int(l.split()[1])
    print("the Z80 and Python said the same for",n,"pieces; keys looked at",k,"times");l=run("salt.py").stdout;print(l.strip())
    if "salt "+str(ref.SALT)+" " not in l:bad.append("the number the words start from isn't the one that keeps rude ones out")
print("\n".join(["WRONG:"]+bad) if bad else "All right.");sys.exit(bool(bad))
