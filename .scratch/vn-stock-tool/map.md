---
labels: [wayfinder:map]
title: "Map — Vietnamese stock decision-support tool spec"
---

# Map — Vietnamese stock decision-support tool spec

## Destination

A written **spec** for a single-user tool that recommends which Vietnamese stocks
its owner should buy, steered by an [[Investor Profile]] (the owner's risk
tolerance, horizon, and goals). Plan now; the tool is built in a later, separate
effort. The spec is "done" when nothing about *what to build* is left to decide.

> **Status: COMPLETE (2026-07-20).** All 8 decision tickets closed; no in-scope fog
> remains. The assembled spec lives at [`/SPEC.md`](../../SPEC.md). Runtime
> architecture handed to the build effort.

## Notes

**Domain.** Advisory decision-support, single-user, forward-looking. The tool
recommends; it does **not** track existing net worth as a product, and it does
**not** place trades. Glossary lives in `/CONTEXT.md`.

**Data access.** _Revised after 0002._ The core data (prices, fundamentals,
financial statements, ratios, screener) is available via **unofficial JSON APIs**
(`vnstock` → VCI/Vietcap + TCBS), so persistent Playwright is a **fallback** for
the few fields APIs lack, not the backbone. The access-method choice is ticket 0007.

**Skills every session should consult:** `/grilling` and `/domain-modeling`
(one question at a time; sharpen terms into `/CONTEXT.md` as they crystallise).
Owner's standing prefs: TypeScript, plan-don't-do.

**Tracker convention (local markdown — no external tracker configured).**
- This map is the file labelled `wayfinder:map`. Tickets are files under `./tickets/`.
- A ticket's identity is its `id`. `status:` is `open` | `closed`. `assignee:` is
  the claim — `null` means unclaimed; set it to yourself *before* working a ticket.
- Blocking is expressed by `blocked-by: [<id>, ...]`. A ticket is **unblocked**
  when every id it lists is `closed`.
- The **frontier** = tickets that are `open`, unblocked, and unassigned. Those are
  the ones takeable now.

## Decisions so far

<!-- one line per closed ticket -->

- [Define the Investor Profile — dimensions & capture](./tickets/0001-investor-profile.md) —
  aligned high-risk long-term growth investor; 100M VND now + 10M/month; no margin,
  no penny stocks; blank slate. Focused ~8–15 name portfolio; inherently recurring.
- [Research the Vietnamese stock data-source landscape](./tickets/0002-data-source-landscape.md) —
  core data (fundamentals, statements, ratios, screener) available via free
  unofficial JSON APIs (`vnstock` → VCI + TCBS); Playwright demoted to fallback.
  Unblocked T5 + T6; surfaced [access-method decision](./tickets/0007-data-access-method.md).
- [Choose the data-access method](./tickets/0007-data-access-method.md) —
  single backbone = Tier A (`vnstock`); official broker API deferred; Playwright a
  conditional fallback decided by T6; EOD/daily, locally cached. Original
  "must use Playwright" premise overturned.
- [Choose the core methodology](./tickets/0006-core-methodology.md) —
  **GARP**: hard gates (profitable, low debt, liquid) → composite rank on
  growth+valuation → human-judged shortlist of ~8–15, sector-diversified.
  Playwright confirmed unbuilt. Exact numbers → [calibration](./tickets/0008-calibrate-garp-screen.md).
- [Decide the candidate stock universe](./tickets/0005-stock-universe.md) —
  all HOSE + HNX names above a liquidity floor; **UPCoM excluded** in v1. Broad
  pool over VN30-only (room for mid-cap growth, better diversification).
- [Decide the output shape](./tickets/0003-output-shape.md) —
  ranked shortlist (~20–30) with per-name rationale, then **suggested lot-rounded
  position sizes** (equal-weight default) for the ~8–15 the owner selects. Machine
  sizes, human picks.
- [Decide the cadence](./tickets/0004-cadence.md) —
  **on-demand ~monthly**; each run also **sell-watches** current holdings against
  the gates; holdings kept in a **stored file** (no broker integration in v1);
  lightweight **decision log**.
- [Calibrate the GARP screen](./tickets/0008-calibrate-garp-screen.md) —
  starting numbers (validate at build): gates ROE≥15%, D/E≤1, +cash flow,
  growth≥10%, liquidity≥3 tỷ/day; banks exempt from debt/cash-flow gates; rank by
  **PEG** (ROE tiebreak); sector cap ≤30%.

## Not yet specified

Fog toward the destination — real decisions, too vague to ticket until the
frontier advances:

- ~~Profile → picks mapping~~ — **largely absorbed** into the methodology (0006):
  the profile's growth goal set the GARP engine, its constraints became the gates,
  its focused-portfolio reality set the sector cap. Residual parameter-tuning folds
  into calibration (0008).
- ~~Position sizing / allocation~~ — **resolved** in output-shape (0003):
  equal-weight, lot-rounded, sector-cap-respecting; sizing *method* is a knob in
  calibration 0008.
- ~~Decision / performance log~~ — **resolved** in cadence (0004): a lightweight
  log of shortlist + confirmed buys + prices/date.
- ~~Per-pick rationale~~ — **resolved** in output-shape (0003): each name carries
  its rank/score + key metrics + gate-pass + sector + liquidity.
- ~~Existing holdings as an input~~ — **resolved** in cadence (0004): a stored
  local portfolio file, updated on the owner's confirmation.
_All in-scope fog has cleared — the map is complete._ (Runtime architecture was
ruled out of scope; see below.)
- ~~Specific metrics & thresholds~~ — **graduated** into calibration ticket 0008
  now that the methodology structure is set.

## Out of scope

- **Automated trade execution** — placing orders through a broker. Ruled out of
  this effort; advisory only.
- **Net-worth / portfolio tracking as a product** — aggregating existing holdings
  for their own sake. (Distinct from holdings-as-an-input, which was resolved in
  0004 as a stored file.)
- **Runtime architecture** — the tool's software structure (project layout, how a
  run launches, exact file storage). Handed to the build effort: the locked product
  decisions already constrain it, and the rest is best decided with code in front of
  you. Not a step on the route to the spec.
