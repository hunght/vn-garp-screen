"""Seam 1: evaluate_gates — pass/fail quality filters with failure reasons."""

from vn_screen.domain import GateResult, GateThresholds, StockMetrics, evaluate_gates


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
    )
    base.update(overrides)
    return StockMetrics(**base)


def test_zero_pe_fails_valuation_data_gate():
    result = evaluate_gates(_metrics(pe=0.0))
    assert result.passed is False
    assert "valuation_data" in result.failures


def test_missing_pe_fails_valuation_data_gate():
    result = evaluate_gates(_metrics(pe=None, is_financial=True))
    assert result.passed is False
    assert "valuation_data" in result.failures


def test_passing_non_financial_clears_all_gates():
    result = evaluate_gates(_metrics())
    assert result == GateResult(symbol="ABC", passed=True, failures=())


def test_roe_below_threshold_fails_roe_gate():
    result = evaluate_gates(_metrics(roe=14.9))
    assert result.passed is False
    assert "roe" in result.failures


def test_debt_above_one_fails_for_non_financial():
    result = evaluate_gates(_metrics(debt_to_equity=1.01))
    assert result.passed is False
    assert "debt_to_equity" in result.failures


def test_financial_exempt_from_debt_and_cash_flow_gates():
    result = evaluate_gates(
        _metrics(
            is_financial=True,
            debt_to_equity=10.0,
            operating_cash_flow=-1,
            net_profit=-1,  # real-earnings gate is non-financial only
        )
    )
    assert result.passed is True
    assert result.failures == ()


def test_negative_net_profit_fails_earnings_gate():
    result = evaluate_gates(_metrics(net_profit=-1))
    assert result.passed is False
    assert "net_profit" in result.failures


def test_negative_ocf_fails_for_non_financial():
    result = evaluate_gates(_metrics(operating_cash_flow=-1))
    assert result.passed is False
    assert "operating_cash_flow" in result.failures


def test_weak_cash_conversion_fails_for_non_financial():
    """Long-horizon screen: OCF should cover a meaningful share of reported profit."""
    result = evaluate_gates(
        _metrics(net_profit=1_000_000_000, operating_cash_flow=400_000_000)
    )
    assert result.passed is False
    assert "cash_conversion" in result.failures


def test_cash_conversion_at_threshold_passes():
    result = evaluate_gates(
        _metrics(net_profit=1_000_000_000, operating_cash_flow=500_000_000)
    )
    assert result.passed is True


def test_financial_exempt_from_cash_conversion_gate():
    result = evaluate_gates(
        _metrics(
            is_financial=True,
            debt_to_equity=10.0,
            net_profit=1_000_000_000,
            operating_cash_flow=100_000_000,
        )
    )
    assert result.passed is True


def test_three_positive_ocf_years_with_good_conversion_passes():
    result = evaluate_gates(
        _metrics(
            ocf_history=(700e6, 800e6, 900e6),
            net_profit_history=(900e6, 1000e6, 1100e6),
        )
    )
    assert result.passed is True


def test_negative_ocf_year_in_last_three_fails_stability():
    result = evaluate_gates(
        _metrics(
            ocf_history=(700e6, -100e6, 900e6),
            net_profit_history=(900e6, 1000e6, 1100e6),
        )
    )
    assert result.passed is False
    assert "cash_stability" in result.failures


def test_short_history_fails_stability():
    """< 3 years of statements: too young to judge for a 10-year hold."""
    result = evaluate_gates(
        _metrics(ocf_history=(800e6, 900e6), net_profit_history=(1e9, 1.1e9))
    )
    assert result.passed is False
    assert "cash_stability" in result.failures


def test_cumulative_conversion_below_half_fails():
    result = evaluate_gates(
        _metrics(
            ocf_history=(100e6, 200e6, 300e6),  # sums to 600e6
            net_profit_history=(1e9, 1e9, 1e9),  # sums to 3e9; 20% conversion
        )
    )
    assert result.passed is False
    assert "cash_conversion" in result.failures


def test_older_negative_years_outside_window_are_ignored():
    result = evaluate_gates(
        _metrics(
            ocf_history=(-5e9, 700e6, 800e6, 900e6),
            net_profit_history=(1e9, 900e6, 1000e6, 1100e6),
        )
    )
    assert result.passed is True


def test_financial_exempt_from_stability_gate():
    result = evaluate_gates(
        _metrics(
            is_financial=True,
            debt_to_equity=10.0,
            ocf_history=(-1e9, -1e9),
            net_profit_history=(1e9, 1e9),
        )
    )
    assert result.passed is True


def test_growth_below_threshold_fails():
    result = evaluate_gates(_metrics(growth_rate=9.9))
    assert result.passed is False
    assert "growth" in result.failures


def test_liquidity_below_threshold_fails():
    result = evaluate_gates(_metrics(adtv=2_999_999_999))
    assert result.passed is False
    assert "liquidity" in result.failures


def test_missing_roe_fails_roe_gate():
    result = evaluate_gates(_metrics(roe=None))
    assert result.passed is False
    assert "roe" in result.failures


def test_multiple_failures_are_all_reported():
    result = evaluate_gates(_metrics(roe=10.0, growth_rate=5.0, adtv=1))
    assert result.passed is False
    assert set(result.failures) == {"roe", "growth", "liquidity"}


def test_custom_thresholds_are_honoured():
    tight = GateThresholds(roe_min=25.0)
    result = evaluate_gates(_metrics(roe=20.0), thresholds=tight)
    assert result.passed is False
    assert "roe" in result.failures
