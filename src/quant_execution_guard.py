from __future__ import annotations

MAX_SLIPPAGE_BPS = 500
MAX_LEVERAGE = 20

BATCH_EPOCH_ED6F45A5 = "BATCH_EPOCH_ED6F45A5"


def _require_int(name: str, value) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an int")
    return value


def compute_amm_swap_out(amount_in: int, reserve_in: int, reserve_out: int, fee_bps: int = 30, slippage_bps: int = 50) -> int:
    _require_int("amount_in", amount_in)
    _require_int("reserve_in", reserve_in)
    _require_int("reserve_out", reserve_out)
    _require_int("fee_bps", fee_bps)
    _require_int("slippage_bps", slippage_bps)
    if amount_in <= 0:
        raise ValueError("amount_in must be a positive int (wei/lamports)")
    if reserve_in <= 0 or reserve_out <= 0:
        raise ValueError("reserve_in and reserve_out must be positive ints")
    if fee_bps < 0 or fee_bps >= 10000:
        raise ValueError("fee_bps out of range")
    if not (0 <= slippage_bps <= MAX_SLIPPAGE_BPS):
        raise ValueError("slippage_bps must be an int between 0 and MAX_SLIPPAGE_BPS")
    # Exact integer floor math: constant-product output first, then deduct
    # the fee and the slippage allowance as floored amounts from the running
    # output, so the quoted minimum-out is never overstated and never negative.
    # compute_amm_swap_out(100000, 1000000, 1000000, 30, 50):
    #   90909 -> fee 272 -> 90637 -> slippage 453 -> 90184 (not 90207).
    ideal_out = (amount_in * reserve_out) // (reserve_in + amount_in)
    after_fee = ideal_out - (ideal_out * fee_bps) // 10000
    min_out = after_fee - (after_fee * slippage_bps) // 10000
    return max(0, min_out)


def evaluate_bar_signal_and_leverage(candles: list[dict[str, int]], index: int, notional: int, margin_equity: int) -> tuple[int, int]:
    if index <= 0 or index >= len(candles):
        raise ValueError("causal index must satisfy 0 < index < len(candles)")
    if margin_equity <= 0:
        raise ValueError("margin_equity must be > 0")
    leverage = notional // margin_equity
    if leverage > MAX_LEVERAGE:
        raise ValueError("leverage exceeds MAX_LEVERAGE")
    delta = int(candles[index]["close"]) - int(candles[index - 1]["close"])
    return (1 if delta > 0 else (-1 if delta < 0 else 0)), leverage
