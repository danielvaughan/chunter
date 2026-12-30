"""kern.py: which loop is quickest? The same random ternary sum done three ways on a 128K, with the telly holding things up, and checked against Python."""
import subprocess,random,sys
from skoolkit.cmiosimulator import CMIOSimulator
from skoolkit.pagingtracer import Memory
R=random.Random(1);N=240;ROWS=64;X=[R.randint(-25,25) for _ in range(N)];W=[[R.choice((-1,0,1)) for _ in range(N)] for _ in range(ROWS)]
want=[sum(w*x for w,x in zip(r,X)) for r in W]
def asm(src,name):
    open(name+".asm","w").write(src);subprocess.run(["sjasmplus","--nologo","--msg=err",f"--sym={name}.sym",f"--raw={name}.bin",name+".asm"],check=True)
    return open(name+".bin","rb").read(),{l.split(":")[0]:int(l.split("0x")[1],16) for l in open(name+".sym") if "0x" in l}
def run(code,S,org,data,bank,out,extra=()):
    B=[[0]*16384 for _ in range(8)];B[bank][:len(data)]=list(data)
    b={0x8000:2,0x4000:5}[org&0xC000];o=org&0x3FFF;B[b][o:o+len(code)]=list(code)
    for a,d in extra: B[{2:2,1:5}[a>>14]][a&0x3FFF:(a&0x3FFF)+len(d)]=list(d)
    m=Memory(tuple(B),0x10|bank);c=CMIOSimulator(m,{"PC":S["start"],"SP":0xBFF0},{"iff":0},config={"frame_duration":70908,"int_active":36})
    c.run(None,S["build_end"] if "build_end" in S else S["start"],True) if "build_end" in S else None
    t1=c.registers[25];c.run(None,S["done"],True);t=c.registers[25]
    got=[m[out+2*i]|m[out+2*i+1]<<8 for i in range(ROWS)];got=[g-65536 if g>32767 else g for g in got]
    return t1,t-t1,got==want
def pack5(): return bytes(sum((r[i+j]+1)*3**j for j in range(5)) for r in W for i in range(0,N,5))
G=N//5
LUT=0x8000
def k5(org):
    s=f"""        org ${org:X}
start:  ld ix,XV
        ld h,high LUT
        ld iyl,{G}
bld:    ld e,(ix+0)            ; c=a0, d=a1-2a0, e=a2-2a1-2a0 ...
        ld c,e
        ld a,(ix+1)
        sub c
        sub c
        ld d,a                 ; d1
        ld a,(ix+2)
        sub (ix+1)
        sub (ix+1)
        sub c
        sub c
        ld e,a                 ; d2
        ld a,(ix+3)
        sub (ix+2)
        sub (ix+2)
        sub (ix+1)
        sub (ix+1)
        sub c
        sub c
        ld (d3+1),a
        ld a,(ix+4)
        sub (ix+3)
        sub (ix+3)
        sub (ix+2)
        sub (ix+2)
        sub (ix+1)
        sub (ix+1)
        sub c
        sub c
        ld (d4+1),a
        ld a,128
        sub c
        sub (ix+1)
        sub (ix+2)
        sub (ix+3)
        sub (ix+4)
        ld l,0
        ld iyh,3
b4:     call b81
        dec iyh
        jr z,bn
d4:     add a,0
        jr b4
bn:     ld bc,5
        add ix,bc
        inc h
        dec iyl
        jr nz,bld
build_end:
        ld (sps+1),sp
        ld ix,OUT
        ld iyl,{ROWS}
        ld sp,$C000
row:    ld h,high LUT
        xor a
        ld b,a
        DUP {G//2}
        pop de
        ld l,e
        add a,(hl)
        inc h
        jr nc,$+3
        inc b
        ld l,d
        add a,(hl)
        inc h
        jr nc,$+3
        inc b
        EDUP
        ld (ix+0),a            ; take the 128s off: {G}*128 = ${G*128:X}
        ld a,b
        sub {G//2}
        ld (ix+1),a
        inc ix
        inc ix
        dec iyl
        jp nz,row
sps:    ld sp,0
done:   nop
b81:    call b27
d3:     add a,0
        call b27
        push af
        ld a,(d3+1)
        ld b,a
        pop af
        add a,b
b27:    call b9
        add a,e
        call b9
        add a,e
b9:     DUP 3,I
        ld (hl),a
        inc l
        add a,c
        ld (hl),a
        inc l
        add a,c
        ld (hl),a
        inc l
        IF I<2
        add a,d
        ENDIF
        EDUP
        ret
XV:     ds {N}
OUT     equ $BE00-$8000+${org&0xC000:X}
LUT     equ $8000
"""
    return s
def two(org):
    """2 bits a weight, four to a byte, taken out one at a time: the plain way. 00 nothing, 01 add, 11 take away"""
    return f"""        org ${org:X}
start:  ld ix,OUT
        ld iyl,{ROWS}
        ld de,$C000
row:    ld (keep+1),de
        ld bc,XV
        ld hl,0
        ld iyh,{N//4}
keep:   ld de,0
        push de
        exx
        pop hl
        exx
by:     exx
        ld c,(hl)
        inc hl
        exx
        DUP 4
        exx
        srl c
        jr nc,1F
        srl c
        exx
        ld a,(bc)
        jr nc,2F
        neg
2:      ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        jr 3F
1:      srl c
        exx
3:      inc bc
        EDUP
        dec iyh
        jp nz,by
        exx
        push hl
        exx
        pop de
        ld (ix+0),l
        ld (ix+1),h
        inc ix
        inc ix
        dec iyl
        jp nz,row
done:   nop
XV:     ds {N}
OUT     equ $BE00-$8000+${org&0xC000:X}
"""
def multiples(org):
    """HippoGPT's way (Discourage, MIT), written again: a table of every multiple of each number going in, and a byte a weight that says where in it to look. It holds 15 sizes of weight, not 3"""
    return f"""        org ${org:X}
start:  ld ix,OUT
        ld iyl,{ROWS}
        ld de,$C000
row:    ld h,$80
        ld bc,0
        DUP {N//8}
        DUP 8
        ld a,(de)
        inc de
        ld l,a
        ld a,(hl)
        add a,c
        ld c,a
        inc l
        ld a,(hl)
        adc a,b
        ld b,a
        EDUP
        inc h
        EDUP
        ld (ix+0),c
        ld (ix+1),b
        inc ix
        inc ix
        dec iyl
        jp nz,row
done:   nop
XV:     ds 1
OUT     equ $BE00-$8000+${org&0xC000:X}
"""
def fours(org):
    """c64-llm's way (Emrah Diril, MIT) on a Z80: 81 totals for every four, 16 bits each, a column of weights at a time. Written again, not copied"""
    return f"""        org ${org:X}
start:  ld hl,OUT
        ld de,OUT+1
        ld bc,{2*ROWS-1}
        ld (hl),0
        ldir
        ld d,$80                ; the page of low halves; the high halves are the page after
        exx
        ld de,$C000
        ld b,{N//4}
col:    ld c,{ROWS}
        ld hl,OUT
one:    ld a,(de)
        inc de
        exx
        ld e,a
        ld a,(de)
        inc d
        ex af,af'
        ld a,(de)
        dec d
        ld b,a
        ex af,af'
        exx
        add a,(hl)
        ld (hl),a
        inc hl
        exx
        ld a,b
        exx
        adc a,(hl)
        ld (hl),a
        inc hl
        dec c
        jp nz,one
        exx
        inc d
        inc d
        exx
        dec b
        jp nz,col
done:   nop
XV:     ds 1
OUT     equ $BE00-$8000+${org&0xC000:X}
"""
xb=bytes(x&255 for x in X)
def go(name,src,org,data,bank,extra=None,per=5):
    c,S=asm(src,name);t0,t,ok=run(c,S,org,data,bank,S["OUT"],extra if extra is not None else [(S["XV"],xb)])
    print(f"{name:26} bank {bank}: {t/ROWS/N:6.2f} T a weight, {8*len(data)/ROWS/N:4.2f} bits a weight | right: {ok}",flush=True)
w16=lambda v:(v&65535).to_bytes(2,"little")
P5=pack5();P2=bytes(sum((0 if r[i+j]==0 else 1 if r[i+j]==1 else 3)<<2*j for j in range(4)) for r in W for i in range(0,N,4))
PT=bytearray(256*(N//8))
for i,x in enumerate(X):
    for c in range(-7,8):PT[(i//8)*256+(i&7)*32+(c+7)*2:][:2]=b"";a=(i//8)*256+(i&7)*32+(c+7)*2;PT[a:a+2]=w16(c*x)
PM=bytes((i&7)*32+(c+7)*2 for r in W for i,c in enumerate(r))
T4=bytearray(512*(N//4))
for g in range(N//4):
    for k in range(81):
        v=sum((k//3**j%3-1)*X[g*4+j] for j in range(4))&65535;T4[g*512+k]=v&255;T4[g*512+256+k]=v>>8
P4=bytes(sum((r[g*4+j]+1)*3**j for j in range(4)) for g in range(N//4) for r in W)
for b in (0,1):
    go("fives, 8 bits, popped",k5(0xB000),0xB000,P5,b);go("plain, 2 bits",two(0xB000),0xB000,P2,b)
    go("multiples, a byte each",multiples(0xB000),0xB000,PM,b,[(0x8000,PT)])

N=96;X=X[:N];W=[r[:N] for r in W];want=[sum(w*x for w,x in zip(r,X)) for r in W];P4=bytes(sum((r[g*4+j]+1)*3**j for j in range(4)) for g in range(N//4) for r in W)
go("fours, 16 bits, by column",fours(0xB000),0xB000,P4,0,[(0x8000,T4[:512*(N//4)])]);go("fours, 16 bits, by column",fours(0xB000),0xB000,P4,1,[(0x8000,T4[:512*(N//4)])])
