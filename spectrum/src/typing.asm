; typing.asm: you put the start of a sentence in
; It uses the Spectrum's own keyboard routine, so it's only here that interrupts are on.
;
;   newgo   everything back to nothing, and the screen that asks       ng0, ng1   its empty head, and my six starts
;   ty0     shows what you've typed           ty1     waits for a key           ty2, ty3   puts a letter on the end
;   tydel   rubs one out                      typick  you pressed 1 to 6        tygo       you pressed ENTER
;   tylast  the last letter so far            oklet   is it a letter it knows?  lower      small letters
;   tshow   draws what you've typed           right   one along
;   stir1, stir   how long you take is what starts the dice

newgo:  ld sp,TOP
        call blank
        call forget
        ld hl,HD                        ; nothing in its head, and you can see there isn't
        ld (hl),0
        ld de,HD+1
        ld bc,N-1
        ldir
        call renew
        xor a
        ld (tbl),a
        ld hl,m_none
        ld de,$0000
        ld b,$44
        call prs
        ld hl,m_you
        ld de,$0900
        ld b,$47
        call prs
        ld hl,starts
        ld d,14
        ld a,"1"
        push af
        push de
        ld hl,GRL                       ; nothing in its head yet
ng0:    ld e,(hl)
        inc h
        ld d,(hl)
        dec h
        ld a,1
        ld (de),a
        inc l
        ld a,l
        cp N
        jr nz,ng0
        pop de
        pop af
        ld hl,starts
ng1:    ld e,1
        ld b,$47
        call prc
        ld e,3
        push af
        ld b,YOURS
        call prs
        pop af
        inc hl
        inc d
        inc a
        cp "7"
        jr nz,ng1
        ld hl,m_or
        ld de,$0D00
        ld b,$47
        call prs
        ld hl,m_joo
        ld de,$1700
        ld b,$44
        call prs
        ld iy,$5C3A
        res 5,(iy+1)
        set 3,(iy+1)                    ; letters, not BASIC words
        xor a
        ld ($5C41),a
        res 3,(iy+$30)                  ; caps lock off
        ld (lastk),a
ty0:    call tshow
ty1:    ei
        halt
        di
        call stir1
        bit 5,(iy+1)
        jr z,ty1
        res 5,(iy+1)
        ld a,($5C08)
        call stir
        cp 13
        jr z,tygo
        cp 12
        jr z,tydel
        ld c,a
        ld hl,tbl
        ld a,(hl)
        or a
        jr nz,ty2
        ld a,c                          ; nothing there yet: a number picks one
        sub "1"
        cp 6
        jp c,typick
        ld a,c
        cp " "
        jr z,ty1
        xor a
ty2:    cp 44
        jr nc,ty1
        ld a,c
        call oklet
        jr nc,ty1
        cp " "
        jr nz,ty3
        call tylast
        cp " "
        jr z,ty1
        ld a,c
ty3:    ld e,(hl)
        inc (hl)
        ld d,0
        ld hl,tb
        add hl,de
        ld (hl),a
        jr ty0
tydel:  ld hl,tbl
        ld a,(hl)
        or a
        jr z,ty1
        dec (hl)
        jr ty0
typick: ld hl,starts
        ld b,a
        or a
        jr z,tp2
tp1:    ld a,(hl)
        inc hl
        or a
        jr nz,tp1
        djnz tp1
tp2:    ld de,tb
        ld b,0
tp3:    ld a,(hl)
        or a
        jr z,tp4
        ld (de),a
        inc hl
        inc de
        inc b
        jr tp3
tp4:    ld a,b
        ld (tbl),a
tygo:   ld a,(tbl)
        or a
        jr z,tyg1
        call tylast
        cp " "
        jr nz,tyg1
        ld hl,tbl
        dec (hl)
tyg1:   jp again
tylast: push hl                         ; the last letter so far
        push de
        ld a,(tbl)
        ld e,a
        ld d,0
        ld hl,tb-1
        add hl,de
        ld a,(hl)
        pop de
        pop hl
        ret
oklet:  push hl                         ; is it one it knows? Carry if it is
        push bc
        ld c,a
        call lower
        ld hl,lets
ol1:    bit 7,(hl)
        jr nz,ol2
        cp (hl)
        inc hl
        jr nz,ol1
        ld a,c
        pop bc
        pop hl
        scf
        ret
ol2:    ld a,c
        pop bc
        pop hl
        or a
        ret
lower:  cp "A"
        ret c
        cp "Z"+1
        ret nc
        or 32
        ret
tshow:  ld de,$0B01                     ; what you've typed, and a square for where you are
        ld hl,tb
        ld a,(tbl)
        ld c,a
        ld b,YOURS
ts1:    ld a,c
        or a
        jr z,ts2
        ld a,(hl)
        inc hl
        dec c
        call prc
        call right
        jr ts1
ts2:    call faceT
        ld b,$68
        ld a," "
        call prc
        call right
        ld b,7
ts3:    ld a," "
        call prc
        call right
        ld a,d
        cp 13
        jr nz,ts3
        ret
right:  inc e
        ld a,e
        cp 31
        ret c
        ld e,1
        inc d
        ret
; how long you take is where the dice start. A Spectrum's the same every time it's switched on, and you aren't
stir1:  push hl
        ld hl,(seed)
        inc hl
        ld (seed),hl
        pop hl
        ret
stir:   push af
        push hl
        push de
        ld hl,(seed)
        ld e,a
        ld a,r
        ld d,a
        add hl,de
        ld a,h
        or l
        jr nz,$+3
        inc hl
        ld (seed),hl
        call dice
        pop de
        pop hl
        pop af
        ret
