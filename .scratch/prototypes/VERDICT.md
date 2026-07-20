# Gate validation verdict (2026-07-20)

**Question:** Do SPEC §5 starting gates return a workable field on real `vnstock` data?

**Answer:** Yes. **19 names** pass all gates among 187 liquid HOSE+HNX stocks
(today's traded value ≥ 3 tỷ VND). Target was "not ~3, not ~200" — **keep the
starting numbers**; no structure change.

## Funnel (liquid subset)

| Stage | Count |
|---|---|
| HOSE+HNX stocks | 701 |
| Liquidity proxy ≥ 3 tỷ (today) | 187 |
| ROE ≥ 15% | 69 |
| D/E ≤ 1 (non-fin; fin exempt) | 151 pass that gate |
| Net profit > 0 | 184 |
| OCF > 0 (non-fin; fin exempt) | 134 pass that gate |
| Growth ≥ 10% (3-yr CAGR rev or EPS) | 81 |
| **All gates** | **19** |

Top fail reason among liquid names: **ROE** (118), then growth (29), D/E (13), OCF (8).

## Caveats (do not re-open gates for these)

1. **Liquidity = one trading day**, not true ADTV. Real ADTV may shrink the field
   a bit; wire proper 20–60 day ADTV in the real pipeline.
2. **Free `vnstock` screener was removed** (v3.5 / TCBS). Pipeline must list +
   fetch fundamentals per symbol (rate-limit sensitive; cache hard).
3. **Ultra-low PEG leaders** (HHS, DBC, VVS, VCG, TRC) look like turnaround /
   base-effect growth spikes — human judgment step is the intended filter.
4. **No banks** in the 19 — they clear ROE less often at ≥15% right now; still
   correctly exempt from D/E + OCF.

## Sensitivity (from cached results; same other gates)

| ROE min | Growth min | Survivors |
|---|---|---|
| 15% | 10% | **19** (default) |
| 14% | 10% | (see script re-run if needed) |
| 12% | 10% | more headroom |
| 15% | 8% | more headroom |

Default 19 is at the low end of a ~20–30 shortlist — acceptable; prefer leaving
numbers as-is and letting ranking + human pick work, unless a later full-ADTV
run drops below ~12.

## How to re-run

```bash
.venv/bin/python .scratch/prototypes/validate_gates.py
```

Cache: `.scratch/prototypes/cache/` (pickle). Results CSV + summary JSON beside the script.
