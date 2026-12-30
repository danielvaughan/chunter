; encode.asm: what you typed, turned into pieces
; Inside, a capital's a ^ in front of a small letter, and a word brings its space with it. encode() writes it that way, and cut takes
; the longest piece it can off the front, over and over. enc() and cut() in python/chunter/words.py are the same.
;
;   encode  en1 to en9 go along your letters, encap and enlow put one in
;   cut     cu1 tries a piece, cu2 a letter of it, cu5 skips the rest of one that doesn't fit

encode: ld hl,tb
        ld a,(tbl)
        ld c,a
        ld b,0
        add hl,bc
        ld (hl),0
        ld hl,tb
        ld de,TX
        ld b,1                          ; there's a space to come
        ld c,0                          ; the letter before
en1:    ld a,(hl)
        or a
        jr z,en9
        cp " "
        jr nz,en2
        ld b,1
        ld c,a
        inc hl
        jr en1
en2:    call lower
        cp (hl)
        jr nz,encap                     ; it was a capital
        ld a,c
        or a
        jr z,en3
        ld a,(hl)
        cp "i"
        jr nz,enlow
        ld a,c                          ; an i all by itself
        call lower
        call letter
        jr c,enlow
        inc hl
        ld a,(hl)
        dec hl
        cp "'"
        jr z,encap
        call lower
        call letter
        jr c,enlow
        jr encap
en3:    ld a,(hl)                       ; the very first
        cp "'"
        jr z,enlow
        call letter
        jr nc,enlow
encap:  ld a,"^"
        ld (de),a
        inc de
enlow:  ld a,b
        or a
        jr z,en4
        ld a," "
        ld (de),a
        inc de
en4:    ld b,0
        ld c,(hl)
        ld a,c
        call lower
        ld (de),a
        inc de
        inc hl
        jr en1
en9:    ex de,hl
        ld de,TX
        or a
        sbc hl,de
        ld (txl),hl
        ld b,h
        ld c,l
        call seal
        ld a,b
        or c
        ret z
        ld hl,OW
        ld (hl),YOURS
        ld d,h
        ld e,l
        inc de
        dec bc
        ld a,b
        or c
        ret z
        ldir
        ret
; cut: the longest piece that starts at (at)
cut:    ld a,3                          ; these two lines do nothing now: the letters used to be in bank 3. Taking them out would change the tape
        call page
        ld hl,0
        ld (tok),hl
        xor a
        ld (pl),a
        ld ix,1
        ld hl,LETTERS+1                 ; not the first, that's the end
cu1:    ld de,(at)
        ld b,0
cu2:    ld a,(de)
        inc de
        ld c,a
        ld a,(hl)
        and 127
        cp c
        jr nz,cu5
        inc b
        bit 7,(hl)
        inc hl
        jr z,cu2
        ld a,(pl)
        cp b
        jr nc,cu6
        ld a,b
        ld (pl),a
        ld (tok),ix
        jr cu6
cu5:    bit 7,(hl)
        inc hl
        jr z,cu5
cu6:    inc ix
        ld a,ixh
        cp V/256
        jr nz,cu1
        ld a,(pl)
        or a
        jr nz,$+3
        inc a
        ld hl,(at)
        ld e,a
        ld d,0
        add hl,de
        ld (at),hl
        ret
