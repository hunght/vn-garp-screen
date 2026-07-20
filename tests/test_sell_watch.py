"""Seam 4: sell_watch — flag holdings that no longer pass gates."""

from vn_screen.domain import GateResult, Holding, SellFlag, sell_watch


def test_holding_that_still_passes_is_not_flagged():
    holdings = [Holding(symbol="FPT", shares=100)]
    gates = {"FPT": GateResult(symbol="FPT", passed=True, failures=())}
    assert sell_watch(holdings, gates) == []


def test_holding_that_fails_gates_is_flagged_with_reasons():
    holdings = [Holding(symbol="ABC", shares=200)]
    gates = {
        "ABC": GateResult(symbol="ABC", passed=False, failures=("roe", "growth")),
    }
    flags = sell_watch(holdings, gates)
    assert flags == [
        SellFlag(symbol="ABC", shares=200, failures=("roe", "growth")),
    ]


def test_only_failing_holdings_are_flagged():
    holdings = [
        Holding(symbol="OK", shares=100),
        Holding(symbol="BAD", shares=300),
    ]
    gates = {
        "OK": GateResult(symbol="OK", passed=True, failures=()),
        "BAD": GateResult(symbol="BAD", passed=False, failures=("liquidity",)),
    }
    flags = sell_watch(holdings, gates)
    assert [f.symbol for f in flags] == ["BAD"]


def test_holding_with_missing_gate_result_is_flagged_unknown():
    holdings = [Holding(symbol="XYZ", shares=100)]
    flags = sell_watch(holdings, gates={})
    assert flags == [
        SellFlag(symbol="XYZ", shares=100, failures=("no_data",)),
    ]
