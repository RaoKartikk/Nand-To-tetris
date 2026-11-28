# Official Nand2Tetris reference files used for assembler checks

These sample source files are the official Nand2Tetris Project 06 programs:

- Add.asm: https://raw.githubusercontent.com/nand2tetris/projects/main/projects/06/add/Add.asm
- Max.asm: https://raw.githubusercontent.com/nand2tetris/projects/main/projects/06/max/Max.asm
- Rect.asm: https://raw.githubusercontent.com/nand2tetris/projects/main/projects/06/rect/Rect.asm

The binary reference files are the official Project 05 `Add.hack`, `Max.hack`,
and `Rect.hack` supplied for the Computer chip tests:

- https://raw.githubusercontent.com/nand2tetris/projects/main/projects/05/Add.hack
- https://raw.githubusercontent.com/nand2tetris/projects/main/projects/05/Max.hack
- https://raw.githubusercontent.com/nand2tetris/projects/main/projects/05/Rect.hack

The project verifies byte-for-byte instruction equality for these three pairs.
Pong is intentionally not represented as passed: its course source is much
larger and the official `Pong.asm` / `Pong.hack` pair was not downloaded into
this execution workspace. The course's full four-program requirement remains
open until Pong is verified too.

Official project descriptions:
- Project 05: https://www.nand2tetris.org/project05
- Project 06: https://www.nand2tetris.org/project06
