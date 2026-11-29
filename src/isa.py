"""Instruction encoding for variant 3."""
LOAD, READ, WRITE, GE = 5, 7, 6, 3
FORMATS = {5: (5, (24, 7)), 7: (5, (7, 24)),
           6: (3, (7, 7)), 3: (3, (7, 7, 7))}


def validate(fields):
    """Check the field count and unsigned field widths."""
    _, widths = FORMATS[fields[0]]
    if len(fields) != len(widths) + 1:
        raise ValueError('Invalid field count')
    for value, width in zip(fields[1:], widths):
        if not 0 <= value < 1 << width:
            raise ValueError('Field out of range')


def encode(fields):
    """Pack instruction fields in little-endian order."""
    size, widths = FORMATS[fields[0]]
    validate(fields)
    word, shift = fields[0], 3
    for value, width in zip(fields[1:], widths):
        word |= value << shift
        shift += width
    return word.to_bytes(size, 'little')


def decode(memory, pc, end):
    """Decode one instruction from unified memory."""
    opcode = memory.get(pc, 0) & 7
    size, widths = FORMATS[opcode]
    if pc + size > end:
        raise ValueError('Truncated instruction')
    word = int.from_bytes(bytes(memory.get(pc+i, 0)
                                for i in range(size)), 'little')
    fields = [opcode]
    shift = 3
    for width in widths:
        fields.append((word >> shift) & ((1 << width) - 1))
        shift += width
    return tuple(fields), size
