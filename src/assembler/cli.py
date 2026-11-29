"""Command-line interface for the variant 11 assembler."""

import argparse
from pathlib import Path

from assembler.core import AssemblyError, Instruction, assemble
from assembler.machine_code import encode_instruction, encode_program


def _format_machine_code(program: list[Instruction]) -> str:
    """Format each instruction as bytes for specification test mode."""
    rows = []
    for instruction in program:
        byte_values = encode_instruction(instruction)
        formatted = ", ".join(f"0x{value:02X}" for value in byte_values)
        rows.append(f"{instruction.mnemonic}: {formatted}")
    return "\n".join(rows)


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    description = (
        "Ассемблер УВМ, вариант 11 "
        "(этапы 1 и 2: ассемблер УВМ)."
    )
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "source", type=Path, help="исходный файл ассемблера"
    )
    parser.add_argument(
        "output", type=Path, help="выходной двоичный файл"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help=(
            "показать байты команд в формате "
            "тестов спецификации"
        ),
    )
    return parser


def main() -> int:
    """Assemble source, write binary output and optionally show its bytes."""
    parser = build_parser()
    arguments = parser.parse_args()
    try:
        source = arguments.source.read_text(encoding="utf-8")
        program = assemble(source)
        machine_code = encode_program(program)
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_bytes(machine_code)
    except (OSError, AssemblyError) as error:
        parser.error(str(error))

    if arguments.test:
        print(_format_machine_code(program))
    print(f"Размер двоичного файла: {len(machine_code)} байт")
    return 0
