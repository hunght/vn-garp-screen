"""Adapt raw market fundamentals into domain StockMetrics."""

from __future__ import annotations

from dataclasses import dataclass

from vn_screen.domain import StockMetrics
from vn_screen.metrics import (
    cagr_percent,
    debt_ratio_from_vnstock_percent,
    is_financial_sector,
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


def to_stock_metrics(raw: RawFundamentals) -> StockMetrics:
    rev = cagr_percent(raw.revenue_start, raw.revenue_end, raw.revenue_years)
    eps = cagr_percent(raw.eps_start, raw.eps_end, raw.eps_years)
    growth_candidates = [g for g in (rev, eps) if g is not None]
    growth = max(growth_candidates) if growth_candidates else None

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
