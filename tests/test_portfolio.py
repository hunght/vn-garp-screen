"""Portfolio file load/save through the public portfolio interface."""

from pathlib import Path

from vn_screen.domain import Holding
from vn_screen.portfolio import load_portfolio, save_portfolio


def test_missing_portfolio_file_means_empty_holdings(tmp_path: Path):
    assert load_portfolio(tmp_path / "portfolio.json") == []


def test_round_trip_preserves_holdings(tmp_path: Path):
    path = tmp_path / "portfolio.json"
    holdings = [Holding(symbol="FPT", shares=200), Holding(symbol="MWG", shares=100)]
    save_portfolio(path, holdings)
    assert load_portfolio(path) == holdings
