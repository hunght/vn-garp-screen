"""One-off: report gate verdicts for community test-names + flagged names."""

from pathlib import Path

from vn_screen.adapt import to_stock_metrics
from vn_screen.domain import evaluate_gates
from vn_screen.vnstock_client import VnstockClient

CACHE = Path("data/cache")
client = VnstockClient(CACHE)

sectors = {r.symbol: r.sector for r in client.list_symbols()}

for sym in ["VEA", "ACB", "DCM", "SHB"]:
    sector = sectors.get(sym, "?")
    raw = client.fetch_fundamentals(sym, sector)
    if raw is None:
        print(f"{sym:5s} no fundamentals (not in liquid universe or fetch failed)")
        continue
    m = to_stock_metrics(raw)
    r = evaluate_gates(m)
    verdict = "PASS" if r.passed else "fail: " + ", ".join(r.failures)
    print(
        f"{sym:5s} {verdict:45s} roe={m.roe} grw={m.growth_rate and round(m.growth_rate,1)} "
        f"ocf3={tuple(round(v/1e9,1) for v in m.ocf_history[-3:])} "
        f"np3={tuple(round(v/1e9,1) for v in m.net_profit_history[-3:])} "
        f"adtv={(m.adtv or 0)/1e9:.1f}ty price={client.latest_price(sym)}"
    )
