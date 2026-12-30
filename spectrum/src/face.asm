; face.asm: its face
;
; Chunter's a little robot at the top right. Nothing on its face is made up: the eyes say how sure it was of the last piece
; (wide when it was sure, looking down at what it nearly said when it wasn't), the dial on its chest says the same, the mouth's
; the shape of the piece's last vowel, the grille lights up while it hums, the aerial flashes while it's working it out, and the
; brows are how daft you've set it. While you type, it watches what you type.
FC      equ 24
scr:    ld a,d                          ; row D, column E: HL the top of the cell on the screen
        and 24
        or $40
        ld h,a
        ld a,d
        rrca
        rrca
        rrca
        and 224
        or e
        ld l,a
        ret
att:    ld a,d                          ; and HL its colour
        rrca
        rrca
        rrca
        ld l,a
        and 3
        or $58
        ld h,a
        ld a,l
        and 224
        or e
        ld l,a
        ret
cell:   ld b,8                          ; 8 dots from DE to HL
ce1:    ld a,(de)
        ld (hl),a
        inc de
        inc h
        djnz ce1
        ret
put8:   push hl                         ; dots at HL to row B, column C
        ld d,b
        ld e,c
        call scr
        pop de
        jp cell
put16:  push hl                         ; two cells
        push bc
        call put8
        pop bc
        pop hl
        ld de,8
        add hl,de
        inc c
        jp put8
robot:  ld de,ROBOT                     ; all of it
        ld ix,RATTR
        xor a
        ld (rbr),a
rb1:    xor a
        ld (rbc),a
rb2:    push de
        ld a,(rbr)
        ld d,a
        ld a,(rbc)
        add a,FC
        ld e,a
        call att
        ld a,(ix+0)
        ld (hl),a
        inc ix
        call scr
        pop de
        call cell
        ld hl,rbc
        inc (hl)
        ld a,(hl)
        cp 8
        jr nz,rb2
        ld hl,rbr
        inc (hl)
        ld a,(hl)
        cp 9
        jr nz,rb1
        jp fbrows
; the bits that change
feyes:  add a,a                         ; A: ahead left right down-left down-right wide sleepy
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,EYES
        add hl,de
        push hl
        ld bc,$0200+FC+2
        call put8
        pop hl
        ld bc,$0200+FC+5
        jp put8
fbrows: ld a,(temp)
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,BROWS
        add hl,de
        push hl
        ld bc,$0100+FC+2
        call put8
        pop hl
        ld de,8
        add hl,de
        ld bc,$0100+FC+5
        jp put8
fmouth: add a,a                         ; A: shut smile small round wide
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,MOUTHS
        add hl,de
        ld bc,$0300+FC+3
        jp put16
fdial:  add a,a                         ; A: nought to 8
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,DIALS
        add hl,de
        ld bc,$0600+FC+3
        jp put16
fgrill: add a,a                         ; A: 0 quiet, 1 humming
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,GRILLE
        add hl,de
        push hl
        ld bc,$0500+FC+3
        call put8
        pop hl
        ld bc,$0500+FC+4
        jp put8
flight: ld ($5800+FC+3),a               ; the aerial
        ld ($5800+FC+4),a
        ret
; face0: it's working
face0:  ld a,$82                        ; red, flashing: the Spectrum does the flashing, it costs nothing
        jp flight                       ; the mouth and the grille stay as the last piece left them, or you'd never see them
; fsync: after going back or a swap, what it said and how sure it was come back off the history page, so the face says the same as the board
fsync:  call here
        ld l,Q+2
        ld de,alts
        ld bc,11
        ldir
        xor a
        ld (drw),a
        ld hl,(tok)
        ld a,h
        or l
        ret z
        jp getp
; faceS: it's said something
faceS:  ld a,1
        ld ($5800+FC+3),a
        ld ($5800+FC+4),a
        ld a,(snd)                      ; the grille's lit only when it really hums
        call fgrill
        ld a,(pcts)
        ld e,a
        ld d,0
        ld hl,0
        ld b,23
fs1:    add hl,de
        djnz fs1
        ld a,h
        cp 9
        jr c,$+4
        ld a,8
        call fdial
        ld a,(drw)
        inc a
        ld a,3
        jr z,fs3
        ld a,(pcts)
        cp 50
        ld a,5
        jr nc,fs3
        ld a,(pcts)
        cp 20
        ld a,0
        jr nc,fs3
        ld a,3
fs3:    call feyes
        ld hl,(tok)                     ; the mouth: the last vowel
        ld a,h
        or l
        ld a,1
        jr z,fm9
        ld a,(pl)
        ld b,a
        ld hl,pb
        ld c,0
fm1:    ld a,(hl)
        inc hl
        cp "a"
        jr z,fmr
        cp "o"
        jr z,fmr
        cp "u"
        jr z,fmr
        cp "e"
        jr z,fmw
        cp "i"
        jr z,fmw
        cp "y"
        jr z,fmw
        call letter
        jr nc,fm2
        ld a,c
        or a
        jr nz,fm2
        ld c,2
        jr fm2
fmr:    ld c,3
        jr fm2
fmw:    ld c,4
fm2:    djnz fm1
        ld a,c
fm9:    jp fmouth
; faceT: you're typing, at column E. It looks
faceT:  push de
        push hl
        push bc
        ld a,1
        call flight
        pop bc
        push bc
        ld a,e
        cp 26                           ; the cursor's down and to its left till about here
        ld a,3
        jr c,ft1
        ld a,4
ft1:    call feyes
        pop bc
        pop hl
        pop de
        ret
; faceE: it's stopped, pleased with itself. faceW: it's waiting for you
faceE:  ld a,6
        call feyes
        ld a,1
        call fmouth
        xor a                           ; and it's stopped humming
        call fgrill
faceW:  ld a,1
        jp flight
rbr:    db 0                            ; robot: which row
rbc:    db 0                            ; robot: which column
