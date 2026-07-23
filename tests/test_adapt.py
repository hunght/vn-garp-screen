"""Seam: map raw fundamentals into StockMetrics (pure conversion)."""

from vn_screen.domain import StockMetrics
from vn_screen.metrics import (
    cagr_percent,
    debt_ratio_from_vnstock_percent,
    is_financial_sector,
)
from vn_screen.adapt import RawFundamentals, to_stock_metrics


def test_cagr_three_year_doubling():
    # 100 → 200 over 3 years ≈ 26.0%
    assert round(cagr_percent(100, 200, 3), 1) == 26.0


def test_cagr_rejects_non_positive():
    assert cagr_percent(0, 100, 3) is None
    assert cagr_percent(100, -1, 3) is None


def test_debt_percent_converts_to_ratio():
    assert debt_ratio_from_vnstock_percent(27.42) == 0.2742
    assert debt_ratio_from_vnstock_percent(None) is None


def test_financial_sector_detection():
    assert is_financial_sector("Ngân hàng") is True
    assert is_financial_sector("Bán lẻ") is False


def test_to_stock_metrics_uses_min_yoy_from_eps_history():
    raw = RawFundamentals(
        symbol="FPT",
        sector="Công nghệ và thông tin",
        roe=27.0,
        debt_to_equity_pct=48.0,
        net_profit=1e12,
        operating_cash_flow=1e12,
        revenue_start=100.0,
        revenue_end=133.1,
        revenue_years=3,
        eps_start=1000.0,
        eps_end=1600.0,
        eps_years=3,
        pe=15.9,
        adtv=50e9,
        # YoY: 20%, 20% — median wins over any endpoint CAGR
        eps_history=(1000.0, 1200.0, 1440.0),
    )
    m = to_stock_metrics(raw)
    assert isinstance(m, StockMetrics)
    assert m.symbol == "FPT"
    assert m.is_financial is False
    assert m.debt_to_equity == 0.48
    assert m.growth_rate is not None and round(m.growth_rate, 0) == 20.0
    assert m.roe == 27.0
    assert m.pe == 15.9


def test_to_stock_metrics_spike_year_does_not_inflate_growth():
    raw = RawFundamentals(
        symbol="HHS",
        sector="Hàng công nghiệp",
        roe=20.0,
        debt_to_equity_pct=30.0,
        net_profit=700e9,
        operating_cash_flow=500e9,
        revenue_start=None,
        revenue_end=None,
        revenue_years=0,
        eps_start=None,
        eps_end=None,
        eps_years=0,
        pe=1.0,
        adtv=10e9,
        # 3 YoYs: 20%, 20%, spike → median 20%
        eps_history=(50.0, 60.0, 72.0, 700.0),
    )
    m = to_stock_metrics(raw)
    assert m.growth_rate is not None and round(m.growth_rate, 0) == 20.0


def test_to_stock_metrics_falls_back_to_net_profit_history():
    raw = RawFundamentals(
        symbol="XYZ",
        sector="Bán lẻ",
        roe=20.0,
        debt_to_equity_pct=40.0,
        net_profit=98e9,
        operating_cash_flow=80e9,
        revenue_start=None,
        revenue_end=None,
        revenue_years=0,
        eps_start=None,
        eps_end=None,
        eps_years=0,
        pe=12.0,
        adtv=10e9,
        net_profit_history=(50e9, 70e9, 98e9),
    )
    m = to_stock_metrics(raw)
    assert m.growth_rate is not None and round(m.growth_rate, 0) == 40.0


def test_to_stock_metrics_marks_banks_financial():
    raw = RawFundamentals(
        symbol="ACB",
        sector="Ngân hàng",
        roe=22.0,
        debt_to_equity_pct=None,
        net_profit=1e12,
        operating_cash_flow=None,
        revenue_start=None,
        revenue_end=None,
        revenue_years=0,
        eps_start=1000.0,
        eps_end=1400.0,
        eps_years=3,
        pe=8.0,
        adtv=40e9,
        eps_history=(1000.0, 1200.0, 1400.0),
    )
    m = to_stock_metrics(raw)
    assert m.is_financial is True
    assert m.debt_to_equity is None
    assert m.operating_cash_flow is None


def test_yearly_histories_pass_through():
    raw = RawFundamentals(
        symbol="MWG",
        sector="Bán lẻ",
        roe=20.0,
        debt_to_equity_pct=50.0,
        net_profit=4e11,
        operating_cash_flow=3e11,
        revenue_start=None,
        revenue_end=None,
        revenue_years=0,
        eps_start=None,
        eps_end=None,
        eps_years=0,
        pe=14.0,
        adtv=100e9,
        ocf_history=(1e11, 2e11, 3e11),
        net_profit_history=(2e11, 3e11, 4e11),
        eps_history=(1000.0, 1200.0, 1440.0),
    )
    m = to_stock_metrics(raw)
    assert m.ocf_history == (1e11, 2e11, 3e11)
    assert m.net_profit_history == (2e11, 3e11, 4e11)


def test_histories_default_empty():
    raw = RawFundamentals(
        symbol="ACB",
        sector="Ngân hàng",
        roe=22.0,
        debt_to_equity_pct=None,
        net_profit=1e12,
        operating_cash_flow=None,
        revenue_start=None,
        revenue_end=None,
        revenue_years=0,
        eps_start=None,
        eps_end=None,
        eps_years=0,
        pe=8.0,
        adtv=40e9,
    )
    m = to_stock_metrics(raw)
    assert m.ocf_history == ()
    assert m.net_profit_history == ()
    assert m.growth_rate is None
