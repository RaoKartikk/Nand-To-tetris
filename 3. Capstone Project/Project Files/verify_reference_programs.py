#!/usr/bin/env python3
"""Compare official Nand2Tetris Project 06 sources to course-supplied .hack files.

The official Project 05 repository ships Add.hack, Max.hack and Rect.hack as
Computer-test programs. Those are used here as golden binary references for the
corresponding official Project 06 Add.asm, Max.asm and Rect.asm sources.
Pong is omitted because its full course source/reference pair is not bundled.
"""
from __future__ import annotations

from pathlib import Path
import sys

from assembler import AssemblyError, assemble_text

ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "official_reference" / "sources"
REFERENCE_DIR = ROOT / "official_reference" / "hack"
PROGRAMS = ("Add", "Max", "Rect")


def main() -> int:
    failures = 0
    rows: list[str] = []
    for name in PROGRAMS:
        source = SOURCE_DIR / f"{name}.asm"
        reference = REFERENCE_DIR / f"{name}.hack"
        try:
            actual = assemble_text(source.read_text(encoding="utf-8"))[0]
            expected = reference.read_text(encoding="utf-8").split()
        except (OSError, AssemblyError) as exc:
            rows.append(f"{name}: ERROR - {exc}")
            failures += 1
            continue
        status = "MATCH" if actual == expected else "MISMATCH"
        rows.append(f"{name}: {status} ({len(actual)} instructions; reference {len(expected)})")
        if actual != expected:
            failures += 1
            for index, (left, right) in enumerate(zip(actual, expected), start=1):
                if left != right:
                    rows.append(f"  first mismatch at instruction {index}: ours={left}, reference={right}")
                    break

    rows.append("Pong: NOT RUN - official Pong.asm and its official reference .hack were not available in the workspace.")
    output = "\n".join(rows) + "\n"
    (ROOT / "results" / "official_reference_comparisons.txt").write_text(output, encoding="utf-8")
    print(output, end="")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
