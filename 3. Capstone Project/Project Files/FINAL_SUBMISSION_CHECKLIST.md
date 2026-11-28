# Final submission checklist

## Completed in this package

- [x] `CPU.hdl`, `Memory.hdl`, `Computer.hdl` created; built-in chip substitutions disclosed.
- [x] Two-pass `assembler.py` created.
- [x] K-specific `symbols.txt` feature implemented for K=66.
- [x] `Box.asm` and `Box.hack` generated; 48 x 20 pixels, row 66, left edge.
- [x] 10/10 assembler unit tests passed locally.
- [x] Add, Max and Rect binary reference comparisons match.
- [x] 68 independent local behavior / source checks passed.
- [x] Local screenshots created for CPU, Memory, Add/Max/Rect, assembler and Box key-down/key-up behavior. Each local screenshot is explicitly marked as non-official evidence.
- [x] Four-page project report generated and visually checked.
- [x] Download helper and reproducible instructions added for the official tools and source files.

## Still required before the assignment can be marked fully complete

- [ ] Confirm student identity details: Kartik Yadav, roll number 2501730166, K=66.
- [ ] Run the five Project 05 `.tst` files in the official Hardware Simulator and capture genuine screenshots.
- [ ] Run the official Assembler on Add, Max, Rect and Pong; compare all four `.hack` files using `verify_official_suite.py`. Add/Max/Rect already match the supplied references; Pong is outstanding.
- [ ] Run `Box.hack` in the official CPU Emulator; capture a genuine key-pressed screenshot (and optionally a key-released screenshot).
- [ ] Add official screenshots to `screenshots/`, update the report with those screenshots/results, and submit the final PDF to ZOSIMA.
- [ ] Upload the `capstone/` folder to the existing GitHub lab repository yourself.

See `OFFICIAL_RUN_STEPS.md` for the exact official tool commands and screenshot names. Do not substitute files under `screenshots/local_evidence/` for official simulator screenshots.
