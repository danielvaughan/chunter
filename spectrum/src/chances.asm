; chances.asm: from how much it wants each thing, to picking one
; What the sums give is a score for each choice. Here they turn into chances, and the dice land on one of them.
;
;   likely  scores to chances                 mul     the dice times a number
;   throw   lands on one (th5 walks along the chances till the throw's used up)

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
