# Project status and verification record

Last audited: 2026-11-18.

## Completed in this workspace

- [x] Set the current working assumption to roll number `2501730166`, hence `K = 66` (student must confirm these identity details before submission).
- [x] Derived the required box geometry: start row 66, 20 rows high, 48 pixels / 3 screen words per row.
- [x] Created `CPU.hdl`, `Memory.hdl`, and `Computer.hdl` using standard Nand2Tetris built-in chips.
- [x] Corrected CPU output wiring: the ALU result drives `outM` once; the A register drives one full-width internal bus, and a separate Mux16 path exposes bits 0..14 as `addressM`.
- [x] Implemented the two-pass Python assembler.
- [x] Implemented K-specific `symbols.txt` output, including predefined symbols, labels and variables.
- [x] Created `Box.asm` and generated `Box.hack` using the custom assembler.
- [x] Added 10 assembler unit tests; all 10 pass locally.
- [x] Assembled the official Project 06 Add, Max and Rect sample sources and compared the results against course-supplied Project 05 `.hack` reference files: all three match byte-for-byte.
- [x] Ran course Add, Max and Rect machine programs in the local instruction-level CPU model: Add stores 5 in RAM[0]; Max returns 5 and 23456 for the two official input pairs; Rect draws four 16-pixel rows as expected.
- [x] Simulated the Box program in an independent instruction-level Hack model: 60/60 target words fill while a key is pressed and clear after release; 8,132 other screen words remain unchanged.
- [x] Created and visually inspected a four-page PDF report styled after the supplied reference report, using this project's own K-specific values, implementation details, diagrams, symbol entries and local key-state evidence.
- [x] Added reproducible local verification scripts and a step-by-step official verification guide.
- [x] Ran 68 independent local checks across HDL source structure, CPU behavior, memory mapping, sample programs and Box behavior.
- [x] Generated nine local evidence images, including separate key-pressed and key-released Box screen captures from actual local screen RAM.
- [x] Added a downloader for the official Project 05 test assets and all four Project 06 assembler source programs.

## Still required before final submission

- [ ] Confirm the student name and roll number used in the report; if the roll number does not end in `66`, recalculate K-dependent requirements and regenerate the project.
- [ ] Run `CPU.tst` in the official Nand2Tetris Hardware Simulator and save `screenshots/CPU-test.png`.
- [ ] Run `Memory.tst` and save `screenshots/Memory-test.png`.
- [ ] Run `ComputerAdd.tst`, `ComputerMax.tst`, and `ComputerRect.tst`; save their successful result screenshots.
- [ ] Obtain the official `Pong.asm`, assemble it with the custom assembler, and compare its `.hack` output byte-for-byte with the official assembler's output.
- [ ] Run `Box.hack` in the official CPU Emulator, verify key press and release behavior, and save `screenshots/Box-output.png`.
- [ ] Update the report with genuine official simulator screenshots and the final Pong comparison result when those checks have been completed.

## Important implementation note

The existing student lab repository ZIP and earlier custom HDL chips were not supplied. The Part A files in this standalone package therefore use standard built-in `ARegister`, `DRegister`, `ALU`, `PC`, `RAM16K`, `Screen`, `Keyboard`, and `ROM32K` chips. The assignment allows built-in substitutions when earlier chips do not work, but these substitutions are disclosed in the report. Integrate custom lab chips only if the instructor requires them.

## Verification boundary

The official Java simulator suite is not installed in this execution workspace, and its download is blocked from the workspace network. No official Hardware Simulator or CPU Emulator result is claimed. The local screenshots are marked accordingly. Run `OFFICIAL_RUN_STEPS.md` on a system with the official suite before treating the package/report as submission-ready.


For the latest independent package audit and exact remaining submission checklist, see `AUDIT_SUMMARY.md`.
