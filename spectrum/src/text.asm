; text.asm: the words in the middle of the screen
; It lays the text out in memory first, then only draws the letters that have changed. LC and LA are where every letter should
; go and its colour. SC and SA are what's on the screen now. To save time it starts from the last line, not the top, unless (dtop)
; says everything might have moved.
;
;   blank   rubs it all out
;   draw    dw1 to dw3 clear, dr1 to dr9 lay it out, dd1 to dd3 draw what's different. ddr's a number it writes into itself
;   think   the little square that fills up while it's working out the next piece

blank:  ld a,1
        ld (dtop),a
        ld hl,SC                        ; rub out rows 8 to 23
        ld de,SC+1
        ld bc,319
        ld (hl)," "
        ldir
        ld hl,SA
        ld de,SA+1
        ld bc,319
        ld (hl),7
        ldir
        ld de,$0900
        ld b,7
bl1:    ld a," "
        call prc
        inc e
        bit 5,e
        jr z,bl1
        ld e,0
        inc d
        ld a,d
        cp 24
        jr nz,bl1
        ret
; draw: where every letter should go, in LC and LA. Then only what's different gets drawn
draw:   ld a,(dtop)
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
dr1:    ld a,(hl)
        cp 255
        jr z,dr9
        cp "^"
        jr nz,dr2
        ld c,1
        inc hl
        jr dr1
dr2:    cp " "
        jr nz,dr6
        ld a,e
        and 31
        jr z,dr5                        ; at the start of a line you don't need one
        push hl
        ld b,a
        inc b
dr3:    inc hl
        ld a,(hl)
        cp 255
        jr z,dr4
        cp " "
        jr z,dr4
        cp "^"
        jr z,dr3
        inc b
        jr dr3
dr4:    pop hl
        ld a,b
        cp 33
        jr c,dr45
        ld a,e
        or 31
        ld e,a
        inc de
        jr dr5
dr45:   inc de
dr5:    inc hl
        jr dr1
dr6:    ld b,a
        ld a,d
        cp high LC+1
        jr c,dr7
        ld a,e
        cp 32                           ; nine rows of it
        jr nc,dr8
dr7:    ld a,e
        and 31
        jr nz,dr7a
        ld (lsh),hl
        ld (lsd),de
        ld a,c
        ld (lsc),a
dr7a:   ld a,b
        dec c
        inc c
        jr z,dr71
        ld c,0
        cp "a"
        jr c,dr71
        and 223
dr71:   ld (de),a
        push hl                         ; whose is it?
        push bc
        ld bc,OW-TX
        add hl,bc
        ld a,(hl)
        pop bc
        pop hl
        inc d
        inc d
        ld (de),a
        dec d
        dec d
        inc de
        jr dr5
dr8:    ld a,1
        ld (full),a
dr9:    ld (curs),de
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
dd1:    ld a,(hl)
        ld c,a
        inc h
        inc h
        ld b,(hl)
        inc h
        inc h
        cp (hl)
        jr nz,dd2
        inc h
        inc h
        ld a,(hl)
        dec h
        dec h
        cp b
        jr z,dd3
dd2:    ld (hl),c
        inc h
        inc h
        ld (hl),b
        dec h
        dec h
        ld a,c
        call prc
dd3:    dec h
        dec h
        dec h
        dec h
        inc hl
        inc e
        bit 5,e
        jr z,dd1
        ld e,0
        inc d
        ld a,d
ddr:    cp 18
        jr c,dd1
        ret
; think: a square fills up where the next bit's going to go. A dot's worth for each lot of rows
think:  push hl
        ld hl,(curs)
        ld a,h
        cp high LC+1
        jr c,th1
        ld a,l
        cp 32
        jr nc,th9
th1:    ld a,(stage)
        inc a
        ld (stage),a
        add a,a
        cp 8
        jr c,$+4
        ld a,7
        ld c,a
        ld hl,(curs)
        ld a,h
        and 1
        ld h,a                          ; how far in
        ld a,l
        push hl
        set 2,h                         ; that square'll want drawing again
        ld de,LC
        add hl,de
        ld (hl),255
        pop hl
        ld de,288                       ; the text starts on row 9
        add hl,de
        ld a,h
        rlca
        rlca
        rlca
        or $40
        ld h,a
        push hl
        ld a,7
        sub c
        or h
        ld h,a
        ld (hl),$7E
        pop hl
        ld a,h
        rrca
        rrca
        rrca
        and 3
        or $58
        ld h,a
        ld (hl),ITS
th9:    pop hl
        ret
