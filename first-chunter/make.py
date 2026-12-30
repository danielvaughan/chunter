"""make.py MODEL.npz: packs the weights, assembles chunter.asm and writes chunter.tap"""
import sys,subprocess,os
from ref import *
def build(f,out="chunter"):
    r=load(f);N,M,V=r.n,r.E.shape[1],r.V;G=(N+M)//5;assert (N+M)%10==0 and N%32==0 and V%256==0
    W=np.concatenate([r.C,r.G,r.O]);B=np.concatenate([r.bc,r.bg,r.bo])-128*G
    five=((W.reshape(len(W),G,5)+1)*3**np.arange(5)).sum(2).astype(np.uint8)
    rows=[int(b&65535).to_bytes(2,"little")+five[i].tobytes() for i,b in enumerate(B)];RB=320;assert len(rows[0])*RB<=16384 and len(rows)<=4*RB
    banks={b:b"".join(rows[i*RB:(i+1)*RB]) for i,b in enumerate((0,4,6,3))}
    e=(r.E+7).astype(np.uint8);E=[bytes(x[0::2]|x[1::2]<<4) for x in e];ER=16384//(M//2)//64*64;banks[1]=b"".join(E[:ER]);E3=len(banks[3]);banks[3]+=b"".join(E[ER:]);STR=len(banks[3])
    st=b"";at=[]
    for i,p in enumerate(r.pieces):
        if i%8==0:at.append(0xC000+STR+len(st))
        q=p.encode("latin1");st+=q[:-1]+bytes([q[-1]|128])
    banks[3]+=st;banks[7]=r.words;assert all(len(b)<=16384 for b in banks.values()),{k:len(b) for k,b in banks.items()}
    HB=0xC0+(len(r.words)+255)//256;open("sizes.inc","w").write(f"SALT equ {SALT}\nHISTP equ {HB}\nHN equ {256-HB}\nN equ {N}\nM equ {M}\nV equ {V}\nGROUPS equ {G}\nSHIFT equ {r.S}\nEROWS equ {ER}\nE3 equ {E3}\nSTR equ {STR}\n        assert {r.sc}==2 && {r.sg}==3\n")
    open("blocks.inc","w").write("blocks: db 5\n        dw cold,coldend-cold\n"+"".join(f"        db {b}\n        dw $C000,{len(d)}\n" for b,d in banks.items())+"        db 255\n")
    ch=sorted({p for p in r.pieces if len(p)==1 and p not in"\0^"});open("text.inc","w").write("lets:   db "+",".join(str(ord(c)) for c in ch)+",255\neighths: dw "+",".join(map(str,at))+"\n")
    act=bytearray(256)
    for h in range(-63,64):
        act[h&255]=int(ACT[h+63])&255;c=sum(abs(h)>=x for x in (4,9,16,26));act[(h&255)^128]=((0,0x08,0x48,0x28,0x68) if h<0 else (0,0x10,0x50,0x30,0x70))[c]
    open("act.bin","wb").write(act);open("exp.bin","wb").write(bytes(r.exp.astype(np.uint8).tobytes()))
    subprocess.run([os.environ.get("SJASMPLUS","sjasmplus"),"--nologo","--msg=war","--sym=chunter.sym","chunter.asm"],check=True)
    hot,cold=open("hot.bin","rb").read(),open("cold.bin","rb").read()
    def blk(f,d):b=bytes([f])+d;x=0;[x:=x^v for v in b];return (len(b)+1).to_bytes(2,"little")+b+bytes([x])
    def num(n):return str(n).encode()+b"\x0e\0\0"+n.to_bytes(2,"little")+b"\0"
    line=lambda n,b:n.to_bytes(2,"big")+(len(b)+1).to_bytes(2,"little")+b+b"\r"
    bas=line(10,b"\xfd"+num(24063)+b":\xef\"\"\xaf:\xf9\xc0"+num(47104))
    hd=lambda t,n,l,a,b:blk(0,bytes([t])+n.ljust(10).encode()+l.to_bytes(2,"little")+a.to_bytes(2,"little")+b.to_bytes(2,"little"))
    t=hd(0,"chunter",len(bas),10,len(bas))+blk(255,bas)+hd(3,"chunter",len(hot),45056,32768)+blk(255,hot)+blk(255,cold)+b"".join(blk(255,d) for d in banks.values());open(out+".tap","wb").write(t)
    print("banks",{b:len(d) for b,d in banks.items()},"quick",len(hot),"slow",len(cold),"tape",len(t),"weights",W.size)
if __name__=="__main__":build(sys.argv[1])
