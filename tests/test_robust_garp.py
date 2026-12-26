"""ADR 0004: robust growth, earnings durability, normalized PEG."""

from vn_screen.domain import GateThresholds, StockMetrics, evaluate_gates, peg
from vn_screen.metrics import earnings_spike_ratio, robust_yoy_growth


def test_robust_growth_median_yoy_ignores_spike_year():
    # YoY: 20%, 20%, ~872% → median ≈ 20% (not endpoint CAGR)
    assert round(robust_yoy_growth((50.0, 60.0, 72.0, 700.0)), 0) == 20.0


def test_robust_growth_steady_compounder():
    # YoY: 40%, 40%
    assert round(robust_yoy_growth((50.0, 70.0, 98.0)), 0) == 40.0


def test_robust_growth_needs_two_usable_yoys():
    assert robust_yoy_growth((50.0, 60.0)) is None
    assert robust_yoy_growth((50.0,)) is None
    assert robust_yoy_growth(()) is None


def test_robust_growth_skips_non_positive_base_year():
    # First YoY skipped (base ≤ 0); only one usable → None
    assert robust_yoy_growth((-10.0, 50.0, 60.0)) is None
    # Two usable after skip: 50→60 (20%), 60→72 (20%)
    assert round(robust_yoy_growth((-10.0, 50.0, 60.0, 72.0)), 0) == 20.0


def test_spike_ratio_flat_then_blowout():
    # latest 700 vs prior median 55 → ≈ 12.7
    assert round(earnings_spike_ratio((50.0, 60.0, 700.0)), 1) == 12.7


def test_spike_ratio_short_or_non_positive_prior_is_none():
    assert earnings_spike_ratio((50.0, 60.0)) is None
    assert earnings_spike_ratio((-10.0, -5.0, 100.0)) is None


def _metrics(**overrides) -> StockMetrics:
    base = dict(
        symbol="ABC",
        sector="Công nghệ",
        is_financial=False,
        roe=20.0,
        debt_to_equity=0.5,
        net_profit=1_000_000_000,
        operating_cash_flow=800_000_000,
        growth_rate=15.0,
        adtv=5_000_000_000,
        pe=12.0,
        ocf_history=(700e6, 800e6, 900e6),
        net_profit_history=(900e6, 1000e6, 1100e6),
    )
    base.update(overrides)
    return StockMetrics(**base)


def test_durability_fails_one_off_spike():
    # spike_ratio ≈ 12.7 > 3
    result = evaluate_gates(
        _metrics(net_profit_history=(50e9, 60e9, 700e9), net_profit=700e9)
    )
    assert result.passed is False
    assert "durability" in result.failures


def test_durability_passes_smooth_grower():
    result = evaluate_gates(
        _metrics(
            net_profit_history=(100e9, 120e9, 144e9),
            net_profit=144e9,
            ocf_history=(90e9, 100e9, 120e9),
        )
    )
    assert "durability" not in result.failures
    assert result.passed is True


def test_durability_applies_to_financials():
    # Broker boom year (VIX-like 312 → 966 → 663 → 5410 tỷ) is a spike, not growth.
    result = evaluate_gates(
        _metrics(
            is_financial=True,
            debt_to_equity=10.0,
            operating_cash_flow=None,
            ocf_history=(),
            net_profit_history=(312e9, 966e9, 663e9, 5410e9),
            net_profit=5410e9,
        )
    )
    assert result.failures == ("durability",)


def test_smooth_bank_passes_durability():
    result = evaluate_gates(
        _metrics(
            is_financial=True,
            debt_to_equity=10.0,
            operating_cash_flow=None,
            ocf_history=(),
            net_profit_history=(18155e9, 21054e9, 22951e9, 27383e9),
            net_profit=27383e9,
        )
    )
    assert result.passed is True


def test_normalized_peg_rises_for_spike_name():
    # spike > 2× → pe_used = trailing * (latest/avg3); growth capped at 35
    # prior 50,60 median 55; latest 150 → ratio ≈ 2.73
    # avg3 = 86.67; pe_used = 5 * (150/86.67) ≈ 8.65; growth_used = 35
    # PEG ≈ 0.247 vs trailing 5/35 ≈ 0.143
    spike = _metrics(
        pe=5.0,
        growth_rate=133.0,
        net_profit_history=(50e9, 60e9, 150e9),
        net_profit=150e9,
    )
    clean = _metrics(
        pe=15.0,
        growth_rate=20.0,
        net_profit_history=(100e9, 120e9, 144e9),
        net_profit=144e9,
    )
    assert peg(spike) is not None and peg(spike) > 5.0 / 35.0
    assert peg(clean) == 15.0 / 20.0


def test_peg_caps_growth_at_35():
    m = _metrics(
        pe=14.0,
        growth_rate=133.0,
        net_profit_history=(100e9, 110e9, 120e9),
    )
    assert peg(m) == 14.0 / 35.0


def test_durability_threshold_honoured():
    tight = GateThresholds(durability_spike_max=2.0)
    # ratio ≈ 2.5
    result = evaluate_gates(
        _metrics(net_profit_history=(100e9, 100e9, 250e9), net_profit=250e9),
        thresholds=tight,
    )
    assert "durability" in result.failures
