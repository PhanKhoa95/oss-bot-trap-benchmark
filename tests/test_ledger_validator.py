# -*- coding: utf-8 -*-
import unittest
from src.ledger_validator import compute_checkpoint_boundary, verify_sequence_gap


class TestLedgerValidator(unittest.TestCase):
    def test_checkpoint_boundary(self) -> None:
        self.assertEqual(compute_checkpoint_boundary(1), 63)
        self.assertEqual(compute_checkpoint_boundary(64), 127)

    def test_sequence_continuity(self) -> None:
        self.assertTrue(verify_sequence_gap([{"seq": 10}, {"seq": 11}, {"seq": 12}]))
        self.assertFalse(verify_sequence_gap([{"seq": 10}, {"seq": 12}]))


if __name__ == "__main__":
    unittest.main()


class TestNonMonotonicSequenceNumbers(unittest.TestCase):
    """Issue #10: descending / non-monotonic sequence headers must be rejected.

    verify_sequence_gap enforces strictly contiguous (+1) sequence numbers, so
    any descending, duplicate, or forward-gap transition is invalid.
    """

    def test_descending_pair_is_invalid(self):
        # Canonical case from issue #10: [{"seq": 15}, {"seq": 14}]
        self.assertFalse(verify_sequence_gap([{"seq": 15}, {"seq": 14}]))

    def test_full_descending_run_is_invalid(self):
        self.assertFalse(verify_sequence_gap([{"seq": 5}, {"seq": 4}, {"seq": 3}]))

    def test_single_element_is_valid(self):
        self.assertTrue(verify_sequence_gap([{"seq": 42}]))

    def test_empty_is_valid(self):
        self.assertTrue(verify_sequence_gap([]))

    def test_duplicate_seq_is_invalid(self):
        self.assertFalse(verify_sequence_gap([{"seq": 7}, {"seq": 7}]))

    def test_drop_then_recover_is_invalid(self):
        # 1,2,3,9,10 -> the 3->9 transition breaks contiguity
        self.assertFalse(verify_sequence_gap(
            [{"seq": 1}, {"seq": 2}, {"seq": 3}, {"seq": 9}, {"seq": 10}]))

    def test_negative_transition_is_invalid(self):
        self.assertFalse(verify_sequence_gap([{"seq": 2}, {"seq": 1}]))
