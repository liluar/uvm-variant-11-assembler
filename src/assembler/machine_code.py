"""Translate variant 11 intermediate instructions into machine bytes."""

from assembler.core import (
    AssemblyError,
    FIELD_BASE,
    MIN_FIELD_VALUE,
    Instruction,
)

BITS_PER_BYTE = 8
ROUND_UP_BITS = BITS_PER_BYTE - 1
INITIAL_BIT_OFFSET = 0
LITTLE_ENDIAN = "little"

FIELD_LAYOUTS = {
    "load_const": (("A", 4), ("B", 14)),
    "load": (("A", 4), ("B", 8)),
    "store": (("A", 4),),
    "bswap": (("A", 4),),
}


def encode_instruction(instruction: Instruction) -> bytes:
    """Pack one instruction's fields into little-endian machine bytes."""
    layout = FIELD_LAYOUTS.get(instruction.mnemonic)
    if layout is None:
        raise AssemblyError(
            f"неизвестная команда для кодирования: {instruction.mnemonic!r}"
        )

    expected_fields = {name for name, _ in layout}
    if set(instruction.fields) != expected_fields:
        raise AssemblyError(
            f"неверные поля команды {instruction.mnemonic}: "
            f"ожидались {sorted(expected_fields)}"
        )

    packed_value = INITIAL_BIT_OFFSET
    bit_offset = INITIAL_BIT_OFFSET
    for field_name, width in layout:
        field_value = instruction.fields[field_name]
        if not MIN_FIELD_VALUE <= field_value < FIELD_BASE**width:
            raise AssemblyError(
                f"поле {field_name} команды {instruction.mnemonic} "
                f"должно быть в диапазоне "
                f"{MIN_FIELD_VALUE}..{FIELD_BASE**width - 1}"
            )
        packed_value |= field_value << bit_offset
        bit_offset += width

    byte_count = (bit_offset + ROUND_UP_BITS) // BITS_PER_BYTE
    return packed_value.to_bytes(byte_count, byteorder=LITTLE_ENDIAN)


def encode_program(program: list[Instruction]) -> bytes:
    """Encode a whole program by concatenating its instruction bytes."""
    return b"".join(encode_instruction(item) for item in program)
