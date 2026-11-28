#!/usr/bin/env python3
"""Two-pass Hack assembler for the Nand2Tetris capstone (K=66).

Usage:
    python assembler.py path/to/Program.asm

Creates Program.hack and symbols.txt beside the input file. The symbols file
lists predefined symbols, labels, and variables with their resolved addresses.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")
LABEL_RE = re.compile(r"^\(([A-Za-z_.$:][A-Za-z0-9_.$:]*)\)$")

COMP_BITS = {
    # a = 0 (A register)
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101",
    "!A": "0110001", "-D": "0001111", "-A": "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    # a = 1 (M register)
    "M": "1110000", "!M": "1110001", "-M": "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101",
}

DEST_BITS = {
    "": "000", "M": "001", "D": "010", "MD": "011",
    "A": "100", "AM": "101", "AD": "110", "AMD": "111",
}

JUMP_BITS = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}


def predefined_symbols() -> dict[str, int]:
    symbols = {
        "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
        "SCREEN": 16384, "KBD": 24576,
    }
    symbols.update({f"R{i}": i for i in range(16)})
    return symbols


@dataclass(frozen=True)
class SourceLine:
    line_number: int
    text: str


@dataclass
class SymbolEntry:
    address: int
    kind: str
    line_number: int | None = None


@dataclass
class AssemblyResult:
    asm_path: Path
    hack_path: Path
    symbols_path: Path
    instruction_count: int
    label_count: int
    variable_count: int


class AssemblyError(Exception):
    """An assembly error annotated with the original physical source line."""

    def __init__(self, line_number: int, message: str):
        self.line_number = line_number
        self.message = message
        super().__init__(f"Line {line_number}: {message}")


def clean_source(raw_lines: Iterable[str]) -> list[SourceLine]:
    cleaned: list[SourceLine] = []
    for line_number, raw in enumerate(raw_lines, start=1):
        code = raw.split("//", 1)[0]
        # Whitespace is not significant in Hack assembly commands.
        code = re.sub(r"\s+", "", code)
        if code:
            cleaned.append(SourceLine(line_number, code))
    return cleaned


def _validate_symbol(name: str, line_number: int) -> None:
    if not SYMBOL_RE.fullmatch(name):
        raise AssemblyError(line_number, f"invalid symbol '{name}'")


def first_pass(lines: list[SourceLine]) -> tuple[dict[str, SymbolEntry], list[SourceLine], int]:
    """Collect labels before translating instructions; ROM addresses start at 0."""
    entries = {
        name: SymbolEntry(address=value, kind="PREDEFINED")
        for name, value in predefined_symbols().items()
    }
    instructions: list[SourceLine] = []
    rom_address = 0
    label_count = 0

    for source_line in lines:
        text = source_line.text
        if text.startswith("(") or text.endswith(")"):
            match = LABEL_RE.fullmatch(text)
            if not match:
                raise AssemblyError(source_line.line_number, "malformed label declaration")
            label = match.group(1)
            if label in entries:
                raise AssemblyError(source_line.line_number, f"duplicate or reserved label '{label}'")
            entries[label] = SymbolEntry(address=rom_address, kind="LABEL", line_number=source_line.line_number)
            label_count += 1
        else:
            instructions.append(source_line)
            rom_address += 1

    if rom_address > 32768:
        raise AssemblyError(lines[-1].line_number if lines else 1, "program exceeds the 32K instruction ROM")
    return entries, instructions, label_count


def encode_a_instruction(operand: str, source_line: SourceLine,
                         symbols: dict[str, SymbolEntry], next_variable: int) -> tuple[str, int, bool]:
    if not operand:
        raise AssemblyError(source_line.line_number, "empty A-instruction")

    if operand.isdecimal():
        address = int(operand, 10)
        if not 0 <= address <= 32767:
            raise AssemblyError(source_line.line_number, "A-instruction constant must be between 0 and 32767")
        return f"{address:016b}", next_variable, False

    _validate_symbol(operand, source_line.line_number)
    if operand not in symbols:
        if next_variable > 32767:
            raise AssemblyError(source_line.line_number, "variable address exceeds 32767")
        symbols[operand] = SymbolEntry(address=next_variable, kind="VARIABLE", line_number=source_line.line_number)
        next_variable += 1
        return f"{symbols[operand].address:016b}", next_variable, True

    return f"{symbols[operand].address:016b}", next_variable, False


def encode_c_instruction(text: str, source_line: SourceLine) -> str:
    if text.count("=") > 1 or text.count(";") > 1:
        raise AssemblyError(source_line.line_number, "malformed C-instruction")

    if "=" in text:
        dest, remainder = text.split("=", 1)
    else:
        dest, remainder = "", text

    if ";" in remainder:
        comp, jump = remainder.split(";", 1)
    else:
        comp, jump = remainder, ""

    if dest not in DEST_BITS:
        raise AssemblyError(source_line.line_number, f"invalid destination mnemonic '{dest}'")
    if comp not in COMP_BITS:
        raise AssemblyError(source_line.line_number, f"invalid computation mnemonic '{comp}'")
    if jump not in JUMP_BITS:
        raise AssemblyError(source_line.line_number, f"invalid jump mnemonic '{jump}'")
    if not comp:
        raise AssemblyError(source_line.line_number, "missing computation mnemonic")

    return "111" + COMP_BITS[comp] + DEST_BITS[dest] + JUMP_BITS[jump]


def assemble_text(text: str) -> tuple[list[str], dict[str, SymbolEntry], int, int]:
    lines = clean_source(text.splitlines())
    symbols, instructions, label_count = first_pass(lines)
    machine_code: list[str] = []
    next_variable = 16
    variable_count = 0

    for source_line in instructions:
        command = source_line.text
        if command.startswith("@"):
            encoded, next_variable, allocated = encode_a_instruction(
                command[1:], source_line, symbols, next_variable
            )
            if allocated:
                variable_count += 1
        else:
            encoded = encode_c_instruction(command, source_line)
        if len(encoded) != 16 or set(encoded) - {"0", "1"}:
            raise AssertionError(f"internal error: invalid 16-bit output for line {source_line.line_number}")
        machine_code.append(encoded)

    return machine_code, symbols, label_count, variable_count


def render_symbols(symbols: dict[str, SymbolEntry]) -> str:
    """Write every predefined symbol, label and variable with its address."""
    lines = [
        "# Hack assembler symbol table (K = 66; required feature: symbols.txt)",
        "# SYMBOL                 ADDRESS  TYPE",
    ]
    for name, entry in sorted(symbols.items(), key=lambda item: (item[1].address, item[0])):
        lines.append(f"{name:<24} {entry.address:>7}  {entry.kind}")
    return "\n".join(lines) + "\n"


def assemble_file(asm_path: str | Path, symbols_path: str | Path | None = None) -> AssemblyResult:
    source_path = Path(asm_path).expanduser().resolve()
    if not source_path.exists() or not source_path.is_file():
        raise FileNotFoundError(f"input file not found: {source_path}")
    if source_path.suffix.lower() != ".asm":
        raise ValueError("input file must have the .asm extension")

    source_text = source_path.read_text(encoding="utf-8")
    machine_code, symbols, label_count, variable_count = assemble_text(source_text)
    hack_path = source_path.with_suffix(".hack")
    symbol_file_path = Path(symbols_path).resolve() if symbols_path else source_path.parent / "symbols.txt"

    hack_path.write_text("\n".join(machine_code) + "\n", encoding="utf-8")
    symbol_file_path.write_text(render_symbols(symbols), encoding="utf-8")

    return AssemblyResult(
        asm_path=source_path,
        hack_path=hack_path,
        symbols_path=symbol_file_path,
        instruction_count=len(machine_code),
        label_count=label_count,
        variable_count=variable_count,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Assemble Hack .asm source into 16-bit .hack machine code.")
    parser.add_argument("asm_file", help="path to the input .asm file")
    parser.add_argument("--symbols", dest="symbols_path", help="optional output path for symbols.txt")
    args = parser.parse_args(argv)

    try:
        result = assemble_file(args.asm_file, args.symbols_path)
    except (AssemblyError, FileNotFoundError, OSError, ValueError) as exc:
        print(f"Assembler error: {exc}", file=sys.stderr)
        return 1

    print(f"Assembled: {result.asm_path.name}")
    print(f"Machine code: {result.hack_path}")
    print(f"Symbols: {result.symbols_path}")
    print(
        f"Instructions: {result.instruction_count}; labels: {result.label_count}; "
        f"variables: {result.variable_count}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
