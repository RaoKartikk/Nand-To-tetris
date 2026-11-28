#!/usr/bin/env python3
"""Download official Nand2Tetris Project 05 tests and Project 06 Pong source.

Run this script on a computer with Internet access. It does not download the
Nand2Tetris Java simulator suite; obtain that separately from nand2tetris.org.
"""
from __future__ import annotations
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://raw.githubusercontent.com/nand2tetris/projects/main/projects"
FILES = {
    "05/CPU.tst": "official_reference/project05_tests/CPU.tst",
    "05/CPU.cmp": "official_reference/project05_tests/CPU.cmp",
    "05/Memory.tst": "official_reference/project05_tests/Memory.tst",
    "05/Memory.cmp": "official_reference/project05_tests/Memory.cmp",
    "05/ComputerAdd.tst": "official_reference/project05_tests/ComputerAdd.tst",
    "05/ComputerAdd.cmp": "official_reference/project05_tests/ComputerAdd.cmp",
    "05/ComputerMax.tst": "official_reference/project05_tests/ComputerMax.tst",
    "05/ComputerMax.cmp": "official_reference/project05_tests/ComputerMax.cmp",
    "05/ComputerRect.tst": "official_reference/project05_tests/ComputerRect.tst",
    "05/ComputerRect.cmp": "official_reference/project05_tests/ComputerRect.cmp",
    "06/add/Add.asm": "official_reference/project06/Add.asm",
    "06/max/Max.asm": "official_reference/project06/Max.asm",
    "06/rect/Rect.asm": "official_reference/project06/Rect.asm",
    "06/pong/Pong.asm": "official_reference/project06/Pong.asm",
}


def main() -> int:
    failures = []
    for remote, relative in FILES.items():
        url = f"{BASE}/{remote}"
        path = ROOT / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Nand2Tetris-Capstone-Asset-Fetcher/1.0"})
            with urllib.request.urlopen(request, timeout=25) as response:
                data = response.read()
            if not data or b"404: Not Found" in data[:100]:
                raise ValueError("empty response or 404")
            path.write_bytes(data)
            print(f"DOWNLOADED {remote} -> {relative} ({len(data):,} bytes)")
        except Exception as exc:
            failures.append((remote, str(exc)))
            print(f"FAILED {remote}: {exc}")
    print(f"\nDownloaded {len(FILES) - len(failures)}/{len(FILES)} official files.")
    if failures:
        print("Run this script again on a network with access to raw.githubusercontent.com.")
        return 1
    print("Next: use the official Nand2Tetris Assembler to create Add.hack, Max.hack, Rect.hack and Pong.hack in a separate reference folder, then run verify_official_suite.py.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
