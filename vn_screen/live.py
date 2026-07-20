"""Orchestration: pull listings + fundamentals via an injected market client."""

from __future__ import annotations

from typing import Protocol

from vn_screen.adapt import RawFundamentals, to_stock_metrics
from vn_screen.domain import StockMetrics
from vn_screen.universe import ListingRow, eligible_listings


class MarketClient(Protocol):
    def list_symbols(self) -> list[ListingRow]: ...

    def day_traded_values(self, symbols: list[str]) -> dict[str, float]: ...

    def fetch_fundamentals(self, symbol: str, sector: str) -> RawFundamentals | None: ...

    def latest_price(self, symbol: str) -> float | None: ...


def load_screen_universe(
    client: MarketClient,
    *,
    min_day_value: float = 3_000_000_000,
    limit: int | None = None,
) -> list[StockMetrics]:
    """Eligible HOSE+HNX names with day-value prefilter, then fundamentals."""
    eligible = eligible_listings(client.list_symbols())
    symbols = [r.symbol for r in eligible]
    day_values = client.day_traded_values(symbols)
    liquid = [r for r in eligible if day_values.get(r.symbol, 0.0) >= min_day_value]
    # Most-traded first so --limit smokes the liquid names that matter
    liquid.sort(key=lambda r: day_values.get(r.symbol, 0.0), reverse=True)
    if limit is not None:
        liquid = liquid[:limit]

    out: list[StockMetrics] = []
    for row in liquid:
        raw = client.fetch_fundamentals(row.symbol, row.sector)
        if raw is None:
            continue
        out.append(to_stock_metrics(raw))
    return out


def metrics_for_symbols(client: MarketClient, symbols: list[str]) -> list[StockMetrics]:
    """Fetch fundamentals for specific symbols (e.g. portfolio holdings)."""
    by_symbol = {r.symbol: r for r in eligible_listings(client.list_symbols())}
    out: list[StockMetrics] = []
    for sym in symbols:
        row = by_symbol.get(sym)
        if row is None:
            continue
        raw = client.fetch_fundamentals(row.symbol, row.sector)
        if raw is None:
            continue
        out.append(to_stock_metrics(raw))
    return out
