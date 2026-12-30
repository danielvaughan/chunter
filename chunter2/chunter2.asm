; Chunter 2: a small language model for a Spectrum 128. By Joo, 30 December 2026.
; The second one. 192 numbers that remember, and a weight that isn't nought is one byte. It chooses a drawer and then a
; piece out of it, so it only works out a few dozen of the 768. And it's got a face.
        device zxspectrum128
        include "sizes2.inc"
LC      equ $7000
LA      equ LC+512
SC      equ LC+1024
SA      equ LC+1536
TX      equ $7800
OW      equ $7A00
TOP     equ $AFFE
YOURS   equ $45
ITS     equ $46
Q       equ N
GROUPS  equ 0
        org $8000
        incbin "tables.bin"
        org $B000
page:   or 16                           ; A = bank at $C000. Spoils A
        push bc
        ld bc,$7FFD
        ld ($5B5C),a
        out (c),a
        pop bc
        ret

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
        ld h,$9B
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

        include "hotk.asm"
tok:    dw 0
tot:    dw 0
seed:   dw 1
temp:   db 1
q0:     dw 0
qt:     dw 0
p0:     dw 0
pq:     db 0
pi:     db 0
drw:    db 0
a1:     db 0
dn:     db 0
ox:     db 0
ft:     dw 0
fn:     db 0
stage:  db 0
        include "blks.inc"
        include "face.inc"
        display "quick bits end at ",$
start:  di
        ld sp,TOP
        ld a,7                          ; 48 ROM, bank 7
        call page
        xor a
        out (254),a
        ld hl,$4000
        ld de,$4001
        ld bc,6143
        ld (hl),a
        ldir
        ld hl,$5800
        ld de,$5801
        ld bc,767
        ld (hl),$46
        ldir
        ld hl,m_wait
        ld de,$0B01
        ld b,$46
        call prs
        ld hl,blocks                    ; the rest of the tape, a bank at a time
st1:    ld a,(hl)
        inc hl
        cp 255
        jr z,st2
        call page
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push de
        pop ix
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld iy,$5C3A
        ld a,255
        scf
        call $0556
        di
        jr nc,bad
        pop hl
        jr st1
bad:    ld hl,m_bad
        ld de,$0D01
        ld b,$42
        call prs
        halt
st2:    jp main
m_wait: db "Hang on. It's a lot of reading.",0
m_bad:  db "The tape went wrong. Try again.",0
        include "blocks.inc"

        assert $<=$C000
hotend:
; ================================================================ bank 5: everything that can take its time
        org $5E00
cold:
main:   ld hl,$5800                     ; the picture round it
        ld de,$5801
        ld bc,767
        ld (hl),7
        ldir
        xor a
        out (254),a
        ld hl,$4000
        ld de,$4001
        ld bc,6143
        ld (hl),a
        ldir
        ld (lastk),a
        ld hl,m_name
        ld de,0
        ld b,$47
        call prs
        ld hl,m_head
        ld de,$0000
        ld b,$44
        call prs
        ld de,$0100                     ; faint lines, so its head's a grid: 24 across, 8 down
mg1:    call scr
        ld b,7
mg2:    ld (hl),1
        inc h
        djnz mg2
        ld (hl),255
        inc e
        ld a,e
        cp 24
        jr nz,mg1
        ld e,0
        inc d
        ld a,d
        cp 9
        jr nz,mg1
        ld hl,$9B00                     ; nothing on the board yet
        ld de,$9B01
        ld bc,255
        ld (hl),255
        ldir
        ld hl,XA                        ; nothing going in to the sum yet, and 120's always nought
        ld de,XA+1
        ld bc,511
        ld (hl),0
        ldir
        call robot
        call quiet
; ---- you type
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

; ---- off it goes
again:  ld sp,TOP
        call stir
runit:  ld hl,(seed)
        ld a,h
        or l
        jr nz,ru0
        inc l
        ld (seed),hl
ru0:    call blank
        call forget
        ld hl,m_head
        ld de,$0000
        ld b,$44
        call prs
        call encode
        call draw
        call help
        ld hl,HD                        ; it starts with nothing in its head
        ld (hl),0
        ld de,HD+1
        ld bc,N-1
        ldir
        call renew
        ld hl,0
        ld (tok),hl
        ld hl,TX
        ld (at),hl
ru1:    ld hl,(at)                      ; is that the last bit of what you put?
        ld a,(hl)
        cp 255
        jr z,ru2
        call remem
        jp c,pressed
        call cut
        jr ru1
ru2:    xor a                           ; if you've left a word it's never seen half done, it can finish it how it likes
        ld (free),a
        call wrun
        ld a,b
        or a
        jr z,ru3
        call hash0
        call hashw
        ld c,0
        call has
        jr c,ru3
        ld a,1
        ld (free),a
ru3:    call step
        jp c,pressed
; ---- one piece after another
next:   call choose
        call others
        call keep
picked: call say
nx1:    call draw
        call kpoll
        call board
        call hum
        call kpoll
        call faceS
        ld hl,(tok)
        ld a,h
        or l
        jp z,ended
        ld a,(full)
        or a
        jp nz,ended
        ld a,(rdsp)                     ; SPACE was pressed while it read: wait now there's a piece
        or a
        jr z,nx2
        xor a
        ld (rdsp),a
        jp wait
nx2:    call step
        jr nc,next
; ---- you pressed something
pressed:ld a,(kev)
        cp 8
        jp z,newgo
        cp 6
        jp z,again
        ld hl,hcount
        ld c,(hl)
        inc c
        dec c
        jr nz,pr1
        jp again                        ; it was still reading
pr1:    cp 1
        jp z,wait
        cp 5
        jp z,back
swap:   sub 2                           ; 0, 1 or 2: say that instead
        ld c,a
        call here
        ld l,Q+8
        ld a,c
        cp (hl)
        jr nc,carry                     ; there isn't one
        add a,a
        add a,Q+2
        ld l,a
        ld e,(hl)
        inc l
        ld d,(hl)
        push hl
        ld l,Q
        ld a,(hl)
        ld (hl),e
        inc l
        ld b,(hl)
        ld (hl),d
        pop hl
        ld (hl),b
        dec l
        ld (hl),a
        ld (tok),de
        ld a,c
        add a,Q+10
        ld l,a
        ld b,(hl)
        ld e,l
        ld l,Q+9
        ld a,(hl)
        ld (hl),b
        ld l,e
        ld (hl),a
        call restore
        ld a,YOURS
        ld (whose),a
        call say
        ld a,ITS
        ld (whose),a
        call fsync
        jp nx1
carry:  call restore                    ; and off again from where it was
        ld hl,OW                        ; it's still whoever's it was
        ld de,(txl)
        add hl,de
        ld a,(hl)
        ld (whose),a
        call say
        ld a,ITS
        ld (whose),a
        call draw
        call help
        jp nx2
back:   ld hl,hcount
        ld a,(hl)
        cp 2
        jr c,wait
        dec (hl)
        call here                       ; the text goes back to before the one that's gone
        ld l,Q+13
        ld e,(hl)
        inc l
        ld d,(hl)
        ld (txl),de
        ld hl,hi
        dec (hl)
        jp p,$+5
        ld (hl),HN-1
        call here
        ld l,Q
        ld e,(hl)
        inc l
        ld d,(hl)
        ld (tok),de
        ld a,1
        ld (dtop),a
        call seal
        call draw
        call board
        call fsync
        call faceS                      ; and the face goes back with it
wait:   call faceW
        xor a
        ld (kpend),a
        ld a,1
        ld (held),a
        call help
wt1:    call delay
        call keys
        jr nc,wt1
        ld a,(held)                     ; the end screen doesn't offer SPACE, so a SPACE meant for "wait" doesn't carry it on past the end
        cp 2
        jr nz,wt0
        ld a,(kev)
        cp 1
        jr z,wt1
wt0:    xor a
        ld (held),a
        ld a,(kev)
        cp 1
        jr nz,wt2
        call help
        jp carry
wt2:    push af
        call help
        pop af
        jp pressed
ended:  call faceE
        xor a
        ld (rdsp),a
        xor a
        ld (kpend),a
        ld a,2
        ld (held),a
        call help
        jr wt1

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

; ---- pieces
; getp: piece HL's letters in pb, how many in (pl)
getp:   ld a,LB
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
        ld h,$A8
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
wok:    db 0
wb:     db 0
whb:    db 0
wha:    dw 0
; ---- what you typed, turned into the way it's written down in here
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
cut:    ld a,3
        call page
        ld hl,0
        ld (tok),hl
        xor a
        ld (pl),a
        ld ix,1
        ld hl,$9C00+1               ; not the first, that's the end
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

; ---- the screen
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

; kpoll: a look at the keys between looks. A new one's kept in (kpend) for keyz
kpoll:  call keys
        ret nc
        ld a,1
        ld (kpend),a
        ret
; keyz: the keys, and one that was kept
keyz:   ld a,(kpend)
        or a
        jp z,keys
        xor a
        ld (kpend),a
        scf
        ret
kpend:  db 0
; ---- keys, while it's thinking. A new one leaves its number in (kev) and carry. T changes how daft it is and doesn't stop it
keys:   ld hl,ktab
        ld b,9
ky1:    ld a,(hl)
        inc hl
        in a,(254)
        cpl
        and (hl)
        inc hl
        jr nz,ky2
        djnz ky1
        xor a
        ld (lastk),a
        ret
ky2:    ld a,10
        sub b
        ld hl,lastk
        cp (hl)
        jr z,ky3
        ld (hl),a
        cp 7
        jr z,kyt
        cp 9
        jr z,kys
        ld hl,hcount                    ; still reading: SPACE is kept for when the first piece is out, A and ENTER act, the rest wait
        inc (hl)
        dec (hl)
        jr nz,ky6
        cp 1
        jr nz,ky5
        ld (rdsp),a
ky5:    cp 6
        jr z,ky6
        cp 8
        jr z,ky6
        or a
        ret
ky6:    ld (kev),a
        scf
        ret
rdsp:   db 0
ky3:    or a
        ret
kys:    ld a,(snd)                      ; S: the hum on or off. Like T, it doesn't stop it
        xor 1
        ld (snd),a
        call z,quiet
        push ix
        call help
        pop ix
        or a
        ret
snd:    db 0                            ; it starts quiet
kyt:    ld a,(temp)
        inc a
        cp 3
        jr c,$+3
        xor a
        ld (temp),a
        push ix
        call help
        call fbrows
        pop ix
        or a
        ret
ktab:   db $7F,1,$F7,1,$F7,2,$F7,4,$DF,2,$FD,1,$FB,16,$BF,1,$FD,2     ; SPACE 1 2 3 O A T ENTER S
delay:  ld bc,1200
de1:    dec bc
        ld a,b
        or c
        jr nz,de1
        ret

; ---- it mutters: one low note a piece, off the sound chip, and it dies away by itself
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

m_name: db "CHUNTER  a small LM",0
m_head: db "CHUNTER: its 192 numbers",0
m_none: db "CHUNTER: an empty head  ",0
m_you:  db "Start it off, then press ENTER. ",0
m_or:   db "Or press a number:",0
m_joo:  db "Everything it's read, Joo wrote.",0
m_said: db "It said   ",0
m_near: db " nearly  ",0
m_in:   db " in 100",0
m_stop: db "(stop)",0
m_cap:  db "(a capital)",0
m_t:    db "T:          S:     A: another go",0
m_off:  db "off",0
m_on:   db "on ",0
m_temps:db "careful ",0,"ordinary",0,"daft    ",0
m_this: db "1, 2 or 3: have that one instead",0
m_run:  db "SPACE: wait     ENTER: new start",0
m_held: db "SPACE: carry on      O: back one",0
m_end:  db "That's it. O: back  ENTER: start",0
starts: db "Percy",0,"I thought",0,"It's only",0,"Somebody",0,"The moon",0,"At Christmas",0
        include "text.inc"              ; lets, eighths

txl:    dw 0
at:     dw 0
curs:   dw LC
best:   dw 0
ha:     dw 0
hb:     db 0
hi:     db 0
hcount: db 0
held:   db 0
free:   db 0
stuck:  db 0
full:   db 0
kev:    db 0
lastk:  db 0
whose:  db ITS
pl:     db 0
pb:     ds 16
alts:   ds 6
nalt:   db 0
pcts:   ds 4
bd:     ds 13
tbl:    db 0
tb:     ds 64
dtop:   db 1
lsc:    db 0
lsh:    dw TX
lsd:    dw LC
lsd0:   dw LC
dend:   dw LC+320
        include "facek.asm"
coldend:
        assert $<=LC
        savebin "hot.bin",$8000,hotend-$8000
        savebin "cold.bin",cold,coldend-cold
