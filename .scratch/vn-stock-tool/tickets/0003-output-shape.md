---
id: 0003
title: "Decide the output shape of a tool run"
labels: [wayfinder:grilling]
status: closed
assignee: hth321
blocked-by: []
---

## Question

What does one run of the tool hand the owner? Options span a spectrum:

- a **shortlist** of tickers to research further (names only, ranked or not),
- a **ranked buy-list** with a suggested size/weight per name,
- a **full model portfolio** (target allocation across names, cash included).

Also: how many names, and how much rationale rides along with each? The answer
determines whether a position-sizing / allocation decision exists at all (it
graduates from here into the fog otherwise).

## Resolution

**Option B — ranked shortlist + rationale, then suggested lot-rounded sizing.**

Each run produces:
1. A **ranked shortlist** (~20–30 gate-passing names), each carrying its
   **rationale** — composite rank/score, growth, ROE, PEG/valuation, sector tag,
   liquidity, gate-pass status. _(Resolves the per-pick-rationale fog.)_
2. After the owner selects their ~8–15, a **suggested position size** per name:
   splits available cash, **equal-weight by default**, rounded to whole HOSE lots,
   respecting the sector cap. _(Resolves the position-sizing fog.)_

Machine does the arithmetic; human keeps name selection.

**Graduated / handed off:**
- Sizing method (equal-weight vs. rank-tilt) → a knob in calibration **0008**.
- On recurring runs, sizing needs **current holdings** as input → handed to
  cadence **0004**; the "existing holdings as an input" fog now hangs there.
