# Vietnamese Stock Investing

A single-user decision-support tool that helps its owner decide which Vietnamese
stocks to buy. Forward-looking and advisory: it recommends, it does not merely
track existing holdings, and it does not place trades.

## Language

**Investor Profile**:
The characterization of the tool's owner as an investor — risk tolerance, time
horizon, and goals — used to steer which stocks the tool considers and recommends.
_Avoid_: investment profile (ambiguous — was unclear whether it meant the person or their holdings), portfolio snapshot (that is the factual state of holdings, a different concept).

**Risk Capacity**:
The owner's *objective* ability to absorb losses without being forced to sell —
driven by time horizon, emergency reserves, and how essential the money is.
_Avoid_: risk tolerance (conflates this with the separate psychological measure below).

**Risk Appetite**:
The owner's *psychological* willingness to endure volatility without panic-selling.
Distinct from Risk Capacity; the two can diverge, and the profile must honour the
lower of the two.
_Avoid_: risk tolerance (ambiguous — pick capacity or appetite).

**Gate (hard gate)**:
A pass/fail filter a stock must clear before it can enter the shortlist. Failures
are reported by name (e.g. `roe`, `liquidity`).
_Avoid_: soft score (gates are binary, not weighted).

**PEG**:
Price/Earnings ÷ growth rate (%). Lower means cheaper growth. Used to rank
gate survivors; ROE breaks ties.
_Avoid_: P/E alone (ignores growth).

**Sector cap**:
Maximum portfolio weight in any one industry (default 30%). Applied when sizing
positions, after the owner picks names.

**Sell-watch**:
On every run, re-check current holdings against the gates and flag any that fail —
a prompt to consider selling, never an automatic sell.

**Investor Profile**:
One-time config in `data/profile.json` (capital, horizon, risk). Steers defaults
like monthly `--cash`; not re-asked each run. `ethical_exclusions` is a list of
symbols the owner refuses **by name** — personal conflict or scandal only (currently
FPT, PNJ). Quality concerns are never handled by name bans; they belong to the
gates, so the screen's strength stays testable.

**Cash stability**:
Gate for non-financials: operating cash flow positive in each of the last 3 years.
A single good snapshot year is not "dòng tiền ổn định" — lumpy cash producers fail.

**Cash conversion**:
Gate for non-financials: cumulative 3-year OCF ≥ 50% of cumulative 3-year net
profit, so long-horizon picks are earnings backed by cash, not accrual stories.

## Market regime (considered and **rejected** — see `docs/adr/0003-regime-overlay-failed-gate.md`; terms kept as historical vocabulary)

**Market regime**:
The binary up/down state of the broad market on the **weekly** timeframe, decided
by a mechanical signal. Drives whether the basket is held or moved to cash.
_Avoid_: trend (too vague), sentiment (subjective — regime here is a rule).

**Regime overlay (macro switch)**:
A portfolio-level on/off applied *on top of* the GARP basket: regime down → sell the
whole basket to cash; regime up → redeploy into the GARP picks. Keeps stock-picking;
does not replace it with index-timing.
_Avoid_: market timing (loaded, and implies per-name calls — this is one macro switch),
hedge (the defence is cash, not a hedge instrument).

**Regime signal**:
The single mechanical, **symmetric** rule that flips the overlay — the same rule
turns it off and back on. No separate discretionary re-entry. Two families are on
the test bench: **primary** = weekly close vs a moving average (30-/40-week, one
parameter); **secondary** = a range/distribution break (cut ~20–30% from ATH). Only
these pre-registered variants are tested, and the winner is judged out-of-sample.
_Avoid_: indicator (an indicator is an input; the signal is the pass/fail rule).

**Eat-the-middle (mua đầu gối bán ở cổ)**:
The re-entry/exit philosophy behind the symmetric rule: don't try to nail the exact
bottom or top — take the middle of the move. Justifies acting on a lagging mechanical
signal rather than a discretionary attempt to be early.
_Avoid_: "buy the bottom" / "sell the top" (the rule deliberately does neither).

**Idiosyncratic risk (phốt/tù)**:
The single-name blow-up risk specific to VN — fraud, delisting, or a jailed chairman
(FLC, VTP/SCB, Tân Hoàng Minh) — that wipes a holding out overnight. The main reason
to prefer a diversified basket over ~8–15 names. Note a VN30 ETF only *partly* escapes
it: the ETF is itself concentrated in Vingroup + banks.
_Avoid_: market risk / systematic risk (that is the shared risk the regime overlay
addresses; this is the opposite — name-specific).

## Cycle heat (under evaluation — see `docs/wayfinder/vn-cycle-index/map.md`)

**Cycle heat (nhiệt độ chu kỳ)**:
A 0–100 score of how stretched VN-Index is versus its own history — 0 cold/cheap,
100 hot/expensive — built as an equal-weight average of normalized metrics, CBBI-style.
A *level*, not a trend: unlike the rejected **Regime signal**, it never flips the basket
to cash.
_Avoid_: CBBI (a Bitcoin index), sentiment (subjective), market timing (implies selling).

**Heat tilt (DCA tilt)**:
Scaling the monthly contribution by Cycle heat — invest more when cold, less when hot,
never sell. Money held back goes to a **cash reserve** that is spent in cold months, so
total contributions equal flat DCA.
_Avoid_: value averaging (a different, target-path rule), timing.

## GARP ranking robustness (see `docs/adr/0004-robust-garp-ranking.md`)

**Robust growth**:
The growth rate used for PEG, measured as the **median of yearly YoY growth** and
capped at 35% — not endpoint CAGR, and not the max of revenue vs EPS. Chosen so a
single blow-out year cannot inflate it (min YoY was tried; it emptied the field).
_Avoid_: CAGR (endpoint-sensitive), "max growth" (cherry-picks the flattering figure).

**Earnings spike / cyclical peak**:
A latest year whose net profit is abnormally high versus its own history — either a
one-off event (asset sale) or a cyclical business at its cycle top. Detected as
`latest net profit ÷ median(prior years)`. Both corrupt PEG by depressing trailing P/E.
_Avoid_: "good year" (the point is that it is *not* repeatable).

**Normalized P/E (mid-cycle)**:
P/E computed on **3-year average earnings**, used *only* when a spike/peak is detected
(`> 2×`); genuine growers keep trailing P/E. Protects the ranking from value traps
without penalising real GARP names.
_Avoid_: trailing P/E as the sole basis (fooled by spike/peak earnings).

**Earnings durability**:
A gate: reject a name whose latest net profit is more than **3×** the median of prior
years — the profit is a one-off, not durable for a 10-year hold. Applies to every
sector, financials included (broker profits spike with market booms).
_Avoid_: earnings quality (too broad; this is the specific one-off-spike test).

**Valuation data gate**:
A gate: reject a name whose P/E is missing or zero — a data gap, not a PEG of 0.
_Avoid_: "cheap" / PEG 0 (the valuation is unknown, not low).

**Hold benchmark (DCA-and-hold)**:
The yardstick the overlay must beat before it may ship: the monthly capital invested
into the basket and held, with no timing. Judged on **terminal wealth after fees and
the 0.1% sell tax**, not on drawdown.
_Avoid_: "the market" / VNIndex (the owner holds mid-cap GARP, not the index).
