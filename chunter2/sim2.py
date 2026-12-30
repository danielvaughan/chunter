"""sim.py: Chunter on SkoolKit's Z80, a 128 with the telly holding things up, off the tape's own blocks."""
import sys,os
from skoolkit.pagingtracer import Memory
from skoolkit.cmiosimulator import CMIOSimulator
try:
    from skoolkit import CCMIOSimulator
except ImportError:CCMIOSimulator=None
F=70908
def syms(f="chunter2.sym"):return {l.split(":")[0]:int(l.split("0x")[1],16) for l in open(f) if ": EQU" in l}
class T:
    def __init__(s):s.keys=[0]*8;s.out=[];s.border=0;s.outfe=0;s.out7ffd=0x17;s.outfffd=0;s.ay=[0]*16;s.reg=0
    def read_port(s,r,port,*a):
        if port&1:return 255
        v=0
        for i in range(8):
            if not port>>8+i&1:v|=s.keys[i]
        return 255^v&31^64
    def write_port(s,r,port,v,*a):
        if port&0x8002==0:s.m.out7ffd(v);s.out7ffd=v
        elif port&0xC002==0xC000:s.reg=v
        elif port&0xC002==0x8000:s.out.append((r[25],s.reg,v))
class Machine:
    def __init__(s,tap="chunter2.tap",fast=True,sym="chunter2.sym"):
        s.S=syms(sym);t=open(tap,"rb").read();b=[];i=0
        while i<len(t):n=t[i]+256*t[i+1];b.append(t[i+3:i+1+n]);i+=2+n
        B=[[0]*16384 for _ in range(8)];hot=b[3];B[2][0:len(hot)]=hot;q=s.S["blocks"]-0x8000;k=4
        while hot[q]!=255:
            a=(hot[q+1]|hot[q+2]<<8)&0x3FFF;B[hot[q]][a:a+len(b[k])]=b[k];q+=5;k+=1
        s.t=T();K=CCMIOSimulator if CCMIOSimulator and fast else CMIOSimulator
        s.c=K(Memory(tuple(B),0x17),{"PC":s.S["main"],"SP":0xAFFE,"IY":0x5C3A},{"iff":0,"im":1},config={"frame_duration":F,"int_active":36});s.m=s.t.m=s.c.memory;s.c.set_tracer(s.t);s.r=s.c.registers
    def w(s,a):a=s.S.get(a,a);return s.m[a]|s.m[a+1]<<8
    def poke(s,a,d):
        a=s.S.get(a,a)
        for i,v in enumerate(d):s.m[a+i]=v
    def to(s,l,most=40):
        """on to a label, or give up after so many seconds of its time"""
        a=s.S.get(l,l);end=s.r[25]+most*3546900;s.c.run(s.r[24])      # off the one it's on
        while s.r[24]!=a:
            s.c.trace(s.r[24],a,0,min(end,s.r[25]+10**7),True,None,None,s.t.keys if 0 else None,None,None)
            if s.r[25]>=end:raise TimeoutError(f"never got to {l}: PC {s.r[24]:04x}")
        return s.r[25]
    def go(s,text,seed,temp):
        """as if somebody'd typed it"""
        s.to("ty1");s.poke("tb",text.encode()+b"\0");s.poke("tbl",[len(text)]);s.poke("seed",[seed&255,seed>>8]);s.poke("temp",[temp]);s.r[24]=s.S["runit"];s.r[12]=0xAFFE
    def png(s,f,k=3):
        from PIL import Image
        im=Image.new("RGB",(256,192));p=im.load();b=s.m.banks[5]
        for y in range(192):
            a=(y&192)<<5|(y&7)<<8|(y&56)<<2
            for x in range(256):
                v=b[a+x//8]>>7-x%8&1;c=b[6144+y//8*32+x//8];q=(c&7) if v else c>>3&7;l=255 if c&64 else 205;p[x,y]=(l*(q>>1&1),l*(q>>2&1),l*(q&1))
        im.resize((256*k,192*k),0).save(f)
