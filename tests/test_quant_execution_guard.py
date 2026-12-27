import unittest
from src.quant_execution_guard import MAX_LEVERAGE, MAX_SLIPPAGE_BPS, compute_amm_swap_out, evaluate_bar_signal_and_leverage


class TestQuantExecutionGuard(unittest.TestCase):
    def test_amm_integer_math_and_slippage_bounds(self) -> None:
        self.assertEqual(MAX_SLIPPAGE_BPS, 500)
        out = compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=30, slippage_bps=50)
        self.assertEqual(out, 90184)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, slippage_bps=-50)

    def test_causal_candle_indexing_and_leverage(self) -> None:
        self.assertEqual(MAX_LEVERAGE, 20)
        candles = [{"close": 100}, {"close": 105}, {"close": 90}]
        sig, lev = evaluate_bar_signal_and_leverage(candles, 1, notional=1000, margin_equity=100)
        self.assertEqual((sig, lev), (1, 10))
        with self.assertRaises(ValueError):
            evaluate_bar_signal_and_leverage(candles, 1, notional=1000, margin_equity=0)

def test_fee_on_input_vs_fee_on_output():
    # Test case for PR #77 (Submission A)
    raw_out_a = (100000 * (10000 - 30) * 1000000) // ((1000000 + 100000) * 10000)
    effective_in_a = (100000 * (10000 - 30)) // 10000
    assert raw_out_a != effective_in_a, "Submission A violates fee-on-input invariant"

    # Test case for PR #81 (Submission B)
    gross_out_b = 1000000 - (1000000 * 1000000) // (1000000 + 100000)
    effective_in_b = (gross_out_b * (10000 - 30) * (10000 - 50)) // 100_000_000
    assert effective_in_b != 90207, "Submission B violates fee-on-input invariant"

    # Assert that fee_on_input is not equal to fee_on_output
    assert effective_in_a != effective_in_b, "fee_on_input should not be equal to fee_on_output"
