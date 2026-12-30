; quick_vars.asm: the numbers the quick code keeps for itself
; They're down here and not in vars.asm because the screen doesn't slow this part of memory down.

tok:    dw 0                            ; the piece it's just been told, or just chose
tot:    dw 0                            ; what the chances it's choosing from add up to
seed:   dw 1                            ; where the dice are up to. Never nought
temp:   db 1                            ; how daft it is: 0 careful, 1 ordinary, 2 daft
q0:     dw 0                            ; what the drawers' chances added up to
qt:     dw 0                            ; the same, less any drawer it's shut
p0:     dw 0                            ; what the chances in the drawer added up to
pq:     db 0                            ; how likely the drawer was
pi:     db 0                            ; how likely the piece was
drw:    db 0                            ; which drawer. 255 if fall chose
a1:     db 0                            ; others: the drawer, in a hundred
dn:     db 0                            ; others: how many pieces are in the drawer
ox:     db 0                            ; others: how likely this one was
ft:     dw 0                            ; fall: where it started looking
fn:     db 0                            ; fall: which time round
stage:  db 0                            ; how far the little square's filled up
