; feed.asm: getting things ready for the sums
; The sums look their numbers up in two pages, XA and XB. This fills them in.
;
;   piece   puts what a piece looks like in XB: 48 little numbers. pe1 goes along them, pe2 does one
;   renew   puts all it remembers back in, and on the screen, after you've gone back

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
