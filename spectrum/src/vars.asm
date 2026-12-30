; vars.asm: the numbers the slower code keeps

txl:    dw 0                            ; how long the text is
at:     dw 0                            ; how far cut has got
curs:   dw LC                           ; where the next letter goes
best:   dw 0                            ; the likeliest one others has found
ha:     dw 0                            ; a word squashed down, the first 16 bits
hb:     db 0                            ; and the last 8
hi:     db 0                            ; which page of history is now
hcount: db 0                            ; how many pages there are to go back to
held:   db 0                            ; 0 it's writing, 1 you made it wait, 2 it's ended
free:   db 0                            ; 1: this word needn't be one I've used, because you started it
stuck:  db 0                            ; nothing uses this now
full:   db 0                            ; 1: there's no more room
kev:    db 0                            ; the key you pressed
lastk:  db 0                            ; the key that's down, so holding it counts once
whose:  db ITS                          ; the colour the next letters go in: yours or its
pl:     db 0                            ; how many letters are in (pb)
pb:     ds 16                           ; a piece's letters
alts:   ds 6                            ; up to three pieces it nearly said
nalt:   db 0                            ; how many there are
pcts:   ds 4                            ; in a hundred: what it said, and then those three
bd:     ds 13                           ; board's copy of all that
tbl:    db 0                            ; how many letters you've typed
tb:     ds 64                           ; and what they are
dtop:   db 1                            ; 1: lay the text out from the top next time
lsc:    db 0                            ; for draw: was a capital wanted, at the start of the last line?
lsh:    dw TX                           ; for draw: where the last line starts in the text
lsd:    dw LC                           ; and where that is in LC
lsd0:   dw LC                           ; where it started from this time
dend:   dw LC+320                       ; where the text ended last time
