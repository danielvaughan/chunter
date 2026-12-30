; setup.asm: the picture round it
; It clears the screen, draws the grid its head shows up in and the robot, and goes on into typing.asm, which is next in memory.
;
;   main    where the loader ends up          mg1, mg2   draw the faint lines of the grid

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
        ld hl,BOARD_COPY                ; nothing on the board yet
        ld de,BOARD_COPY+1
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
