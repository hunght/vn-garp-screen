---
id: 0004
title: "Decide the tool's cadence and workflow"
labels: [wayfinder:grilling]
status: closed
assignee: hth321
blocked-by: []
---

## Question

Is this a **one-time / on-demand** analysis the owner runs when they want ideas,
or an **ongoing** thing that re-runs on a schedule, remembers prior runs, and
watches existing positions for changes? If ongoing: what triggers a re-run, and
does it alert on anything?

The answer decides whether a decision/performance log and any monitoring exist —
those graduate from here into the fog otherwise.

**Input from T1 (resolved):** the owner adds 10M VND/month, so there is a real
recurring "what do I buy this month" decision regardless. This tilts strongly
toward an ongoing cadence; the open question is really *how much* ongoing
(re-run only, vs. also monitor existing positions).

**Input from 0003 (resolved):** the tool suggests position sizes. On a recurring
run that means it needs the owner's **current holdings** as input (to size the
monthly top-up and respect the sector cap across what's already owned). So this
ticket now also decides **how current-holdings state gets in** — manual entry each
run, a stored portfolio file, or (later) pulled from the broker.

## Resolution

**On-demand ~monthly; sell-watch on holdings; stored portfolio file; lightweight log.**

- **Run trigger — on-demand, ~monthly:** the owner runs it when their 10M arrives
  (or whenever they want ideas). No scheduler, no continuous monitoring/alerts —
  that speed fits long-term buy-and-hold and avoids nudging over-trading.
- **Sell-watch:** each run re-checks the owner's current holdings against the gates
  and **flags** any that no longer pass, as a prompt to *consider* selling. Never
  auto-sells — judgment stays with the owner.
- **Current holdings — stored local portfolio file**, updated when the owner
  confirms actual buys/sells. **No broker integration in v1** (keeps the single
  Tier-A backbone). _Resolves the "existing holdings as an input" fog._
- **Decision log — lightweight:** each run records its shortlist, the owner's
  confirmed buys, and prices/date, for later review. Not a performance-analytics
  engine. _Resolves the "decision / performance log" fog._
