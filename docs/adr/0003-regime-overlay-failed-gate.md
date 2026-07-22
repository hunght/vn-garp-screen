# The market-regime overlay failed its backtest gate — not adopted

Status: accepted (resolves the pending gate in ADR 0001 and ADR 0002)

## Result

A throwaway backtest (`.scratch/regime-backtest/`) ran the overlay against the
pre-committed bar from ADR 0001: beat DCA-and-hold on **terminal wealth** after costs
(0.15% buy; 0.15% + 0.10% sell). Signal computed on VNINDEX ("nhìn vnindex"); traded
on VNINDEX (2008–2026, ~18 yr) and on the E1VFVN30 ETF (2018–2026, ~8 yr). Four
pre-registered variants: MA30, MA40, Donchian-26, Donchian-13.

**Every variant lost to DCA-and-hold, on every instrument and every period** — by
−17% to −27% of terminal multiple over 18 years, and −2% to −9% over the recent
8 years. The overlay roughly halved max drawdown (−54% → ~−20% for the MA variants),
but drawdown reduction was explicitly ruled out as success (ADR 0001: the owner's risk
appetite is high). The favoured "range break" (Donchian) protected drawdown the
*least* (it exits late) and still lost on return. The numbers are **generous** to the
overlay — they ignore ETF bid/ask slippage and dividends, both of which widen the
benchmark's lead.

## Decision

Do **not** build the regime overlay into the product. Buy-and-hold stands; the SPEC §1
"would buy more in a ~35% crash" clause is **reinstated** (it was struck only
conditionally on adoption). DCA wins because monthly contributions already harvest the
cycle — they buy the crashes the overlay sits out.

## What survives (not settled by this test)

**Indexing to avoid single-name jail/fraud risk (phốt/tù)** is a separate, legitimate
point. Buy-and-hold VN30 ETF even out-returned buy-and-hold VNINDEX over 2018–2026 here
(1.75 vs 1.50). Whether an **ETF core beats the GARP basket** is untested and is its own
question — about *diversification*, not *timing*. Timing is closed by the data above.
