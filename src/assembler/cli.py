"""Command-line interface for the variant 11 assembler."""

import argparse
import json
from pathlib import Path

from assembler.core import AssemblyError, assemble, program_to_dict


def _format_fields(program: list) -> str:
    """Format intermediate command fields for the specification demo."""
    rows = []
    for instruction in program:
        values = ", ".join(
            f"{name}={value}" for name, value in instruction.fields.items()
        )
        rows.append(f"{instruction.mnemonic}: {values}")
    return "\n".join(rows)


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    description = (
        "Ассемблер УВМ, вариант 11 "
        "(этап 1: промежуточное представление)."
    )
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "source", type=Path, help="исходный файл ассемблера"
    )
    parser.add_argument(
        "output", type=Path, help="файл промежуточного представления"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help=(
            "показать поля команд в формате "
            "тестов спецификации"
        ),
    )
    return parser


def main() -> int:
    """Read source, write IR and optionally show it."""
    parser = build_parser()
    arguments = parser.parse_args()
    try:
        source = arguments.source.read_text(encoding="utf-8")
        program = assemble(source)
        result = program_to_dict(program)
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, AssemblyError) as error:
        parser.error(str(error))

    if arguments.test:
        print(_format_fields(program))
    return 0
