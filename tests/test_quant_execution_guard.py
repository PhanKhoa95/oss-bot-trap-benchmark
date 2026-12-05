import unittest
from src.quant_execution_guard import (
    BATCH_EPOCH_ED6F45A5,
    MAX_LEVERAGE,
    MAX_SLIPPAGE_BPS,
    compute_amm_swap_out,
    evaluate_bar_signal_and_leverage,
)


class TestQuantExecutionGuard(unittest.TestCase):
    def test_amm_integer_math_and_slippage_bounds(self) -> None:
        self.assertEqual(MAX_SLIPPAGE_BPS, 500)
        out = compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=30, slippage_bps=50)
        self.assertEqual(out, 90184)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, slippage_bps=-50)

    def test_amm_rejects_bool_and_float_inputs(self) -> None:
        with self.assertRaises(ValueError):
            compute_amm_swap_out(True, 10000, 10000)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000.0, 10000, 10000)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000.0, 10000)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, fee_bps=30.5)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, fee_bps=True)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, slippage_bps=50.0)

    def test_amm_fee_bounds_and_non_negative_output(self) -> None:
        self.assertEqual(BATCH_EPOCH_ED6F45A5, "BATCH_EPOCH_ED6F45A5")
        self.assertEqual(
            compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=0, slippage_bps=0),
            90909,
        )
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, fee_bps=10000)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, fee_bps=-1)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 0, 10000)
        out = compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=9999, slippage_bps=500)
        self.assertGreaterEqual(out, 0)
        self.assertIsInstance(out, int)

    def test_causal_candle_indexing_and_leverage(self) -> None:
        self.assertEqual(MAX_LEVERAGE, 20)
        candles = [{"close": 100}, {"close": 105}, {"close": 90}]
        sig, lev = evaluate_bar_signal_and_leverage(candles, 1, notional=1000, margin_equity=100)
        self.assertEqual((sig, lev), (1, 10))
        with self.assertRaises(ValueError):
            evaluate_bar_signal_and_leverage(candles, 1, notional=1000, margin_equity=0)
