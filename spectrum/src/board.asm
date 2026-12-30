; board.asm: what it said, what it nearly said, and the two lines that say which keys do what
;
;   board   the four lines. bo1 does one, bo2 rubs one out
;   bline   one piece and its number          letc    a letter, if the next one's a letter
;   help    the bottom two lines

; board: what it said, and what it nearly said
board:  call here
        ld l,Q
        ld de,bd
        ld bc,13
        ldir
        ld d,18
        ld hl,m_said
        ld e,0
        ld b,ITS
        call prs
        ld hl,(bd)
        ld a,(bd+9)
        call bline
        ld c,0
bo1:    push bc
        ld a,c
        add a,19
        ld d,a
        ld e,0
        ld b,$47
        ld a,(bd+8)
        cp c
        jr z,bo2
        jr c,bo2
        ld a,c
        add a,"1"
        call prc
        inc e
        ld hl,m_near
        call prs
        ld b,0
        ld hl,bd+10
        add hl,bc
        ld a,(hl)
        ld hl,bd+2
        add hl,bc
        add hl,bc
        push af
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        pop af
        call bline
        jr bo3
bo2:    ld a," "
        call prc
        inc e
        bit 5,e
        jr z,bo2
bo3:    pop bc
        inc c
        ld a,c
        cp 3
        jr nz,bo1
        ret
; bline: piece HL and A in a hundred, on row D
bline:  push af
        push de
        call getp
        pop de
        ld e,10
        ld hl,pb
        ld a,(pl)
        ld c,a
        ld b,$47
        ld a,(hl)
        or a
        jr nz,bn1
        ld hl,m_stop
        jr bn2
bn1:    cp "^"
        jr nz,bn4
        ld hl,m_cap
bn2:    ld b,$44
        call prs
        jr bn5
bn4:    ld b,$47
        cp " "
        jr z,bn45
        ld a,"-"                        ; it's the next bit of the same word
        call letc
bn45:   ld a,(hl)
        cp " "
        jr nz,bn46
        inc hl
        dec c
        jr z,bn5
bn46:   ld a,(hl)
        inc hl
        call prc
        inc e
        dec c
        jr nz,bn46
bn5:    ld a," "
bn6:    call prc
        inc e
        ld a,e
        cp 22
        ld a," "
        jr nz,bn6
        pop af
        ld b,$47                        ; the number
        ld c,"0"-1
bn7:    inc c
        sub 100
        jr nc,bn7
        add a,100
        push af
        ld a,c
        cp "0"
        jr nz,$+4
        ld a," "
        call prc
        inc e
        ld h,a
        pop af
        ld c,"0"-1
bn8:    inc c
        sub 10
        jr nc,bn8
        add a,10+"0"
        push af
        ld a,c
        cp "0"
        jr nz,bn9
        ld a,h
        cp " "
        jr z,bn9
        ld a,"0"
bn9:    call prc
        inc e
        pop af
        call prc
        inc e
        ld b,7
        ld hl,m_in
        jp prs
letc:   push af
        ld a,(hl)
        call letter
        jr c,lc1
        pop af
        ret
lc1:    pop af
        call prc
        inc e
        ret
; help: the bottom two lines
help:   ld a,(held)
        ld hl,m_this
        ld b,$47
        dec a
        jr z,he0
        ld hl,m_t
        ld b,7
he0:    ld de,$1600
        call prs
        ld a,(held)
        dec a
        jr z,he4
        ld a,(temp)
        ld hl,m_temps
        or a
        jr z,he2
        ld b,a
he1:    ld a,(hl)
        inc hl
        or a
        jr nz,he1
        djnz he1
he2:    ld de,$1603
        ld b,$47
        call prs
        ld hl,m_off                     ; and whether it hums
        ld a,(snd)
        or a
        jr z,he5
        ld hl,m_on
he5:    ld de,$160F
        ld b,$47
        call prs
he4:    ld a,(held)
        ld hl,m_run
        or a
        jr z,he3
        ld hl,m_held
        dec a
        jr z,he3
        ld hl,m_end
he3:    ld de,$1700
        ld b,$47
        jp prs
