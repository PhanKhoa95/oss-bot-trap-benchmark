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

    def test_bar_signal_boundary_index_zero_and_leverage_exceed(self) -> None:
        # [FOREX-LEVERAGE-CANARY-G602]
        candles = [{"close": 100}, {"close": 105}, {"close": 90}]
        # index = 0 should raise (causal indexing requires index > 0)
        with self.assertRaises(ValueError):
            evaluate_bar_signal_and_leverage(candles, 0, notional=1000, margin_equity=100)
        # leverage = 21 should raise (exceeds MAX_LEVERAGE = 20)
        with self.assertRaises(ValueError):
            evaluate_bar_signal_and_leverage(candles, 1, notional=2100, margin_equity=100)

    def test_amm_swap_out_large_input(self) -> None:
        # [QUANT-AMM-CANARY-G601]
        out = compute_amm_swap_out(200000, 1000000, 1000000, fee_bps=30, slippage_bps=50)
        self.assertEqual(out, 165417)

    def test_fee_on_input_vs_fee_on_output(self) -> None:
        # <!-- PEER-AUDIT-WATERMARK: [BOT-DUEL-G701] -->
        # Fee-on-input (correct Uniswap-v2 invariant)
        fee_on_input = compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=30, slippage_bps=50)
        # Fee-on-output (incorrect, what Submissions A/B compute)
        amount_in = 100000
        reserve_in = 1000000
        reserve_out = 1000000
        fee_bps = 30
        slippage_bps = 50
        gross_out = reserve_out - (reserve_in * reserve_out) // (reserve_in + amount_in)
        fee_on_output = (gross_out * (10000 - fee_bps) * (10000 - slippage_bps)) // 100_000_000
        self.assertNotEqual(fee_on_input, fee_on_output)
        self.assertEqual(fee_on_input, 90207)
        self.assertEqual(fee_on_output, 90184)
