; ---------------- the sum ----------------
; Every weight that isn't nought is one byte: which number it takes (0 to 119), and the top bit says take it away instead of
; adding it. The numbers are in two pages, the first 120 in XA and the rest in XB, each with its own minus at +128, and 120's
; always nought, for rows with fewer. So a weight's one look and one add, and the sum's one byte that goes round the clock:
; nothing to carry, ever. What the sum comes to is looked up in a table at the end of the row.
; rows: B rows from bank A at HL, answers to DE (inside one page), looked up in page C
rows:   call page
        ld a,c
        ld (rtab+1),a
        ld (rsp+1),sp
        ld sp,hl
        ld ixl,b
        ld b,d
        ld c,e
row:    ld h,high XA
        include "rowcode.inc"           ; make2.py writes it: pop de, ld l,e, add a,(hl), ld l,d, add a,(hl), and inc h half way
rtab:   ld h,0
        ld l,a
        ld a,(hl)
        ld (bc),a
        inc c
        dec ixl
        jp nz,row
rsp:    ld sp,0
        ret
; block: block A's rows (0 C, 1 G, 2 the drawers, 3 on drawer A-3), answers to DE, looked up in page C
block:  push de
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,blks
        add hl,de
        ld a,(hl)                       ; bank, how many rows, where
        inc hl
        ld b,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        pop de
        jp rows

; remem: it's told piece (tok). What it remembers changes. Carry back if somebody's pressed something
remem:  call face0                      ; the light's on: it's working
        xor a
        ld (stage),a
        call piece
        xor a
        ld de,CZ
        ld c,high CT
        call block
        call think
        call keys
        ret c
        ld a,1
        ld de,GZ
        ld c,high GT
        call block
        call think
        call keys
        ret c
        call upd
        or a
        ret
; step: and then how much it wants each drawer
step:   call remem
        ret c
        ld a,2
        ld de,ZQ
        ld c,high ID
        call block
        call think
        jp keys

; upd: each number goes some of the way to what the sum says, as far as the second lot say, 0 to GL eighths: a table does it
upd:    ld hl,HD
up1:    ld h,high CZ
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
        call put
        inc l
        ld a,l
        cp N
        jr nz,up1
        ret
; put: number L is A now: what goes in to the sum, its minus, and its square on the screen. Keeps HL
put:    push hl
        ld e,a
        ld d,high ACT
        ld a,(de)
        ld c,a
        ld a,e
        xor 128
        ld e,a
        ld a,(de)
        ld b,a                          ; its colour
        ld a,l
        sub 120
        jr c,pu1
        ld l,a
        ld h,high XB
        jr pu2
pu1:    ld h,high XA
pu2:    ld (hl),c
        set 7,l
        ld a,c
        neg
        ld (hl),a
        pop hl
        push hl
        ld h,high GRL
        ld e,(hl)
        inc h
        ld d,(hl)
        ld a,b
        ld (de),a
        pop hl
        ret

; ---------------- choosing ----------------
; likely: B answers at HL to how likely each one is, at DE; the lot added up in (tot). The best's 255
likely: push hl
        push bc
        ld c,0
lk1:    ld a,(hl)
        xor 128
        cp c
        jr c,lk2
        ld c,a
lk2:    inc hl
        djnz lk1
        ld a,c
        ld (lkm+1),a
        ld a,(temp)
        add a,high EXP
        ld (lkt+1),a
        pop bc
        pop hl
        exx
        ld hl,0
        ld d,h
        exx
lk3:    ld a,(hl)
        xor 128
        ld c,a
lkm:    ld a,0
        sub c
        push hl
lkt:    ld h,0
        ld l,a
        ld a,(hl)
        pop hl
        ld (de),a
        inc de
        inc hl
        exx
        ld e,a
        add hl,de
        exx
        djnz lk3
        exx
        ld (tot),hl
        exx
        ret
; mul: the dice, times DE, and the top half of that in HL
mul:    push de
        call dice
        pop de
        ld b,h
        ld c,l
        ld hl,0
        ld a,16
mu2:    bit 0,c
        jr z,mu3
        add hl,de
        jr mu4
mu3:    or a
mu4:    rr h
        rr l
        rr b
        rr c
        dec a
        jr nz,mu2
        ret
; throw: the dice, out of (tot), along the page at DE. HL's the one it lands on, and A's how likely that was
throw:  push de
        ld de,(tot)
        call mul
        pop de
        ld b,0
th5:    ld a,(de)
        inc de
        ld c,a
        or a
        sbc hl,bc
        jr nc,th5
        dec de
        ex de,hl
        ld a,(hl)
        ret
; dice: a xorshift. These lines, down to the ret, are John Metcalf's (7, 9, 8), not mine
dice:   ld hl,(seed)
        ld a,h
        rra
        ld a,l
        rra
        xor h
        ld h,a
        ld a,l
        rra
        ld a,h
        rra
        xor l
        ld l,a
        xor h
        ld h,a
        ld (seed),hl
        ret
; choose: first a drawer, then a piece out of it. If it isn't allowed that one it throws again, and if there's nothing in the
; drawer it's allowed, the drawer's shut and it chooses another
choose: ld hl,ZQ
        ld b,KD
        ld de,PQ
        call likely
        ld hl,(tot)
        ld (q0),hl
        ld (qt),hl
cq1:    ld hl,(qt)
        ld a,h
        or l
        jp z,fall
        ld (tot),hl
        ld de,PQ
        call throw
        ld (pq),a
        ld a,l
        ld (drw),a
        call opend
cq2:    ld hl,(tot)
        ld a,h
        or l
        jr z,cq9
        ld de,PP
        call throw
        ld (pi),a
        ld (hl),0
        ld c,a
        ld b,0
        push hl
        ld hl,(tot)
        or a
        sbc hl,bc
        ld (tot),hl
        pop hl
        ld a,l
        call dpiece
        ld (tok),hl
        call okp
        ret c
        jr cq2
cq9:    ld a,(drw)                      ; nothing it's allowed in there
        ld l,a
        ld h,high PQ
        ld c,(hl)
        ld (hl),0
        ld b,0
        ld hl,(qt)
        or a
        sbc hl,bc
        ld (qt),hl
        jr cq1
; dpiece: HL = the piece that's A in to drawer (drw)
dpiece: push af
        ld a,(drw)
        call dinfo
        pop af
        add a,e
        ld l,a
        ld a,d
        adc a,0
        ld h,a
        ret
; dinfo: drawer A: DE its first piece, B how many
dinfo:  ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,blks+12
        add hl,de
        inc hl
        ld b,(hl)
        ld hl,dfirst
        ld e,a
        ld d,0
        add hl,de
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ret
; opend: open drawer (drw): its answers in ZP, how likely in PP, and (p0)
opend:  ld a,(drw)
        add a,3
        ld de,ZP
        ld c,high ID
        call block
        ld a,(drw)
        call dinfo
        ld hl,ZP
        ld de,PP
        call likely
        ld hl,(tot)
        ld (p0),hl
        ret
; fall: nothing it's allowed anywhere. So any piece it is allowed, from somewhere the dice say, and if there's none it can stop the word
fall:   ld a,255
        ld (drw),a
        ld de,V
        call mul
        ld (ft),hl
        ld a,2
fa1:    ld (fn),a
        ld hl,(ft)
        ld bc,V
fa2:    push hl
        push bc
        ld (tok),hl
        call okp
        pop bc
        pop hl
        ret c
        inc hl
        ld a,h
        cp high V
        jr nz,fa3
        ld a,l
        cp low V
        jr nz,fa3
        ld hl,0
fa3:    dec bc
        ld a,b
        or c
        jr nz,fa2
        ld a,1
        ld (free),a
        ld a,(fn)
        dec a
        jr nz,fa1
        ld hl,0
        ld (tok),hl
        ret
; pct: A in a hundred of DE, rounded down
pct:    push de
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l                          ; 4
        add hl,hl
        add hl,hl
        add hl,hl                       ; 32
        ld d,h
        ld e,l
        add hl,hl                       ; 64
        add hl,de
        add hl,bc                       ; 100
        pop de
        ld a,255
        or a
pc1:    inc a
        sbc hl,de
        jr nc,pc1
        ret
; both: (a1) in a hundred times A in a hundred, in a hundred: how sure of the drawer, and then of the piece in it
both:   ld e,a
        ld d,0
        ld hl,0
        ld a,(a1)
        or a
        jr z,bt2
bt1:    add hl,de
        dec a
        jr nz,bt1
bt2:    ld de,100
        ld a,255
        or a
bt3:    inc a
        sbc hl,de
        jr nc,bt3
        ret
; others: the three likeliest in the drawer it didn't say, if they're allowed. Eight looks at most
others: xor a
        ld (nalt),a
        ld (pcts),a
        ld a,(drw)
        inc a
        ret z                           ; it wasn't choosing
        ld a,(pq)
        ld de,(q0)
        call pct
        ld (a1),a
        ld a,(pi)
        ld de,(p0)
        call pct
        call both
        ld (pcts),a
        ld a,(drw)
        call dinfo
        ld a,b
        ld (dn),a
        ld b,8
ot1:    push bc
        ld hl,PP
        ld a,(dn)
        ld b,a
        ld e,0
ot2:    ld a,(hl)
        cp e
        jr c,ot3
        jr z,ot3
        ld e,a
        ld (best),hl
ot3:    inc hl
        djnz ot2
        ld a,e
        or a
        jr z,ot9
        ld (ox),a
        ld hl,(best)
        ld (hl),0
        ld a,l
        call dpiece
        push hl
        call okp
        pop de
        jr nc,ot8
        ld a,(nalt)
        ld c,a
        ld b,0
        ld hl,alts
        add hl,bc
        add hl,bc
        ld (hl),e
        inc hl
        ld (hl),d
        push bc
        ld a,(ox)
        ld de,(p0)
        call pct
        call both
        pop bc
        ld hl,pcts+1
        add hl,bc
        ld (hl),a
        ld hl,nalt
        inc (hl)
        ld a,(hl)
        cp 3
        jr z,ot9
ot8:    pop bc
        djnz ot1
        ret
ot9:    pop bc
        ret
; piece: what (tok) looks like, M numbers, two to a byte, in to XB after the last of what it remembers, and their minuses
piece:  ld hl,(tok)
        ld a,l
        rla
        ld a,h
        rla                             ; which 128
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        push hl
        ld hl,echunk
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        call page
        pop hl
        ld h,0
        res 7,l
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        add hl,hl
        add hl,bc
        add hl,de
        ld de,XB+N-120
        ld b,M/2
pe1:    ld a,(hl)
        and 15
        call pe2
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 15
        call pe2
        inc hl
        djnz pe1
        ret
pe2:    sub 7
        ld (de),a
        neg
        set 7,e
        ld (de),a
        res 7,e
        inc e
        ret
; renew: everything in its head goes in to the sum and on to the screen again, after it's been put back
renew:  ld hl,HD
rn1:    ld a,(hl)
        call put
        inc l
        ld a,l
        cp N
        jr nz,rn1
        ret
