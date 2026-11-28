# Official Nand2Tetris verification and screenshot steps

This package includes independent local evidence, but the following results must come from the official Nand2Tetris tools. The official suite is freely available from https://www.nand2tetris.org/software. The site documents both interactive and batch invocation; a successful Hardware Simulator batch test reports `End of script - Comparison ended successfully`.

## 1. Download official test assets

On a computer with Internet access, open a terminal in this `capstone/` directory and run:

```powershell
python download_official_assets.py
```

This fetches the official Project 05 `.tst` and `.cmp` files plus all four Project 06 assembly programs (Add, Max, Rect and Pong) from the official `nand2tetris/projects` repository. The script does not download the Java tools.

## 2. Hardware Simulator tests (Windows)

1. Download and extract the Nand2Tetris Software Suite from https://www.nand2tetris.org/software.
2. Locate its `tools` and `projects/05` folders.
3. Copy this package's `CPU.hdl`, `Memory.hdl`, and `Computer.hdl` into `projects/05`.
4. Copy the downloaded official Project 05 test and compare files from `capstone/official_reference/project05_tests/` into `projects/05`.
5. Also copy the supplied course machine-code test programs `official_reference/hack/Add.hack`, `Max.hack`, and `Rect.hack` into `projects/05`.
6. Open PowerShell in `projects/05`. Add the suite's `tools` folder to `PATH` for the current PowerShell session, for example:

   ```powershell
   $env:Path += ";C:\nand2tetris\tools"
   ```

7. Run each official test in batch mode:

   ```powershell
   HardwareSimulator CPU.tst
   HardwareSimulator Memory.tst
   HardwareSimulator ComputerAdd.tst
   HardwareSimulator ComputerMax.tst
   HardwareSimulator ComputerRect.tst
   ```

8. Confirm each ends with `End of script - Comparison ended successfully`.
9. To capture genuine screenshots, open the interactive Hardware Simulator, load the matching `.hdl` file, load and run each `.tst` script, and capture the visible successful result with `Win + Shift + S`. Save them in `screenshots/` as `CPU-test.png`, `Memory-test.png`, `ComputerAdd-test.png`, `ComputerMax-test.png`, and `ComputerRect-test.png`.

Do not use screenshots in `screenshots/local_evidence/` as substitutes for these official runs. They are local Python-model evidence only.

## 3. Pong assembler comparison

1. Run `python download_official_assets.py` to obtain official Add, Max, Rect and Pong source files in `official_reference/project06/`.
2. Create a separate folder for official assembler outputs and copy the four `.asm` files into it:

   ```powershell
   New-Item -ItemType Directory -Force official_reference\project06_official_output
   Copy-Item official_reference\project06\*.asm official_reference\project06_official_output\
   ```

3. Add the Nand2Tetris `tools` folder to `PATH`, then run the official assembler from the separate folder:

   ```powershell
   Push-Location official_reference\project06_official_output
   Assembler Add.asm
   Assembler Max.asm
   Assembler Rect.asm
   Assembler Pong.asm
   Pop-Location
   ```

   This creates the official `.hack` outputs alongside the copied official sources.
4. Run the custom-versus-official comparison. The helper assembles each source in a temporary directory using this project's Python assembler, then compares it against the official `.hack` files:

   ```powershell
   python verify_official_suite.py --source-dir "official_reference\project06" --reference-dir "official_reference\project06_official_output"
   ```

5. Confirm all four output lines state `comparison: MATCH`, including Pong.

The package includes Project 05 `Add.hack`, `Max.hack`, and `Rect.hack` as golden references; those already match. The official Pong `.hack` must be generated with the official assembler on the user's machine.

## 4. Official CPU Emulator box demonstration

1. Open `Box.hack` from this package in the official CPU Emulator.
2. Run the program. Press and hold a key; confirm the 48 x 20 black rectangle appears at row 66 from the left edge.
3. Release the key; confirm the rectangle disappears.
4. Capture a genuine screenshot of the emulator showing the rectangle while a key is held. Save it as `screenshots/Box-output.png`.
5. Optionally save a second screenshot after release as `screenshots/Box-cleared.png`.

## 5. Evidence naming

Official screenshots required by the assignment:

- `CPU-test.png`
- `Memory-test.png`
- `ComputerAdd-test.png`
- `ComputerMax-test.png`
- `ComputerRect-test.png`
- `Box-output.png`

The included `screenshots/local_evidence/` images are clearly watermarked local-model results. Keep both categories separate.
