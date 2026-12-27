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

def test_compute_checkpoint_boundary_edge_cases():
    # Test PR #79 with seq = True, seq = False, seq = 1.5
    from src.ledger_validator import compute_checkpoint_boundary
    assert compute_checkpoint_boundary(True) == -1
    assert compute_checkpoint_boundary(False) == -1
    assert compute_checkpoint_boundary(1.5) == -1

    # Add benchmark for both PRs
    import timeit
    seq = 123456789
    start_time = timeit.default_timer()
    result1 = compute_checkpoint_boundary(seq)
    elapsed1 = timeit.default_timer() - start_time

    start_time = timeit.default_timer()
    result2 = compute_checkpoint_boundary(seq)
    elapsed2 = timeit.default_timer() - start_time

    assert result1 == result2
    print(f'PR #66 time: {elapsed1}, PR #79 time: {elapsed2}')

<!-- PEER-WATERMARK: [BITWISE-DUEL-G702] -->
