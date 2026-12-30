; dice.asm: the dice
; THIS FILE ISN'T MINE, apart from these lines at the top and where the seed's kept. It's John Metcalf's 16-bit xorshift for
; the Z80, and the repository's licence doesn't cover it: see NOTICES.md.
;
;   dice    mixes up the number in (seed) and leaves it in HL as well. It mustn't ever be nought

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
