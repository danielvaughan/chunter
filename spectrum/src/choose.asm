; choose.asm: what does it say next?
; It's the same as pick() in python/chunter/model.py: a drawer first, then a piece out of the drawer, and it throws again if
; that piece would make a word I've never used.
;
;   choose  leaves the piece in (tok). cq1 chooses a drawer, cq2 a piece, cq9 shuts a drawer with nothing in it it's allowed
;   opend   works out everything in a drawer  dpiece, dinfo   which pieces are in a drawer, and how many
;   fall    there was nothing it's allowed anywhere, so it takes any piece it is allowed

; choose: first a drawer, then a piece out of it. If it isn't allowed that one it throws again, and if there's nothing in the
; drawer it's allowed, the drawer's shut and it chooses another
choose: xor a
        ld (wok),a
        ld hl,ZQ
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
        call kpoll
        jr cq2
cq9:    call kpoll
        ld a,(drw)                      ; nothing it's allowed in there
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
