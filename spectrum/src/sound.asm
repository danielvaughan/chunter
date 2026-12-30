; sound.asm: it hums, a low note for each piece
; The sound chip lets the note die away by itself. Which note comes from the piece's second letter.
;
;   hum     one note                          ay      A to register C of the chip
;   quiet   stops it                          notes   how low each letter is

hum:    ld a,(snd)
        or a
        jr z,quiet
        ld hl,(tok)
        ld a,h
        or l
        jr z,quiet
        call getp
        ld a,(pb+1)
        and 31
        ld e,a
        ld d,0
        ld hl,notes
        add hl,de
        ld e,(hl)
        ld c,0
        ld a,e
        call ay
        ld c,1
        ld a,3
        call ay
        ld c,7
        ld a,$3E
        call ay
        ld c,8
        ld a,16
        call ay
        ld c,11
        ld a,0
        call ay
        ld c,12
        ld a,9
        call ay
        ld c,13
        xor a
ay:     push bc
        push af
        ld a,c
        ld bc,$FFFD
        out (c),a
        pop af
        ld b,$BF
        out (c),a
        pop bc
        ret
quiet:  ld c,8
        xor a
        jr ay
notes:  db 0,20,60,100,140,180,220,30,70,110,150,190,230,40,80,120,160,200,240,50,90,130,170,210,250,10,55,95,135,175,215,235
