"""Virtual processor words and decoding helpers; genomes are never Python code."""

NOP, MOVE, READ, WRITE, SELECT, JZ, JMP, TRANSFER = range(8)


def signed(operand: int) -> int:
    """Interpret a four-bit operand as an integer from -8 to 7."""
    return operand if operand < 8 else operand - 16


def word(opcode: int, operand: int = 0) -> int:
    """Pack an opcode and operand into one byte."""
    if not 0 <= opcode <= 15 or not -8 <= operand <= 15:
        raise ValueError("instruction fields are out of range")
    return (opcode << 4) | (operand & 15)


def designed_copier(tape_length: int) -> list[int]:
    """Return the human-designed eastward copier for Experiment A.

    It reads its own tape from the last word down to word zero and writes
    each word to the eastern tape. Word zero activates the neighbor last.
    """
    if tape_length < 8:
        raise ValueError("the designed copier needs at least eight words")
    program = [
        word(MOVE, -1),  # p = last index
        word(READ),      # a = self[p]
        word(SELECT, 2), # east
        word(WRITE),     # east[p] = a
        word(SELECT, 0), # self
        word(JZ, -6),    # after word zero, start again
        word(MOVE, -1),  # otherwise move to preceding word
        word(JMP, -7),   # go to READ
    ]
    return program + [word(NOP)] * (tape_length - len(program))
