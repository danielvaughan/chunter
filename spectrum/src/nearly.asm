; nearly.asm: what it nearly said, and how many times in a hundred
; It's the same as nearly() in python/chunter/model.py. The answers go in (nalt), (alts) and (pcts), in vars.asm.
;
;   pct     A out of DE, in a hundred         both    one lot of that times another
;   others  the three likeliest in the drawer that it didn't say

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
        ld (wok),a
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
