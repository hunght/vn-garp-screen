# Market-regime overlay on the GARP screen, gated on a prototype backtest

Status: accepted — **gate resolved FAIL; overlay not adopted (see [ADR 0003](0003-regime-overlay-failed-gate.md))**

## Context & decision

The tool's locked profile is 10+ year buy-and-hold GARP with "would buy *more* in
a ~35% crash." The owner challenged this: VNIndex is strongly cyclical — after big
up-legs it roughly halves from its ATH (~−45% in 2020, ~−43% in 2022, ~−80% in
2007–09) — and in market-wide declines correlation goes to ~1, so even quality
mid-caps fall (often harder, being thinner). He wants to stop holding through the
whole cycle and instead act on the weekly timeframe.

We decided to **evaluate — not yet adopt — an optional market-regime overlay**: a
single *mechanical, symmetric* signal (the same rule flips the basket **off** to
cash on a confirmed weekly downtrend and **on** again on the confirmed up-turn),
applied at the **portfolio level on top of the existing GARP picks**. Stock-picking
is kept, not replaced. Adoption is **gated**: build a throwaway backtest first; the
overlay ships into the product **only if** it beats a DCA-and-hold benchmark on
**terminal wealth after fees and the 0.1% sell tax, judged out-of-sample**. If it
fails the gate, no product code changes and the buy-and-hold profile stands.

## Considered options

- **Index-timing (drop stock-picking, trade a VN30 ETF).** Rejected here — "the index
  is Vin-distorted" argues *against* using the index as the exposure, i.e. *for* active
  picking, not against it. **Reopened by [ADR 0002](0002-vn30-etf-primary-arm.md):** the
  single-name jail/fraud tail is a strong enough counter-argument that VN30 ETF is now
  the backtest's *primary* arm and a live candidate to replace the GARP basket.
- **Per-stock trend signals (cut individual breakdowns).** Rejected — thin mid-cap
  liquidity whipsaws badly; a different discipline from GARP.
- **Discretionary "read the weekly chart."** Rejected — not backtestable,
  hindsight-biased.
- **Keep buy-and-hold unchanged.** The null option; it stands if the gate fails.

## Consequences

- Success is measured on **terminal wealth**, not drawdown. The owner's risk
  appetite is high, so a smoother equity curve is worth little; only *more money*
  after costs justifies the overlay.
- The profile clause "would buy MORE in a ~35% crash" is **struck if the overlay is
  adopted**: when regime = down the basket holds cash and does **not** buy dips,
  however far price falls; it re-enters only on the confirmed up-flip, which arrives
  *above* the bottom. The regime rule overrides the buy-the-dip instinct. (If the
  gate fails, the clause survives.)
- Cadence shifts from "on-demand ~monthly" to a **weekly regime check**; action is
  still rare (only on a flip), so this is monitoring, not over-trading.
- A regime-down flip sells the **entire basket**, superseding the per-stock
  sell-watch for that event and incurring 0.1% sell tax on the whole portfolio each
  off-cycle — a cost the backtest must clear.
