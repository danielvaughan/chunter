; loader.asm: the first thing that runs. It reads the rest of the tape
; The BASIC on the tape loads this and jumps to start. It reads one block for each line of the list at blocks, puts it in its bank,
; and goes to main.
;
;   st1     one block at a time               bad     the tape went wrong         st2     it's all in
;   blocks  the list: a bank, where it goes and how long, till 255. Python writes it, because the model decides how long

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
