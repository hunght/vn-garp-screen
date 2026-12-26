# Robust GARP ranking — resist one-off spikes and cyclical-peak earnings

Status: accepted (implemented; thresholds locked 2026-07-23 — 2× normalize / 3×
durability / 35% growth cap; median YoY)

## Context

The r/vozforums thread on the 100M GARP portfolio surfaced a real ranking flaw
(raised by RideWorldly7805, and matching the owner's own doubt about HHS). The screen
ranked HHS #1 with PEG 0.01 / growth 133%. Root cause, confirmed in code:

- `adapt.py`: growth = `max(revenue_CAGR, eps_CAGR)`, CAGR measured endpoint→endpoint —
  a single blow-out year (e.g. a one-off asset-sale profit) inflates growth.
- `domain.py`: `PEG = trailing_pe / growth`. A one-off spike (or a cyclical stock at
  its cycle peak) inflates the latest year's earnings → depresses trailing P/E → PEG
  collapses toward zero → the worst names rank first.

Both the one-off spike and the cyclical peak share one shape: **latest-year earnings
abnormally high**, which corrupts *both* the growth numerator and the P/E.

## Decision

1. **Robust growth** — replace endpoint `max(rev,eps) CAGR` with the **median of
   yearly YoY growth**; drop `max()` (prefer EPS); cap the growth used in PEG at 35%.
   (Min YoY was the first candidate; validation showed it emptied the field to ~7
   bank-heavy names — median restores ~19, matching the original calibration size.)
2. **Normalized P/E, only when suspect** — when the latest year is flagged as a
   spike/peak, compute P/E on **3-year average earnings**; otherwise keep trailing P/E.
   Fixes the P/E side of both failure modes without penalising genuine growers.
3. **Detection** — `latest_net_profit / median(prior years)`: `> 2×` → normalize P/E;
   `> 3×` → **fail a new "earnings durability" gate** (a one-off profit isn't durable
   for a 10-year hold; a sibling of the cash-stability gate).
4. **Validate, don't hardcode** — starting 2× / 3× / 35% locked after a 2026-07-23
   run on the cached liquid universe; HHS (spike ~10×) fails durability; steady
   growers keep trailing P/E.

## Considered & rejected

- **Blanket normalized P/E for every name** — simple, but penalises true growers
  (average earnings < current → higher P/E → real GARP names pushed down; anti-GARP).
- **Gate-only (reject spikes, no P/E change)** — a cyclical rising smoothly into its
  peak still "looks durable" and slips through; the value trap survives.
- **Log-linear regression growth / outlier-year removal** — statistically cleaner but
  more parameters, harder to explain, over-engineered for ~3–5 annual points.
- **Min of yearly YoY** — resists spikes harder than median, but one soft year fails
  otherwise-solid recoveries; emptied the live field.

## Amendment 2026-09-13 — durability extended to financials; valuation-data gate

The first live run after this ADR (175 screened → 18) was dominated by securities
firms riding a market boom, which the non-financial-only durability gate let through:
VIX spike 8.2× (net profit 312 → 966 → 663 → 5,410 tỷ), VCK 4.4×, VPX 3.7×, CTS 3.1×.
On the cached liquid universe (168 names) applying the unchanged **3×** gate to all
sectors fails exactly those brokers (plus LPS, already failing) and **no bank** — the
highest bank ratio is 2.4× (EVF, already failing). Earnings durability is therefore
sector-agnostic; the balance-sheet and cash-flow exemptions for financials stay.

Separately, VCK/VPX/TCX carried **P/E = 0** (missing data), which gave PEG 0.00 and put
them at ranks 1–3. A new **valuation-data** gate fails any name with P/E missing or
≤ 0. Result on cache: 14 survivors (NAB, HAH, CTG, SHB, HDB, TPB, VGS, MBB, BMP, BID,
TCB, MWG, LPB, NTP). Thresholds unchanged.

## Provenance

Distilled from the whole thread, not one comment. Other thread ideas went elsewhere:
VN30-timing → rejected (ADR 0003); concentration 3–5 vs spread → a portfolio-construction
preference in tension with jail/fraud diversification, left open; specific stock tips →
mostly failed the gates.
