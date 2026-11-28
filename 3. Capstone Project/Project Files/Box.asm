// Make the Computer Draw a Box - K = 66
// Box: row 66, 20 rows high, 48 pixels wide (3 screen words per row).
// Any key pressed: draw black. No key pressed: clear the same rectangle.
// Screen row r starts at SCREEN + 32*r. Base = 16384 + 32*66 = 18496.

(LOOP)
    @KBD
    D=M
    @DRAW
    D;JGT
    @CLEAR
    0;JMP

(DRAW)
    @18496
    D=A
    @SCREEN_PTR
    M=D
    @20
    D=A
    @ROWS_LEFT
    M=D
    D=-1
    @FILL_VALUE
    M=D
    @RENDER_ROWS
    0;JMP

(CLEAR)
    @18496
    D=A
    @SCREEN_PTR
    M=D
    @20
    D=A
    @ROWS_LEFT
    M=D
    @0
    D=A
    @FILL_VALUE
    M=D

(RENDER_ROWS)
    // Write the selected fill value to three consecutive 16-pixel words.
    @FILL_VALUE
    D=M
    @SCREEN_PTR
    A=M
    M=D

    @SCREEN_PTR
    M=M+1
    @FILL_VALUE
    D=M
    @SCREEN_PTR
    A=M
    M=D

    @SCREEN_PTR
    M=M+1
    @FILL_VALUE
    D=M
    @SCREEN_PTR
    A=M
    M=D

    // Move to the same column in the next row: 3 words written + 29 skipped.
    @SCREEN_PTR
    M=M+1
    @29
    D=A
    @SCREEN_PTR
    M=D+M

    // Repeat for exactly 20 rows.
    @ROWS_LEFT
    MD=M-1
    @RENDER_ROWS
    D;JGT

    @LOOP
    0;JMP
