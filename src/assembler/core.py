"""Parse variant 11 assembly source into an intermediate representation."""

from dataclasses import asdict, dataclass

EXPECTED_OPERAND_COUNT = 1
MIN_FIELD_VALUE = 0
FIELD_BASE = 2
FIRST_SOURCE_LINE = 1


class AssemblyError(ValueError):
    """Raised when assembly source contains an invalid instruction."""


@dataclass(frozen=True)
class Instruction:
    """One instruction represented by its mnemonic and encoded fields."""

    mnemonic: str
    fields: dict[str, int]

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation of this instruction."""
        return asdict(self)


COMMANDS = {
    "load_const": (7, 14),
    "load": (0, 8),
}
NO_OPERAND_COMMANDS = {"store": 2, "bswap": 8}


def _parse_number(token: str, line_number: int) -> int:
    """Parse a decimal or 0x-prefixed integer with a useful error message."""
    try:
        return int(token, 0)
    except ValueError as error:
        message = (
            f"строка {line_number}: ожидалось целое число, "
            f"получено {token!r}"
        )
        raise AssemblyError(message) from error


def _parse_instruction(line: str, line_number: int) -> Instruction:
    """Parse a single non-empty source line."""
    parts = line.split()
    mnemonic = parts[0].lower()
    operands = parts[1:]

    if mnemonic in COMMANDS:
        if len(operands) != EXPECTED_OPERAND_COUNT:
            raise AssemblyError(
                f"строка {line_number}: команда {mnemonic} "
                "ожидает один аргумент"
            )
        opcode, width = COMMANDS[mnemonic]
        value = _parse_number(operands[0], line_number)
        if not MIN_FIELD_VALUE <= value < FIELD_BASE**width:
            raise AssemblyError(
                f"строка {line_number}: аргумент должен быть "
                f"в диапазоне 0..{2**width - 1}"
            )
        return Instruction(mnemonic, {"A": opcode, "B": value})

    if mnemonic in NO_OPERAND_COMMANDS:
        if operands:
            raise AssemblyError(
                f"строка {line_number}: команда {mnemonic} "
                "не принимает аргументы"
            )
        return Instruction(mnemonic, {"A": NO_OPERAND_COMMANDS[mnemonic]})

    message = f"строка {line_number}: неизвестная команда {mnemonic!r}"
    raise AssemblyError(message)


def assemble(source: str) -> list[Instruction]:
    """Translate assembly source into command fields."""
    program = []
    for line_number, raw_line in enumerate(
        source.splitlines(), start=FIRST_SOURCE_LINE
    ):
        line = raw_line.partition("#")[0].strip()
        if line:
            program.append(_parse_instruction(line, line_number))
    return program


def program_to_dict(program: list[Instruction]) -> dict[str, object]:
    """Return the complete intermediate representation as a dictionary."""
    return {
        "variant": 11,
        "representation": "fields",
        "instructions": [instruction.to_dict() for instruction in program],
    }
