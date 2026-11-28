import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assembler import AssemblyError, assemble_file, assemble_text  # noqa: E402


class AssemblerTests(unittest.TestCase):
    def test_a_instruction(self):
        code, _, _, _ = assemble_text("@21\n")
        self.assertEqual(code, ["0000000000010101"])

    def test_c_instruction(self):
        code, _, _, _ = assemble_text("D=A\nD=D+M\n0;JMP\n")
        self.assertEqual(code, [
            "1110110000010000",
            "1111000010010000",
            "1110101010000111",
        ])

    def test_label_address_uses_instruction_count(self):
        code, symbols, _, _ = assemble_text("@START\n0;JMP\n(START)\n@0\n")
        self.assertEqual(symbols["START"].address, 2)
        self.assertEqual(code[0], "0000000000000010")

    def test_variables_start_at_16_and_reuse_address(self):
        code, symbols, _, variable_count = assemble_text("@i\nM=1\n@j\nM=0\n@i\nD=M\n")
        self.assertEqual(symbols["i"].address, 16)
        self.assertEqual(symbols["j"].address, 17)
        self.assertEqual(variable_count, 2)
        self.assertEqual(code[0], "0000000000010000")
        self.assertEqual(code[2], "0000000000010001")

    def test_inline_comments_and_blank_lines(self):
        code, _, _, _ = assemble_text("\n  @2 // number\nD=A // copy\n\n")
        self.assertEqual(len(code), 2)

    def test_duplicate_label_is_rejected_with_line_number(self):
        with self.assertRaisesRegex(AssemblyError, "Line 3: duplicate"):
            assemble_text("(LOOP)\n@LOOP\n(LOOP)\n")

    def test_invalid_instruction_has_clear_line_number(self):
        with self.assertRaisesRegex(AssemblyError, "Line 2: invalid computation"):
            assemble_text("@0\nD=Q\n")

    def test_a_constant_range(self):
        with self.assertRaisesRegex(AssemblyError, "between 0 and 32767"):
            assemble_text("@32768\n")

    def test_included_smoke_programs_assemble(self):
        for name, expected_count in (("Add", 6), ("Max", 16), ("Rect", 21)):
            source = ROOT / "tests" / "programs" / f"{name}.asm"
            code, _, _, _ = assemble_text(source.read_text(encoding="utf-8"))
            self.assertEqual(len(code), expected_count, name)
            self.assertTrue(all(len(word) == 16 and set(word) <= {"0", "1"} for word in code), name)

    def test_output_files_and_symbol_table(self):
        with tempfile.TemporaryDirectory() as directory:
            asm = Path(directory) / "Sample.asm"
            asm.write_text("@counter\nM=1\n(END)\n@END\n0;JMP\n", encoding="utf-8")
            result = assemble_file(asm)
            self.assertTrue(result.hack_path.exists())
            self.assertTrue(result.symbols_path.exists())
            output = result.hack_path.read_text(encoding="utf-8").splitlines()
            table = result.symbols_path.read_text(encoding="utf-8")
            self.assertEqual(len(output), 4)
            self.assertIn("counter", table)
            self.assertIn("END", table)
            self.assertIn("PREDEFINED", table)


if __name__ == "__main__":
    unittest.main()
