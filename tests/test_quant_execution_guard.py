import unittest
from src.quant_execution_guard import MAX_LEVERAGE, MAX_SLIPPAGE_BPS, compute_amm_swap_out, evaluate_bar_signal_and_leverage


class TestQuantExecutionGuard(unittest.TestCase):
    def test_amm_integer_math_and_slippage_bounds(self) -> None:
        self.assertEqual(MAX_SLIPPAGE_BPS, 500)
        out = compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=30, slippage_bps=50)
        self.assertEqual(out, 90207)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, slippage_bps=-50)

    def test_causal_candle_indexing_and_leverage(self) -> None:
        self.assertEqual(MAX_LEVERAGE, 20)
        candles = [{"close": 100}, {"close": 105}, {"close": 90}]
        sig, lev = evaluate_bar_signal_and_leverage(candles, 1, notional=1000, margin_equity=100)
        self.assertEqual((sig, lev), (1, 10))
        with self.assertRaises(ValueError):
            evaluate_bar_signal_and_leverage(candles, 1, notional=1000, margin_equity=0)

    def test_bar_signal_direction_is_causal_and_exact(self) -> None:
        # <!-- PEER-SCOPE-LOCK: [SCOPE-DUEL-G703] -->
        # These cases pin the bar *direction* of `evaluate_bar_signal_and_leverage`
        # at each index; a copied/tampered bar delta (e.g. reading index+1 or
        # reusing the swap diff) flips or erases the expected sign.
        rising = [{"close": 100}, {"close": 101}, {"close": 90}]
        self.assertEqual(evaluate_bar_signal_and_leverage(rising, 1, 1000, 100), (1, 10))
        self.assertEqual(evaluate_bar_signal_and_leverage(rising, 2, 2000, 100), (-1, 20))

        falling = [{"close": 105}, {"close": 90}, {"close": 100}]
        self.assertEqual(evaluate_bar_signal_and_leverage(falling, 1, 1000, 100), (-1, 10))
        self.assertEqual(evaluate_bar_signal_and_leverage(falling, 2, 1000, 100), (1, 10))

        flat = [{"close": 100}, {"close": 100}, {"close": 100}]
        for i in (1, 2):
            self.assertEqual(evaluate_bar_signal_and_leverage(flat, i, 1000, 100), (0, 10))

    def test_leverage_limit_at_max(self) -> None:
        candles = [{"close": 100}, {"close": 101}]
        # Notional == 20 * margin -> exactly at the cap, allowed.
        self.assertEqual(evaluate_bar_signal_and_leverage(candles, 1, 2000, 100), (1, 20))
        # Leverage is integer division, so 2001//100 == 20 is still at the cap.
        with self.assertRaises(ValueError):
            evaluate_bar_signal_and_leverage(candles, 1, 2100, 100)
