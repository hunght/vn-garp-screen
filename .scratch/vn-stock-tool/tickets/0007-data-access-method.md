---
id: 0007
title: "Choose the data-access method"
labels: [wayfinder:grilling]
status: closed
assignee: hth321
blocked-by: []
---

## Question

How does the tool actually acquire its data? The research (0002) found three tiers:

- **A — unofficial JSON APIs** (`vnstock` → VCI/Vietcap + TCBS): free, fast,
  covers fundamentals + statements + ratios + screener; but self-disclaimed as
  possibly incomplete and can break when upstream changes.
- **B — official broker API** (SSI FastConnect, DNSE EntradeX etc.): **free**
  (confirmed — the cost is friction, opening an account + getting keys, not cash);
  stable, real-time; oriented at trading/real-time more than batch fundamentals.
  Note: the owner will likely open a broker account to *buy* anyway, so if that
  broker is SSI/DNSE, its API comes free as a byproduct.
- **C — Playwright scraping** (cafef / vietstock / fireant / simplize): brittle,
  ToS-gray; the only path for a few fields (Vietstock ratings, analyst reports,
  news) the APIs lack.

Decide the mix — almost certainly A as the backbone, with C as a targeted fallback
and B parked until/unless real-time or execution matters. Also settle: is the
owner's original "persistent Playwright" requirement still wanted, and for what?

Surfaced by 0002; graduated from the runtime-architecture fog. Loosely informs T5
(the screener can seed the universe) and T6 (which data the methodology leans on),
but does not hard-block them.

## Resolution

**Single-backbone, API-first. No scraping in v1's core.**

- **Backbone — Tier A (`vnstock`)**: prices, fundamentals, financial statements,
  ratios (P/E, P/B, ROE, EPS), dividends, ownership, and the screener. One pipe.
- **Tier B (official broker API) — deferred.** No real-time or execution need for a
  long-term monthly-DCA investor, so it earns no place in v1. It's free and arrives
  as a byproduct of opening a broker to buy, so it's zero-penalty to add later if
  execution/real-time ever enters scope.
- **Tier C (Playwright scraping) — deferred, targeted fallback.** Not in the
  backbone. Whether *any* scraping is needed is **contingent on T6 (methodology)**:
  only if the chosen methodology uses scraped-only fields (Vietstock/Simplize
  curated ratings, analyst reports, news sentiment) does a targeted scraper get
  built. Expected to be unnecessary for a purely quantitative fundamental approach.
- **Freshness — end-of-day / daily**, cached locally between runs. No intraday.

**This explicitly overturns the original "the tool must use persistent Playwright"
premise** — Playwright is now a conditional fallback, not a requirement.

**Consequence carried to T6:** the methodology ticket now also decides whether
Playwright is needed at all (via whether it reaches for scraped-only inputs).
