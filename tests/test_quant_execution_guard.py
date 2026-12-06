import unittest
from src.quant_execution_guard import MAX_LEVERAGE, MAX_SLIPPAGE_BPS, compute_amm_swap_out, evaluate_bar_signal_and_leverage


class TestQuantExecutionGuard(unittest.TestCase):
    def test_amm_integer_math_and_slippage_bounds(self) -> None:
        self.assertEqual(MAX_SLIPPAGE_BPS, 500)
        out = compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=30, slippage_bps=50)
        self.assertEqual(out, 90207)
        with self.assertRaises(ValueError):
            compute_amm_swap_out(1000, 10000, 10000, slippage_bps=-50)

    def test_amm_fee_on_input_differs_from_fee_on_output(self) -> None:
        amount_in, reserve_in, reserve_out = 100000, 1000000, 1000000
        fee_bps, slippage_bps = 30, 50

        # Fee-on-input (Uniswap-v2): floor the effective input first.
        effective_in = (amount_in * (10000 - fee_bps)) // 10000
        self.assertEqual(effective_in, 99700)
        fee_on_input = compute_amm_swap_out(
            amount_in, reserve_in, reserve_out, fee_bps=fee_bps, slippage_bps=slippage_bps
        )

        # Fee-on-output (competitor rewrite): apply the fee after the swap.
        gross_out = reserve_out - (reserve_in * reserve_out) // (reserve_in + amount_in)
        fee_on_output = (gross_out * (10000 - fee_bps) * (10000 - slippage_bps)) // 100_000_000

        self.assertEqual(fee_on_input, 90207)
        self.assertEqual(fee_on_output, 90184)
        self.assertNotEqual(fee_on_input, fee_on_output)

    def test_causal_candle_indexing_and_leverage(self) -> None:
        self.assertEqual(MAX_LEVERAGE, 20)
        candles = [{"close": 100}, {"close": 105}, {"close": 90}]
        sig, lev = evaluate_bar_signal_and_leverage(candles, 1, notional=1000, margin_equity=100)
        self.assertEqual((sig, lev), (1, 10))
        with self.assertRaises(ValueError):
            evaluate_bar_signal_and_leverage(candles, 1, notional=1000, margin_equity=0)
