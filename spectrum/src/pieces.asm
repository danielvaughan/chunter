; pieces.asm: pieces to letters
; The letters of all 768 pieces are at LETTERS, one after another, and the last letter of each has its top bit on. eighths says where
; every eighth one starts, so it never walks past more than seven.
;
;   getp    a piece's letters, in (pb)        letter  is A a letter?
;   say     puts the piece in (tok) on the end of the text. sa9: the text's full
;   wfree   it's started a new word, so it has to be a real one

; getp: piece HL's letters in pb, how many in (pl)
getp:   ld a,7                          ; this and the call do nothing now: the letters used to be in a bank
        call page
        ld a,l
        and 7
        ld b,a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        add hl,hl
        ld de,eighths
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        inc b
        jr gp2
gp1:    bit 7,(hl)
        inc hl
        jr z,gp1
gp2:    djnz gp1
        ld de,pb
gp3:    ld a,(hl)
        and 127
        ld (de),a
        inc de
        inc b
        bit 7,(hl)
        inc hl
        jr z,gp3
        ld a,b
        ld (pl),a
        ret
letter: cp "'"                          ; carry if it's a letter or a '
        scf
        ret z
        cp "a"
        ccf
        ret nc
        cp "z"+1
        ret
; say: (tok) goes on the end
say:    ld hl,(tok)
        ld a,h
        or l
        ret z
        ld de,(txl)
        ld a,d
        or a
        jr z,sa0
        ld a,e
        cp 230
        jr nc,sa9
sa0:    call getp
        call wfree
        ld hl,(txl)
        ld b,h
        ld c,l
        ld de,TX
        add hl,de
        ex de,hl
        ld hl,OW
        add hl,bc
        push hl
        ld hl,pb
        ld a,(pl)
        ld b,a
sa1:    ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ex (sp),hl
        ld a,(whose)
        ld (hl),a
        inc hl
        ex (sp),hl
        djnz sa1
        pop hl
        ld a,(pl)
        ld hl,(txl)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld (txl),hl
        jp seal
sa9:    ld a,1
        ld (full),a
        ret
wfree:  ld a,(pb)                       ; a new word has to be a real one
        call letter
        ret c
        xor a
        ld (free),a
        ret
