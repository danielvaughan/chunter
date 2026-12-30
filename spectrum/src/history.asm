; history.asm: what it needs to go back
; Each time it says something, a page of bank 7 keeps all it remembered, what it said and what it nearly said. There's room for
; HN of them, and then the oldest goes. In a page: its N numbers, then at Q the piece, at Q+2 what it nearly said, at Q+8 how many
; of those there are, at Q+9 the chances, at Q+13 how long the text was, and at Q+15 whether the word was free.
;
;   here    which page is now                 keep    fills one in
;   restore puts one back                     seal    the 255 that ends the text  forget  nothing's happened yet

; here: HL = the page for where it is now, in bank 7
here:   ld a,7
        call page
        ld a,(hi)
        add a,HISTP                     ; HN pages, round and round
        ld h,a
        ld l,0
        ret
; keep: what it remembered before it said this, and what else it could have said
keep:   ld hl,hi
        inc (hl)
        ld a,(hl)
        cp HN
        jr c,$+4
        ld (hl),0
        ld hl,hcount
        ld a,(hl)
        cp HN
        jr nc,$+3
        inc (hl)
        call here
        ex de,hl
        ld hl,HD
        ld bc,N
        ldir
        ld hl,tok
        ldi
        ldi
        ld hl,alts
        ld bc,11
        ldir
        ld hl,txl
        ldi
        ldi
        ld a,(free)
        ld (de),a
        ret
restore:ld a,1
        ld (dtop),a
        call here
        ld de,HD
        ld bc,N
        ldir
        ld e,(hl)
        inc l
        ld d,(hl)
        ld (tok),de
        ld l,Q+13
        ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        ld a,(hl)
        ld (free),a
        ld (txl),de
        call seal
        jp renew
seal:   ld hl,TX                        ; 255 on the end
        ld de,(txl)
        add hl,de
        ld (hl),255
        ret
forget: xor a
        ld (rdsp),a
        ld (kpend),a
        ld (hi),a
        ld (hcount),a
        ld (held),a
        ld (kev),a
        ld (free),a
        ld (full),a
        ld hl,0
        ld (txl),hl
        jr seal
