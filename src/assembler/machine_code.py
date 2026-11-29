"""Translate variant 11 intermediate instructions into machine bytes."""

from assembler.core import (
    AssemblyError,
    COMMANDS,
    FIELD_BASE,
    MIN_FIELD_VALUE,
    Instruction,
    NO_OPERAND_COMMANDS,
)

BITS_PER_BYTE = 8
ROUND_UP_BITS = BITS_PER_BYTE - 1
INITIAL_BIT_OFFSET = 0
LITTLE_ENDIAN = "little"
OPCODE_WIDTH = 4
OPCODE_MASK = FIELD_BASE**OPCODE_WIDTH - 1

FIELD_LAYOUTS = {
    "load_const": (("A", 4), ("B", 14)),
    "load": (("A", 4), ("B", 8)),
    "store": (("A", 4),),
    "bswap": (("A", 4),),
}
OPCODE_TO_MNEMONIC = {
    opcode: mnemonic for mnemonic, (opcode, _) in COMMANDS.items()
}
OPCODE_TO_MNEMONIC.update(
    {opcode: mnemonic for mnemonic, opcode in NO_OPERAND_COMMANDS.items()}
)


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


def decode_program(machine_code: bytes) -> list[Instruction]:
    """Decode a machine-code byte stream into intermediate instructions."""
    instructions = []
    offset = INITIAL_BIT_OFFSET
    while offset < len(machine_code):
        opcode = machine_code[offset] & OPCODE_MASK
        mnemonic = OPCODE_TO_MNEMONIC.get(opcode)
        if mnemonic is None:
            raise AssemblyError(f"неизвестный код операции: {opcode}")

        layout = FIELD_LAYOUTS[mnemonic]
        bit_count = sum(width for _, width in layout)
        byte_count = (bit_count + ROUND_UP_BITS) // BITS_PER_BYTE
        command_bytes = machine_code[offset:offset + byte_count]
        if len(command_bytes) != byte_count:
            raise AssemblyError(
                f"неполная команда {mnemonic} в конце двоичного файла"
            )

        packed_value = int.from_bytes(command_bytes, byteorder=LITTLE_ENDIAN)
        fields = {}
        bit_offset = INITIAL_BIT_OFFSET
        for field_name, width in layout:
            mask = FIELD_BASE**width - 1
            fields[field_name] = (packed_value >> bit_offset) & mask
            bit_offset += width
        instructions.append(Instruction(mnemonic, fields))
        offset += byte_count
    return instructions
