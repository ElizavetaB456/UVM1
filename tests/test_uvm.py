"""Tests for the UVM specification."""
import unittest
from pathlib import Path
from assembler import parse
from isa import encode
from interpreter import VM

ROOT = Path(__file__).resolve().parents[1]


class TestUVM(unittest.TestCase):
    """Check the specification examples."""

    def test_fields(self):
        """Check intermediate representation."""
        fields = parse((ROOT / 'examples/spec.asm').read_text())
        self.assertEqual(fields, [(5, 121, 51), (7, 81, 284),
                                  (6, 102, 32), (3, 67, 7, 3)])

    def test_bytes(self):
        """Check exact machine bytes."""
        fields = parse((ROOT / 'examples/spec.asm').read_text())
        self.assertEqual(b''.join(map(encode, fields)), bytes.fromhex(
            'CD 03 00 98 01 8F 72 04 00 00 36 83 00 1B 1E 06'))

    def check_example(self, name, expected):
        """Run an example and check its output vector."""
        source = (ROOT / 'examples' / (name + '.asm')).read_text()
        vm = VM(b''.join(map(encode, parse(source))))
        vm.run()
        self.assertEqual([vm.memory[1100 + i]
                          for i in range(len(expected))], expected)

    def test_copy(self):
        """Check memory copy."""
        self.check_example('copy', [12, 34, 56])

    def test_alu(self):
        """Check less, equal and greater operands."""
        self.check_example('alu', [0, 1, 1])

    def test_vectors(self):
        """Check all three task vectors."""
        for name, expected in [('vector1', [0, 0, 1, 1, 1]),
                               ('vector2', [0] * 5),
                               ('vector3', [1] * 5)]:
            with self.subTest(name=name):
                self.check_example(name, expected)
