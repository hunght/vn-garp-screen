"""Public domain types for the GARP screen.

Seams under test (confirmed):
  1. evaluate_gates — pass/fail + failure reasons
  2. rank_by_peg — PEG ascending, ROE tiebreak
  3. size_positions — equal-weight lots, sector cap
  4. sell_watch — flag holdings that fail gates
"""

from __future__ import annotations

from dataclasses import dataclass

from vn_screen.metrics import earnings_spike_ratio


@dataclass(frozen=True)
class StockMetrics:
    """Fundamentals already fetched — pure numbers for the screen logic."""

    symbol: str
    sector: str
    is_financial: bool
    roe: float | None  # percent, e.g. 18.5
    debt_to_equity: float | None  # ratio, e.g. 0.5 means D/E = 0.5
    net_profit: float | None
    operating_cash_flow: float | None
    growth_rate: float | None  # percent / year, e.g. 12.0
    adtv: float | None  # VND average daily trading value
    pe: float | None = None
    # Yearly statements, oldest → newest. Empty when only a snapshot is known;
    # the gate then falls back to the single-year fields above.
    ocf_history: tuple[float, ...] = ()
    net_profit_history: tuple[float, ...] = ()


@dataclass(frozen=True)
class GateThresholds:
    roe_min: float = 15.0
    debt_to_equity_max: float = 1.0
    growth_min: float = 10.0
    adtv_min: float = 3_000_000_000  # 3 tỷ VND
    # Long-horizon quality: OCF must cover this share of net profit
    ocf_to_profit_min: float = 0.5
    # Stability window: OCF must be positive in each of the last N years
    ocf_stability_years: int = 3
    # One-off / cyclical-peak earnings: fail when latest ÷ median(prior) exceeds this
    durability_spike_max: float = 3.0
    # Ranking: normalize P/E when spike exceeds this; cap growth used in PEG
    peg_normalize_spike: float = 2.0
    peg_growth_cap: float = 35.0


@dataclass(frozen=True)
class GateResult:
    symbol: str
    passed: bool
    failures: tuple[str, ...] = ()


def evaluate_gates(
    metrics: StockMetrics,
    thresholds: GateThresholds | None = None,
) -> GateResult:
    t = thresholds or GateThresholds()
    failures: list[str] = []

    if metrics.roe is None or metrics.roe < t.roe_min:
        failures.append("roe")

    if not metrics.is_financial:
        if metrics.debt_to_equity is None or metrics.debt_to_equity > t.debt_to_equity_max:
            failures.append("debt_to_equity")
        if metrics.net_profit is None or metrics.net_profit <= 0:
            failures.append("net_profit")
        if metrics.ocf_history:
            window = metrics.ocf_history[-t.ocf_stability_years :]
            if len(metrics.ocf_history) < t.ocf_stability_years or any(
                v <= 0 for v in window
            ):
                failures.append("cash_stability")
            profit_window = metrics.net_profit_history[-t.ocf_stability_years :]
            cumulative_profit = sum(profit_window) if profit_window else None
            if (
                cumulative_profit is not None
                and cumulative_profit > 0
                and sum(window) < cumulative_profit * t.ocf_to_profit_min
            ):
                failures.append("cash_conversion")
        else:
            if metrics.operating_cash_flow is None or metrics.operating_cash_flow <= 0:
                failures.append("operating_cash_flow")
            elif (
                metrics.net_profit is not None
                and metrics.net_profit > 0
                and metrics.operating_cash_flow
                < metrics.net_profit * t.ocf_to_profit_min
            ):
                failures.append("cash_conversion")

    # Applies to financials too: broker profits spike with market booms (ADR 0004 amendment).
    spike = earnings_spike_ratio(metrics.net_profit_history)
    if spike is not None and spike > t.durability_spike_max:
        failures.append("durability")

    if metrics.growth_rate is None or metrics.growth_rate < t.growth_min:
        failures.append("growth")

    if metrics.adtv is None or metrics.adtv < t.adtv_min:
        failures.append("liquidity")

    # A missing or zero P/E is a data gap, not a bargain — PEG can't be judged.
    if metrics.pe is None or metrics.pe <= 0:
        failures.append("valuation_data")

    return GateResult(
        symbol=metrics.symbol,
        passed=len(failures) == 0,
        failures=tuple(failures),
    )


def peg(
    metrics: StockMetrics,
    thresholds: GateThresholds | None = None,
) -> float | None:
    t = thresholds or GateThresholds()
    if metrics.pe is None or metrics.growth_rate is None or metrics.growth_rate <= 0:
        return None
    pe_used = metrics.pe
    spike = earnings_spike_ratio(metrics.net_profit_history)
    # When latest earnings look spiked, use P/E on 3-yr avg earnings.
    # Algebra: trailing_pe * (latest / avg3) ≈ price ÷ avg_earnings, assuming
    # roughly constant shares outstanding (heavy dilution would need real EPS avg).
    if spike is not None and spike > t.peg_normalize_spike:
        window = metrics.net_profit_history[-3:]
        if len(window) == 3 and all(v is not None for v in window):
            avg3 = sum(window) / 3.0
            latest = window[-1]
            if avg3 > 0 and latest > 0:
                pe_used = metrics.pe * (latest / avg3)
    growth_used = min(metrics.growth_rate, t.peg_growth_cap)
    if growth_used <= 0:
        return None
    return pe_used / growth_used


def rank_by_peg(stocks: list[StockMetrics]) -> list[StockMetrics]:
    def sort_key(s: StockMetrics) -> tuple:
        p = peg(s)
        roe = s.roe if s.roe is not None else float("-inf")
        if p is None:
            return (1, 0.0, -roe)  # unrankable last; within that, higher ROE first
        return (0, p, -roe)

    return sorted(stocks, key=sort_key)


@dataclass(frozen=True)
class Pick:
    symbol: str
    sector: str
    price: float  # VND per share


@dataclass(frozen=True)
class ExistingPosition:
    """Current holding valued for sector-cap maths."""

    symbol: str
    sector: str
    value: float


@dataclass(frozen=True)
class PositionSize:
    symbol: str
    sector: str
    shares: int
    value: float


def size_positions(
    picks: list[Pick],
    cash: float,
    sector_cap: float = 0.30,
    lot_size: int = 100,
    existing: list[ExistingPosition] | None = None,
) -> list[PositionSize]:
    if not picks:
        return []

    existing = existing or []
    existing_value = sum(e.value for e in existing)
    portfolio_value = existing_value + cash
    sector_budget = portfolio_value * sector_cap

    sector_spent: dict[str, float] = {}
    for e in existing:
        sector_spent[e.sector] = sector_spent.get(e.sector, 0.0) + e.value

    target = cash / len(picks)
    remaining = cash
    result: list[PositionSize] = []

    for pick in picks:
        spent = sector_spent.get(pick.sector, 0.0)
        sector_room = max(0.0, sector_budget - spent)
        budget = min(target, remaining, sector_room)
        lot_value = pick.price * lot_size
        if lot_value <= 0 or budget < lot_value:
            result.append(
                PositionSize(symbol=pick.symbol, sector=pick.sector, shares=0, value=0.0)
            )
            continue
        lots = int(budget // lot_value)
        shares = lots * lot_size
        value = shares * pick.price
        remaining -= value
        sector_spent[pick.sector] = spent + value
        result.append(
            PositionSize(
                symbol=pick.symbol, sector=pick.sector, shares=shares, value=value
            )
        )

    return result


@dataclass(frozen=True)
class Holding:
    symbol: str
    shares: int


@dataclass(frozen=True)
class SellFlag:
    symbol: str
    shares: int
    failures: tuple[str, ...]


def sell_watch(
    holdings: list[Holding],
    gates: dict[str, GateResult],
) -> list[SellFlag]:
    flags: list[SellFlag] = []
    for h in holdings:
        result = gates.get(h.symbol)
        if result is None:
            flags.append(
                SellFlag(symbol=h.symbol, shares=h.shares, failures=("no_data",))
            )
        elif not result.passed:
            flags.append(
                SellFlag(symbol=h.symbol, shares=h.shares, failures=result.failures)
            )
    return flags
