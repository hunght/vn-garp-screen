"""Seam: daily traded value from OHLCV (vnstock quote scale)."""

from vn_screen.metrics import daily_values_from_ohlcv


def test_scales_thousand_vnd_closes():
    # close 56.2 (= 56,200 VND), volume 1_000_000 → 56.2e9
    rows = [{"close": 56.2, "volume": 1_000_000}]
    assert daily_values_from_ohlcv(rows) == [56.2 * 1000 * 1_000_000]


def test_keeps_full_vnd_closes():
    rows = [{"close": 56200.0, "volume": 1000}]
    assert daily_values_from_ohlcv(rows) == [56200.0 * 1000]
