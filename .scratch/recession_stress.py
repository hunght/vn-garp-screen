"""How fast does the shortlist empty in a recession?

Simulates a downturn by appending N recession years to each company's history
(earnings/OCF/ROE haircut h per year), then re-runs the real gates. No new
thresholds are invented - this only measures the fragility of the current ones.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

from vn_screen.adapt import to_stock_metrics
from vn_screen.domain import GateThresholds, evaluate_gates
from vn_screen.profile import load_profile
from vn_screen.vnstock_client import VnstockClient

CACHE = Path("data/cache")


def haircut(raw, h: float, years: int):
    """Append `years` recession years, each `h` below the previous."""

    def extend(series):
        if not series:
            return series
        out = list(series)
        for _ in range(years):
            out.append(out[-1] * (1 - h))
        return tuple(out)

    factor = (1 - h) ** years
    return dataclasses.replace(
        raw,
        eps_history=extend(raw.eps_history),
        net_profit_history=extend(raw.net_profit_history),
        revenue_history=extend(raw.revenue_history),
        ocf_history=extend(raw.ocf_history),
        roe=None if raw.roe is None else raw.roe * factor,
        net_profit=None if raw.net_profit is None else raw.net_profit * factor,
        operating_cash_flow=(
            None
            if raw.operating_cash_flow is None
            else raw.operating_cash_flow * factor
        ),
    )


def main() -> None:
    client = VnstockClient(CACHE, sleep_s=0.0)
    profile = load_profile(Path("data/profile.json"))
    banned = {s.upper() for s in profile.ethical_exclusions}
    syms = sorted({p.name[len("income_") : -4] for p in CACHE.glob("income_*.pkl")})

    try:
        sectors = {r.symbol: r.sector for r in client.list_symbols()}
    except Exception:
        sectors = {}

    raws = []
    for sym in syms:
        if sym.upper() in banned:
            continue
        raw = client.fetch_fundamentals(sym, sectors.get(sym, ""))
        if raw is None:
            continue
        m = to_stock_metrics(raw)
        if m.adtv is None or m.adtv < 3e9:
            continue
        raws.append(raw)

    t = GateThresholds()
    print(f"Universe (ADTV>=3ty): {len(raws)}\n")
    print(f"{'scenario':<26}{'pass':>6}{'growth fail':>13}{'roe fail':>10}"
          f"{'cash fail':>11}")

    for years in (1, 2):
        for h in (0.0, 0.15, 0.30, 0.45):
            if h == 0.0 and years == 2:
                continue
            passed = growth_f = roe_f = cash_f = 0
            for raw in raws:
                m = to_stock_metrics(haircut(raw, h, years) if h else raw)
                g = evaluate_gates(m, t)
                if g.passed:
                    passed += 1
                if "growth" in g.failures:
                    growth_f += 1
                if "roe" in g.failures:
                    roe_f += 1
                if {"cash_stability", "cash_conversion", "real_earnings"} & set(
                    g.failures
                ):
                    cash_f += 1
            label = "base (today)" if h == 0 else f"-{int(h * 100)}%/yr x {years}yr"
            print(f"{label:<26}{passed:>6}{growth_f:>13}{roe_f:>10}{cash_f:>11}")


if __name__ == "__main__":
    main()
