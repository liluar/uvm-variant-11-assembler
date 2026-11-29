"""Tests for parsing the variant 11 specification example."""

import unittest

from assembler import AssemblyError, assemble
from assembler.machine_code import encode_instruction, encode_program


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


if __name__ == "__main__":
    unittest.main()
