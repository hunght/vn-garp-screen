# Vietnamese Stock Decision-Support Tool — Specification

_A single-user tool that recommends which Vietnamese stocks its owner should buy,
steered by a profile of the owner as an investor. Advisory only: it recommends, it
does not track net worth for its own sake, and it does not place trades._

**Status:** spec complete (2026-07-20). Product decisions are locked; the software
architecture is intentionally left to the build. Every decision below traces to a
resolved ticket under [`.scratch/vn-stock-tool/`](.scratch/vn-stock-tool/map.md).

---

## 1. The investor it serves (Investor Profile)

The tool is tuned to one specific investor. This profile is captured once (stable;
revisited only on life events), not per run.

| Dimension | Value |
|---|---|
| **Goal** | Long-term wealth growth — maximize total return |
| **Horizon** | 10+ years, untouchable (a separate emergency fund exists) |
| **Risk** | High capacity *and* high appetite, aligned — would buy *more* in a ~35% crash |
| **Capital** | 100M VND now, plus 10M VND/month ongoing |
| **Constraints** | No margin/leverage; no penny/speculative/illiquid names; no ethical sector exclusions |
| **Starting point** | Blank slate — build the portfolio from scratch |

Consequences that shaped the tool: a **focused portfolio (~8–15 names)** — small
capital vs. HOSE's 100-share lots rules out broad diversification — and an
**inherently recurring** workflow driven by the monthly 10M.

---

## 2. How it works — one run, end to end

1. The owner launches the tool (on demand, roughly monthly when new cash arrives).
2. It pulls fresh **end-of-day** data for the eligible universe.
3. It applies **hard gates** (pass/fail quality & safety filters) to that universe.
4. It **ranks** the survivors by PEG (growth-at-reasonable-price) and produces a
   **shortlist (~20–30 names)**, each with its rationale (the numbers behind it).
5. The owner applies **qualitative judgment** and selects the ~8–15 to actually buy.
6. The tool suggests a **position size** for each selected name (equal-weight,
   rounded to whole lots, respecting the sector cap and available cash).
7. It **sell-watches**: re-checks current holdings against the gates and flags any
   that no longer pass, as a prompt to consider selling (never auto-sells).
8. It **logs** the run (shortlist, confirmed buys, prices, date) for later review.

The machine does the data work and the arithmetic; the human keeps every real
decision (which names, whether to buy, whether to sell).

---

## 3. Data

- **Backbone:** the open-source **`vnstock`** library (unofficial JSON APIs from
  Vietcap/VCI + TCBS) — prices, fundamentals, full financial statements, ratios
  (P/E, P/B, ROE, EPS), dividends, ownership, and a screener. Free.
- **Freshness:** end-of-day / daily; data cached locally between runs. No intraday.
- **No broker API** in v1 (deferred; free to add later with whichever broker the
  owner opens to buy). **No web scraping / Playwright** in v1 — the methodology uses
  no scraped-only fields, so none is needed.
- **Caveat:** the unofficial APIs self-disclaim completeness. Acceptable here because
  the field is small (~8–15 names) and the owner cross-checks each pick against the
  broker before buying.

---

## 4. Stock universe

- **All HOSE + HNX names** that clear a liquidity floor.
- **UPCoM excluded** in v1 (weak data, thin liquidity — conflicts with the
  no-illiquid constraint).
- Chosen broad rather than VN30-only: VN30 is too narrow and too bank/real-estate-
  heavy to build a sector-diversified GARP list, and GARP's best finds are often the
  mid-caps VN30 excludes.

---

## 5. Methodology — the screen

**Engine: GARP** (Growth At a Reasonable Price) — growing, genuinely profitable
companies bought at a not-crazy price. Robust in Vietnam because the quality filter
screens out the speculative names the profile already excludes.

**Structure: hard gates → composite rank → human-judged shortlist.**

### Gates (pass/fail — starting values, validate against real data at build)

| Gate | Starting value | Applies to |
|---|---|---|
| ROE | ≥ 15% | all (incl. banks) |
| Debt/Equity | ≤ 1 | non-financials |
| Real earnings | positive net profit **and** positive operating cash flow | non-financials |
| Cash stability | OCF positive in **each of the last 3 years** (< 3 years of statements = fail) | non-financials |
| Cash conversion | 3-yr cumulative OCF ≥ 50% of 3-yr cumulative net profit | non-financials |
| Growth | revenue or EPS growth ≥ ~10%/yr (3-yr avg) | all |
| Liquidity | average daily trading value ≥ ~3 tỷ VND/day | all |

**Banks & financials** are included but **exempt from the Debt/Equity and cash-flow
gates** (a bank structurally carries huge debt), judged instead on ROE + growth +
valuation. Bank-specific quality metrics (bad-loan ratio, capital adequacy) are a
later enhancement.

### Ranking

Survivors are ranked by **PEG ascending** (P/E ÷ growth rate; lowest = best value
for the growth), with **ROE as the tiebreaker**.

### Portfolio construction

- **Sector cap:** ≤ 30% of the portfolio in any one sector (≈ max 3 of ~10 names),
  so a single-sector shock can't dominate the portfolio.
- **Sizing:** equal-weight by default, rounded to whole HOSE lots, within available
  cash and the sector cap. (Rank-tilted sizing is a later option.)

_Validated 2026-07-20 against live `vnstock` data (see
[`.scratch/prototypes/VERDICT.md`](.scratch/prototypes/VERDICT.md)): among 187
liquid HOSE+HNX names, **19 pass all gates** — workable field; **keep these
numbers**. Liquidity in that run used one-day traded value as a stand-in for
ADTV; the real pipeline should use a 20–60 day average._

---

## 6. Output of a run

1. A **ranked shortlist (~20–30 names)** that passed the gates. Each name carries
   its **rationale**: composite rank/score, growth, ROE, PEG/valuation, sector tag,
   liquidity, and gate-pass status — so the owner understands *why* it's there.
2. After the owner selects their ~8–15, a **suggested position size** per name
   (equal-weight, whole lots, sector-cap-respecting).

---

## 7. Cadence & workflow

- **On-demand, ~monthly** — run when new cash arrives or ideas are wanted. No
  scheduler, no continuous monitoring/alerts (that speed suits long-term
  buy-and-hold and avoids nudging over-trading).
- **Sell-watch** on every run (see §2, step 7).
- **Current holdings** live in a **stored local portfolio file**, updated when the
  owner confirms real buys/sells. No broker integration in v1.
- **Decision log** — lightweight; records each run's shortlist, confirmed buys, and
  prices/date for later review. Not a performance-analytics engine.

---

## 8. Explicitly out of scope (v1)

- Placing trades / order execution.
- Net-worth or portfolio tracking as a product.
- Real-time/intraday data; official broker APIs; web scraping / Playwright.
- Full bank-specific analysis, rank-tilted sizing, weighted composite scoring — all
  noted as later enhancements.

---

## 9. Build handoff

- **Architecture is the builder's call.** The decisions above already point at
  Python + `vnstock`, local files for the portfolio and the log, EOD data, and an
  on-demand run; project layout, CLI/UI details, and exact storage are best chosen
  with code in front of you.
- **First build task:** validate the §5 gate numbers against real `vnstock` data
  before wiring the full pipeline — confirm the screen returns a workable field.

---

## Key terms (English · Tiếng Việt)

- **GARP** · mua công ty tăng trưởng tốt với giá hợp lý.
- **Gate (hard gate)** · bộ lọc bắt buộc — không đạt là loại ngay.
- **ROE** · tỷ suất lợi nhuận trên vốn — công ty lời bao nhiêu trên vốn cổ đông.
- **Debt/Equity** · nợ trên vốn — vay nhiều hay ít so với vốn tự có.
- **PEG** · P/E chia cho tốc độ tăng trưởng; ~1 là hợp lý, dưới 1 là rẻ so với tăng trưởng.
- **Sector cap** · giới hạn tỷ trọng mỗi ngành trong danh mục.
- **Shortlist** · danh sách ngắn các mã tốt nhất để xem kỹ.
- **Position size** · số tiền bỏ vào mỗi mã; **Lot (lô)** · HOSE mua theo lô 100 cổ phiếu.
- **Sell-watch** · mỗi lần chạy, kiểm tra lại mã đang giữ, mã nào rớt chuẩn thì báo.
- **Liquidity (ADTV)** · thanh khoản — giá trị giao dịch trung bình mỗi ngày.
