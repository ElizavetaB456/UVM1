"""Algebraic assembler CLI."""
import argparse
import re
from pathlib import Path
from isa import encode, validate

RULES = (
    (r'r(\d+)=(\d+)', 5, (2, 1)),
    (r'r(\d+)=m\[(\d+)\]', 7, (1, 2)),
    (r'm\[r(\d+)\]=r(\d+)', 6, (2, 1)),
    (r'r(\d+)=r(\d+)>=r(\d+)', 3, (2, 3, 1)),
)


def parse(source):
    """Translate source lines into validated field tuples."""
    result = []
    for number, line in enumerate(source.splitlines(), 1):
        line = ''.join(line.split())
        if not line:
            continue
        for pattern, opcode, order in RULES:
            match = re.fullmatch(pattern, line)
            if match:
                fields = (opcode, *(int(match[i]) for i in order))
                validate(fields)
                result.append(fields)
                break
        else:
            raise ValueError(f'Invalid instruction on line {number}')
    return result


def main():
    """Read CLI arguments and assemble a program."""
    cli = argparse.ArgumentParser()
    cli.add_argument('source', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--test', action='store_true')
    cli.add_argument('--stage1', action='store_true')
    args = cli.parse_args()
    fields = parse(args.source.read_text(encoding='utf-8'))
    if args.stage1:
        if args.test:
            for item in fields:
                print(', '.join(f'{k}={v}' for k, v in zip('ABCD', item)))
        return
    chunks = [encode(item) for item in fields]
    args.output.write_bytes(b''.join(chunks))
    print(f'Size: {sum(map(len, chunks))} bytes')
    if args.test:
        for chunk in chunks:
            print(', '.join(f'0x{byte:02X}' for byte in chunk))


if __name__ == '__main__':
    main()
