; keys.asm: the keys, while it's busy
; It can't stop and wait for you, so it looks at the keys now and then. A new press leaves its number in (kev) and the carry flag on.
;   1 SPACE   2, 3, 4 the numbers 1 to 3   5 O   6 A   7 T   8 ENTER   9 S
;
;   kpoll   a look in passing. One that's pressed is kept in (kpend)
;   keyz    was one kept? If not, look now    keys    looks
;   ky5, ky6   it's still reading your start: which keys count yet?
;   kys     S, the hum                        kyt     T, how daft                 delay   a little wait
;   ktab    for each key, which half-row it's in and which bit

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
kpend:  db 0                            ; a key was pressed while it was drawing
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
rdsp:   db 0                            ; SPACE was pressed while it was still reading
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
snd:    db 0                            ; 1: it hums. It starts quiet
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
