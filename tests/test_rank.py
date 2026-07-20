"""Seam 2: rank_by_peg — lowest PEG first, higher ROE breaks ties."""

from vn_screen.domain import StockMetrics, peg, rank_by_peg


def _stock(symbol: str, pe: float, growth: float, roe: float) -> StockMetrics:
    return StockMetrics(
        symbol=symbol,
        sector="X",
        is_financial=False,
        roe=roe,
        debt_to_equity=0.3,
        net_profit=1e9,
        operating_cash_flow=1e9,
        growth_rate=growth,
        adtv=5e9,
        pe=pe,
    )


def test_peg_is_pe_divided_by_growth_rate():
    # PE 15, growth 15% → PEG 1.0
    assert peg(_stock("A", pe=15.0, growth=15.0, roe=20.0)) == 1.0


def test_rank_orders_by_peg_ascending():
    cheap = _stock("CHEAP", pe=10.0, growth=20.0, roe=15.0)  # PEG 0.5
    dear = _stock("DEAR", pe=20.0, growth=10.0, roe=15.0)  # PEG 2.0
    ranked = rank_by_peg([dear, cheap])
    assert [s.symbol for s in ranked] == ["CHEAP", "DEAR"]


def test_equal_peg_higher_roe_ranks_first():
    low_roe = _stock("LOW", pe=10.0, growth=10.0, roe=16.0)  # PEG 1.0
    high_roe = _stock("HIGH", pe=15.0, growth=15.0, roe=25.0)  # PEG 1.0
    ranked = rank_by_peg([low_roe, high_roe])
    assert [s.symbol for s in ranked] == ["HIGH", "LOW"]


def test_missing_pe_or_non_positive_growth_sorts_last():
    good = _stock("GOOD", pe=10.0, growth=20.0, roe=15.0)
    no_pe = _stock("NOPE", pe=10.0, growth=20.0, roe=15.0)
    no_pe = StockMetrics(
        symbol="NOPE",
        sector="X",
        is_financial=False,
        roe=30.0,
        debt_to_equity=0.3,
        net_profit=1e9,
        operating_cash_flow=1e9,
        growth_rate=20.0,
        adtv=5e9,
        pe=None,
    )
    zero_growth = _stock("FLAT", pe=10.0, growth=0.0, roe=40.0)
    ranked = rank_by_peg([no_pe, zero_growth, good])
    assert ranked[0].symbol == "GOOD"
    assert {s.symbol for s in ranked[1:]} == {"NOPE", "FLAT"}
