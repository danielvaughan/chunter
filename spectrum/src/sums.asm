; sums.asm: the model's sums. This is the part that has to be quick: it's half of all the time a piece takes.
; It's the same as step() and drawer() in python/chunter/model.py, sum for sum.
;
;   rows    adds up a lot of rows of signs     block   finds where a lot of rows are, and does them
;   remem   it's told a piece, and what it remembers changes
;   step    that, and then how much it wants each drawer
;   upd     moves its 192 numbers             put     puts one number where the sums and the screen want it

; Every weight that isn't nought is one byte: which number it takes (0 to 119), and the top bit says take it away instead of
; adding it. The numbers are in two pages, the first 120 in XA and the rest in XB, each with its own minus at +128, and 120's
; always nought, for rows with fewer. So a weight's one look and one add, and the sum's one byte that goes round the clock:
; nothing to carry, ever. What the sum comes to is looked up in a table at the end of the row.
;
; Half a row has room for GK signs, and GK's 24. They come off the stack two at a time, because pop's the quickest way to read.
        assert GK % 2 == 0
; rows: B rows from bank A at HL, answers to DE (inside one page), looked up in page C
rows:   call page
        ld a,c
        ld (rtab+1),a
        ld (rsp+1),sp
        ld sp,hl
        ld ixl,b
        ld b,d
        ld c,e
row:    ld h,high XA
        pop de                          ; the first two bytes: a number to start from, and a sign
        ld a,e
        ld l,d
        add a,(hl)
        DUP GK/2-1                      ; the rest of the first half, two signs at a time
        pop de
        ld l,e
        add a,(hl)
        ld l,d
        add a,(hl)
        EDUP
        pop de                          ; the last of the first half, and the first of the second
        ld l,e
        add a,(hl)
        inc h
        ld l,d
        add a,(hl)
        DUP GK/2-1
        pop de
        ld l,e
        add a,(hl)
        ld l,d
        add a,(hl)
        EDUP
        pop de                          ; and the last. The other byte's only there to make it even
        ld l,e
        add a,(hl)
rtab:   ld h,0
        ld l,a
        ld a,(hl)
        ld (bc),a
        inc c
        dec ixl
        jp nz,row
rsp:    ld sp,0
        ret
; block: block A's rows (0 C, 1 G, 2 the drawers, 3 on drawer A-3), answers to DE, looked up in page C
block:  push de
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,blks
        add hl,de
        ld a,(hl)                       ; bank, how many rows, where
        inc hl
        ld b,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        pop de
        jp rows

; remem: it's told piece (tok). What it remembers changes. Carry back if somebody's pressed something
remem:  call face0                      ; the light's on: it's working
        xor a
        ld (stage),a
        call piece
        xor a
        ld de,CZ
        ld c,high CT
        call block
        call think
        call keyz
        ret c
        ld a,1
        ld de,GZ
        ld c,high GT
        call block
        call think
        call keyz
        ret c
        call upd
        or a
        ret
; step: and then how much it wants each drawer
step:   call remem
        ret c
        ld a,2
        ld de,ZQ
        ld c,high ID
        call block
        call think
        jp keyz

; upd: each number goes some of the way to what the sum says, as far as the second lot say, 0 to GL eighths: a table does it
        MACRO MOVE_ONE where, table     ; number L. where is its place in the table that goes in to the sum
        ld h,high CZ                    ; what the sum says, less what it is now
        ld a,(hl)
        ld h,high HD
        sub (hl)
        ld e,a
        ld h,high GZ                    ; how far to go, 0 to GL
        ld a,(hl)
        add a,high UP
        ld d,a
        ld a,(de)
        ld h,high HD
        add a,(hl)
        ld (hl),a
        ld c,a
        ld e,a
        ld d,high ACT
        ld a,(de)
        ld e,where
        ld d,high table
        ld (de),a
        set 7,e
        neg
        ld (de),a
        ld a,c
        xor 128
        ld e,a
        ld d,high ACT
        ld a,(de)
        ld h,high GRL
        ld e,(hl)
        inc h
        ld d,(hl)
        ld (de),a
        ENDM

upd:    ld hl,HD
uq1:    MOVE_ONE l, XA                  ; the first 120
        inc l
        ld a,l
        cp 120
        jp nz,uq1
        ld b,0
uq2:    MOVE_ONE b, XB                  ; and the rest
        inc l
        inc b
        ld a,l
        cp N
        jp nz,uq2
        ret
; put: number L is A now: what goes in to the sum, its minus, and its square on the screen. Keeps HL
put:    push hl
        ld e,a
        ld d,high ACT
        ld a,(de)
        ld c,a
        ld a,e
        xor 128
        ld e,a
        ld a,(de)
        ld b,a                          ; its colour
        ld a,l
        sub 120
        jr c,pu1
        ld l,a
        ld h,high XB
        jr pu2
pu1:    ld h,high XA
pu2:    ld (hl),c
        set 7,l
        ld a,c
        neg
        ld (hl),a
        pop hl
        push hl
        ld h,high GRL
        ld e,(hl)
        inc h
        ld d,(hl)
        ld a,b
        ld (de),a
        pop hl
        ret

; ---------------- choosing ----------------
