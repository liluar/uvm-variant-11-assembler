"""Tests for parsing the variant 11 specification example."""

import unittest
from pathlib import Path

from assembler import AssemblyError, assemble
from assembler.machine_code import (
    decode_program,
    encode_instruction,
    encode_program,
)
from assembler.vm import InterpreterError, VirtualMachine


class AssembleSpecificationTests(unittest.TestCase):
    """Check that the IR matches the fields in the assignment."""

    def test_specification_fields(self) -> None:
        source = "load_const 444\nload 105\nstore\nbswap\n"
        actual = [item.fields for item in assemble(source)]
        expected = [
            {"A": 7, "B": 444},
            {"A": 0, "B": 105},
            {"A": 2},
            {"A": 8},
        ]
        self.assertEqual(actual, expected)

    def test_rejects_argument_out_of_range(self) -> None:
        with self.assertRaises(AssemblyError):
            assemble("load 256")

    def test_specification_machine_bytes(self) -> None:
        program = assemble(
            "load_const 444\nload 105\nstore\nbswap\n"
        )
        expected_instructions = [
            bytes.fromhex("C7 1B 00"),
            bytes.fromhex("90 06"),
            bytes.fromhex("02"),
            bytes.fromhex("08"),
        ]
        actual_instructions = [
            encode_instruction(instruction) for instruction in program
        ]
        self.assertEqual(actual_instructions, expected_instructions)
        expected_program = b"".join(expected_instructions)
        self.assertEqual(encode_program(program), expected_program)

    def test_decode_machine_code(self) -> None:
        program = assemble("load_const 444\nload 105\nstore\nbswap\n")
        decoded = decode_program(encode_program(program))
        self.assertEqual(decoded, program)

    def test_copy_array_program(self) -> None:
        source_path = Path(__file__).parents[1] / "examples" / "copy_array.asm"
        program = assemble(source_path.read_text(encoding="utf-8"))
        machine = VirtualMachine(decode_program(encode_program(program)))
        memory = machine.run()
        self.assertEqual(memory[200:203], [11, 22, 33])

    def test_stage_three_rejects_unimplemented_operation(self) -> None:
        program = assemble("bswap\n")
        machine = VirtualMachine(decode_program(encode_program(program)))
        with self.assertRaises(InterpreterError):
            machine.run()


if __name__ == "__main__":
    unittest.main()
