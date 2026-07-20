---
id: 0005
title: "Decide the candidate stock universe"
labels: [wayfinder:grilling]
status: closed
assignee: hth321
blocked-by: [0002]
---

## Question

Which Vietnamese stocks are eligible candidates? All of HOSE / HNX / UPCoM, or
VN30 (the large-cap blue chips), or a liquidity- / market-cap-filtered subset?
Trade-off: breadth surfaces more opportunity but includes illiquid, poorly-covered
names; VN30 is safe and data-rich but narrow.

Blocked by the data-source research (T2) — the universe is constrained by what
data and liquidity we can actually get for each name.

**Input from T1 (resolved):** the profile already excludes penny / speculative /
low-liquidity names, so a **liquidity floor** on the universe is a given — the
open question is where to set it (VN30 only vs. a broader liquidity-filtered set).

## Resolution

**Universe = all HOSE + HNX names that clear a liquidity floor; UPCoM excluded in v1.**

- Chose the **broad** pool (option B, ~300+ names), not VN30-only: VN30 is too
  narrow and too bank/real-estate-heavy to build a sector-diversified GARP list,
  and GARP's best finds are often the mid-caps VN30 excludes.
- **UPCoM excluded** — its weak data and thin liquidity directly conflict with the
  fragile-data reality and the profile's no-illiquid-names constraint. Revisit only
  if a later need justifies it.
- The **exact liquidity floor** (min average daily trading value / market cap) is a
  number → calibration ticket 0008.
