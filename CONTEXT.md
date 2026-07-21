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
