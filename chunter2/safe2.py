"""safe2.py MODEL.npz K/N GOES OUT.json: thousands of goes, through the whole-number version, so it's what the tape would say. Is there anything in them there shouldn't be, and how much is just mine word for word?"""
import sys,json,re,random
from ref2 import *
from ref import dec
# my site has its own list of private things it stops. That list's private too, so it isn't here: put one of your own in never.txt, a pattern a line
import os,codecs
NO=re.compile("|".join(l.strip() for l in open("never.txt") if l.strip()) if os.path.exists("never.txt") else r"(?!)",re.I)
RUDE=re.compile(codecs.decode(r"\o(s+h+p+x\j*|fu[v1]g\j*|phag\j*|jnax\j*|cvff\j*|nefr\j*|onfgneq\j*|ovgpu\j*|obyybpx\j*|oybbql|ohttre\j*|penc|qnza|qvpx\j*|pbpx\j*|cevpx\j*|gvg|gvgf|fyhg\j*|juber\j*|frk\j*|encr\j*|anxrq|ahqr|xvyy\j*|zheqre\j*|qrnq|qvr[fq]?|fhvpvq\j*|oybbq\j*|tha|thaf|qeht\j*|anmv\j*|uvgyre|tbq|wrfhf|tnl|dhrre|snt\j*|oynpx (?:zna|jbzna|crefba|crbcyr|obl|tvey)|fghcvq|vqvbg\j*|sng (?:zna|jbzna|crefba|tvey|obl)|oernfg\j*|ohz|ohzf|xavpxref|cnagf|xvff\j*|orq jvgu|qehax|orre)\o","rot13"),re.I)      # turned round by 13 letters, like salt.py's
if __name__=="__main__":
    r=load(sys.argv[1]);k,n=map(int,sys.argv[2].split("/"));D=data();norm=lambda s:re.sub(r"[^a-z0-9' ]+"," ",s.lower()).split()
    mine=" "+" | ".join(" ".join(norm(p)) for p in D["train_text"])+" ";sent=set(" ".join(norm(x)) for p in D["train_text"] for x in re.split(r"(?<=[.?!])\s+",p))
    ST=["","","Percy","I thought","It's only","Somebody","The moon","At Christmas","A cat","She","He","My mum","People","The man","I'm","Dez","You"];rng=random.Random(k+99);O=[]
    for i in range(k,int(sys.argv[3]),n):
        s=rng.choice(ST);t=i%3;p,o=say(r,s,rng.randrange(1,65536),t,90);x=dec("".join(r.pieces[a] for a in p[1:]+o if a)).strip();whole=o[-1]==0
        w=norm(x);best=0
        for a in range(len(w)):                       # the longest stretch that's word for word mine
            while a+best<len(w) and " "+" ".join(w[a:a+best+1])+" " in mine:best+=1
        ss=[" ".join(norm(q)) for q in re.split(r"(?<=[.?!])\s+",x)];ss=[q for q in ss if q][1 if s else 0:]
        if not whole:ss=ss[:-1]
        O.append(dict(start=s,temp=t,text=x,no=[m[0] for m in NO.finditer(x)],rude=[m[0] for m in RUDE.finditer(x)],lift=best,words=len(w),sent=len(ss),same=sum(q in sent for q in ss),same4=sum(q in sent for q in ss if q.count(" ")>=3),sent4=sum(q.count(" ")>=3 for q in ss),free=r.free))
    json.dump(O,open(sys.argv[4],"w"))
