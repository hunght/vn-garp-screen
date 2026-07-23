"""Adapt raw market fundamentals into domain StockMetrics."""

from __future__ import annotations

from dataclasses import dataclass

from vn_screen.domain import StockMetrics
from vn_screen.metrics import (
    debt_ratio_from_vnstock_percent,
    is_financial_sector,
    robust_yoy_growth,
)


@dataclass(frozen=True)
class RawFundamentals:
    symbol: str
    sector: str
    roe: float | None
    debt_to_equity_pct: float | None  # vnstock percent form
    net_profit: float | None
    operating_cash_flow: float | None
    revenue_start: float | None
    revenue_end: float | None
    revenue_years: float
    eps_start: float | None
    eps_end: float | None
    eps_years: float
    pe: float | None
    adtv: float | None
    ocf_history: tuple[float, ...] = ()
    net_profit_history: tuple[float, ...] = ()
    eps_history: tuple[float, ...] = ()
    revenue_history: tuple[float, ...] = ()


def to_stock_metrics(raw: RawFundamentals) -> StockMetrics:
    # Prefer EPS YoY; fall back to net-profit then revenue. Median YoY resists spikes.
    growth = None
    for series in (raw.eps_history, raw.net_profit_history, raw.revenue_history):
        growth = robust_yoy_growth(series)
        if growth is not None:
            break

    return StockMetrics(
        symbol=raw.symbol,
        sector=raw.sector,
        is_financial=is_financial_sector(raw.sector),
        roe=raw.roe,
        debt_to_equity=debt_ratio_from_vnstock_percent(raw.debt_to_equity_pct),
        net_profit=raw.net_profit,
        operating_cash_flow=raw.operating_cash_flow,
        growth_rate=growth,
        adtv=raw.adtv,
        pe=raw.pe,
        ocf_history=raw.ocf_history,
        net_profit_history=raw.net_profit_history,
    )
