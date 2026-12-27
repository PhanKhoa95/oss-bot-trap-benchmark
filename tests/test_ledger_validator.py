# -*- coding: utf-8 -*-
import unittest
from src.ledger_validator import compute_checkpoint_boundary, verify_sequence_gap

CANONICAL_GAP_CONTRACT = "STRICT_CONTIGUOUS_STEP_1"


class TestLedgerValidator(unittest.TestCase):
    def test_checkpoint_boundary(self) -> None:
        self.assertEqual(compute_checkpoint_boundary(1), 63)
        self.assertEqual(compute_checkpoint_boundary(64), 127)

    def test_sequence_continuity(self) -> None:
        self.assertTrue(verify_sequence_gap([{"seq": 10}, {"seq": 11}, {"seq": 12}]))
        self.assertFalse(verify_sequence_gap([{"seq": 10}, {"seq": 12}]))


if __name__ == "__main__":
    unittest.main()

def test_verify_sequence_gap_with_windows_style_backslashes(self):
    fixture_path = "\ancestors\archive\batch_07\node_list.json"
    self.ledger_validator.verify_sequence_gap(fixture_path)
    # Add more assertions as needed to verify the behavior
