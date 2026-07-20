"""Seam: ADTV — average daily trading value from daily value series."""

from vn_screen.metrics import average_daily_value


def test_adtv_is_mean_of_daily_values():
    # 3 tỷ, 5 tỷ, 4 tỷ → mean 4 tỷ
    assert average_daily_value([3e9, 5e9, 4e9]) == 4e9


def test_adtv_empty_or_all_zero_returns_none():
    assert average_daily_value([]) is None
    assert average_daily_value([0.0, 0.0]) is None


def test_adtv_ignores_non_positive_days():
    # only the two positive days average
    assert average_daily_value([0.0, 2e9, 4e9]) == 3e9
