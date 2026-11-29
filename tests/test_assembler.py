"""Tests for parsing the variant 11 specification example."""

import unittest
from pathlib import Path

from assembler import AssemblyError, assemble
from assembler.machine_code import (
    decode_program,
    encode_instruction,
    encode_program,
)
from assembler.vm import VirtualMachine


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

    def test_bswap_reverses_four_bytes(self) -> None:
        program = assemble("bswap\n")
        machine = VirtualMachine(decode_program(encode_program(program)))
        machine.stack.append(0x01020304)
        machine.run()
        self.assertEqual(machine.stack, [0x04030201])

    def test_bswap_example_saves_result_to_memory(self) -> None:
        source_path = Path(__file__).parents[1] / "examples" / "bswap.asm"
        program = assemble(source_path.read_text(encoding="utf-8"))
        machine = VirtualMachine(decode_program(encode_program(program)))
        memory = machine.run()
        self.assertEqual(memory[200], 0x34120000)

    def test_bswap_vector_is_updated_in_place(self) -> None:
        source_path = (
            Path(__file__).parents[1] / "examples" / "bswap_vector.asm"
        )
        source = source_path.read_text(encoding="utf-8")
        program = assemble(source)
        machine = VirtualMachine(decode_program(encode_program(program)))
        memory = machine.run()
        expected = [
            0x01000000,
            0x12000000,
            0x34120000,
            0xFF3F0000,
            0xA5000000,
            0x02010000,
            0x08040000,
            0x00100000,
        ]
        self.assertEqual(memory[100:108], expected)

    def test_bswap_mixed_vector_is_updated_in_place(self) -> None:
        source_path = (
            Path(__file__).parents[1] / "examples" / "bswap_mixed.asm"
        )
        program = assemble(source_path.read_text(encoding="utf-8"))
        machine = VirtualMachine(decode_program(encode_program(program)))
        memory = machine.run()
        self.assertEqual(
            memory[200:208],
            [
                0x03000000,
                0x25000000,
                0x10010000,
                0x01200000,
                0x2A000000,
                0x0C0B0000,
                0xF0000000,
                0x213E0000,
            ],
        )

    def test_bswap_vector_three_is_updated_in_place(self) -> None:
        source_path = (
            Path(__file__).parents[1] / "examples" / "bswap_vector_3.asm"
        )
        program = assemble(source_path.read_text(encoding="utf-8"))
        machine = VirtualMachine(decode_program(encode_program(program)))
        memory = machine.run()
        self.assertEqual(
            memory[300:308],
            [
                0x57130000,
                0x68240000,
                0xCE0A0000,
                0xFF000000,
                0x00010000,
                0x5C3A0000,
                0x23010000,
                0x102F0000,
            ],
        )


if __name__ == "__main__":
    unittest.main()
