"""Tests for the UVM specification."""
import unittest
from pathlib import Path
from assembler import parse

ROOT = Path(__file__).resolve().parents[1]


class TestUVM(unittest.TestCase):
    """Check the specification examples."""

    def test_fields(self):
        """Check intermediate representation."""
        fields = parse((ROOT / 'examples/spec.asm').read_text())
        self.assertEqual(fields, [(5, 121, 51), (7, 81, 284),
                                  (6, 102, 32), (3, 67, 7, 3)])
