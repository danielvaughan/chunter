; face_cells.asm: the robot, a square at a time, which is how face.asm puts it on the screen
; It's copied out of face_pictures.asm while it's being put together, so there's nothing to change here but the colours.

        MACRO SQUARES strip0, across    ; a strip of squares, that many across: eight rows of the first, then of the next
square = 0
        DUP across
line = 0
        DUP 8
        db {b strip0+square+line*across}
line = line+1
        EDUP
square = square+1
        EDUP
        ENDM

ROBOT:
strip = 0
        DUP 9
        SQUARES robot_picture+strip*64, 8
strip = strip+1
        EDUP
RATTR:                                  ; its colours: 1 blue, 2 red, 6 yellow, 7 white
        db 6,6,6,1,1,6,6,6
        db 6,6,6,6,6,6,6,6
        db 6,6,7,6,6,7,6,6
        db 6,6,6,6,6,6,6,6
        db 6,6,6,6,6,6,6,6
        db 6,6,6,6,6,6,6,6
        db 6,6,6,6,6,6,6,6
        db 6,6,6,6,6,6,6,6
        db 6,6,6,6,6,6,6,6
EYES:   SQUARES eyes_picture, 7
BROWS:  SQUARES brows_picture, 6
MOUTHS: SQUARES mouths_picture, 10
DIALS:  SQUARES dials_picture, 18
GRILLE: SQUARES grille_picture, 2
