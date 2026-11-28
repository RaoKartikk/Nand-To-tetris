#!/usr/bin/env python3
"""Run local assembler unit tests and the Box program instruction-level check."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    tests = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", "test_*.py", "-v"],
        cwd=ROOT,
        check=False,
    )
    if tests.returncode:
        return tests.returncode

    from assembler import assemble_file
    from hack_sim import verify_box_behavior

    box = ROOT / "Box.asm"
    result = assemble_file(box)
    print(f"\nBox assembled: {result.instruction_count} machine instructions")
    verification = verify_box_behavior(result.hack_path)
    print("Box instruction-level simulation: PASS")
    for key, value in verification.items():
        print(f"  {key}: {value}")
    print("NOTE: This simulation is not a substitute for the official CPU Emulator screenshot.")

    reference_check = subprocess.run(
        [sys.executable, str(ROOT / "verify_reference_programs.py")],
        cwd=ROOT,
        check=False,
    )
    if reference_check.returncode:
        return reference_check.returncode

    sample_program_check = subprocess.run(
        [sys.executable, str(ROOT / "verify_sample_programs.py")],
        cwd=ROOT,
        check=False,
    )
    return sample_program_check.returncode


if __name__ == "__main__":
    raise SystemExit(main())
