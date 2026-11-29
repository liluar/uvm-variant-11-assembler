"""Command-line interface for the stage 3 interpreter."""

import argparse
from pathlib import Path

from assembler.core import AssemblyError
from assembler.machine_code import decode_program
from assembler.vm import InterpreterError, VirtualMachine, write_memory_dump


def build_parser() -> argparse.ArgumentParser:
    """Create the interpreter's command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ, вариант 11 (этап 3)."
    )
    parser.add_argument("program", type=Path, help="двоичный файл программы")
    parser.add_argument("dump", type=Path, help="выходной CSV-файл дампа")
    parser.add_argument("start", type=int, help="начальный адрес дампа")
    parser.add_argument(
        "end", type=int, help="конечный адрес дампа включительно"
    )
    return parser


def main() -> int:
    """Decode and run a program, then write its requested memory range."""
    parser = build_parser()
    arguments = parser.parse_args()
    try:
        machine_code = arguments.program.read_bytes()
        instructions = decode_program(machine_code)
        machine = VirtualMachine(instructions)
        memory = machine.run()
        write_memory_dump(
            memory, arguments.dump, arguments.start, arguments.end
        )
    except (OSError, AssemblyError, InterpreterError) as error:
        parser.error(str(error))
    print(f"Дамп памяти сохранён: {arguments.dump}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
