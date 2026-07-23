# Handoff — implement ADR 0004 (robust GARP ranking)

**Status: DONE (2026-07-23).** Design locked and implemented. Thresholds locked in
SPEC §5 after a cached-universe validation run.

Goal: stop the PEG ranking from putting one-off-spike and cyclical-peak names at the
top (the HHS PEG 0.01 bug). Full rationale in [ADR 0004](adr/0004-robust-garp-ranking.md).

## What shipped

1. **Data** — `eps_history` / `revenue_history` via `_yearly_series` in
   `vnstock_client.py`; `RawFundamentals` + `to_stock_metrics` consume them.
2. **Robust growth** — `metrics.robust_yoy_growth` = **median** of yearly YoY
   (EPS → net-profit → revenue fallback). Min YoY emptied the field; median kept.
3. **Spike detection** — `metrics.earnings_spike_ratio` =
   `latest / median(prior)`; None when <3 yrs or prior median ≤ 0.
4. **Durability gate** — non-financials fail `"durability"` when spike > **3×**.
5. **Normalized PEG** — spike > **2×** → `pe_used = trailing_pe * (latest/avg3)`;
   `growth_used = min(growth, 35)`; `PEG = pe_used / growth_used`.
6. **Tests** — `tests/test_robust_garp.py` + updated adapt/live fixtures; 92 pass.
7. **Validation script** — `.scratch/validate_robust_garp.py` (cache-only).

## Validation result (cached liquid universe, 139 names)

| Check | Result |
|---|---|
| Pass rate | **19/139** (~13.7%) — workable, matches prior calibration size |
| HHS | spike **10.0×**, robust grw 50.8% → **fail durability** (off shortlist) |
| VCG | spike **4.2×** → **fail durability** |
| Prior shortlist kept | HAH, BMP, MWG still pass (trailing P/E) |
| Prior shortlist dropped | HHS, VCG (durability); SCS (growth 8.6%<10%); GAS (neg. growth) |
| Normalized band | e.g. LPB 2.05× PEG 0.46→0.59; VGS 2.17× 0.20→0.33 |
| Thresholds locked | **2×** normalize / **3×** durability / **35%** cap / **median** YoY |

## Optional follow-ups (not blocking)

- Flag `PEG < ~0.2` as "too good to be true → manual review".
- Zero/`None` P/E names (VCK/VPX/TCX showed PE=0 → PEG=0) — data-quality gate.
- Re-run against a fresh `--live` day-board when market is open (this validation used
  ADTV-from-history because the cached price board had zero day values).

Provenance: r/vozforums thread `1v25gbi` (RideWorldly7805 + the owner's HHS doubt).
