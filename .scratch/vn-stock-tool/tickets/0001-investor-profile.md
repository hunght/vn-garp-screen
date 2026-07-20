---
id: 0001
title: "Define the Investor Profile — dimensions & capture"
labels: [wayfinder:grilling]
status: closed
assignee: hth321
blocked-by: []
---

## Question

What dimensions make up the [[Investor Profile]], and how does the tool capture
them? Candidates to pin down: risk tolerance, time horizon, goals (income vs.
growth vs. preservation), investable capital, and hard constraints (sectors to
avoid, liquidity needs, ESG/religious limits, tax). Which of these matter for
*this* owner, how are they elicited (one-time questionnaire? manual entry?
inferred?), and how stable are they over time?

Resolving this feeds the profile → picks mapping and the methodology (T6).

## Resolution

The [[Investor Profile]] has six dimensions, captured as a **one-time manual
config** (stable; revisited only on life events, never per-run). The owner's
values as elicited:

| Dimension | Value |
|---|---|
| **Goal** | Long-term wealth growth; maximize total return. Not income, not a dated goal, not preservation. |
| **Time horizon** | 10+ years, untouchable. A separate cash emergency fund exists, so the portfolio never has to be sold under duress. |
| **Risk Capacity** | High — long horizon + emergency reserve + surplus money. |
| **Risk Appetite** | High and *aligned* with capacity — would **buy more** in a ~35% crash. No capacity/appetite mismatch to protect against. |
| **Capital** | 100M VND lump sum now **plus** 10M VND/month ongoing (pattern: both). |
| **Constraints** | No margin/leverage (it would break the "buy the crash" strategy via forced liquidation). Exclude penny / speculative / low-liquidity names. No ethical sector exclusions. |
| **Existing holdings** | None — blank slate. Tool designs the portfolio from scratch. |

**Design consequences carried to other tickets:**
- Small capital + HOSE 100-share lots ⇒ a **focused portfolio (~8–15 names)**, not broad diversification. Feeds T6 (methodology sizing) and the parked position-sizing fog.
- 10M/month DCA makes the tool **inherently recurring** ("what do I buy this month"). Strong input to T4 (cadence).
- "Exclude penny/speculative/illiquid" is a **liquidity floor** on the universe. Strong input to T5 (universe).
- Aligned high risk ⇒ methodology may tilt toward **growth/total-return**, but the focused-portfolio constraint argues against single-name concentration. Feeds T6.
