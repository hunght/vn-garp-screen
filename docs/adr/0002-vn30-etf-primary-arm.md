# Test the VN30 ETF as the backtest's primary arm; index-only is a live candidate

Status: accepted (amends the "index-timing rejected" option in ADR 0001) — **backtest complete; overlay rejected (see [ADR 0003](0003-regime-overlay-failed-gate.md))**

## Context & decision

ADR 0001 kept stock-picking and rejected index-timing. A follow-up argument reopened
it: in VN, single-name blow-up risk is real and high — fraud/jail cases (FLC / Trịnh
Văn Quyết, Vạn Thịnh Phát / SCB, Tân Hoàng Minh) wipe a holding out overnight — and in
"only-Vin-gets-pulled" seasons a picked basket lags the index. With only ~8–15 names,
one such blow-up costs ~7–12% of the portfolio.

We decided the prototype's **primary arm is DCA into a tradeable VN30 ETF**
(E1VFVN30 / FUEVN100), with and without the overlay — because that is a real, buyable
instrument (cleaner to backtest than a reconstructed GARP total-return series) and it
is the exact strategy under consideration. The GARP engine is **not retired**; whether
index-only replaces it is decided **after** the backtest clears the ADR 0001 gate.

## The counter that kept it from being an unconditional switch

- **VN30 is itself concentrated** in Vingroup (VIC/VHM/VRE) + banks — a handful of
  names dominate the basket. It does **not** escape the "chairman goes to jail" tail it
  was meant to avoid; if Vượng is jailed, VN30 falls with it.
- **The GARP gates already exclude the pump/fraud names** (FLC/ROS fail real-earnings
  and cash-conversion). "Picking loses to jail risk" is strongest against *unscreened*
  picking, much weaker against a quality-gated basket. Diversification — not indexing
  per se — is the actual defence, and a 30-name ETF diversifies more than 8–15 names.

## Signal families to test (anti-curve-fit discipline)

- **Primary:** weekly close vs a moving average (30- and 40-week) — one parameter,
  hard to overfit.
- **Secondary:** the range/distribution break the owner favours (cut ~20–30% from ATH).
- **Pre-registered:** only these few variants; scored **out-of-sample**; the winner
  must beat DCA-and-hold by a **clear margin**, not a hair (a hair is noise). No wide
  parameter sweep — multiple-comparison guarantees a lucky in-sample "winner".

## Internal-contradiction flag (for the reader)

The motivating argument is internally strained: "VN is fundamentally weak / all pump"
(pessimist) yet "buy the dip, 70–100% every 2 years is easy" (optimist). Both hold
only if the timing edge is real, persistent, and survives costs — exactly what the
ADR 0001 gate tests. The backtest, not the bravado, decides.
