#!/usr/bin/env python3
"""Run the course-supplied Add/Max/Rect binaries in the local Hack CPU model.

This verifies their machine-code behavior at instruction level; it is not the
official Hardware Simulator or CPU Emulator.
"""
from __future__ import annotations

from pathlib import Path
from hack_sim import HackMachine, MASK16

ROOT = Path(__file__).resolve().parent
REF = ROOT / "official_reference" / "hack"


def main() -> int:
    results: list[str] = []

    add = HackMachine.from_hack_file(REF / "Add.hack")
    add.run(6)
    assert add.ram[0] == 5, f"Add expected RAM[0]=5, got {add.ram[0]}"
    results.append("Add: PASS - RAM[0] = 5")

    max_a = HackMachine.from_hack_file(REF / "Max.hack")
    max_a.ram[0], max_a.ram[1] = 3, 5
    max_a.run(14)
    assert max_a.ram[2] == 5, f"Max(3,5) expected RAM[2]=5, got {max_a.ram[2]}"
    results.append("Max(3, 5): PASS - RAM[2] = 5")

    max_b = HackMachine.from_hack_file(REF / "Max.hack")
    max_b.ram[0], max_b.ram[1] = 23456, 12345
    max_b.run(12)
    assert max_b.ram[2] == 23456, f"Max(23456,12345) expected RAM[2]=23456, got {max_b.ram[2]}"
    results.append("Max(23456, 12345): PASS - RAM[2] = 23456")

    rect = HackMachine.from_hack_file(REF / "Rect.hack")
    rect.ram[0] = 4
    rect.run(100)
    expected_screen = {16384 + row * 32 for row in range(4)}
    written = {address for address in range(16384, 24576) if rect.ram[address] == MASK16}
    assert written == expected_screen, (
        f"Rect screen footprint mismatch: expected {sorted(expected_screen)}, got {sorted(written)}"
    )
    results.append("Rect(height=4): PASS - four 16-pixel rows drawn at the top-left screen column")

    output = "\n".join(results) + "\n"
    (ROOT / "results" / "sample_program_simulation.txt").write_text(output, encoding="utf-8")
    print(output, end="")
    print("NOTE: These are local instruction-level CPU model checks, not official simulator test results.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
