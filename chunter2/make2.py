"""make2.py MODEL.npz [OUT]: packs the second Chunter, writes its tables, puts chunter2.asm together, assembles it and writes the tape"""
import sys,subprocess,os,re,numpy as np
from ref2 import *
UNC=(0,4,6);CON=(1,3);WT=os.environ.get('WT','1')=='1';BS=os.environ.get('BS','1')=='1';DS=os.environ.get('DS','1')=='1';hkfix=[]            # banks that the telly doesn't hold up, and the ones it does (1 3 5 7 on a 128)
def enc_row(w,b,gk):
    """bias, then gk from the first 120, then gk from the rest, and a nought to make it even"""
    o=[b&255]
    for h in (0,1):
        q=w[h*120:(h+1)*120];ix=[i|(128 if q[i]<0 else 0) for i in np.flatnonzero(q)];assert len(ix)<=gk,(len(ix),gk);o+=ix+[120]*(gk-len(ix))
    if len(o)%2:o.append(120)
    return bytes(o)
def rowcode(gk):
    """the code for one row: each pair of bytes is pop de and two looks and adds"""
    L=1+2*gk+((1+2*gk)%2==1);o=[]
    for p in range(0,L,2):
        o.append("        pop de")
        for j,r in ((p,"e"),(p+1,"d")):
            if j==0:o.append("        ld a,e")
            elif j>2*gk:pass
            else:
                if j==gk+1:o.append("        inc h")
                o+= [f"        ld l,{r}","        add a,(hl)"]
    return "\n".join(o)+"\n",L
def build(f,out="chunter2"):
    r=load(f);N,M,V=r.n,r.E.shape[1],r.V;gk=int(r.gk);assert N+M==240 and N>=120 and M%2==0 and V==768
    code,RL=rowcode(gk);open("rowcode.inc","w").write(code)
    # blocks of rows
    B=[("C",b"".join(enc_row(r.C[i],int(r.bc[i]),gk) for i in range(N)),1),("G",b"".join(enc_row(r.G[i],int(r.bg[i]),gk) for i in range(N)),1),("Q",b"".join(enc_row(r.Q[i],int(r.bq[i]),gk) for i in range(r.K)),1)]
    for d,(a,n) in enumerate(r.drawers):B.append((f"D{d}",b"".join(enc_row(r.O[a+i],int(r.bo[a+i]),gk) for i in range(n)),2))
    e=(r.E+7).astype(np.uint8);E=b"".join(bytes(x[0::2]|x[1::2]<<4) for x in e);EC=[E[i*128*(M//2):(i+1)*128*(M//2)] for i in range(6)]
    st=b"";at=[]
    for i,p in enumerate(r.pieces):
        if i%8==0:at.append(len(st))
        q=p.encode("latin1");st+=q[:-1]+bytes([q[-1]|128])
    used={b:0 for b in UNC+CON};place={}
    def put(name,data,banks):
        for b in banks:
            if used[b]+len(data)<=16384:place[name]=(b,0xC000+used[b]);used[b]+=len(data);return
        raise SystemExit(f"no room for {name} ({len(data)})")
    for n,d,_ in B:put(n,d,(CON+UNC) if os.environ.get('SLOW') and n in('C','G') else UNC+CON)                            # the rows go where they're quickest, the drawers used most first
    for i,c in enumerate(EC):put(f"E{i}",c,CON+UNC)
    assert len(st)<=0xA800-0x9C00;place["S"]=(7,0x9C00)            # the letters go at $9C00, under the stack
    banks={b:bytearray() for b in UNC+CON}
    for n,d,_ in B+[(f"E{i}",c,0) for i,c in enumerate(EC)]:
        b,a=place[n];assert len(banks[b])==a-0xC000;banks[b]+=d
    banks[7]=bytearray(r.words);HB=0xC0+(len(r.words)+255)//256
    lb,la=place["S"]
    # tables, at $8000
    T=bytearray(0x1C00);P=lambda k:k*256
    for h in range(-63,64):
        a=int(r.ACT[h+63]);T[P(5)+(h&255)]=a&255;c=sum(abs(h)>=x for x in (4,9,16,26));T[P(5)+((h&255)^128)]=((0,0x08,0x48,0x28,0x68) if h<0 else (0,0x10,0x50,0x30,0x70))[c]
    T[P(2):P(3)]=bytes(int(x)&255 for x in r.CT);T[P(3):P(4)]=bytes(int(x)&255 for x in r.GT);T[P(4):P(5)]=bytes(range(256))
    T[P(6):P(9)]=bytes(r.exp.astype(np.uint8).ravel())
    for g in range(r.gl+1):T[P(9+g):P(10+g)]=bytes(int(np.round((((i+128)%256-128)*g)/r.gl))&255 for i in range(256))
    gp=9+r.gl+1
    for i in range(N):a=0x5800+32*(1+i//24)+i%24;T[P(gp)+i]=a&255;T[P(gp+1)+i]=a>>8
    T+=bytes(0x9C00-0x8000-len(T))+st
    if WT:                                          # where each of the 256 word lists starts, so it needn't walk past the others
        T+=bytes(0xA800-0x8000-len(T));o=0;wl=bytearray(512)
        for b in range(256):wl[b]=(0xC000+o)&255;wl[256+b]=(0xC000+o)>>8;o+=1+2*r.words[o]
        T+=wl
    open("tables.bin","wb").write(T)
    eq=dict(N=N,M=M,V=V,KD=r.K,GK=gk,RL=RL,GL=r.gl,LB=lb,HISTP=HB,HN=256-HB,SALT=SALT,XA=0x8000,XB=0x8100,CT=0x8200,GT=0x8300,ID=0x8400,ACT=0x8500,EXP=0x8600,UP=0x8900,GRL=0x8000+P(gp),GRH=0x8000+P(gp+1),
            ZQ=0x8000+P(gp+2),PQ=0x8000+P(gp+3),ZP=0x8000+P(gp+4),PP=0x8000+P(gp+5),CZ=0x8000+P(gp+6),GZ=0x8000+P(gp+7),HD=0x8000+P(gp+8))
    assert eq["HD"]<0xA000
    open("sizes2.inc","w").write("".join(f"{k} equ {v}\n" for k,v in eq.items()))
    blks=[place["C"]+(N,),place["G"]+(N,),place["Q"]+(r.K,)]+[place[f"D{d}"]+(n,) for d,(a,n) in enumerate(r.drawers)]
    inc="blks:\n"+"".join(f"        db {b},{n}\n        dw {a}\n" for b,a,n in blks)+"dfirst: dw "+",".join(str(a) for a,n in r.drawers)+"\n"
    inc+="echunk:"+"".join(f"\n        db {place[f'E{i}'][0]}\n        dw {place[f'E{i}'][1]}" for i in range(6))+"\n"
    open("blks.inc","w").write(inc)
    open("blocks.inc","w").write("blocks: db 5\n        dw cold,coldend-cold\n"+"".join(f"        db {b}\n        dw $C000,{len(d)}\n" for b,d in banks.items() if len(d))+"        db 255\n")
    ch=sorted({p for p in r.pieces if len(p)==1 and p not in"\0^"});open("text.inc","w").write("lets:   db "+",".join(str(ord(c)) for c in ch)+",255\neighths: dw "+",".join(str(la+a) for a in at)+"\n")
    asm(out);hot,cold=open("hot.bin","rb").read(),open("cold.bin","rb").read();S={l.split(":")[0]:int(l.split("0x")[1],16) for l in open(out+".sym") if ": EQU" in l}
    def blk(f,d):b=bytes([f])+d;x=0;[x:=x^v for v in b];return (len(b)+1).to_bytes(2,"little")+b+bytes([x])
    def num(n):return str(n).encode()+b"\x0e\0\0"+n.to_bytes(2,"little")+b"\0"
    line=lambda n,b:n.to_bytes(2,"big")+(len(b)+1).to_bytes(2,"little")+b+b"\r"
    bas=line(10,b"\xfd"+num(24063)+b":\xef\"\"\xaf:\xf9\xc0"+num(S["start"]))
    hd=lambda t,n,l,a,b:blk(0,bytes([t])+n.ljust(10).encode()+l.to_bytes(2,"little")+a.to_bytes(2,"little")+b.to_bytes(2,"little"))
    t=hd(0,"chunter",len(bas),10,len(bas))+blk(255,bas)+hd(3,"chunter",len(hot),0x8000,32768)+blk(255,hot)+blk(255,cold)+b"".join(blk(255,bytes(d)) for b,d in banks.items() if len(d));open(out+".tap","wb").write(t)
    print("banks",{b:len(d) for b,d in banks.items()},"quick",len(hot),"slow",len(cold),"tape",len(t),"weights that aren't nought",sum(int((x!=0).sum()) for x in (r.C,r.G,r.O,r.Q)),"row",RL,"bytes")
    print("where:",{k:v[0] for k,v in place.items()})
def asm(out):
    """chunter2.asm: the first one's cold half, with the new hot half and the face"""
    v1=open("chunter.asm").read().split("\n");L=lambda pat:next(i for i,l in enumerate(v1) if re.match(pat,l))
    head=v1[:L(r"\s+org \$B000")];hotkeep=v1[L(r"\s+org \$B000"):L(r"; ---------------- the sum")]
    start=v1[L(r"start:"):L(r"hotend:")+1];cold=v1[L(r"; =+ bank 5"):]
    H=["; Chunter 2: a small language model for a Spectrum 128. By Joo, 30 December 2026.",
       "; The second one. 192 numbers that remember, and a weight that isn't nought is one byte. It chooses a drawer and then a",
       "; piece out of it, so it only works out a few dozen of the 768. And it's got a face.",
       "        device zxspectrum128","        include \"sizes2.inc\"",
       "LC      equ $7000","LA      equ LC+512","SC      equ LC+1024","SA      equ LC+1536","TX      equ $7800","OW      equ $7A00","TOP     equ $AFFE",
       "YOURS   equ $45","ITS     equ $46","Q       equ N","GROUPS  equ 0",
       "        org $8000","        incbin \"tables.bin\""]
    hk="\n".join(l for l in hotkeep if "LUT" not in l)
    if BS:                                      # the board's four lines: a copy of what's there, at $9B00, and a letter's only printed if it's different
        hk=hk.replace("prc:    push af\n        push hl\n        push de","""prc:    push af
        push hl
        push af
        ld a,d
        sub 18
        cp 4
        jr nc,pr8
        rrca
        rrca
        rrca
        or e
        ld l,a
        ld h,$9B
        pop af
        cp (hl)
        jr nz,pr7
        set 7,l
        ld a,b
        cp (hl)
        jr nz,pr6
        pop hl
        pop af
        ret
pr7:    ld (hl),a
        set 7,l
pr6:    ld (hl),b
        pop hl
        pop af
        push af
        push hl
        jr pr9
pr8:    pop af
pr9:    push de""",1)
        assert "pr9:" in hk
    hk=hk.split("\n")
    vars_=["tok:    dw 0","tot:    dw 0","seed:   dw 1","temp:   db 1","q0:     dw 0","qt:     dw 0","p0:     dw 0","pq:     db 0","pi:     db 0","drw:    db 0","a1:     db 0","dn:     db 0","ox:     db 0","ft:     dw 0","fn:     db 0","stage:  db 0",
           "        include \"blks.inc\"","        include \"face.inc\""]
    st=[l.replace("assert $<=HD","assert $<=$C000") for l in start]
    c="\n".join(cold)
    def cut(a,b,new=""):
        nonlocal c;i=c.index(a);j=c.index(b,i);c=c[:i]+new+c[j:]
    cut("; dice: a xorshift","; ---- pieces")                    # dice, choose, piece, renew, rewind: all in the hot half now
    cut("; others: the three likeliest","; ---- what you typed")
    if WT:cut("        ld hl,$C000\n        ld b,a\n        or a\n        jr z,ha2","ha2:    ld b,(hl)","        ld l,a\n        ld h,$A8\n        ld a,(hl)\n        inc h\n        ld h,(hl)\n        ld l,a\n")
    if BS:
        hkfix.append(1)
    if DS:                                      # lay the text out from the start of its last line, not from the top
        old="""draw:   ld hl,LC
        ld de,LC+1
        ld bc,319
        ld (hl)," "
        ldir
        ld hl,LA
        ld de,LA+1
        ld bc,319
        ld (hl),7
        ldir
        ld hl,TX
        ld de,LC
        ld c,0                          ; is a capital wanted?
"""
        assert old in c;c=c.replace(old,"""draw:   ld a,(dtop)
        or a
        jr z,dw1
        xor a
        ld (dtop),a
        ld (lsc),a
        ld hl,TX
        ld (lsh),hl
        ld hl,LC
        ld (lsd),hl
        ld hl,LC+320
        ld (dend),hl
dw1:    ld de,(lsd)                     ; clear from there to where it ended last time: after that it's clear already
        ld (lsd0),de
        ld hl,(dend)
        or a
        sbc hl,de
        ld b,h
        ld c,l
        ld a,b
        or c
        jr z,dw2
        push bc
        push de
        ld h,d
        ld l,e
        ld (hl)," "
        dec bc
        ld a,b
        or c
        jr z,dw3
        inc de
        ldir
dw3:    pop hl
        inc h
        inc h
        pop bc
        ld (hl),7
        dec bc
        ld a,b
        or c
        jr z,dw2
        ld d,h
        ld e,l
        inc de
        ldir
dw2:    ld hl,(lsh)
        ld de,(lsd)
        ld a,(lsc)
        ld c,a
""")
        old="dr7:    ld a,b\n";assert old in c;c=c.replace(old,"""dr7:    ld a,e
        and 31
        jr nz,dr7a
        ld (lsh),hl
        ld (lsd),de
        ld a,c
        ld (lsc),a
dr7a:   ld a,b
""")
        old="dr9:    ld (curs),de\n        ld hl,LC\n        ld de,$0900\n";assert old in c;c=c.replace(old,"""dr9:    ld (curs),de
        ld h,d                          ; the next time, it's only clear from the end of this line on
        ld a,e
        or 31
        ld l,a
        inc hl
        ld de,(dend)
        ld (dend),hl
        push hl
        or a
        sbc hl,de
        pop hl
        jr nc,dr9a
        ex de,hl                        ; it was longer last time (you went back): look as far as it went then, or what's gone stays
dr9a:   ld a,h                          ; and it only looks as far as this row
        and 1
        add a,a
        add a,a
        add a,a
        ld b,a
        ld a,l
        rlca
        rlca
        rlca
        and 7
        add a,b
        add a,9
        cp 18
        jr c,$+4
        ld a,18
        ld (ddr+1),a
        ld hl,(lsd0)
        ld a,l
        and 224
        ld l,a
        ld a,h
        and 1
        ld d,a
        ld a,l
        rlca
        rlca
        rlca
        ld e,a
        ld a,d
        add a,a
        add a,a
        add a,a
        add a,e
        add a,9
        ld d,a
        ld e,0
""")
        old="        inc d\n        ld a,d\n        cp 18\n        jr nz,dd1\n";assert old in c;c=c.replace(old,"        inc d\n        ld a,d\nddr:    cp 18\n        jr c,dd1\n")
        old="restore:call here\n";assert old in c;c=c.replace(old,"restore:ld a,1\n        ld (dtop),a\n        call here\n")
        old="        call seal\n        call draw\n        call board\nwait:";assert old in c;c=c.replace(old,"        ld a,1\n        ld (dtop),a\n        call seal\n        call draw\n        call board\nwait:")
        old="blank:  ld hl,SC ";assert old in c;c=c.replace(old,"blank:  ld a,1\n        ld (dtop),a\n        ld hl,SC ")
        c=c.replace("coldend:","dtop:   db 1\nlsc:    db 0\nlsh:    dw TX\nlsd:    dw LC\nlsd0:   dw LC\ndend:   dw LC+320\ncoldend:")
    c=c.replace("next:   call likely\n        call choose","next:   call choose")
    c=c.replace("getp:   ld a,3\n","getp:   ld a,LB\n").replace("ld hl,$C000+STR+1","ld hl,$9C00+1")
    c=c.replace("th1:    ld a,(bki)\n        ld c,a\n        add a,a\n        add a,a\n        add a,a\n        add a,c\n        add a,c                         ; tens\n        ld c,a\n        ld a,ROWSB\n        ld hl,left\n        sub (hl)\n        add a,c                         ; how many lots so far, up to 36\n        srl a\n        srl a\n        cp 8",
                "th1:    ld a,(stage)\n        inc a\n        ld (stage),a\n        add a,a\n        cp 8")
    assert "bki" not in c,"think"
    c=c.replace("blank:  ld hl,SC","blank:  ld hl,SC").replace("        ld de,$0800\n        ld b,7\nbl1:","        ld de,$0900\n        ld b,7\nbl1:")
    c=c.replace("        ld hl,m_head\n        ld de,$0700","        ld hl,m_head\n        ld de,$0000").replace("        ld hl,m_none\n        ld de,$0700","        ld hl,m_none\n        ld de,$0000")
    # the head's grid: 24 across and 8 down, and the robot beside it
    i=c.index("        ld hl,$4020                     ; faint lines");j=c.index("        call quiet",i)
    c=c[:i]+"""        ld de,$0100                     ; faint lines, so its head's a grid: 24 across, 8 down
mg1:    call scr
        ld b,7
mg2:    ld (hl),1
        inc h
        djnz mg2
        ld (hl),255
        inc e
        ld a,e
        cp 24
        jr nz,mg1
        ld e,0
        inc d
        ld a,d
        cp 9
        jr nz,mg1
        ld hl,$9B00                     ; nothing on the board yet
        ld de,$9B01
        ld bc,255
        ld (hl),255
        ldir
        ld hl,XA                        ; nothing going in to the sum yet, and 120's always nought
        ld de,XA+1
        ld bc,511
        ld (hl),0
        ldir
        call robot
"""+c[j:]
    c=c.replace("""        ld hl,$5820                     ; nothing in its head yet
        ld bc,$C001
ng0:    ld (hl),c
        inc l
        djnz ng0
""","""        push af
        push de
        ld hl,GRL                       ; nothing in its head yet
ng0:    ld e,(hl)
        inc h
        ld d,(hl)
        dec h
        ld a,1
        ld (de),a
        inc l
        ld a,l
        cp N
        jr nz,ng0
        pop de
        pop af
""")
    assert "ng0:    ld e,(hl)" in c
    c=c.replace("nx1:    call draw\n        call board\n        call hum","nx1:    call draw\n        call board\n        call hum\n        call faceS")
    c=c.replace("wait:   ld a,1\n        ld (held),a","wait:   call faceW\n        ld a,1\n        ld (held),a").replace("ended:  ld a,2\n","ended:  call faceE\n        ld a,2\n")
    assert "ty2:    cp 60\n" in c;c=c.replace("ty2:    cp 60\n","ty2:    cp 44\n")      # a start fits a line and a half, so it doesn't run into the numbers, and it's read in under 3 seconds
    old="        call draw\n        call board\nwait:   call faceW\n";assert old in c;c=c.replace(old,"        call draw\n        call board\n        call fsync\n        call faceS                      ; and the face goes back with it\nwait:   call faceW\n")
    old="        ld a,ITS\n        ld (whose),a\n        jp nx1\n";assert c.count(old)==1;c=c.replace(old,"        ld a,ITS\n        ld (whose),a\n        call fsync\n        jp nx1\n")
    c=c.replace("ts2:    ld b,$68\n","ts2:    call faceT\n        ld b,$68\n")
    c=c.replace("        push ix\n        call help\n        pop ix","        push ix\n        call help\n        call fbrows\n        pop ix")
    c=c.replace('m_name: db "CHUNTER  a small language model",0','m_name: db "CHUNTER  a small LM",0')
    c=c.replace('m_head: db "It\'s got 192 numbers in its head",0','m_head: db "CHUNTER: its 192 numbers",0').replace('m_none: db "192 numbers, nothing in them yet",0','m_none: db "CHUNTER: an empty head  ",0')
    c=c.replace("coldend:","        include \"face2.asm\"\ncoldend:")
    moved=[]
    for nm in [x for x in os.environ.get("MOVE","").split(",") if x]:      # routines moved out of bank 5, where the telly holds them up, to $B000 on
        i=c.index("\n"+nm+":")+1;j=c.index("\n; ",i)                       # from its label to the next comment that starts a routine
        k=c.rindex("\n\n",0,i) if "\n\n" in c[:i] else i
        moved.append(c[i:j+1]);c=c[:i]+c[j+1:]
    hot="hot2.asm"
    if os.environ.get("UQ","1")=="1":                  # upd with put inside it, in two loops, one for each page of numbers: no call, no pushes, no asking which page
        q=open(hot).read();i=q.index("upd:    ld hl,HD");j=q.index("; put:")
        def body(e,pg):return f"""        ld h,high CZ
        ld a,(hl)
        ld h,high HD
        sub (hl)
        ld e,a
        ld h,high GZ
        ld a,(hl)
        add a,high UP
        ld d,a
        ld a,(de)
        ld h,high HD
        add a,(hl)
        ld (hl),a
        ld c,a
        ld e,a
        ld d,high ACT
        ld a,(de)
        ld e,{e}
        ld d,high {pg}
        ld (de),a
        set 7,e
        neg
        ld (de),a
        ld a,c
        xor 128
        ld e,a
        ld d,high ACT
        ld a,(de)
        ld h,high GRL
        ld e,(hl)
        inc h
        ld d,(hl)
        ld (de),a
"""
        q=q[:i]+"upd:    ld hl,HD\nuq1:\n"+body("l","XA")+"        inc l\n        ld a,l\n        cp 120\n        jp nz,uq1\n        ld b,0\nuq2:\n"+body("b","XB")+"        inc l\n        inc b\n        ld a,l\n        cp N\n        jp nz,uq2\n        ret\n"+q[j:]
        hot="hotq.asm";open(hot,"w").write(q)
    if os.environ.get("WC","1")=="1":                  # the word so far is hashed once a choice, not once for every piece it tries
        q=open(hot).read()
        q=q.replace("choose: ld hl,ZQ\n","choose: xor a\n        ld (wok),a\n        ld hl,ZQ\n",1).replace("others: xor a\n","others: xor a\n        ld (wok),a\n",1)
        assert q.count("ld (wok),a")==2
        hot="hotw.asm";open(hot,"w").write(q)
        old="""okp:    call getp
        call wrun
        ld a,(pb)"""
        assert old in c;c=c.replace(old,"""okp:    call getp
        ld a,(wok)
        or a
        jr nz,okc
        call wrun
        ld a,b
        ld (wb),a
        call hash0
        call hashw
        ld hl,(ha)
        ld (wha),hl
        ld a,(hb)
        ld (whb),a
        ld a,1
        ld (wok),a
okc:    ld a,(wb)
        ld b,a
        ld a,(pb)""")
        old="""        jr nz,ok1
        call hash0
        call hashw
        ld c,128"""
        assert old in c;c=c.replace(old,"""        jr nz,ok1
        call wget
        ld c,128""")
        old="""okm:    call hash0
        call hashw
        ld a,(pl)"""
        assert old in c;c=c.replace(old,"""okm:    call wget
        ld a,(pl)""")
        old="\n; ---- what you typed"
        assert old in c;c=c.replace(old,"""
; wget: the word so far's hash, as okp kept it
wget:   ld hl,(wha)
        ld (ha),hl
        ld a,(whb)
        ld (hb),a
        ret
wok:    db 0
wb:     db 0
whb:    db 0
wha:    dw 0"""+old,1)
    if os.environ.get("KL","1")=="1":                  # a key that's tapped while it's drawing is kept till it next looks (playtest F-1: a short SPACE could fall between looks)
        q=open(hot).read();assert q.count("call keys")==2 and q.count("jp keys")==1
        q=q.replace("call keys","call keyz").replace("jp keys","jp keyz")
        for a,b in (("        call okp\n        ret c\n        jr cq2","        call okp\n        ret c\n        call kpoll\n        jr cq2"),("cq9:    ld a,(drw)","cq9:    call kpoll\n        ld a,(drw)")):
            assert q.count(a)==1,a;q=q.replace(a,b)      # and between pieces it turns down, which is where the slow ones are slow (playtest round 2)
        hot="hotk.asm";open(hot,"w").write(q)
        old="nx1:    call draw\n        call board\n        call hum\n        call faceS";assert old in c
        c=c.replace(old,"nx1:    call draw\n        call kpoll\n        call board\n        call hum\n        call kpoll\n        call faceS")
        for a,b in (("wait:   call faceW\n","wait:   call faceW\n        xor a\n        ld (kpend),a\n"),("ended:  call faceE\n","ended:  call faceE\n        xor a\n        ld (kpend),a\n"),("forget: xor a\n","forget: xor a\n        ld (kpend),a\n")):
            assert c.count(a)==1,a;c=c.replace(a,b)
        old="; ---- keys, while it's thinking."
        assert old in c;c=c.replace(old,"""; kpoll: a look at the keys between looks. A new one's kept in (kpend) for keyz
kpoll:  call keys
        ret nc
        ld a,1
        ld (kpend),a
        ret
; keyz: the keys, and one that was kept
keyz:   ld a,(kpend)
        or a
        jp z,keys
        xor a
        ld (kpend),a
        scf
        ret
kpend:  db 0
"""+old,1)
    if os.environ.get("SR","1")=="1":                  # playtest round 3: F-19, a SPACE while it's still reading started the go over (each press put the first piece off); F-18/F-14, SPACE on the end screen carried on
        a="ky2:    ld a,9\n        sub b\n        ld hl,lastk\n        cp (hl)\n        jr z,ky3\n        ld (hl),a\n        cp 7\n        jr z,kyt\n        ld (kev),a\n        scf\n        ret"
        assert c.count(a)==1,a
        c=c.replace(a,"""ky2:    ld a,9
        sub b
        ld hl,lastk
        cp (hl)
        jr z,ky3
        ld (hl),a
        cp 7
        jr z,kyt
        ld hl,hcount                    ; still reading: SPACE is kept for when the first piece is out, A and ENTER act, the rest wait
        inc (hl)
        dec (hl)
        jr nz,ky6
        cp 1
        jr nz,ky5
        ld (rdsp),a
ky5:    cp 6
        jr z,ky6
        cp 8
        jr z,ky6
        or a
        ret
ky6:    ld (kev),a
        scf
        ret
rdsp:   db 0""")
        a="        jr nc,wt1\n        xor a\n        ld (held),a"
        assert c.count(a)==1,a
        c=c.replace(a,"""        jr nc,wt1
        ld a,(held)                     ; the end screen doesn't offer SPACE, so a SPACE meant for "wait" doesn't carry it on past the end
        cp 2
        jr nz,wt0
        ld a,(kev)
        cp 1
        jr z,wt1
wt0:    xor a
        ld (held),a""")
        a="        ld a,(full)\n        or a\n        jp nz,ended\nnx2:"
        assert c.count(a)==1,a
        c=c.replace(a,"""        ld a,(full)
        or a
        jp nz,ended
        ld a,(rdsp)                     ; SPACE was pressed while it read: wait now there's a piece
        or a
        jr z,nx2
        xor a
        ld (rdsp),a
        jp wait
nx2:""")
        for a,b in (("ended:  call faceE\n","ended:  call faceE\n        xor a\n        ld (rdsp),a\n"),("forget: xor a\n","forget: xor a\n        ld (rdsp),a\n")):
            assert c.count(a)==1,a;c=c.replace(a,b)
    if os.environ.get("SN","1")=="1":                  # somebody who watched it said the sound was very distracting. So it starts quiet, and S turns the hum on and off
        a="ktab:   db $7F,1,$F7,1,$F7,2,$F7,4,$DF,2,$FD,1,$FB,16,$BF,1     ; SPACE 1 2 3 O A T ENTER"
        assert c.count(a)==1,a;c=c.replace(a,"ktab:   db $7F,1,$F7,1,$F7,2,$F7,4,$DF,2,$FD,1,$FB,16,$BF,1,$FD,2     ; SPACE 1 2 3 O A T ENTER S")
        a="keys:   ld hl,ktab\n        ld b,8\n";assert c.count(a)==1,a;c=c.replace(a,"keys:   ld hl,ktab\n        ld b,9\n")
        a="ky2:    ld a,9\n        sub b\n";assert c.count(a)==1,a;c=c.replace(a,"ky2:    ld a,10\n        sub b\n")
        a="        cp 7\n        jr z,kyt\n";assert c.count(a)==1,a;c=c.replace(a,"        cp 7\n        jr z,kyt\n        cp 9\n        jr z,kys\n")
        a="kyt:    ld a,(temp)\n";assert c.count(a)==1,a
        c=c.replace(a,"""kys:    ld a,(snd)                      ; S: the hum on or off. Like T, it doesn't stop it
        xor 1
        ld (snd),a
        call z,quiet
        push ix
        call help
        pop ix
        or a
        ret
snd:    db 0                            ; it starts quiet
"""+a)
        a="hum:    ld hl,(tok)\n";assert c.count(a)==1,a;c=c.replace(a,"hum:    ld a,(snd)\n        or a\n        jr z,quiet\n        ld hl,(tok)\n")
        a='m_t:    db "T:              A: another go   ",0';assert c.count(a)==1,a
        c=c.replace(a,'m_t:    db "T:          S:     A: another go",0\nm_off:  db "off",0\nm_on:   db "on ",0')
        a="he2:    ld de,$1603\n        ld b,$47\n        call prs\n";assert c.count(a)==1,a
        c=c.replace(a,a+"""        ld hl,m_off                     ; and whether it hums
        ld a,(snd)
        or a
        jr z,he5
        ld hl,m_on
he5:    ld de,$160F
        ld b,$47
        call prs
""")
        q=open("face2.asm").read();a="faceS:  ld a,1\n        ld ($5800+FC+3),a\n        ld ($5800+FC+4),a\n        call fgrill"
        assert q.count(a)==1;q=q.replace(a,"faceS:  ld a,1\n        ld ($5800+FC+3),a\n        ld ($5800+FC+4),a\n        ld a,(snd)                      ; the grille's lit only when it really hums\n        call fgrill")
        open("facek.asm","w").write(q);assert c.count('include "face2.asm"')==1;c=c.replace('include "face2.asm"','include "facek.asm"')
    src="\n".join(H+hk+["        include \""+hot+"\""]+moved+vars_+["        display \"quick bits end at \",$"]+st)+"\n"+c
    src=src.replace("        assert $<=$C000\nhotend:","        assert $<=$C000\nhotend:")
    src=src.replace('        savebin "hot.bin",$B000,hotend-$B000','        savebin "hot.bin",$8000,hotend-$8000')
    open(out+".asm","w").write(src)
    subprocess.run([os.environ.get("SJASMPLUS","sjasmplus"),"--nologo","--msg=war",f"--sym={out}.sym",out+".asm"],check=True)
if __name__=="__main__":build(sys.argv[1],*sys.argv[2:])
