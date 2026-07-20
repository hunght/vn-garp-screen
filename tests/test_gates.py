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
