"""Interpreter with unified instruction and data memory."""
import argparse
import csv
from pathlib import Path
from isa import decode, LOAD, READ, WRITE, GE

REGISTER_COUNT = 128
MEMORY_SIZE = 1 << 24


class VM:
    """Sparse unified memory and register bank."""

    def __init__(self, code):
        """Load machine code into the shared address space."""
        self.memory = dict(enumerate(code))
        self.registers = [0] * REGISTER_COUNT
        self.end = len(code)
        self.pc = 0

    def execute(self, fields):
        """Execute a decoded instruction."""
        opcode, b, c, *rest = fields
        r = self.registers
        if opcode == LOAD:
            r[c] = b
        elif opcode == READ:
            r[b] = self.memory.get(c, 0)
        elif opcode == WRITE:
            if not 0 <= r[c] < MEMORY_SIZE:
                raise ValueError('Invalid memory address')
            self.memory[r[c]] = r[b]
        elif opcode == GE:
            r[rest[0]] = int(r[b] >= r[c])

    def run(self):
        """Fetch, decode and execute until program end."""
        while self.pc < self.end:
            fields, size = decode(self.memory, self.pc, self.end)
            self.execute(fields)
            self.pc += size

    def dump(self, path, start, end):
        """Write an inclusive address range as CSV."""
        if not 0 <= start <= end < MEMORY_SIZE:
            raise ValueError('Invalid dump range')
        with path.open('w', newline='', encoding='utf-8') as stream:
            writer = csv.writer(stream)
            writer.writerow(('address', 'value'))
            for address in range(start, end + 1):
                writer.writerow((address, self.memory.get(address, 0)))


def main():
    """Run a binary program and save its memory dump."""
    cli = argparse.ArgumentParser()
    cli.add_argument('binary', type=Path)
    cli.add_argument('dump', type=Path)
    cli.add_argument('start', type=int)
    cli.add_argument('end', type=int)
    args = cli.parse_args()
    vm = VM(args.binary.read_bytes())
    vm.run()
    vm.dump(args.dump, args.start, args.end)


if __name__ == '__main__':
    main()
