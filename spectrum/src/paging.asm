; paging.asm: which bank of memory is at the top
; A 128 has eight banks of 16K. The top quarter of memory, from $C000, shows one of them at a time, and this says which.
; The signs, what the pieces look like and the word list are all up there, so nearly everything calls this.
;
;   page    A is the bank to show. Spoils A, keeps everything else

page:   or 16                           ; A = bank at $C000. Spoils A
        push bc
        ld bc,$7FFD
        ld ($5B5C),a
        out (c),a
        pop bc
        ret
