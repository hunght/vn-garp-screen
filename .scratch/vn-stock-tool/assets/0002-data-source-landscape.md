# Research: Vietnamese stock data-source landscape

_Asset for ticket 0002. Compiled 2026-07-19 from web research; endpoints/site
structures drift, so treat specifics as "true as of mid-2026," to re-verify at build._

## Bottom line up front

1. **The core data is available via unofficial JSON APIs — Playwright scraping is
   NOT required for it.** The open-source `vnstock` toolkit already exposes
   historical prices, company fundamentals, full financial statements, ratios
   (P/E, P/B, ROE, EPS), dividends, ownership/officers, corporate events, and a
   **built-in stock screener** — everything a fundamental methodology (T6) needs.
2. There are three tiers of access, trading off convenience vs. stability vs.
   effort. This is now a real decision → surfaced as a new ticket.
3. Persistent Playwright drops from "hard requirement" to "fallback for the few
   things the APIs don't cover" (e.g. some Vietstock ratings, analyst PDFs, richer
   news). The owner's original "must use persistent playwright-cli" assumption
   should be revisited.

## The three access tiers

| Tier | What it is | Auth | Cost | Stability | Best for |
|---|---|---|---|---|---|
| **A. Unofficial JSON APIs** (`vnstock` lib → VCI/Vietcap + TCBS; MSN for FX/crypto; FMarket for funds) | Community Python toolkit wrapping brokers' public web endpoints | Free; optional free registration (guest 20 req/min → registered 60 req/min) | Free | Medium — maintainer chases upstream changes; **explicitly disclaims** completeness ("may be incomplete, discontinuous… not for actual trading") | Fast start, batch fundamentals + screener over the whole universe |
| **B. Official broker APIs** (SSI **FastConnect** Data/Trading; DNSE **EntradeX**; BSC; VPS/HSC/VND "coming") | Vendor-supported REST/streaming | Requires broker account + issued API keys | **Free** — SSI FastConnect (_miễn phí_, register with CCCD at a branch) and DNSE (lifetime-free) both confirmed. Cost is friction (open account + keys), not cash | High — official SLA-ish, sample Python/Node clients | Real-time quotes, and later order execution (out of scope here) |
| **C. Web scraping** (cafef.vn, finance.vietstock.vn, fireant.vn, simplize.vn) | Persistent browser reads the same sites a human sees | Login only for premium tiers | Free / freemium | Low — brittle, breaks on redesigns, ToS-gray | The few fields the APIs lack (Vietstock fundamental *ratings*, analyst reports, news sentiment) |

## Data coverage (what each field lives in)

- **Prices / OHLCV, intraday, indices (VNINDEX/HNX/UPCOM)** — Tier A (vnstock) ✓; Tier B ✓ (real-time).
- **Fundamentals & financial statements** (balance sheet, income, cash flow) — Tier A ✓ (VCI/TCBS); Tier C ✓ (richer presentation on Vietstock/CafeF).
- **Ratios: P/E, P/B, ROE, EPS, margins, debt** — Tier A ✓; Tier C ✓.
- **Dividends, ownership/shareholders, officers, subsidiaries, corporate events** — Tier A ✓.
- **Stock screener** (filter the universe by metric) — Tier A ✓ (vnstock 3.2+, added Mar 2025).
- **Curated fundamental ratings / scores** — Tier C (Vietstock, Simplize) — a differentiator, API-unavailable.
- **News & analyst reports** — Tier C (CafeF news, Vietstock, FireAnt); some via scraping only.

## Risks / caveats

- **Unofficial-API fragility & disclaimer.** vnstock warns data may deviate from
  source and is "not recommended for … financial decision-making." For an
  *advisory, single-user, low-frequency* tool this is acceptable **if** picks are
  sanity-checked — with only ~8–15 names, the owner can cross-check each against
  the broker before buying. Not acceptable for automated trading (out of scope).
- **Terms of service.** Both unofficial APIs and scraping are ToS-gray. Personal,
  low-volume use is low-risk; be a polite client (cache, rate-limit).
- **Drift.** Any Tier A/C path needs occasional maintenance when upstream changes.

## Implications for the map

- **Unblocks T5 (universe) and T6 (methodology)** — both were waiting on this.
  A fundamental methodology is fully feasible; the screener even defines a natural
  candidate universe.
- **Surfaces a new decision: data-access method (Tier A/B/C mix).** Graduated from
  the "runtime architecture" fog into its own ticket.
- **Downgrades the persistent-Playwright assumption** from requirement to fallback.

## Sources

- [vnstock — GitHub (thinh-vu/vnstock)](https://github.com/thinh-vu/vnstock)
- [vnstock — PyPI](https://pypi.org/project/vnstock/) · [vnstock docs](https://docs.vnstock.site/)
- [SSI FastConnect API guide](https://guide.ssi.com.vn/ssi-products) · [SSI FastConnect (EN)](https://www.ssi.com.vn/en/individual-customer/fast-connect-api)
- [AlgoTrade Hub — API in the Vietnam stock market](https://hub.algotrade.vn/knowledge-hub/api-in-vietnam-stock-market/)
- [VietstockFinance](https://finance.vietstock.vn/) · [SanbiVN — multi-source VN data (Vietstock/CafeF/VNDirect/FireAnt)](https://github.com/SanbiVN/StockAndFinacial_VnData_Excel)
