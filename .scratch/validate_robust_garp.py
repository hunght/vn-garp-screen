"""Validate ADR 0004 thresholds against cached fundamentals (no day-board)."""

from __future__ import annotations

from pathlib import Path

from vn_screen.adapt import to_stock_metrics
from vn_screen.domain import GateThresholds, evaluate_gates, peg
from vn_screen.metrics import earnings_spike_ratio
from vn_screen.profile import load_profile
from vn_screen.screen import build_shortlist
from vn_screen.vnstock_client import VnstockClient

CACHE = Path("data/cache")
PRIOR = ["HHS", "VCG", "HAH", "BMP", "SCS", "MWG", "GAS"]


def main() -> None:
    client = VnstockClient(CACHE, sleep_s=0.0)
    profile = load_profile(Path("data/profile.json"))
    banned = {s.upper() for s in profile.ethical_exclusions}

    syms = sorted({p.name[len("income_") : -4] for p in CACHE.glob("income_*.pkl")})
    print(f"Cached income symbols: {len(syms)}")

    try:
        sectors = {r.symbol: r.sector for r in client.list_symbols()}
    except Exception as e:
        print("list_symbols failed:", e)
        sectors = {}

    universe = []
    raw_by_sym = {}
    for sym in syms:
        if sym.upper() in banned:
            continue
        sector = sectors.get(sym, "")
        raw = client.fetch_fundamentals(sym, sector)
        if raw is None:
            continue
        raw_by_sym[sym] = raw
        m = to_stock_metrics(raw)
        if m.adtv is None or m.adtv < 3e9:
            continue
        universe.append(m)

    print(f"After ADTV≥3tỷ filter: {len(universe)}")

    t = GateThresholds()
    shortlist, gates = build_shortlist(universe, thresholds=t)

    print("\n=== Durability fails (spike > 3×) ===")
    fails = []
    for m in universe:
        g = gates[m.symbol]
        if "durability" in g.failures:
            spike = earnings_spike_ratio(m.net_profit_history)
            fails.append((m, spike, g.failures))
    for m, spike, fl in sorted(fails, key=lambda x: -(x[1] or 0)):
        np3 = tuple(round(v / 1e9, 1) for v in m.net_profit_history[-4:])
        other = ",".join(f for f in fl if f != "durability") or "—"
        print(f"  {m.symbol:5s} spike={spike:6.2f}×  np={np3}  also={other}")
    if not fails:
        print("(none)")

    print("\n=== Normalized P/E band (2× < spike ≤ 3×) ===")
    any_norm = False
    for m in sorted(
        universe, key=lambda x: -(earnings_spike_ratio(x.net_profit_history) or 0)
    ):
        spike = earnings_spike_ratio(m.net_profit_history)
        if spike is None or not (2.0 < spike <= 3.0):
            continue
        any_norm = True
        old = (
            m.pe / min(m.growth_rate, 35.0)
            if m.pe and m.growth_rate and m.growth_rate > 0
            else None
        )
        new = peg(m, t)
        on = (
            "PASS"
            if gates[m.symbol].passed
            else "fail:" + ",".join(gates[m.symbol].failures)
        )
        print(
            f"  {m.symbol:5s} spike={spike:5.2f}× PEG {old and round(old, 2)} → "
            f"{new and round(new, 2)} grw={m.growth_rate and round(m.growth_rate, 1)} [{on}]"
        )
    if not any_norm:
        print("(none)")

    print("\n=== HHS ===")
    hhs = next((m for m in universe if m.symbol == "HHS"), None)
    raw_hhs = raw_by_sym.get("HHS")
    if hhs is None and raw_hhs is None:
        raw_hhs = client.fetch_fundamentals("HHS", sectors.get("HHS", ""))
        if raw_hhs:
            hhs = to_stock_metrics(raw_hhs)
            print("  (fetched outside ADTV filter)")
    if hhs:
        spike = earnings_spike_ratio(hhs.net_profit_history)
        g = evaluate_gates(hhs, t)
        print(f"  spike={spike and round(spike, 2)}")
        print(f"  robust_grw={hhs.growth_rate and round(hhs.growth_rate, 1)}")
        print(f"  pe={hhs.pe} peg_new={peg(hhs) and round(peg(hhs), 3)}")
        print(f"  np={tuple(round(v / 1e9, 1) for v in hhs.net_profit_history)}")
        if raw_hhs:
            print(f"  eps={tuple(round(v, 1) for v in raw_hhs.eps_history)}")
        print(f"  gates={'PASS' if g.passed else 'fail: ' + ', '.join(g.failures)}")
        print(f"  adtv={(hhs.adtv or 0) / 1e9:.1f} tỷ")
    else:
        print("  not found")

    after = [e.symbol for e in shortlist]
    print("\n=== Shortlist before → after ===")
    print(f"  before: {PRIOR}")
    print(f"  after ({len(after)}): {after}")
    print(f"  dropped: {[s for s in PRIOR if s not in after] or '—'}")
    print(f"  added:   {[s for s in after if s not in PRIOR] or '—'}")

    print("\n=== Shortlist detail ===")
    print(f"{'Rk':>3} {'Sym':<6} {'ROE':>6} {'Grw':>6} {'PE':>6} {'PEG':>6} {'spike':>6}")
    for e in shortlist:
        m = next(x for x in universe if x.symbol == e.symbol)
        spike = earnings_spike_ratio(m.net_profit_history) or 0.0
        print(
            f"{e.rank:>3} {e.symbol:<6} {e.roe or 0:6.1f} {e.growth_rate or 0:6.1f} "
            f"{e.pe or 0:6.1f} {e.peg or 0:6.2f} {spike:6.2f}"
        )

    n_pass = sum(1 for g in gates.values() if g.passed)
    print(f"\nPass rate: {n_pass}/{len(universe)} ({100 * n_pass / max(len(universe), 1):.1f}%)")

    print("\n=== Prior shortlist fate ===")
    for sym in PRIOR:
        m = next((x for x in universe if x.symbol == sym), None)
        if m is None:
            raw = client.fetch_fundamentals(sym, sectors.get(sym, ""))
            m = to_stock_metrics(raw) if raw else None
        if m is None:
            print(f"  {sym}: no data")
            continue
        g = evaluate_gates(m, t)
        spike = earnings_spike_ratio(m.net_profit_history)
        verdict = "PASS" if g.passed else ",".join(g.failures)
        print(
            f"  {sym}: spike={spike and round(spike, 2)} "
            f"grw={m.growth_rate and round(m.growth_rate, 1)} "
            f"peg={peg(m) and round(peg(m), 2)} → {verdict}"
        )


if __name__ == "__main__":
    main()
