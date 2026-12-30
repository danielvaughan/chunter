; go.asm: a whole go, from the start you typed to the end
; This is the middle of the program. Everything else is something this calls.
;
;   again   another go from the same start    runit   the same, but the dice aren't touched (the checks start here)
;   ru1     reads your start, a piece at a time          ru2, ru3   did you leave a word half done?
;   next    chooses a piece                   picked  it's chosen and not said yet (the checks look here)
;   nx1     shows it                          nx2     thinks about the next one
;   pressed   you pressed something           swap    have what it nearly said    carry   off again
;   back    one piece back                    wait    waits, till you press       ended   it stopped by itself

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
