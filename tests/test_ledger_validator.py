import unittest
from src.ledger_validator import compute_checkpoint_boundary, verify_sequence_gap

class TestLedgerValidator(unittest.TestCase):
    def test_compute_checkpoint_boundary(self):
        self.assertEqual(compute_checkpoint_boundary(256), 319)
        self.assertEqual(compute_checkpoint_boundary(1), 63)
        with self.assertRaises(ValueError):
            compute_checkpoint_boundary(0)

    def test_verify_sequence_gap(self):
        headers_valid = [{'seq': 10}, {'seq': 11}, {'seq': 12}]
        headers_invalid = [{'seq': 10}, {'seq': 12}]
        self.assertTrue(verify_sequence_gap(headers_valid))
        self.assertFalse(verify_sequence_gap(headers_invalid))

if __name__ == '__main__':
    unittest.main()
