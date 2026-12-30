; words.asm: is it a word I've used?
; The word list's in bank 7, in 256 lists. A word's squashed down to 23 bits: 8 say which list and 15 say which word. A bit of a
; word you go through on the way to a real one is in there too. key() and ok() in python/chunter are the same.
;
;   wrun    the word it's in the middle of    hash0, hashw   squash letters down
;   has     is it on the list?                okp     may it say this piece next?
;   wget    the word so far, squashed already. It's only worked out once a choice (wok says it's been done)

; wrun: how long's the word it's in the middle of? B, and HL's where it starts
wrun:   ld hl,TX
        ld de,(txl)
        add hl,de
        ld b,0
wr1:    ld a,d
        or e
        ret z
        dec hl
        ld a,(hl)
        call letter
        jr nc,wr2
        inc b
        dec de
        jr wr1
wr2:    inc hl
        ret
; is it a word? 256 lists of them, and all the bits you go through on the way to one. (ha) and (hb) are what it comes down to
hash0:  ld de,SALT            ; so that no rude word happens to come out the same as a good one
        ld (ha),de
        xor a
        ld (hb),a
        ret
hashw:  ld a,b                          ; HL letters, B of them
        or a
        ret z
hw1:    ld a,(hl)
        inc hl
        push hl
        ld hl,(ha)
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ld e,a
        ld d,0
        add hl,de
        ld (ha),hl
        ld hl,hb
        rlc (hl)
        xor (hl)
        ld (hl),a
        pop hl
        djnz hw1
        ret
; has: carry if it's on the list. If C's 128 it has to be a whole word
has:    ld a,7
        call page
        ld de,(ha)
        ld a,(hb)
        xor d
        res 7,d
        ld l,a
        ld h,high WORD_START
        ld a,(hl)
        inc h
        ld h,(hl)
        ld l,a
ha2:    ld b,(hl)
        inc b
        dec b
        scf
        ccf
        ret z
        inc hl
ha3:    ld a,(hl)
        inc hl
        cp e
        jr nz,ha4
        ld a,(hl)
        and 127
        cp d
        jr nz,ha4
        ld a,(hl)
        and c
        cp c
        jr nz,ha4
        scf
        ret
ha4:    inc hl
        djnz ha3
        or a
        ret
; okp: may it say piece HL next? Carry if it may
okp:    call getp
        ld a,(wok)
        or a
        jr nz,okc
        call wrun
        ld a,b
        ld (wb),a
        call hash0
        call hashw
        ld hl,(ha)
        ld (wha),hl
        ld a,(hb)
        ld (whb),a
        ld a,1
        ld (wok),a
okc:    ld a,(wb)
        ld b,a
        ld a,(pb)
        call letter
        jr c,okm
        ld a,b                          ; it's starting a new word, or it's a full stop or something, so is the last one a word?
        or a
        jr z,ok1
        ld a,(free)
        or a
        jr nz,ok1
        call wget
        ld c,128
        call has
        ret nc
ok1:    ld a,(pb)
        cp " "
        scf
        ret nz
        ld a,(pl)
        dec a
        scf
        ret z
        ld b,a
        ld a,(pb+1)
        call letter
        ccf
        ret c
        ld hl,pb+1
        call hash0
        jr ok2
okm:    call wget
        ld a,(pl)
        ld b,a
        ld hl,pb
ok2:    call hashw
        ld c,0
        jp has

; wget: the word so far's hash, as okp kept it
wget:   ld hl,(wha)
        ld (ha),hl
        ld a,(whb)
        ld (hb),a
        ret
wok:    db 0                            ; has the word so far been squashed down for this choice?
wb:     db 0                            ; how long it is
whb:    db 0                            ; what it came to: the last 8 bits
wha:    dw 0                            ; and the first 16
