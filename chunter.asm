; Chunter: a small language model for a Spectrum 128. By Joo, 30 December 2026.
; It's 192 numbers that remember what's been said, and 276,480 weights that are each -1, 0 or 1, five to a byte.
; The sum: every five numbers going in have all 243 of their totals worked out first, in a page of their own. Then a byte of
; weights is one look and one add. c64-llm (Emrah Diril, MIT) does it with fours and 81; the fives, the bytes and the stack are mine.
; What goes where: $8000 the totals, $B000 the quick bits, $B800 the answers. Banks 0 4 6 3 weights, 1 and 3 what each piece looks like,
; 3 the pieces' letters, 7 the words it's allowed and where it's been.
        device zxspectrum128
        include "sizes.inc"             ; N M V GROUPS and the lists make.py works out
LUT     equ $8000
Z       equ $B800                       ; V words: the answers
HD      equ $BE00                       ; what it remembers, -63 to 63
X       equ $BF00                       ; what goes in to the sum, -25 to 25: the 192, squashed, and then the piece
LC      equ $7000                       ; the words on the screen, as they should be, colours 2 pages on. SC is as they are
LA      equ LC+512
SC      equ LC+1024
SA      equ LC+1536
TX      equ $7800                       ; everything said so far, capitals as a ^ in front
OW      equ $7A00                       ; whose it was
P       equ $7C00                       ; how likely each piece is
TOP     equ $7FFE
YOURS   equ $45                         ; cyan
ITS     equ $46                         ; yellow
ROWSB   equ 10                          ; lots of 32 rows in a bank
Q       equ N                           ; +0 piece, +2 three others, +8 how many others, +9 four lots of so many in a hundred, +13 how long the text was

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
        push de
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

; ---------------- the sum ----------------
; luts: B groups from group A on: all 243 totals of each five, with 128 on so they're never under nought
luts:   ld c,a
        add a,high LUT
        ld h,a
        ld a,c
        add a,a
        add a,a
        add a,c
        ld ixl,a
        ld ixh,high X
        ld iyl,b
bld:    ld c,(ix+0)
        ld a,(ix+1)
        ld b,a
        sub c
        sub c
        ld d,a                          ; from the end of a three to the start of the next: a1-2a0
        ld a,(ix+2)
        sub b
        sub b
        sub c
        sub c
        ld e,a
        ld a,(ix+3)
        ld l,(ix+2)
        sub l
        sub l
        sub b
        sub b
        sub c
        sub c
        ld (d3+1),a
        ld (d3b+1),a
        ld a,(ix+4)
        sub (ix+3)
        sub (ix+3)
        sub l
        sub l
        sub b
        sub b
        sub c
        sub c
        ld (d4+1),a
        ld (d4b+1),a
        ld a,128
        sub c
        sub b
        sub l
        sub (ix+3)
        sub (ix+4)
        ld l,0
        call b81
d4:     add a,0
        call b81
d4b:    add a,0
        call b81
        ld bc,5
        add ix,bc
        inc h
        dec iyl
        jr nz,bld
        ret
b81:    call b27
d3:     add a,0
        call b27
d3b:    add a,0
b27:    call b9
        add a,e
        call b9
        add a,e
b9:     DUP 2
        ld (hl),a
        inc l
        add a,c
        ld (hl),a
        inc l
        add a,c
        ld (hl),a
        inc l
        add a,d
        EDUP
        ld (hl),a
        inc l
        add a,c
        ld (hl),a
        inc l
        add a,c
        ld (hl),a
        inc l
        ret

; rows: B lots of 32 rows, answers to IX. Carry comes back if somebody's pressed something
rows:   push bc
        ld a,(bki)
        add a,low bks
        ld l,a
        ld h,high bks
        ld a,(hl)
        call page
        ld (rsp+1),sp
        ld sp,(wptr)
        ld iyl,32
row:    ld h,high LUT
        pop bc                          ; the row's own number, with all the 128s already off it
        ld a,c
        DUP GROUPS/2
        pop de
        ld l,e
        add a,(hl)
        inc h
        jr nc,$+3
        inc b
        ld l,d
        add a,(hl)
        inc h
        jr nc,$+3
        inc b
        EDUP
        ld (ix+0),a
        ld (ix+1),b
        inc ix
        inc ix
        dec iyl
        jp nz,row
        ld (wptr),sp
rsp:    ld sp,0
        ld hl,left
        dec (hl)
        jr nz,rw1
        ld (hl),ROWSB
        ld hl,$C000
        ld (wptr),hl
        ld hl,bki
        inc (hl)
rw1:    call think
        call keys
        pop bc
        ret c
        dec b
        jp nz,rows
        or a
        ret

; step: it's told a piece, (tok). Changes what it remembers, and works out how much it wants to say each of the others
; remem does the first half, which is all it needs while it's reading what you put
step:   call remem
        ret c
        ld b,V/32
        ld ix,Z
        jp rows
remem:  call piece
        ld a,N/5
        ld b,GROUPS-N/5
        call luts
        call rewind
        ld b,2*N/32
        ld ix,Z
        call rows
        ret c
        call upd
        xor a
        ld b,N/5+1
        call luts
        or a
        ret

; upd: each number goes some of the way to what the sum says. The second lot of answers say how far, 0 to 64
upd:    ld ix,Z
        ld iy,Z+2*N
        ld hl,HD
up1:    push hl
        ld l,(iy+0)
        ld h,(iy+1)
        inc iy
        inc iy
        inc h
        bit 7,h
        jr nz,up0
        ld a,h
        cp 2
        ld a,64
        jr nc,up2
        srl h
        rr l
        srl l
        srl l
        ld a,l
up2:    add a,a
        ld c,a
        ld l,(ix+0)
        ld h,(ix+1)
        sra h
        rr l
        sra h
        rr l
        bit 7,h
        jr nz,up3
        ld a,h
        or a
        ld a,63
        jr nz,up4
        cp l
        jr c,up4
        ld a,l
        jr up4
up3:    ld a,h
        inc a
        ld a,193
        jr nz,up4
        cp l
        jr nc,up4
        ld a,l
up4:    pop hl
        push hl
        sub (hl)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld a,c
        ld hl,0
        DUP 7
        add hl,hl
        add a,a
        jr nc,$+3
        add hl,de
        EDUP
        add hl,hl
        add hl,hl
        ld a,h
        pop hl
        add a,(hl)
        ld (hl),a
        call show
        jr up5
up0:    pop hl
up5:    inc ix
        inc ix
        inc l
        ld a,l
        cp N
        jp nz,up1
        ret
; show: number A, at HL in H, goes in to the sum and on to the screen
show:   ld d,high ACT
        ld e,a
        ld a,(de)
        inc h
        ld (hl),a
        dec h
        ld a,e
        xor 128
        ld e,a
        ld a,(de)
        push hl
        ld e,a
        ld a,l
        add a,$20
        ld l,a
        ld a,$58
        adc a,0
        ld h,a
        ld (hl),e
        pop hl
        ret
; ---------------- choosing ----------------
; likely: how likely is each piece, in P, and the lot of them added up in (tot)
likely: ld hl,Z
        ld bc,$8000                     ; the most so far
        ld a,V/256
        ld (cnt),a
        xor a
lk1:    ex af,af'
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,c
        sub e
        ld a,b
        sbc a,d
        jp po,$+5
        xor 128
        jp p,lk2
        ld b,d
        ld c,e
lk2:    ex af,af'
        dec a
        jr nz,lk1
        ex af,af'
        ld a,(cnt)
        dec a
        ld (cnt),a
        ld a,0
        jr nz,lk1
        ld (lkm+1),bc
        ld a,(temp)
        add a,high EXP
        ld (lkt+1),a
        ld ix,Z
        ld de,P
        ld b,0
        ld c,V/256
        exx
        ld hl,0
        ld d,h
        exx
lkm:    ld hl,0
        ld a,l
        sub (ix+0)
        ld l,a
        ld a,h
        sbc a,(ix+1)
        IF SHIFT
        srl a
        rr l
        ENDIF
        or a
        jr nz,lk0
lkt:    ld h,0
        ld a,(hl)
lk3:    ld (de),a
        inc de
        exx
        ld e,a
        add hl,de
        exx
        inc ix
        inc ix
        djnz lkm
        dec c
        jr nz,lkm
        exx
        ld (tot),hl
        ld (tot0),hl
        exx
        ret
lk0:    xor a
        jr lk3

bks:    db 0,4,6,3
        assert (low bks)<253
bki:    db 0
left:   db 0
wptr:   dw 0
tok:    dw 0
tot:    dw 0
tot0:   dw 0
seed:   dw 1
said:   db 0
cnt:    db 0
temp:   db 1
        display "quick bits end at ",$
        assert $<=$B400
        org $B400
ACT:    incbin "act.bin"                ; 256: squashed, and its colour, turn about
EXP:    incbin "exp.bin"                ; three pages: careful, ordinary, daft
        assert $==$B800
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

        assert $<=HD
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
        ld de,$0700
        ld b,$44
        call prs
        ld hl,$4020                     ; faint lines, so its head's a grid
        ld b,8
        ld c,0
mg1:    push bc
        ld a,b
        cp 1
        ld c,255
        jr z,mg2
        ld c,1
mg2:    ld b,192
        push hl
mg3:    ld (hl),c
        inc l
        djnz mg3
        pop hl
        inc h
        pop bc
        djnz mg1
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
        ld de,$0700
        ld b,$44
        call prs
        ld hl,m_you
        ld de,$0900
        ld b,$47
        call prs
        ld hl,starts
        ld d,14
        ld a,"1"
        ld hl,$5820                     ; nothing in its head yet
        ld bc,$C001
ng0:    ld (hl),c
        inc l
        djnz ng0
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
ty2:    cp 60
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
ts2:    ld b,$68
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
        ld de,$0700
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
next:   call likely
        call choose
        call others
        call keep
picked: call say
nx1:    call draw
        call board
        call hum
        ld hl,(tok)
        ld a,h
        or l
        jp z,ended
        ld a,(full)
        or a
        jp nz,ended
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
        call seal
        call draw
        call board
wait:   ld a,1
        ld (held),a
        call help
wt1:    call delay
        call keys
        jr nc,wt1
        xor a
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
ended:  ld a,2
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
restore:call here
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
        ld (hi),a
        ld (hcount),a
        ld (held),a
        ld (kev),a
        ld (free),a
        ld (full),a
        ld hl,0
        ld (txl),hl
        jr seal

; dice: a xorshift. These lines, down to the ret, are John Metcalf's (7, 9, 8), not mine
dice:   ld hl,(seed)
        ld a,h
        rra
        ld a,l
        rra
        xor h
        ld h,a
        ld a,l
        rra
        ld a,h
        rra
        xor l
        ld l,a
        xor h
        ld h,a
        ld (seed),hl
        ret

; choose: throws the dice. Anything it isn't allowed gets nought and it throws again
choose: xor a
        ld (stuck),a
ch0:    ld hl,(tot)
        ld a,h
        or l
        jr nz,ch1
        ld hl,stuck                     ; nothing it's allowed. So anything that is allowed's as good as anything else
        ld a,(hl)
        ld (free),a                     ; still nothing? Then it can stop the word there
        ld (hl),1
        ld hl,P
        ld de,P+1
        ld bc,V-1
        ld (hl),1
        ldir
        ld hl,V
        ld (tot),hl
        jr ch0
ch1:    call dice
        ld b,h
        ld c,l
        ld de,(tot)
        ld hl,0
        ld a,16
ch2:    bit 0,c
        jr z,ch3
        add hl,de
        jr ch4
ch3:    or a
ch4:    rr h
        rr l
        rr b
        rr c
        dec a
        jr nz,ch2
        ld de,P
        ld b,0
ch5:    ld a,(de)
        inc de
        ld c,a
        or a
        sbc hl,bc
        jr nc,ch5
        dec de
        ex de,hl
        ld a,(hl)
        ld (said),a
        ld (hl),0                       ; either way it's not one of the others
        ld c,a
        ld de,P
        or a
        sbc hl,de
        ld (tok),hl
        push bc
        call okp
        pop bc
        jr c,ch6
        ld hl,(tot)
        ld b,0
        or a
        sbc hl,bc
        ld (tot),hl
        jp ch0

ch6:    ld a,(stuck)
        or a
        ret z
        xor a                           ; it wasn't choosing, so there's nothing it nearly said
        ld (said),a
        ld hl,P
        ld de,P+1
        ld bc,V-1
        ld (hl),a
        ldir
        ret
; piece: what it looks like: 48 numbers, two to a byte, 0 to 14, and that's -21 to 21 in threes
piece:  ld hl,(tok)
        ld a,1
        ld de,EROWS
        or a
        sbc hl,de
        jr c,pc1
        ld de,$C000+E3                  ; the last few are in bank 3
        ld a,3
        jr pc2
pc1:    add hl,de
        ld de,$C000
pc2:    call page
        add hl,hl                       ; times 24
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        add hl,hl
        add hl,bc
        add hl,de
        ld de,X+N
        ld b,M/2
pc3:    ld a,(hl)
        and 15
        ld c,a
        add a,a
        add a,c
        sub 21
        ld (de),a
        inc e
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 15
        ld c,a
        add a,a
        add a,c
        sub 21
        ld (de),a
        inc e
        inc hl
        djnz pc3
        ret

; again from H, after it's been put back
renew:  ld hl,HD
rn1:    ld a,(hl)
        call show
        inc l
        ld a,l
        cp N
        jr nz,rn1
        xor a
        ld b,N/5+1
        jp luts

rewind: xor a
        ld (bki),a
        ld a,ROWSB
        ld (left),a
        ld hl,$C000
        ld (wptr),hl
        ret
; ---- pieces
; getp: piece HL's letters in pb, how many in (pl)
getp:   ld a,3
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
        ld hl,$C000
        ld b,a
        or a
        jr z,ha2
ha1:    ld a,(hl)                       ; past the lists before it, two bytes each and one for how many
        inc hl
        add a,a
        jr nc,$+3
        inc h
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        djnz ha1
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
        call wrun
        ld a,(pb)
        call letter
        jr c,okm
        ld a,b                          ; it's starting a new word, or it's a full stop or something, so is the last one a word?
        or a
        jr z,ok1
        ld a,(free)
        or a
        jr nz,ok1
        call hash0
        call hashw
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
okm:    call hash0
        call hashw
        ld a,(pl)
        ld b,a
        ld hl,pb
ok2:    call hashw
        ld c,0
        jp has

; others: the three likeliest it didn't say
others: xor a
        ld (nalt),a
        ld a,(said)
        call hund
        ld (pcts),a
        ld b,8
ot1:    push bc
        ld hl,P                         ; the biggest one left. The first, if they're level
        ld bc,V
        ld e,0
ot2:    ld a,e
ot3:    cp (hl)
        jr c,ot4
        cpi
        jp pe,ot2
        jr ot5
ot4:    ld e,(hl)
        ld (best),hl
        cpi
        jp pe,ot2
ot5:    ld a,e
        or a
        jr z,ot9
        ld hl,(best)
        ld (hl),0
        ld de,P
        or a
        sbc hl,de
        push af
        push hl
        call okp
        pop de
        jr nc,ot8
        ld a,(nalt)
        ld c,a
        ld b,0
        ld hl,alts
        add hl,bc
        add hl,bc
        ld (hl),e
        inc hl
        ld (hl),d
        pop af
        push bc
        call hund
        pop bc
        ld hl,pcts+1
        add hl,bc
        ld (hl),a
        ld hl,nalt
        inc (hl)
        ld a,(hl)
        cp 3
        jr z,ot9
        push af
ot8:    pop af
        pop bc
        djnz ot1
        ret
ot9:    pop bc
        ret
; hund: A of (tot0), in a hundred
hund:   ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl                       ; 100 = 64 + 32 + 4
        add hl,hl
        ld b,h
        ld c,l
        add hl,hl
        add hl,hl
        add hl,hl
        push hl
        add hl,hl
        pop de
        add hl,de
        add hl,bc
        ld de,(tot0)
        ld a,255
        or a
hu1:    inc a
        sbc hl,de
        jr nc,hu1
        ret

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
        ld hl,$C000+STR+1               ; not the first, that's the end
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
blank:  ld hl,SC                        ; rub out rows 8 to 23
        ld de,SC+1
        ld bc,319
        ld (hl)," "
        ldir
        ld hl,SA
        ld de,SA+1
        ld bc,319
        ld (hl),7
        ldir
        ld de,$0800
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
draw:   ld hl,LC
        ld de,LC+1
        ld bc,319
        ld (hl)," "
        ldir
        ld hl,LA
        ld de,LA+1
        ld bc,319
        ld (hl),7
        ldir
        ld hl,TX
        ld de,LC
        ld c,0                          ; is a capital wanted?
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
dr7:    ld a,b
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
        ld hl,LC
        ld de,$0900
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
        cp 18
        jr nz,dd1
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
th1:    ld a,(bki)
        ld c,a
        add a,a
        add a,a
        add a,a
        add a,c
        add a,c                         ; tens
        ld c,a
        ld a,ROWSB
        ld hl,left
        sub (hl)
        add a,c                         ; how many lots so far, up to 36
        srl a
        srl a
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

; ---- keys, while it's thinking. A new one leaves its number in (kev) and carry. T changes how daft it is and doesn't stop it
keys:   ld hl,ktab
        ld b,8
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
ky2:    ld a,9
        sub b
        ld hl,lastk
        cp (hl)
        jr z,ky3
        ld (hl),a
        cp 7
        jr z,kyt
        ld (kev),a
        scf
        ret
ky3:    or a
        ret
kyt:    ld a,(temp)
        inc a
        cp 3
        jr c,$+3
        xor a
        ld (temp),a
        push ix
        call help
        pop ix
        or a
        ret
ktab:   db $7F,1,$F7,1,$F7,2,$F7,4,$DF,2,$FD,1,$FB,16,$BF,1     ; SPACE 1 2 3 O A T ENTER
delay:  ld bc,1200
de1:    dec bc
        ld a,b
        or c
        jr nz,de1
        ret

; ---- it mutters: one low note a piece, off the sound chip, and it dies away by itself
hum:    ld hl,(tok)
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

m_name: db "CHUNTER  a small language model",0
m_head: db "It's got 192 numbers in its head",0
m_none: db "192 numbers, nothing in them yet",0
m_you:  db "Start it off, then press ENTER. ",0
m_or:   db "Or press a number:",0
m_joo:  db "Everything it's read, Joo wrote.",0
m_said: db "It said   ",0
m_near: db " nearly  ",0
m_in:   db " in 100",0
m_stop: db "(stop)",0
m_cap:  db "(a capital)",0
m_t:    db "T:              A: another go   ",0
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
coldend:
        assert $<=LC
        savebin "hot.bin",$B000,hotend-$B000
        savebin "cold.bin",cold,coldend-cold
