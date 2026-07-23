"""Seam: load_screen_universe through an injected MarketClient (no network)."""

from vn_screen.adapt import RawFundamentals
from vn_screen.live import load_screen_universe
from vn_screen.universe import ListingRow


class FakeClient:
    def __init__(self):
        self.listed = [
            ListingRow("FPT", "HOSE", "stock", "Công nghệ và thông tin"),
            ListingRow("UP1", "UPCOM", "stock", "Xây dựng"),
            ListingRow("ILLIQ", "HOSE", "stock", "Bán lẻ"),
            ListingRow("MWG", "HOSE", "stock", "Bán lẻ"),
        ]
        self.day_values = {"FPT": 50e9, "ILLIQ": 1e8, "MWG": 40e9, "UP1": 99e9}
        self.fundamentals = {
            "FPT": RawFundamentals(
                symbol="FPT",
                sector="Công nghệ và thông tin",
                roe=27.0,
                debt_to_equity_pct=48.0,
                net_profit=1e12,
                operating_cash_flow=1e12,
                revenue_start=100.0,
                revenue_end=150.0,
                revenue_years=3,
                eps_start=1000.0,
                eps_end=1600.0,
                eps_years=3,
                pe=15.9,
                adtv=50e9,
                eps_history=(1000.0, 1200.0, 1440.0),
                net_profit_history=(0.8e12, 0.9e12, 1e12),
                ocf_history=(0.8e12, 0.9e12, 1e12),
            ),
            "MWG": RawFundamentals(
                symbol="MWG",
                sector="Bán lẻ",
                roe=23.0,
                debt_to_equity_pct=90.0,
                net_profit=1e12,
                operating_cash_flow=1e12,
                revenue_start=100.0,
                revenue_end=180.0,
                revenue_years=3,
                eps_start=1000.0,
                eps_end=1900.0,
                eps_years=3,
                pe=18.5,
                adtv=40e9,
                eps_history=(1000.0, 1300.0, 1690.0),
                net_profit_history=(0.7e12, 0.85e12, 1e12),
                ocf_history=(0.7e12, 0.85e12, 1e12),
            ),
        }

    def list_symbols(self):
        return list(self.listed)

    def day_traded_values(self, symbols):
        return {s: self.day_values.get(s, 0.0) for s in symbols}

    def fetch_fundamentals(self, symbol, sector):
        return self.fundamentals.get(symbol)

    def latest_price(self, symbol):
        return {"FPT": 67000, "MWG": 75000}.get(symbol)


def test_load_universe_drops_upcom_and_illiquid_then_maps_metrics():
    metrics = load_screen_universe(FakeClient(), min_day_value=3e9)
    symbols = [m.symbol for m in metrics]
    assert symbols == ["FPT", "MWG"]
    assert metrics[0].debt_to_equity == 0.48
    assert metrics[0].is_financial is False


def test_limit_keeps_most_traded_names_first():
    client = FakeClient()
    # MWG 40e9, FPT 50e9 — limit 1 should keep FPT
    metrics = load_screen_universe(client, min_day_value=3e9, limit=1)
    assert [m.symbol for m in metrics] == ["FPT"]


def test_metrics_for_symbols_fetches_requested_only():
    from vn_screen.live import metrics_for_symbols

    metrics = metrics_for_symbols(FakeClient(), ["MWG", "UP1", "NOSUCH"])
    assert [m.symbol for m in metrics] == ["MWG"]
