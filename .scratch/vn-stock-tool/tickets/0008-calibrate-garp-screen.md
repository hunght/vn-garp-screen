---
id: 0008
title: "Calibrate the GARP screen — thresholds, weights, sector cap"
labels: [wayfinder:grilling]
status: closed
assignee: hth321
blocked-by: [0006]
---

## Question

Set the concrete numbers for the methodology structure locked in 0006:

- **Gate thresholds** (pass/fail): minimum ROE, maximum debt/leverage (e.g. D/E),
  a liquidity floor (min average daily trading value and/or market cap), and any
  profitability/cash-flow integrity gate (e.g. positive operating cash flow).
- **Composite weights**: which growth metrics and which valuation metrics feed the
  rank, and how they are weighted (growth vs. valuation tilt).
- **Sector cap size**: max names and/or max % weight per industry.

Blocked by 0006 (needs the structure first). Likely wants a quick look at real VN
data — how many names survive a given gate set — so it may spin off a small data
exploration; thresholds that leave too few or too many survivors are miscalibrated.

**Input from 0005 (resolved):** the pool is HOSE + HNX minus UPCoM, so the liquidity
floor is calibrated within that set (it sets the boundary between "broad HOSE+HNX"
and the actual screened universe).

## Resolution

**Starting calibration — validate against real `vnstock` data at build time.** All
numbers are defaults, chosen against mid-2026 market context (VN-Index P/E ~15,
earnings growth ~15%, 70%+ of names under 10× P/E, trading very concentrated).

- **Banks/financials (Q1 → C):** included, but **exempt from the D/E and cash-flow
  gates**; judged on ROE + growth + valuation like everyone else. Bank-specific
  quality metrics (NPL, capital adequacy) = later enhancement.
- **Gates (Q2):**
  - ROE ≥ **15%** — all names (incl. banks)
  - Debt/Equity ≤ **1** — non-financials
  - positive net profit **and** positive operating cash flow — non-financials
  - revenue or EPS growth ≥ **~10%/yr** (3-yr avg) — all
  - liquidity ≥ **~3 tỷ VND/day** average trading value — all
- **Ranking (Q3):** **PEG ascending** (lowest = best growth-for-price), ROE as
  tiebreak.
- **Sector cap (Q4):** ≤ **30%** of the portfolio per sector (≈ max 3 of ~10 names).
- **Sizing method (from 0003):** equal-weight default; rank-tilt a later option.

Validation target at build: a screen that returns a *workable* field (not 3 names,
not 200) — tune the numbers, not the structure, to hit that.
