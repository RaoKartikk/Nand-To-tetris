// Draws a 16-pixel-wide rectangle at the top-left of the screen.
// R0 contains the desired height.
@R0
D=M
@n
M=D
@SCREEN
D=A
@addr
M=D
(LOOP)
@addr
A=M
M=-1
@32
D=A
@addr
M=D+M
@n
MD=M-1
@LOOP
D;JGT
(END)
@END
0;JMP
