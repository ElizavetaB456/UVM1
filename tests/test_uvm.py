"""Tests for the UVM specification."""
import unittest
from pathlib import Path
from assembler import parse
from isa import encode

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
