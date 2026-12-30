"""prep.py V OUT.json: clean words, cut into V pieces. Real people's names, brands and shouting come out: a line with a capital in the middle that isn't on the list below is left out. (The name of where I work was on the list as well when I ran it. It isn't in this copy, so a line with that in would be left out now.)"""
import json,re,sys,collections,random
V=int(sys.argv[1]);O=json.load(open("corpus-raw.json"))
OKCAP=set("""Spectrum Spectrum's Christmas December January February March April May June July August September October November Monday Tuesday Wednesday Thursday Friday Saturday Sunday Mondays Thursdays Sundays Saturdays Wednesdays Percy Percy's
Manchester Manchester's Macclesfield Macclesfield's Stockport London Leeds Sheffield Bolton Newcastle Paris Japan China Korea Korean Germany German Sweden America American England English French France Dutch Italy Finland Canada Norfolk Lyon Berlin Seoul Mexico India Britain
Dez Dez's Joo Joo's Keith Colin Dot Norman Norman's Pauline Clifford Clifford's Eve Venus Venus's Earth Plough Medlock Ardwick Ancoats Piccadilly Chorlton Winter Hill Easter Mum's Mum AI I I'm I've I'd I'll A4 Hiya Percya
River Street Lane Road Foot Star Oh Well Yes No Mersey Irwell Morning Evening Moon Sun Bank Holiday Year New Northern Polytechnic""".split())
BADWORD=re.compile(r"\b(github|licen[cs]e[ds]?|copyright|javascript|browser|wikipedia|wikimedia|youtube|bbc|google|gpl|jsspeccy|openstreetmap|database|ordnance|noaa|suno|a34eac00x|tda3561a|quick|a minute or two)\b",re.I)
lowseen=collections.Counter(w for v in O.values() for p in v for s in p for w in re.findall(r"(?<![A-Za-z'])[a-z][a-z']*",s))
why=collections.Counter();D=collections.OrderedDict();drop=[]
def ok(s):
    if re.search(r"[^A-Za-z0-9 .,'?!:()\"-]",s): return "odd letters"
    if BADWORD.search(s): return "brand or small print"
    if len(s)<4 or s.count(" ")<1: return "too short"
    if not re.search(r"[.?!][\"')]*$",s): return "not a sentence"
    w=re.findall(r"[A-Za-z0-9][\w']*",s)
    if sum(x.isupper() and len(x)>1 and x not in("AI","A4") for x in w)>0: return "shouting"
    if len(re.findall(r"\d",s))>6: return "numbers"
    for i,x in enumerate(w):
        if x[0].isupper() and x not in OKCAP and lowseen[x.lower()]<3:
            if i and not re.search(r"[\"(:]\s*"+re.escape(x),s): return "a name"
            if not lowseen[x.lower()] and not lowseen[re.sub(r"'.*","",x.lower())]: return "a name first"
    return ""
for k,v in O.items():
    for para in v:
        keep=[]
        for s in para:
            s=s.replace("...","..").replace("..",".") if s.endswith("..") else s.replace("..."," ").replace("  "," ")
            r=ok(s);why[r]+=1
            if r: drop.append((r,s))
            else: keep.append(s)
        if keep: D.setdefault(k,[]).append(" ".join(keep))
def enc(t):
    """capitals become a mark in front of the word, so THE and the share a piece"""
    t=" "+t;return re.sub(r"( ?)([A-Z])",lambda m:"^"+m[1]+m[2].lower(),t)
def dec(t): return re.sub(r"\^( ?)(.)",lambda m:m[1]+m[2].upper(),t)
ids=list(D);random.Random(12).shuffle(ids);tot=sum(len(p) for v in D.values() for p in v);held=[];n=0
for k in ids:
    z=sum(map(len,D[k]))
    if k=="front" or z>9000: continue
    if n>tot*.07: break
    held.append(k);n+=z
tr=[enc(p) for k,v in D.items() if k not in held for p in v];va=[enc(p) for k in held for p in D[k]]
# pieces: pairs joined up, most common first, never across a space or a mark; then everything's cut longest first, which is what the Z80 does
base=["\0","^"]+sorted(set("".join(tr+va))-{"^"})
words=collections.Counter(w for p in tr for w in re.findall(r"\^| ?[a-z']+| ?[0-9]+| ?[^a-z0-9' ^]+| ",p))
W={w:list(w) for w in words};P=list(base)
while len(P)<V:
    c=collections.Counter()
    for w,n in words.items():
        q=W[w]
        for a,b in zip(q,q[1:]): c[a+b]+=n
    a=None
    for (x,n) in c.most_common():
        if x not in P: a=x;break
    P.append(a)
    for w in W:
        q=W[w];i=0;o=[]
        while i<len(q):
            if i+1<len(q) and q[i]+q[i+1]==a:o.append(a);i+=2
            else:o.append(q[i]);i+=1
        W[w]=o
ML=max(map(len,P));ix={p:i for i,p in enumerate(P)}
def tok(t):
    o=[];i=0
    while i<len(t):
        for l in range(min(ML,len(t)-i),0,-1):
            if t[i:i+l] in ix:o.append(ix[t[i:i+l]]);i+=l;break
    return o
T=[tok(p) for p in tr];H=[tok(p) for p in va]
if __name__=="__main__":
    json.dump(dict(pieces=P,train=T,held=H,held_ids=held,train_text=[dec(p)[1:] for p in tr],held_text=[dec(p)[1:] for p in va]),open(sys.argv[2],"w"))
    print(why);print("V",V,"train chars",sum(map(len,tr)),"tokens",sum(map(len,T)),"held chars",sum(map(len,va)),"tokens",sum(map(len,H)),"paras",len(T),len(H),"held",held)
    print("chars a token",sum(map(len,tr))/sum(map(len,T)),"longest",ML,"unused",sum(1 for i in range(V) if i not in {x for t in T for x in t}),"base",base)
    if V==512: open("dropped.txt","w").write("\n".join(f"{a}: {b}" for a,b in sorted(drop)))
