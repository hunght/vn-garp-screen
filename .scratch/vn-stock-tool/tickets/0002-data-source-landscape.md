---
id: 0002
title: "Research the Vietnamese stock data-source landscape"
labels: [wayfinder:research]
status: closed
assignee: hth321
blocked-by: []
---

## Question

What Vietnamese stock data is realistically obtainable via a persistent Playwright
browser session, and from where? Survey the likely sources (cafef.vn,
vietstock.vn, fireant.vn, simplize.vn, and broker portals TCBS / SSI / VNDirect /
DNSE), and for each capture: which fields are available (prices, fundamentals —
P/E, P/B, ROE, EPS, debt, dividends —, financial statements, news, ownership),
historical depth, refresh frequency, whether login is required, and how brittle
the scraping is likely to be.

AFK research. Produce a Markdown summary as a linked asset. Unblocks T5 (universe)
and T6 (methodology) — you can only screen on data you can actually get.

## Resolution

Summary asset: [assets/0002-data-source-landscape.md](../assets/0002-data-source-landscape.md).

Key findings:
- **Core data is obtainable via unofficial JSON APIs (`vnstock` → VCI/Vietcap +
  TCBS)** — prices, fundamentals, full financial statements, ratios (P/E, P/B, ROE,
  EPS), dividends, ownership, and a built-in **screener**. A fundamental
  methodology (T6) is fully feasible.
- Three access tiers exist: **A** unofficial APIs (free, convenient, fragile,
  self-disclaimed), **B** official broker APIs (SSI FastConnect etc.; account +
  keys; stable; real-time/trading-oriented), **C** scraping (cafef/vietstock/
  fireant/simplize; brittle; needed only for ratings/analyst/news the APIs lack).
- **Persistent Playwright drops from hard requirement to fallback.** This overturns
  the original assumption and is now a decision — see new ticket **0007**.
- Unblocks T5 and T6.
