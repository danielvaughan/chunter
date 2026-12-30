; chunter.asm: Chunter 2, a small language model for a 128K Spectrum. By Joo, 30 December 2026.
;
; It finishes off a sentence you start. 192 numbers are all it remembers, and a sign that isn't nought is one byte. It chooses a
; drawer and then a piece out of it, so it only works out a few dozen of its 768 pieces each time. And it's got a face.
;
; This file's the map: what's in memory and where, and which file it's in. To follow the program, read go.asm, then sums.asm and
; choose.asm. python/chunter/model.py is the same sums in Python.
;
; What Python makes out of the model's numbers is in build/, and it's all numbers and no code:
;   sizes.inc    how big things are           where.inc    where each block of rows is, and each drawer
;   banks.inc    the list the loader reads    letters.inc  the letters it knows, and where every eighth piece starts
;   *.bin        the tables below
;
; Labels. A routine has a name (draw). Places inside it have two or three of its letters and a number (dr1, dr2). Capitals are
; addresses and sizes that don't change. A label with a colon where the comment says "keeps" or a number's meaning is a number it keeps.
;
; The order of the files is the order in memory. Move one, and every address after it changes, and so does the tape.

        device zxspectrum128
        include "sizes.inc"             ; N numbers it remembers, M for a piece, V pieces, KD drawers, GK, GL, SALT, HISTP, HN

; ---- the slow part of memory, $4000 to $7FFF: the screen holds the processor up when it's here
;       $4000                             the screen
;       $5E00                             the slower code (cold, below)
LC      equ $7000                       ; the text: every letter where it should be
LA      equ LC+512                      ; and its colour
SC      equ LC+1024                     ; what's on the screen now
SA      equ LC+1536                     ; and its colour
TX      equ $7800                       ; what it's said so far, with 255 on the end
OW      equ $7A00                       ; whose each letter is: the colour for yours, or for its

TOP     equ $AFFE                       ; the stack comes down from here
YOURS   equ $45                         ; bright light blue
ITS     equ $46                         ; bright yellow
Q       equ N                           ; in a page of history, what comes after the numbers (history.asm)

        include "face_pictures.asm"     ; drawn at $C000, and copied out by face_cells.asm. It isn't on the tape

; ---- the quick part, $8000 to $BFFF. Tables first, and each one's a page of 256, so an answer's one look
        org $8000
XA:     ds 256                          ; what goes in to the sums: the first 120 numbers. Each one's minus is 128 further on
XB:     ds 256                          ; and the rest: 72 more, then 48 for the piece
CT:     incbin "cell.bin"               ; what a sum comes to, for where a number's going
GT:     incbin "gate.bin"               ; and for how far it goes
ID:     incbin "same.bin"               ; and just the same, for sums that are answers already
ACT:    incbin "act.bin"                ; a number it remembers, to what goes in to a sum. 128 further on, its colour
EXP:    incbin "chance.bin"             ; how far behind the best, to how likely: a page for careful, one for ordinary, one for daft
UP:     incbin "move.bin"               ; how far to move, to how much: a page for each of 0 to GL eighths
GRL:    incbin "square.bin"             ; where each number's square is on the screen: a page of low halves and a page of high ones
        ASSERT $ == GRL+512
ZQ:     ds 256                          ; how much it wants each drawer
PQ:     ds 256                          ; and how likely that makes them
ZP:     ds 256                          ; how much it wants each piece in the drawer
PP:     ds 256                          ; and how likely that makes them
CZ:     ds 256                          ; where each number's going
GZ:     ds 256                          ; and how far
HD:     ds 256                          ; ITS HEAD: the 192 numbers
        ASSERT $ <= $9B00
BOARD_COPY equ $9B00                    ; what's on the board now: 128 letters, then their colours
        org $9C00
LETTERS: incbin "pieces.bin"            ; the letters of all the pieces, one after another
        ASSERT $ <= $A800
        org $A800
WORD_START: incbin "wordstart.bin"      ; where each of the 256 word lists starts: a page of low halves and a page of high ones
        ASSERT $ < TOP-256              ; room for the stack

        org $B000
        include "paging.asm"
        include "print.asm"
        include "sums.asm"
        include "chances.asm"
        include "dice.asm"
        include "choose.asm"
        include "nearly.asm"
        include "feed.asm"
        include "quick_vars.asm"
        include "where.inc"
        include "face_cells.asm"
        include "loader.asm"
        include "banks.inc"
        ASSERT $ <= $C000
hotend:

; ---- the slow part again: everything that can take its time
        org $5E00
cold:
        include "setup.asm"
        include "typing.asm"
        include "go.asm"
        include "history.asm"
        include "pieces.asm"
        include "words.asm"
        include "encode.asm"
        include "text.asm"
        include "board.asm"
        include "keys.asm"
        include "sound.asm"
        include "messages.asm"
        include "letters.inc"
        include "vars.asm"
        include "face.asm"
coldend:
        ASSERT $ <= LC

; ---- from $C000: a bank at a time. Signs, what the pieces look like, and in bank 7 the word list and the history
; Python packs those, because the model decides what's in them. python/chunter/pack.py says how

        savebin "hot.bin",$8000,hotend-$8000
        savebin "cold.bin",cold,coldend-cold
