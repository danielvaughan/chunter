"""corpus.py OUT.json SITE: Joo's own words, off her public site and nowhere else. One entry a piece, a list of sentences each. SITE is a copy of the site's repository, for its index.html and play pages."""
import re,html,json,sys,pathlib,collections
from html.parser import HTMLParser
S=pathlib.Path(sys.argv[2])
BLOCK={"p","h1","h2","h3","li","div","section","figure","summary","figcaption","button","label","tr","td","option","br","article","details","blockquote","text","main","header","footer","dt","dd"}
class T(HTMLParser):
    def __init__(s,dropLooked=True):
        super().__init__(convert_charrefs=True);s.docs=collections.OrderedDict();s.id="front";s.buf="";s.skip=0;s.stack=[];s.look=0
    def flush(s):
        t=re.sub(r"\s+"," ",s.buf).strip();s.buf=""
        if t and not s.look: s.docs.setdefault(s.id,[]).append(t)
    def handle_starttag(s,tag,a):
        a=dict(a);v=tag in("img","br","input","meta","link","source","hr","path","rect","circle","use","line","wbr")
        if tag in BLOCK: s.flush()
        if tag in("script","style","noscript"): s.skip+=1
        if tag=="p" and "looked" in (a.get("class") or ""): s.look=1
        if tag=="figure" and a.get("id"): s.id=a["id"]
        for k in("alt",):   # the frames' titles are instructions, not sentences
            if a.get(k) and len(a[k])>40 and not s.look: s.docs.setdefault(s.id,[]).append(re.sub(r"(?<![.?!])$",".",re.sub(r"\s+"," ",a[k]).strip()))
    def handle_endtag(s,tag):
        if tag in BLOCK: s.flush()
        if tag=="p": s.look=0
        if tag in("script","style","noscript"): s.skip-=1
        if tag=="figure": s.id="front"
    def handle_data(s,d):
        if not s.skip: s.buf+=d
def parse(t):
    p=T();p.feed(t);p.flush();return p.docs
docs=parse((S/"index.html").read_text(encoding="utf8"))
for f in sorted((S/"play").glob("*.html")):
    t=f.read_text(encoding="utf8",errors="ignore")
    if f.name=="tape.html": continue
    n=f.stem;out=[x for v in parse(t).values() for x in v]
    # words the page puts up itself: whole sentences in quotes in its script
    for m in re.finditer(r'"((?:[^"\\\n]|\\.){25,600})"|\'((?:[^\'\\\n]|\\.){25,600})\'|`((?:[^`\\]|\\.){25,600})`',"\n".join(re.findall(r"(?s)<script[^>]*>(.*?)</script>",t))):
        x=html.unescape(next(g for g in m.groups() if g))
        if re.match(r"[A-Z(][a-z' ]",x) and x.count(" ")>=4 and x.rstrip()[-1:] in ".?!)" and not re.search(r"[{}=<>\\$;_]|=>|function|rgba",x): out.append(re.sub(r"\s+"," ",x))
    docs.setdefault(n,[]).extend(out)
FIX=str.maketrans({"’":"'","‘":"'","“":'"',"”":'"',"–":" to ","—":",","…":"...","\u00a0":" ","×":"x","é":"e","è":"e","ö":"o","ü":"u","ï":"i","â":"a","ê":"e"})
def sents(x):
    x=re.sub(r"\(The picture: (.*?)\)",r" \1 ",x)
    x=x.translate(FIX);return [s.strip() for s in re.split(r"(?<=[.!?])[\"')]*\s+(?=[\"'(]*[A-Z0-9])",x) if s.strip()]
seen=set();O=collections.OrderedDict();raw=0
for k,v in docs.items():
    ps=[]
    for para in v:
        raw+=len(para);keep=[]
        for s in sents(para):
            key=re.sub(r"\W+"," ",s.lower()).strip()
            if key in seen: continue
            seen.add(key);keep.append(s)
        if keep: ps.append(keep)
    if ps: O[k]=ps
json.dump(O,open(sys.argv[1],"w"),indent=0,ensure_ascii=False)
A=[s for v in O.values() for p in v for s in p];print("pieces",len(O),"raw",raw,"kept",sum(len(s)+1 for s in A),"sentences",len(A))
ch=collections.Counter("".join(A));print("".join(c for c,_ in ch.most_common()))
