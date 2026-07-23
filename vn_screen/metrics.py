"""Pure metric helpers used when adapting market data → StockMetrics."""

from __future__ import annotations


def average_daily_value(daily_values: list[float]) -> float | None:
    positive = [v for v in daily_values if v is not None and v > 0]
    if not positive:
        return None
    return sum(positive) / len(positive)


_PRICE_SCALE_THRESHOLD = 1_000


def daily_values_from_ohlcv(rows: list[dict]) -> list[float]:
    """Convert OHLCV rows to VND traded value. close < 1000 ⇒ thousands of VND."""
    values: list[float] = []
    for r in rows:
        close = r.get("close")
        volume = r.get("volume")
        if close is None or volume is None or volume <= 0 or close <= 0:
            continue
        scale = 1000.0 if close < _PRICE_SCALE_THRESHOLD else 1.0
        values.append(float(close) * scale * float(volume))
    return values


def cagr_percent(start: float, end: float, years: float) -> float | None:
    if years is None or years <= 0:
        return None
    if start is None or end is None or start <= 0 or end <= 0:
        return None
    return ((end / start) ** (1 / years) - 1) * 100


def robust_yoy_growth(series: tuple[float, ...] | list[float]) -> float | None:
    """Median of yearly YoY % growth. Skips base-year ≤ 0; needs ≥2 usable YoYs.

    Median resists a single blow-out year better than endpoint CAGR, without the
    one-bad-year kill that min YoY causes on cyclical recoveries.
    """
    yoys: list[float] = []
    for prev, curr in zip(series, series[1:]):
        if prev is None or curr is None or prev <= 0:
            continue
        yoys.append((curr / prev - 1.0) * 100.0)
    if len(yoys) < 2:
        return None
    ordered = sorted(yoys)
    n = len(ordered)
    mid = n // 2
    if n % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2.0


def earnings_spike_ratio(
    net_profit_history: tuple[float, ...] | list[float],
) -> float | None:
    """latest ÷ median(prior years). None when history is too short or prior ≤ 0."""
    if len(net_profit_history) < 3:
        return None
    latest = net_profit_history[-1]
    prior = list(net_profit_history[:-1])
    if latest is None or any(v is None for v in prior):
        return None
    sorted_prior = sorted(prior)
    n = len(sorted_prior)
    mid = n // 2
    if n % 2:
        median = sorted_prior[mid]
    else:
        median = (sorted_prior[mid - 1] + sorted_prior[mid]) / 2.0
    if median <= 0:
        return None
    return latest / median


FINANCIAL_SECTORS = frozenset(
    {"Ngân hàng", "Bảo hiểm", "Chứng khoán", "Tài chính khác"}
)


def is_financial_sector(sector: str) -> bool:
    return sector in FINANCIAL_SECTORS


def debt_ratio_from_vnstock_percent(debt_to_equity_pct: float | None) -> float | None:
    """vnstock ratio field is percent (27.42 → 0.2742)."""
    if debt_to_equity_pct is None:
        return None
    return debt_to_equity_pct / 100.0

