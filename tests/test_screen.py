"""End-to-end screen behaviour through build_shortlist."""

from vn_screen.domain import StockMetrics
from vn_screen.screen import build_shortlist


def _m(symbol: str, *, roe: float, growth: float, pe: float, pass_all: bool = True):
    return StockMetrics(
        symbol=symbol,
        sector="Tech" if symbol != "BANK" else "Ngân hàng",
        is_financial=symbol == "BANK",
        roe=roe if pass_all else 5.0,
        debt_to_equity=0.4,
        net_profit=1e9,
        operating_cash_flow=1e9,
        growth_rate=growth,
        adtv=5e9,
        pe=pe,
    )


def test_shortlist_includes_only_gate_passers_ranked_by_peg():
    universe = [
        _m("DEAR", roe=20.0, growth=10.0, pe=20.0),  # PEG 2.0
        _m("FAIL", roe=20.0, growth=15.0, pe=10.0, pass_all=False),
        _m("CHEAP", roe=18.0, growth=20.0, pe=10.0),  # PEG 0.5
    ]
    shortlist, gates = build_shortlist(universe)
    assert [e.symbol for e in shortlist] == ["CHEAP", "DEAR"]
    assert gates["FAIL"].passed is False
    assert shortlist[0].rank == 1
    assert shortlist[0].peg == 0.5
