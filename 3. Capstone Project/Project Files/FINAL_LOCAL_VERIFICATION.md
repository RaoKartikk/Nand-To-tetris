# Final local verification record

**Verification date:** 18 November 2026  
**Scope:** Local Python tests and independent behavior models only. This record does not claim any official Nand2Tetris simulator execution.

## Completed locally

- Assembler unit tests: **10/10 passed**.
- Custom assembler rebuilt `Box.hack` deterministically: **62 instructions**, SHA-256 `d7a069747e568b9b680970ddcfcda0b63fcfb25510ed4379ba7deaad318bff31`.
- K-specific symbol feature: `symbols.txt` contains predefined symbols, labels and variables; variables begin at RAM[16].
- Exact binary comparisons against the course-supplied Project 05 reference binaries: Add **6/6 MATCH**, Max **16/16 MATCH**, Rect **25/25 MATCH**.
- Independent local CPU/Memory/Computer/Box behavior verification: **68 checks across 5 groups passed**. The groups include static HDL wiring checks, CPU instruction and jump behavior, memory map behavior, Add/Max/Rect sample-program behavior, and Box program behavior.
- Box program model: **60/60 target words filled** while a key is held and **60/60 cleared** after release; **8,132 non-target screen words** remain unchanged.
- Nine local evidence images generated in `screenshots/local_evidence/`, including screen-RAM captures for KBD=65 and KBD=0.
- Report generated and visually inspected as four A4 pages.

## Still open for official submission

1. Run `CPU.tst` in the official Nand2Tetris Hardware Simulator and save `screenshots/CPU-test.png`.
2. Run `Memory.tst` and save `screenshots/Memory-test.png`.
3. Run `ComputerAdd.tst`, `ComputerMax.tst` and `ComputerRect.tst`; save one successful screenshot for each.
4. Download official Project 06 `Pong.asm`, run it through the custom assembler and the official Nand2Tetris Assembler, and compare the two `.hack` outputs byte-for-byte. The Pong source/reference pair was not locally available during this run.
5. Run `Box.hack` in the official CPU Emulator, check key-down and key-up behavior, and save `screenshots/Box-output.png`.
6. Confirm that the student name and roll number in the report are correct (`Kartik Yadav`, `2501730166`, `K=66`).
7. Integrate previously built custom lower-level lab chips only if the instructor requires them; this standalone package uses built-in chips and discloses that choice.

## Why official screenshots are not included

This execution workspace has Java but does not contain the official Nand2Tetris Hardware Simulator, CPU Emulator or their JAR/class assets. Attempts to download them from the official distribution were blocked by network/DNS restrictions in the workspace. The online IDE requires a browser JavaScript session; no controllable browser session is available here. Therefore, the local captures are clearly watermarked and must not be misrepresented as official tool screenshots.

The official Nand2Tetris software page says the suite is available as a browser IDE or downloadable Java desktop package, and documents command-line test execution. See https://www.nand2tetris.org/software. On a network-enabled machine, use `download_official_assets.py` and follow `OFFICIAL_RUN_STEPS.md` to complete the official evidence.

## Official references

- Project 05 (Computer Architecture): https://www.nand2tetris.org/project05
- Project 06 (Assembler): https://www.nand2tetris.org/project06
- Official projects repository: https://github.com/nand2tetris/projects
- Official software suite and IDE: https://www.nand2tetris.org/software
