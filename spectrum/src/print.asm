; print.asm: putting letters on the screen
; It uses the Spectrum's own letters, out of its ROM. The four lines at the bottom that say what it said and nearly said have
; a copy at BOARD_COPY, so a letter that's there already isn't drawn twice.
;
;   prs     prints words that end in a nought
;   prc     prints one letter. pr6 to pr9 are its insides: is it one of the four lines, and is it there already?

; prs: HL = words, nought at the end. D,E = row, column. B = colour
prs:    ld a,(hl)
        or a
        ret z
        inc hl
        call prc
        inc e
        jr prs
; prc: A = letter at D,E in colour B. Keeps everything
prc:    push af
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
        ld h,high BOARD_COPY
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
pr9:    push de
        push bc
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,$3C00
        add hl,bc                       ; HL = its dots
        ld a,d
        and 24
        or $40
        ld b,a
        ld a,d
        rrca
        rrca
        rrca
        and 224
        or e
        ld c,a                          ; BC = where on the screen
        push bc
        DUP 7
        ld a,(hl)
        ld (bc),a
        inc hl
        inc b
        EDUP
        ld a,(hl)
        ld (bc),a
        pop hl
        ld a,h
        rrca
        rrca
        rrca
        and 3
        or $58
        ld h,a
        pop bc
        ld (hl),b
        pop de
        pop hl
        pop af
        ret
