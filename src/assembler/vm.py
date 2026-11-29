"""Execution of variant 11 instructions with separate code and data memory."""

import csv
from pathlib import Path

from assembler.core import Instruction, MIN_FIELD_VALUE

DEFAULT_DATA_MEMORY_SIZE = 65_536
STORE_STACK_VALUES = 2
BYTE_RADIX = 256
BSWAP_WORD_BYTES = 4
BSWAP_WORD_RADIX = BYTE_RADIX**BSWAP_WORD_BYTES
CSV_NEWLINE = ""
CSV_ENCODING = "utf-8"
LITTLE_ENDIAN = "little"
BIG_ENDIAN = "big"


class InterpreterError(ValueError):
    """Raised when an instruction cannot be executed safely."""


class VirtualMachine:
    """Execute supported instructions against a separate data memory."""

    def __init__(
        self,
        instructions: list[Instruction],
        memory_size: int = DEFAULT_DATA_MEMORY_SIZE,
    ) -> None:
        """Store decoded instructions and allocate zero-filled data memory."""
        if memory_size <= MIN_FIELD_VALUE:
            raise InterpreterError("размер памяти должен быть положительным")
        self.instructions = instructions
        self.memory = [MIN_FIELD_VALUE] * memory_size
        self.stack: list[int] = []

    def _pop_stack(self) -> int:
        """Remove and return the stack's top value."""
        if not self.stack:
            raise InterpreterError("недостаточно значений в стеке")
        return self.stack.pop()

    def _require_stack_values(self, count: int) -> None:
        """Ensure the stack has the requested number of values."""
        if len(self.stack) < count:
            raise InterpreterError("недостаточно значений в стеке")

    def _read_memory(self, address: int) -> int:
        """Return a data-memory cell after checking its address."""
        if not MIN_FIELD_VALUE <= address < len(self.memory):
            raise InterpreterError(f"адрес памяти вне диапазона: {address}")
        return self.memory[address]

    def _write_memory(self, address: int, value: int) -> None:
        """Write a value to a checked data-memory cell."""
        if not MIN_FIELD_VALUE <= address < len(self.memory):
            raise InterpreterError(f"адрес памяти вне диапазона: {address}")
        self.memory[address] = value

    def _execute_load_const(self, instruction: Instruction) -> None:
        """Push the immediate constant onto the stack."""
        self.stack.append(instruction.fields["B"])

    def _execute_load(self, instruction: Instruction) -> None:
        """Load memory at the popped base address plus its offset."""
        base_address = self._pop_stack()
        address = base_address + instruction.fields["B"]
        self.stack.append(self._read_memory(address))

    def _execute_store(self, instruction: Instruction) -> None:
        """Pop value then address, and store the value at that address."""
        self._require_stack_values(STORE_STACK_VALUES)
        value = self.stack.pop()
        address = self.stack.pop()
        self._write_memory(address, value)

    def _execute_bswap(self, instruction: Instruction) -> None:
        """Reverse the byte order of an unsigned 32-bit stack value."""
        value = self._pop_stack()
        if not MIN_FIELD_VALUE <= value < BSWAP_WORD_RADIX:
            raise InterpreterError(
                "bswap ожидает беззнаковое 32-битное значение"
            )
        value_bytes = value.to_bytes(
            BSWAP_WORD_BYTES, byteorder=LITTLE_ENDIAN
        )
        swapped_value = int.from_bytes(value_bytes, byteorder=BIG_ENDIAN)
        self.stack.append(swapped_value)

    def run(self) -> list[int]:
        """Execute all instructions and return the resulting data memory."""
        handlers = {
            "load_const": self._execute_load_const,
            "load": self._execute_load,
            "store": self._execute_store,
            "bswap": self._execute_bswap,
        }
        for instruction in self.instructions:
            handler = handlers.get(instruction.mnemonic)
            if handler is None:
                raise InterpreterError(
                    f"команда {instruction.mnemonic} не поддерживается "
                    "интерпретатором"
                )
            handler(instruction)
        return self.memory


def write_memory_dump(
    memory: list[int], output_path: Path, start: int, end: int
) -> None:
    """Write the inclusive address range to a two-column CSV file."""
    if not MIN_FIELD_VALUE <= start <= end < len(memory):
        raise InterpreterError("неверный диапазон адресов дампа")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open(
        "w", newline=CSV_NEWLINE, encoding=CSV_ENCODING
    ) as file:
        writer = csv.writer(file)
        writer.writerow(("address", "value"))
        for address in range(start, end + 1):
            writer.writerow((address, memory[address]))
