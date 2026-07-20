---
id: 0006
title: "Choose the core methodology for judging a stock"
labels: [wayfinder:grilling]
status: closed
assignee: hth321
blocked-by: [0002, 0001]
---

## Question

What is the philosophy for judging whether a Vietnamese stock is worth buying?
The intellectual heart of the tool. Families to weigh: **value** (cheap +
profitable: low P/E, low P/B, high ROE, low debt), **dividend income**, **growth**
(earnings/revenue momentum), **technical/momentum** (price trend), **quality**, or
a blend. The owner has instincts but not a locked approach (see map: methodology
discovery is part of this effort), so expect this to graduate sub-decisions
(specific metrics, thresholds) into the fog once the philosophy is chosen.

Blocked by T2 (can only screen on obtainable data) and T1 (the methodology must
serve the [[Investor Profile]]). **Both now closed — this ticket is unblocked.**

**Input from T2 (resolved):** fundamentals, full financial statements, ratios
(P/E, P/B, ROE, EPS), dividends, and a screener are all available via free APIs —
so a **fundamental** methodology is fully feasible, not just technical/price-based.
**Input from T1:** aligned high-risk long-term growth ⇒ likely a growth/quality or
value-with-growth tilt, held as a focused ~8–15 name portfolio.
**Input from 0007:** data access is API-only (Tier A) in v1. **This ticket also
decides whether Playwright scraping is needed at all** — only if the methodology
reaches for scraped-only inputs (Vietstock/Simplize ratings, analyst reports, news
sentiment) does a Tier-C scraper get built. A purely quantitative screen needs none.

## Resolution

**GARP, gates-then-rank, human-judged shortlist, sector-diversified.**

- **Engine — Quality-Growth / GARP:** growing + genuinely profitable + reasonably
  priced. Robust in Vietnam because the quality filter screens out the speculative
  junk the profile already excludes, and quality names have cleaner data.
- **Process (option B) — systematic shortlist + human judgment:** the tool screens,
  scores, and ranks the field down to a shortlist (~20–30); the owner applies final
  qualitative judgment before buying the ~8–15 they hold.
- **Structure (option C) — hybrid gates → composite rank:** hard pass/fail *gates*
  on the non-negotiables (genuine profitability/quality, low debt, a liquidity
  floor), then a *composite score* of survivors on **growth + valuation** (GARP/PEG)
  to order the shortlist.
- **Sector cap (option A):** enforce diversification across industries so the
  focused portfolio can't become an accidental all-in on banks/real estate.
- **No Playwright:** qualitative judgment is the human's, so there are no
  scraped-only inputs — Tier C stays unbuilt (confirms 0007).

**Graduated:** the exact numbers (gate thresholds, composite weights, sector-cap
size) are sharply specifiable now → **calibration ticket 0008**. Sell/exit rules
fold into cadence (0004).
