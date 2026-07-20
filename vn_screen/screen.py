"""Orchestrate one screen run: gates → PEG rank → shortlist."""

from __future__ import annotations

from dataclasses import dataclass

from vn_screen.domain import (
    GateResult,
    GateThresholds,
    StockMetrics,
    evaluate_gates,
    peg,
    rank_by_peg,
)


@dataclass(frozen=True)
class ShortlistEntry:
    symbol: str
    sector: str
    roe: float | None
    growth_rate: float | None
    pe: float | None
    peg: float | None
    adtv: float | None
    rank: int


def apply_symbol_exclusions(
    universe: list[StockMetrics],
    excluded: frozenset[str] | set[str],
) -> list[StockMetrics]:
    """Drop symbols the owner refuses (personal / ethical exclusions)."""
    banned = {s.upper() for s in excluded}
    return [m for m in universe if m.symbol.upper() not in banned]


def build_shortlist(
    universe: list[StockMetrics],
    *,
    thresholds: GateThresholds | None = None,
    limit: int = 30,
) -> tuple[list[ShortlistEntry], dict[str, GateResult]]:
    """Return ranked shortlist and per-symbol gate results."""
    gate_by_symbol: dict[str, GateResult] = {}
    survivors: list[StockMetrics] = []
    for m in universe:
        result = evaluate_gates(m, thresholds)
        gate_by_symbol[m.symbol] = result
        if result.passed:
            survivors.append(m)

    ranked = rank_by_peg(survivors)
    shortlist = [
        ShortlistEntry(
            symbol=s.symbol,
            sector=s.sector,
            roe=s.roe,
            growth_rate=s.growth_rate,
            pe=s.pe,
            peg=peg(s),
            adtv=s.adtv,
            rank=i,
        )
        for i, s in enumerate(ranked[:limit], start=1)
    ]
    return shortlist, gate_by_symbol
