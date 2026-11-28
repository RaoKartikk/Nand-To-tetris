#!/usr/bin/env python3
"""Small instruction-level Hack CPU model used to test the Box.asm behavior.

This is an independent project test helper, not the official Nand2Tetris
Hardware Simulator or CPU Emulator.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

MASK16 = 0xFFFF
MASK15 = 0x7FFF


@dataclass
class HackMachine:
    rom: list[int]
    ram: list[int] = field(default_factory=lambda: [0] * 32768)
    a: int = 0
    d: int = 0
    pc: int = 0
    cycles: int = 0

    @classmethod
    def from_hack_file(cls, path: str | Path) -> "HackMachine":
        raw = Path(path).read_text(encoding="utf-8").splitlines()
        words: list[int] = []
        for number, line in enumerate(raw, start=1):
            line = line.strip()
            if not line:
                continue
            if len(line) != 16 or set(line) - {"0", "1"}:
                raise ValueError(f"invalid machine word on line {number}")
            words.append(int(line, 2))
        if len(words) > 32768:
            raise ValueError("program exceeds Hack ROM size")
        return cls(rom=words)

    def _read_m(self, address: int) -> int:
        return self.ram[address & MASK15]

    def step(self) -> None:
        if not 0 <= self.pc < len(self.rom):
            raise RuntimeError(f"program counter outside loaded ROM: {self.pc}")
        instruction = self.rom[self.pc]
        self.cycles += 1

        if (instruction & 0x8000) == 0:
            self.a = instruction & MASK15
            self.pc = (self.pc + 1) & MASK15
            return

        if (instruction & 0xE000) != 0xE000:
            raise RuntimeError(f"invalid instruction word: {instruction:016b}")

        old_a = self.a
        x = self.d & MASK16
        y = self._read_m(old_a) if ((instruction >> 12) & 1) else (old_a & MASK16)

        zx = (instruction >> 11) & 1
        nx = (instruction >> 10) & 1
        zy = (instruction >> 9) & 1
        ny = (instruction >> 8) & 1
        f = (instruction >> 7) & 1
        no = (instruction >> 6) & 1

        if zx:
            x = 0
        if nx:
            x = (~x) & MASK16
        if zy:
            y = 0
        if ny:
            y = (~y) & MASK16
        out = (x + y) & MASK16 if f else (x & y)
        if no:
            out = (~out) & MASK16

        is_zero = out == 0
        is_negative = bool(out & 0x8000)

        dest = (instruction >> 3) & 0b111
        jump = instruction & 0b111
        if dest & 0b001:
            self.ram[old_a & MASK15] = out
        if dest & 0b010:
            self.d = out
        if dest & 0b100:
            self.a = out

        positive = not is_negative and not is_zero
        should_jump = (
            (bool(jump & 0b001) and positive)
            or (bool(jump & 0b010) and is_zero)
            or (bool(jump & 0b100) and is_negative)
        )
        self.pc = (old_a & MASK15) if should_jump else ((self.pc + 1) & MASK15)

    def run(self, cycles: int) -> None:
        for _ in range(cycles):
            self.step()

    def screen_word(self, row: int, word: int) -> int:
        return self.ram[16384 + row * 32 + word]


def verify_box_behavior(hack_path: str | Path, cycles_per_state: int = 5000) -> dict[str, int]:
    machine = HackMachine.from_hack_file(hack_path)
    target_addresses = [16384 + 66 * 32 + row * 32 + word for row in range(20) for word in range(3)]
    screen_addresses = range(16384, 24576)
    target_set = set(target_addresses)
    untouched_addresses = [address for address in screen_addresses if address not in target_set]

    # No key: the selected region must be clear.
    machine.ram[24576] = 0
    machine.run(cycles_per_state)
    clear_before = sum(machine.ram[address] != 0 for address in target_addresses)
    if clear_before != 0:
        raise AssertionError(f"clear state contains {clear_before} nonzero target words")

    # Key held: all 60 words in the 48x20 box must be black (0xFFFF).
    machine.ram[24576] = 65
    machine.run(cycles_per_state)
    filled = sum(machine.ram[address] == MASK16 for address in target_addresses)
    wrong_filled = sum(machine.ram[address] != MASK16 for address in target_addresses)
    changed_outside = sum(machine.ram[address] != 0 for address in untouched_addresses)
    if wrong_filled:
        raise AssertionError(f"draw state has {wrong_filled} incorrectly filled target words")
    if changed_outside:
        raise AssertionError(f"draw state modified {changed_outside} words outside the target rectangle")

    # Another positive key code must also request drawing.
    machine.ram[24576] = 128
    machine.run(cycles_per_state)
    second_key_wrong = sum(machine.ram[address] != MASK16 for address in target_addresses)
    if second_key_wrong:
        raise AssertionError(f"second positive key code left {second_key_wrong} target words unfilled")

    # Key released: the program must clear the same rectangle again.
    machine.ram[24576] = 0
    machine.run(cycles_per_state)
    cleared_after = sum(machine.ram[address] == 0 for address in target_addresses)
    outside_after = sum(machine.ram[address] != 0 for address in untouched_addresses)
    if cleared_after != len(target_addresses):
        raise AssertionError("box was not completely cleared after key release")
    if outside_after:
        raise AssertionError(f"release state left {outside_after} nonzero words outside the target rectangle")

    return {
        "target_words": len(target_addresses),
        "filled_words": filled,
        "cleared_words_after_release": cleared_after,
        "untouched_screen_words_checked": len(untouched_addresses),
        "cycles": machine.cycles,
    }
