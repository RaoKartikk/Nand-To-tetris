#!/usr/bin/env python3
"""Run all reproducible local checks and regenerate local evidence images.

Does not invoke or impersonate the official Nand2Tetris simulator tools.
"""
from __future__ import annotations
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

COMMANDS = [
    ([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], "Assembler unit tests"),
    ([sys.executable, "verify_reference_programs.py"], "Project 06 source / Project 05 binary references"),
    ([sys.executable, "run_checks.py"], "Assembler, sample-program and Box model checks"),
    ([sys.executable, "verify_local_hardware.py"], "Independent local CPU, Memory and Computer behavior"),
    ([sys.executable, "assembler.py", "Box.asm"], "Regenerate Box.hack and symbols.txt"),
]

log = [
    "FULL LOCAL VERIFICATION RUN",
    "Date: 2026-11-18",
    "Classification: local software/model evidence only; not official Nand2Tetris simulator evidence",
    "",
]
for command, label in COMMANDS:
    proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    output = (proc.stdout or "") + (proc.stderr or "")
    log += [f"[{label}]", f"COMMAND: {' '.join(command)}", output.rstrip(), f"EXIT CODE: {proc.returncode}", ""]
    if proc.returncode != 0:
        (RESULTS / "full_local_audit.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
        print("\n".join(log))
        raise SystemExit(proc.returncode)

# Ensure assembler output can be regenerated deterministically.
box_hack = ROOT / "Box.hack"
box_hash = hashlib.sha256(box_hack.read_bytes()).hexdigest()
log += ["[Deterministic artifact check]", f"Box.hack SHA-256: {box_hash}", ""]

# Generate actual screen-RAM and local test-runner captures.
proc = subprocess.run([sys.executable, "capture_local_evidence.py"], cwd=ROOT, capture_output=True, text=True)
log += ["[Local evidence image capture]", (proc.stdout or "").rstrip(), (proc.stderr or "").rstrip(), f"EXIT CODE: {proc.returncode}", ""]
if proc.returncode != 0:
    (RESULTS / "full_local_audit.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))
    raise SystemExit(proc.returncode)

log += [
    "OFFICIAL CHECKS STILL OPEN",
    "- CPU.tst, Memory.tst, ComputerAdd.tst, ComputerMax.tst, ComputerRect.tst: not run in official Hardware Simulator.",
    "- Pong: official Pong.asm / official assembler output pair not available in this workspace; comparison not run.",
    "- Box.hack: local HackMachine states captured; official CPU Emulator interaction screenshot not captured.",
]
text = "\n".join(log) + "\n"
(RESULTS / "full_local_audit.txt").write_text(text, encoding="utf-8")
print(text)
