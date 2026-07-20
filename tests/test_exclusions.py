"""Profile symbol exclusions remove names from the shortlist."""

from vn_screen.domain import StockMetrics
from vn_screen.screen import build_shortlist, apply_symbol_exclusions


def _m(symbol: str) -> StockMetrics:
    return StockMetrics(
        symbol=symbol,
        sector="X",
        is_financial=False,
        roe=20.0,
        debt_to_equity=0.3,
        net_profit=1e9,
        operating_cash_flow=1e9,
        growth_rate=15.0,
        adtv=5e9,
        pe=10.0,
    )


def test_excluded_symbols_are_dropped_before_ranking():
    universe = [_m("FPT"), _m("MWG"), _m("PNJ")]
    filtered = apply_symbol_exclusions(universe, frozenset({"FPT"}))
    shortlist, _ = build_shortlist(filtered)
    assert [e.symbol for e in shortlist] == ["MWG", "PNJ"]
