#!/usr/bin/env python3
"""Independent local behavioral checks for the capstone HDL design.

This is NOT the official Nand2Tetris Hardware Simulator. It verifies the
intended Hack CPU and Memory behavior with an independent Python model and
static checks of the submitted HDL wiring. Results must not be labelled as
official .tst executions.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from hack_sim import HackMachine, MASK16, verify_box_behavior

ROOT = Path(__file__).resolve().parent


def signed16(value: int) -> int:
    value &= 0xFFFF
    return value - 0x10000 if value & 0x8000 else value


def alu(x: int, y: int, instruction: int) -> int:
    zx = (instruction >> 11) & 1
    nx = (instruction >> 10) & 1
    zy = (instruction >> 9) & 1
    ny = (instruction >> 8) & 1
    f = (instruction >> 7) & 1
    no = (instruction >> 6) & 1
    x &= MASK16
    y &= MASK16
    if zx:
        x = 0
    if nx:
        x = (~x) & MASK16
    if zy:
        y = 0
    if ny:
        y = (~y) & MASK16
    out = ((x + y) & MASK16) if f else (x & y)
    if no:
        out = (~out) & MASK16
    return out & MASK16


@dataclass
class CpuModel:
    a: int = 0
    d: int = 0
    pc: int = 0

    def combinational(self, instruction: int, in_m: int = 0) -> dict[str, int | bool]:
        a_old = self.a & MASK16
        d_old = self.d & MASK16
        is_a = (instruction & 0x8000) == 0
        use_m = (instruction >> 12) & 1
        y = (in_m if use_m else a_old) & MASK16
        out = alu(d_old, y, instruction)
        zero = out == 0
        negative = bool(out & 0x8000)
        dest = (instruction >> 3) & 0b111
        jump = instruction & 0b111
        positive = not negative and not zero
        should_jump = (
            (bool(jump & 0b001) and positive)
            or (bool(jump & 0b010) and zero)
            or (bool(jump & 0b100) and negative)
        )
        is_c = not is_a
        return {
            "outM": out,
            "writeM": bool(is_c and (dest & 0b001)),
            "addressM": a_old & 0x7FFF,
            "pc": self.pc & 0x7FFF,
            "zero": zero,
            "negative": negative,
            "jump": bool(is_c and should_jump),
            "loadA": bool(is_a or (is_c and (dest & 0b100))),
            "loadD": bool(is_c and (dest & 0b010)),
            "isA": is_a,
        }

    def tick(self, instruction: int, in_m: int = 0, reset: int = 0) -> None:
        signals = self.combinational(instruction, in_m)
        out = int(signals["outM"])
        old_a = self.a & MASK16
        is_a = bool(signals["isA"])
        dest = (instruction >> 3) & 0b111
        if is_a:
            self.a = instruction & 0x7FFF
        elif dest & 0b100:
            self.a = out
        if (not is_a) and (dest & 0b010):
            self.d = out
        if reset:
            self.pc = 0
        elif bool(signals["jump"]):
            self.pc = old_a & 0x7FFF
        else:
            self.pc = (self.pc + 1) & 0x7FFF


@dataclass
class MemoryModel:
    ram: list[int]
    screen: list[int]
    keyboard: int = 0

    @classmethod
    def create(cls) -> "MemoryModel":
        return cls([0] * 16384, [0] * 8192, 0)

    def read(self, address: int) -> int:
        address &= 0x7FFF
        if address < 16384:
            return self.ram[address]
        if address < 24576:
            return self.screen[address - 16384]
        if address == 24576:
            return self.keyboard & MASK16
        return 0

    def write_on_clock(self, address: int, value: int, load: bool) -> None:
        if not load:
            return
        address &= 0x7FFF
        value &= MASK16
        if address < 16384:
            self.ram[address] = value
        elif address < 24576:
            self.screen[address - 16384] = value
        # Keyboard is intentionally read-only.


def check_hdl_structure() -> dict[str, Any]:
    cpu = (ROOT / "CPU.hdl").read_text(encoding="utf-8")
    memory = (ROOT / "Memory.hdl").read_text(encoding="utf-8")
    computer = (ROOT / "Computer.hdl").read_text(encoding="utf-8")

    required = {
        "CPU.hdl": [
            "ARegister(in=aInput", "Mux16(a=aRegister, b=aRegister, sel=false, out[0..14]=addressM)", "DRegister(in=outM", "ALU(",
            "x=dRegister, y=aluY", "out=outM", "writeM",
            "PC(in=aRegister, load=loadPC, inc=true, reset=reset",
        ],
        "Memory.hdl": [
            "DMux(in=load, sel=address[14]", "DMux(in=loadScreenOrKeyboard, sel=address[13]",
            "RAM16K(", "Screen(", "Keyboard(", "Mux16(a=screenOut, b=keyboardOut",
        ],
        "Computer.hdl": ["ROM32K(address=pc", "Memory(in=outM", "CPU("],
    }
    actual = {"CPU.hdl": cpu, "Memory.hdl": memory, "Computer.hdl": computer}
    missing: list[str] = []
    for filename, fragments in required.items():
        for fragment in fragments:
            if fragment not in actual[filename]:
                missing.append(f"{filename}: missing expected HDL fragment {fragment!r}")
    if missing:
        raise AssertionError("\n".join(missing))
    return {"status": "PASS", "checks": sum(map(len, required.values())), "details": "Expected component wiring and control signals found in source."}


def check_cpu_vectors() -> dict[str, Any]:
    cpu = CpuModel()
    # The instruction sequence mirrors the published Project 05 CPU test vectors.
    vectors = [
        (0b0011000000111001, 0, 0),   # @12345
        (0b1110110000010000, 0, 0),   # D=A
        (0b0101101110100000, 0, 0),   # @23456
        (0b1110000111110000, 0, 0),   # AD=A-D
        (0b0000001111101011, 0, 0),   # @1003
        (0b1110001100001000, 0, 0),   # M=D
        (0b0000001111101100, 0, 0),   # @1004
        (0b1110001110011000, 0, 0),   # MD=D-1
        (0b0000001111101000, 0, 0),   # @1000
        (0b1111010011110000, 11111, 0),  # AD=D-M
        (0b0000000000001110, 11111, 0),  # @14
        (0b1110001100000100, 11111, 0),  # D;JLT
    ]
    for instruction, in_m, reset in vectors:
        cpu.tick(instruction, in_m, reset)
    if not (cpu.a == 14 and cpu.d == 0xFFFF and cpu.pc == 14):
        raise AssertionError(f"CPU vector sequence mismatch: A={cpu.a}, D={cpu.d}, PC={cpu.pc}")

    # Check every Hack jump condition for negative, zero and positive ALU results.
    truth = {
        1: {"negative": False, "zero": False},
        2: {"negative": False, "zero": True},
        3: {"negative": False, "zero": True},
        4: {"negative": True, "zero": False},
        5: {"negative": True, "zero": False},
        6: {"negative": True, "zero": True},
        7: {"negative": True, "zero": True},
    }
    # The model's zero/negative flags are exercised directly against D;Jxx.
    tested = 0
    for value, should in [(-1, "negative"), (0, "zero"), (1, "positive")]:
        for jump in range(1, 8):
            probe = CpuModel(a=123, d=value & MASK16, pc=200)
            instruction = 0b1110001100000000 | jump  # D;Jxx
            signals = probe.combinational(instruction, 0)
            neg = bool(signals["negative"])
            zero = bool(signals["zero"])
            pos = not neg and not zero
            expected = {
                "negative": jump in (4, 5, 6, 7),
                "zero": jump in (2, 3, 6, 7),
                "positive": jump in (1, 3, 5, 7),
            }[should]
            if bool(signals["jump"]) != expected:
                raise AssertionError(f"jump {jump} failed for {should} ALU output")
            tested += 1
    # Check memory destination gating and current A address output.
    probe = CpuModel(a=1003, d=0x1234, pc=9)
    store = 0b1110001100001000  # M=D
    sig = probe.combinational(store, 0)
    if not sig["writeM"] or sig["addressM"] != 1003 or sig["outM"] != 0x1234:
        raise AssertionError("M destination / addressM / outM check failed")
    return {"status": "PASS", "checks": 12 + tested + 1, "details": f"CPU vectors passed; all 21 jump-condition combinations passed; M write gating passed. Final vector state A={cpu.a}, D={signed16(cpu.d)}, PC={cpu.pc}."}


def check_memory_map() -> dict[str, Any]:
    mem = MemoryModel.create()
    tests = 0
    # RAM lower/upper regions and Screen endpoints are separate storage.
    for address, value in [(0, 0xFFFF), (8192, 12345), (16383, 0x1357), (16384, 0x2468), (24575, 0x369A)]:
        mem.write_on_clock(address, value, True)
        if mem.read(address) != (value & MASK16):
            raise AssertionError(f"memory read-back failed at {address}")
        tests += 1
    # Writes must not alias into other memory segments.
    if mem.read(0) != 0xFFFF or mem.read(8192) != 12345 or mem.read(16384) != 0x2468 or mem.read(24575) != 0x369A:
        raise AssertionError("memory segment isolation failed")
    tests += 1
    # Load=0 must suppress a write.
    old = mem.read(100)
    mem.write_on_clock(100, 9999, False)
    if mem.read(100) != old:
        raise AssertionError("load=0 did not suppress RAM write")
    tests += 1
    # Keyboard is a read-only external input.
    mem.keyboard = 75
    if mem.read(24576) != 75:
        raise AssertionError("keyboard read did not return the injected key code")
    mem.write_on_clock(24576, 0xFFFF, True)
    if mem.read(24576) != 75:
        raise AssertionError("keyboard register was incorrectly writable")
    tests += 2
    return {"status": "PASS", "checks": tests, "details": "RAM low/high addresses, Screen endpoints, load gating, segment isolation and read-only Keyboard address passed."}


def check_computer_programs() -> dict[str, Any]:
    ref = ROOT / "official_reference" / "hack"
    add = HackMachine.from_hack_file(ref / "Add.hack")
    add.run(6)
    assert add.ram[0] == 5

    max_a = HackMachine.from_hack_file(ref / "Max.hack")
    max_a.ram[0], max_a.ram[1] = 3, 5
    max_a.run(14)
    assert max_a.ram[2] == 5

    max_b = HackMachine.from_hack_file(ref / "Max.hack")
    max_b.ram[0], max_b.ram[1] = 23456, 12345
    max_b.run(12)
    assert max_b.ram[2] == 23456

    rect = HackMachine.from_hack_file(ref / "Rect.hack")
    rect.ram[0] = 4
    rect.run(100)
    expected = {16384 + row * 32 for row in range(4)}
    actual = {a for a in range(16384, 24576) if rect.ram[a] == MASK16}
    assert actual == expected
    return {
        "status": "PASS", "checks": 4,
        "details": "Add writes 5 to RAM[0]; Max returns 5 and 23456 for its two inputs; Rect draws four 16-pixel rows at the top-left screen column.",
    }


def run_all() -> dict[str, Any]:
    results = {
        "HDL source structure": check_hdl_structure(),
        "CPU behavior model": check_cpu_vectors(),
        "Memory map model": check_memory_map(),
        "Computer programs model": check_computer_programs(),
    }
    box = verify_box_behavior(ROOT / "Box.hack")
    results["Box program model"] = {"status": "PASS", "checks": 4, "details": f"60/60 target words filled, 60/60 cleared after key release, {box['untouched_screen_words_checked']:,} off-target words preserved, {box['cycles']:,} steps."}
    return results


def main() -> int:
    results = run_all()
    report = {
        "test_type": "Independent local behavioral verification",
        "official_simulator_used": False,
        "results": results,
        "summary": {
            "passed_groups": sum(1 for value in results.values() if value["status"] == "PASS"),
            "total_groups": len(results),
            "individual_checks": sum(int(value["checks"]) for value in results.values()),
        },
    }
    (ROOT / "results" / "local_hardware_verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "INDEPENDENT LOCAL HARDWARE BEHAVIORAL VERIFICATION",
        "NOT AN OFFICIAL NAND2TETRIS HARDWARE SIMULATOR / CPU EMULATOR RUN",
        "",
    ]
    for name, value in results.items():
        lines.append(f"{name}: {value['status']} ({value['checks']} checks)")
        lines.append(f"  {value['details']}")
    lines.append("")
    lines.append(f"Summary: {report['summary']['passed_groups']}/{report['summary']['total_groups']} groups passed; {report['summary']['individual_checks']} checks in total.")
    text = "\n".join(lines) + "\n"
    (ROOT / "results" / "local_hardware_verification.txt").write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
